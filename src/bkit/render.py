"""Headless Blender-side build, audit, multiview diagnostic, Cycles OptiX render, and MP4 pack runner."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

# Bootstrap repo src/ and root onto sys.path when invoked directly via `blender --python src/bkit/render.py`.
_SRC_DIR = str(Path(__file__).resolve().parents[1])
_REPO_DIR = str(Path(__file__).resolve().parents[2])
for _p in (_REPO_DIR, _SRC_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from bkit.geometry import AABB, frame_bounds_camera_positions  # noqa: E402
from bkit.inspect import point_camera_at  # noqa: E402
from bkit.runtime import ensure_repo_on_path, run_scene  # noqa: E402
from bkit.safe_bpy import configure_cycles_optix, get_enum_identifiers, require_bpy  # noqa: E402
from bkit.spatial import world_aabb  # noqa: E402


def _extract_audit_ok(report: Any) -> bool:
    if not isinstance(report, dict):
        return True
    if "ok" in report:
        return bool(report["ok"])
    for key in ("audit", "structural_audit"):
        sub = report.get(key)
        if isinstance(sub, dict) and "ok" in sub:
            return bool(sub["ok"])
    return True


def _subject_bounds() -> AABB:
    bpy = require_bpy()
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ignore_prefixes = ("Studio", "OpticalBreadboard", "Breadboard", "Callout")
    pts: list[tuple[float, float, float]] = []
    for obj in bpy.context.scene.objects:
        if obj.type != "MESH":
            continue
        if obj.name.startswith(ignore_prefixes):
            continue
        box = world_aabb(obj, depsgraph=dg)
        pts.append(box.min_pt)
        pts.append(box.max_pt)
    if not pts:
        return AABB(min_pt=(-0.25, -0.25, 0.0), max_pt=(0.25, 0.25, 0.35))
    return AABB.from_points(pts)


def _configure_png_output(scene: Any) -> None:
    img = scene.render.image_settings
    formats = get_enum_identifiers(type(img), "file_format")
    if "PNG" in formats:
        img.file_format = "PNG"
    if hasattr(img, "color_mode"):
        modes = get_enum_identifiers(type(img), "color_mode")
        if "RGB" in modes:
            img.color_mode = "RGB"
    if hasattr(img, "compression"):
        img.compression = 15


def _pack_mp4_via_vse(frames_dir: Path, out_mp4: Path, *, fps: int = 24) -> dict[str, object]:
    """Assemble PNG image sequence into an H.264 MP4 using Blender's bundled FFmpeg."""
    bpy = require_bpy()
    pngs = sorted(frames_dir.glob("*.png"))
    if not pngs:
        raise FileNotFoundError(f"No PNG frames found in {frames_dir}")

    scene = bpy.context.scene
    if scene.sequence_editor is None:
        scene.sequence_editor_create()
    seq_ed = scene.sequence_editor
    strips = seq_ed.strips if hasattr(seq_ed, "strips") else seq_ed.sequences
    for st in list(strips):
        strips.remove(st)

    # Read dimensions from first image
    img0 = bpy.data.images.load(str(pngs[0]))
    w, h = int(img0.size[0]), int(img0.size[1])
    bpy.data.images.remove(img0)

    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.resolution_percentage = 100
    scene.render.fps = int(fps)
    scene.frame_start = 1
    scene.frame_end = len(pngs)

    new_img = getattr(strips, "new_image", None)
    if new_img is None:
        raise RuntimeError("Blender sequence editor has no new_image API")
    strip = new_img(
        name="BKitSequence",
        filepath=str(pngs[0]),
        channel=1,
        frame_start=1,
    )
    for p in pngs[1:]:
        strip.elements.append(p.name)

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(out_mp4)
    img_settings = scene.render.image_settings
    if hasattr(img_settings, "media_type"):
        media_types = get_enum_identifiers(type(img_settings), "media_type")
        if "VIDEO" in media_types:
            img_settings.media_type = "VIDEO"
    formats = get_enum_identifiers(type(img_settings), "file_format")
    if "FFMPEG" in formats:
        img_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "HIGH"
    scene.render.ffmpeg.ffmpeg_preset = "GOOD"
    bpy.ops.render.render(animation=True)
    return {"mp4": str(out_mp4), "frames": len(pngs), "resolution": [w, h], "fps": int(fps)}


