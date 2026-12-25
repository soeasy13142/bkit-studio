"""Unified CLI for bkit-studio: list, doctor, build, audit, render, and pack-media."""

from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Sequence

from bkit.registry import discover_scenes, find_blender_executable, get_scene
from bkit.runtime import find_repo_root


def _parse_resolution(text: str) -> tuple[int, int]:
    parts = text.lower().split("x")
    if len(parts) != 2:
        raise ValueError(f"Resolution must be WxH (e.g. 1920x1080), got {text!r}")
    return (int(parts[0]), int(parts[1]))


def _run_blender_job(
    job: dict[str, Any],
    *,
    blender_bin: str | None = None,
    repo_root: Path | None = None,
    stream_output: bool = False,
) -> dict[str, Any]:
    exe = find_blender_executable(blender_bin)
    if exe is None:
        raise FileNotFoundError(
            "Could not find Blender executable. Install Blender 4.2+ or set BKIT_BLENDER_BIN."
        )
    root = repo_root or find_repo_root()
    runner = root / "src" / "bkit" / "render.py"

    with tempfile.TemporaryDirectory(prefix="bkit_job_") as tmp:
        tmp_path = Path(tmp)
        job_file = tmp_path / "job.json"
        res_file = tmp_path / "result.json"
        job_file.write_text(json.dumps(job), encoding="utf-8")

        cmd = [
            str(exe),
            "--background",
            "--python-exit-code",
            "1",
            "--python",
            str(runner),
            "--",
            "--repo-root",
            str(root),
            "--job-json",
            str(job_file),
            "--result-json",
            str(res_file),
        ]

        if stream_output:
            proc = subprocess.run(cmd, check=False)
        else:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )

        if not res_file.is_file():
            stderr_tail = "" if stream_output else (proc.stderr or proc.stdout)[-1500:]
            raise RuntimeError(f"Blender job failed (exit={proc.returncode}):\n{stderr_tail}")

        result = json.loads(res_file.read_text(encoding="utf-8"))
        if proc.returncode != 0 and result.get("ok", True):
            result["ok"] = False
        return result


def _cmd_list(args: argparse.Namespace) -> int:
    scenes = discover_scenes()
    print("bkit-studio registered scenes:")
    tier_order = {"flagship": 0, "example": 1, "template": 2}
    ordered = sorted(scenes.values(), key=lambda s: (tier_order.get(s.tier, 9), s.name))
    if not ordered:
        print("  (no scenes found)")
        return 0
    for spec in ordered:
        w, h = spec.default_resolution
        print(
            f"  [{spec.tier:8s}] {spec.name:20s}  {spec.title} "
            f"({w}x{h}, {spec.frame_end - spec.frame_start + 1}f @ {spec.fps}fps)"
        )
        print(f"             {spec.summary}")
    return 0


def _cmd_doctor(args: argparse.Namespace) -> int:
    exe = find_blender_executable(args.blender)
    if exe is None:
        print("Blender: NOT FOUND (set BKIT_BLENDER_BIN or add blender to PATH)")
        return 1
    print(f"Blender executable: {exe}")
    res = _run_blender_job({"mode": "doctor"}, blender_bin=str(exe))
    print(json.dumps(res, indent=2))
    return 0 if res.get("ok") else 1


def _cmd_build(args: argparse.Namespace) -> int:
    spec = get_scene(args.scene)
    job: dict[str, Any] = {
        "mode": "build",
        "scene_module": spec.module,
        "save_blend": str(Path(args.save_blend).resolve()) if args.save_blend else None,
    }
    res = _run_blender_job(job, blender_bin=args.blender)
    print(json.dumps(res, indent=2))
    return 0 if res.get("ok") else 1


def _cmd_render(args: argparse.Namespace) -> int:
    spec = get_scene(args.scene)
    root = find_repo_root()
    out_dir = Path(args.out_dir) if args.out_dir else (root / "outputs" / spec.name)
    res_wh = _parse_resolution(args.resolution) if args.resolution else spec.default_resolution
    samples = int(args.samples) if args.samples is not None else spec.default_samples

    job: dict[str, Any] = {
        "mode": args.mode,
        "scene_module": spec.module,
        "blend_in": str(Path(args.blend).resolve()) if args.blend else None,
        "save_blend": str(Path(args.save_blend).resolve()) if args.save_blend else None,
        "out_dir": str(out_dir.resolve()),
        "resolution": list(res_wh),
        "samples": samples,
        "noise_threshold": float(args.noise_threshold),
        "prefix": spec.name,
    }
    if args.mode == "hero":
        if args.frames:
            job["frames"] = [int(x.strip()) for x in args.frames.split(",") if x.strip()]
        else:
            job["frames"] = list(spec.hero_frames)
    elif args.mode == "multiview":
        job["frame"] = int(args.frame) if args.frame is not None else spec.multiview_frame
    elif args.mode == "anim":
        job["frame_start"] = int(args.frame_start) if args.frame_start is not None else spec.frame_start
        job["frame_end"] = int(args.frame_end) if args.frame_end is not None else spec.frame_end

    res = _run_blender_job(job, blender_bin=args.blender, stream_output=args.verbose)
    print(json.dumps(res, indent=2))
    return 0 if res.get("ok") else 1


