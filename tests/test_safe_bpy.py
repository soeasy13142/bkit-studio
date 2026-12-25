"""Offline unit tests for L0 bkit.safe_bpy enhancements."""

from __future__ import annotations

from types import SimpleNamespace

from bkit import safe_bpy


def test_select_cycles_device_type_priority_and_fallback() -> None:
    assert safe_bpy._select_cycles_device_type(["CPU", "CUDA", "OPTIX"]) == "OPTIX"
    assert safe_bpy._select_cycles_device_type(["CPU", "CUDA"]) == "CUDA"
    assert safe_bpy._select_cycles_device_type(["CPU", "METAL"]) == "METAL"
    assert safe_bpy._select_cycles_device_type(["CPU", "HIP"]) == "HIP"
    assert safe_bpy._select_cycles_device_type(["CPU"]) == "NONE"
    assert safe_bpy._select_cycles_device_type([]) == "NONE"


def test_set_action_interpolation_blender_4x_fcurves() -> None:
    kp1 = SimpleNamespace(interpolation="BEZIER")
    kp2 = SimpleNamespace(interpolation="BEZIER")
    fc = SimpleNamespace(keyframe_points=[kp1, kp2])
    action = SimpleNamespace(fcurves=[fc])
    obj = SimpleNamespace(animation_data=SimpleNamespace(action=action))

    updated = safe_bpy.set_action_interpolation(obj, "LINEAR")

    assert updated == 2
    assert kp1.interpolation == "LINEAR"
    assert kp2.interpolation == "LINEAR"


def test_set_action_interpolation_blender_5x_slotted_actions() -> None:
    kp1 = SimpleNamespace(interpolation="BEZIER")
    kp2 = SimpleNamespace(interpolation="CONSTANT")
    fc = SimpleNamespace(keyframe_points=[kp1, kp2])
    slot = object()

    class FakeStrip:
        def channelbag(self, requested_slot: object) -> object | None:
            if requested_slot is slot:
                return SimpleNamespace(fcurves=[fc])
            return None

    action = SimpleNamespace(layers=[SimpleNamespace(strips=[FakeStrip()])])
    obj = SimpleNamespace(animation_data=SimpleNamespace(action=action, action_slot=slot))

    updated = safe_bpy.set_action_interpolation(obj, "LINEAR")

    assert updated == 2
    assert kp1.interpolation == "LINEAR"
    assert kp2.interpolation == "LINEAR"


def test_set_action_interpolation_handles_missing_animation_data() -> None:
    obj = SimpleNamespace(animation_data=None)
    assert safe_bpy.set_action_interpolation(obj, "LINEAR") == 0