def run_headless_job(job: dict[str, Any]) -> dict[str, object]:
    """Execute a structured build/render/pack-mp4 job inside Blender."""
    bpy = require_bpy()
    mode = str(job.get("mode", "build"))

    if mode == "doctor":
        cfg = configure_cycles_optix(samples=16, resolution=(320, 180))
        import numpy as np

        return {
            "ok": True,
            "blender_version": list(bpy.app.version[:3]),
            "python_version": sys.version.split()[0],
            "numpy_version": str(np.__version__),
            "cycles": cfg,
        }

    if mode == "pack-mp4":
        res = _pack_mp4_via_vse(
            Path(job["frames_dir"]),
            Path(job["out_mp4"]),
            fps=int(job.get("fps", 24)),
        )
        return {"ok": True, **res}

    scene_module = str(job["scene_module"])
    blend_in = job.get("blend_in")
    if blend_in:
        bpy.ops.wm.open_mainfile(filepath=str(blend_in))
        build_report: dict[str, object] = {"loaded_blend": str(blend_in), "ok": True}
    else:
        build_kwargs = dict(job.get("build_kwargs", {}))
        build_report = run_scene(scene_module, reload_bkit=False, **build_kwargs)

    audit_ok = _extract_audit_ok(build_report)
    save_blend = job.get("save_blend")
    if save_blend:
        target = Path(save_blend)
        target.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(target))

    if mode == "build":
        return {"ok": audit_ok, "build_report": build_report, "saved_blend": save_blend}

    scene = bpy.context.scene
    res = tuple(job.get("resolution", (1920, 1080)))
    samples = int(job.get("samples", 128))
    noise_threshold = float(job.get("noise_threshold", 0.02))
    cycles_info = configure_cycles_optix(
        scene,
        samples=samples,
        resolution=(int(res[0]), int(res[1])),
        use_denoising=True,
        noise_threshold=noise_threshold,
    )
    _configure_png_output(scene)

    out_dir = Path(job["out_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)
    rendered_files: list[str] = []

    if mode == "hero":
        frames = [int(f) for f in job.get("frames", [1])]
        prefix = str(job.get("prefix", "hero"))
        for f in frames:
            scene.frame_set(f)
            out_path = out_dir / f"{prefix}_f{f:03d}.png"
            scene.render.filepath = str(out_path)
            bpy.ops.render.render(write_still=True)
            rendered_files.append(str(out_path))
    elif mode == "multiview":
        frame = int(job.get("frame", 1))
        scene.frame_set(frame)
        box = _subject_bounds()
        views = tuple(job.get("views", ("hero", "side", "top", "back")))
        positions = frame_bounds_camera_positions(box, views=views, distance_factor=2.3)

        orig_cam = scene.camera
        diag_cam_data = bpy.data.cameras.new("BKitDiagCamera")
        diag_cam_data.lens = 45.0
        diag_cam = bpy.data.objects.new("BKitDiagCamera", diag_cam_data)
        scene.collection.objects.link(diag_cam)
        scene.camera = diag_cam

        for view_name, cam_info in positions.items():
            loc = tuple(cam_info["location"])
            tgt = tuple(cam_info["target"])
            point_camera_at(diag_cam, tgt, location=loc)
            out_path = out_dir / f"multiview_{view_name}_f{frame:03d}.png"
            scene.render.filepath = str(out_path)
            bpy.ops.render.render(write_still=True)
            rendered_files.append(str(out_path))

        scene.camera = orig_cam
        bpy.data.objects.remove(diag_cam, do_unlink=True)
    elif mode == "anim":
        f_start = int(job.get("frame_start", scene.frame_start))
        f_end = int(job.get("frame_end", scene.frame_end))
        frames_dir = out_dir / "frames"
        frames_dir.mkdir(parents=True, exist_ok=True)
        for f in range(f_start, f_end + 1):
            scene.frame_set(f)
            out_path = frames_dir / f"frame_{f:04d}.png"
            scene.render.filepath = str(out_path)
            bpy.ops.render.render(write_still=True)
            rendered_files.append(str(out_path))
    else:
        raise ValueError(f"Unsupported render mode: {mode!r}")

    return {
        "ok": audit_ok,
        "mode": mode,
        "cycles": cycles_info,
        "rendered_count": len(rendered_files),
        "rendered_files": rendered_files[:5],
        "out_dir": str(out_dir),
    }


def _main_blender_entry() -> int:
    argv = sys.argv
    if "--" in argv:
        script_args = argv[argv.index("--") + 1 :]
    else:
        script_args = []

    parser = argparse.ArgumentParser(description="bkit Blender-side headless runner")
    parser.add_argument("--repo-root", required=True)
    parser.add_argument("--job-json", required=True)
    parser.add_argument("--result-json", required=True)
    ns = parser.parse_args(script_args)

    ensure_repo_on_path(ns.repo_root)
    job = json.loads(Path(ns.job_json).read_text(encoding="utf-8"))
    result = run_headless_job(job)
    Path(ns.result_json).write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("BKIT_JOB_DONE", json.dumps({"ok": result.get("ok", True)}))
    return 0 if result.get("ok", True) else 1


if __name__ == "__main__":
    raise SystemExit(_main_blender_entry())