def _cmd_pack_media(args: argparse.Namespace) -> int:
    from PIL import Image  # type: ignore[import-not-found]

    root = find_repo_root()
    spec = get_scene(args.scene)
    frames_dir = Path(args.frames_dir) if args.frames_dir else (root / "outputs" / spec.name / "frames")
    out_dir = Path(args.out_dir) if args.out_dir else (root / "docs" / "media")
    out_dir.mkdir(parents=True, exist_ok=True)

    pngs = sorted(frames_dir.glob("*.png"))
    if not pngs:
        raise FileNotFoundError(f"No PNG frames found in {frames_dir}")

    step = max(1, int(args.frame_step))
    selected = pngs[::step]
    fps = float(args.fps) / step
    duration_ms = max(20, int(round(1000.0 / fps)))

    pil_frames: list[Any] = []
    max_w = int(args.max_width)
    for p in selected:
        img = Image.open(p).convert("RGB")
        if img.width > max_w:
            new_h = int(round(img.height * (max_w / img.width)))
            img = img.resize((max_w, new_h), Image.Resampling.LANCZOS)
        pil_frames.append(img.quantize(colors=int(args.colors), method=Image.Quantize.MEDIANCUT))

    gif_path = out_dir / f"{spec.name}_loop.gif"
    pil_frames[0].save(
        gif_path,
        save_all=True,
        append_images=pil_frames[1:],
        duration=duration_ms,
        loop=0,
        optimize=True,
        disposal=2,
    )
    summary: dict[str, object] = {
        "gif": str(gif_path),
        "gif_mb": round(gif_path.stat().st_size / (1024 * 1024), 2),
        "frames_used": len(pil_frames),
        "duration_ms": duration_ms,
    }

    if args.mp4:
        mp4_path = out_dir / f"{spec.name}_loop.mp4"
        mp4_res = _run_blender_job(
            {
                "mode": "pack-mp4",
                "frames_dir": str(frames_dir.resolve()),
                "out_mp4": str(mp4_path.resolve()),
                "fps": int(args.fps),
            },
            blender_bin=args.blender,
        )
        summary["mp4"] = mp4_res

    print(json.dumps(summary, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="bkit", description="bkit-studio Blender engineering CLI")
    parser.add_argument("--blender", default=None, help="Explicit path to Blender executable")
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="List registered scenes")
    p_list.set_defaults(func=_cmd_list)

    p_doc = sub.add_parser("doctor", help="Check Blender installation, Python/NumPy, and Cycles GPU")
    p_doc.set_defaults(func=_cmd_doctor)

    for cmd_name in ("build", "audit"):
        p_b = sub.add_parser(cmd_name, help="Build and spatially audit a scene headlessly")
        p_b.add_argument("scene", help="Registered scene name")
        p_b.add_argument("--save-blend", default=None, help="Save resulting .blend to path")
        p_b.set_defaults(func=_cmd_build)

    p_r = sub.add_parser("render", help="Render hero stills, multiview diagnostics, or animation")
    p_r.add_argument("scene", help="Registered scene name")
    p_r.add_argument("--mode", choices=("hero", "multiview", "anim"), default="hero")
    p_r.add_argument("--resolution", default=None, help="Resolution as WxH (e.g. 2048x1152)")
    p_r.add_argument("--samples", type=int, default=None, help="Cycles sample count")
    p_r.add_argument("--noise-threshold", type=float, default=0.025)
    p_r.add_argument("--frames", default=None, help="Comma-separated frames for hero mode")
    p_r.add_argument("--frame", type=int, default=None, help="Single frame for multiview mode")
    p_r.add_argument("--frame-start", type=int, default=None)
    p_r.add_argument("--frame-end", type=int, default=None)
    p_r.add_argument("--blend", default=None, help="Render an existing .blend instead of rebuilding")
    p_r.add_argument("--save-blend", default=None, help="Also save the built .blend file")
    p_r.add_argument("--out-dir", default=None, help="Output directory")
    p_r.add_argument("--verbose", action="store_true", help="Stream Blender stdout/stderr")
    p_r.set_defaults(func=_cmd_render)

    p_pm = sub.add_parser("pack-media", help="Pack rendered PNG frames into optimized GIF/MP4")
    p_pm.add_argument("scene", help="Registered scene name")
    p_pm.add_argument("--frames-dir", default=None)
    p_pm.add_argument("--out-dir", default=None)
    p_pm.add_argument("--fps", type=int, default=24)
    p_pm.add_argument(
        "--frame-step",
        type=int,
        default=2,
        help="Keep every Nth frame in GIF for compact size",
    )
    p_pm.add_argument("--max-width", type=int, default=720)
    p_pm.add_argument("--colors", type=int, default=160)
    p_pm.add_argument("--mp4", action="store_true", help="Also encode H.264 MP4 via Blender FFmpeg")
    p_pm.set_defaults(func=_cmd_pack_media)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
