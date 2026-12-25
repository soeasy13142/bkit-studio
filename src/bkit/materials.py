"""Version-resilient procedural PBR, optical, and electromagnetic plasma shader factories."""

from __future__ import annotations

from typing import Any

from bkit.safe_bpy import require_bpy


def _set_input(node: Any, names: tuple[str, ...], value: Any) -> bool:
    for name in names:
        if name in node.inputs:
            node.inputs[name].default_value = value
            return True
    return False


def _get_input(node: Any, names: tuple[str, ...]) -> Any | None:
    for name in names:
        if name in node.inputs:
            return node.inputs[name]
    return None


def _reset_material(name: str) -> tuple[Any, Any]:
    bpy = require_bpy()
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    return mat, nt


def make_metal_material(
    name: str,
    base_color: tuple[float, float, float, float],
    *,
    roughness: float = 0.26,
    metallic: float = 0.96,
    anisotropy: float = 0.25,
    noise_scale: float = 42.0,
    bump_strength: float = 0.025,
    coat_weight: float = 0.0,
) -> Any:
    """Create a procedural CNC-machined metal Principled BSDF material with micro-roughness & bump."""
    mat, nt = _reset_material(name)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    rough_map = nt.nodes.new("ShaderNodeMapRange")
    bump = nt.nodes.new("ShaderNodeBump")

    mapping.inputs["Scale"].default_value = (1.0, 1.0, 4.5)
    noise.inputs["Scale"].default_value = float(noise_scale)
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.55

    rough_map.inputs["From Min"].default_value = 0.25
    rough_map.inputs["From Max"].default_value = 0.78
    rough_map.inputs["To Min"].default_value = max(0.05, float(roughness) - 0.06)
    rough_map.inputs["To Max"].default_value = min(0.92, float(roughness) + 0.07)

    bump.inputs["Strength"].default_value = float(bump_strength)
    bump.inputs["Distance"].default_value = 0.0005

    rgba = (float(base_color[0]), float(base_color[1]), float(base_color[2]), 1.0)
    _set_input(bsdf, ("Base Color",), rgba)
    _set_input(bsdf, ("Metallic",), float(metallic))
    _set_input(bsdf, ("Anisotropic",), float(anisotropy))
    if coat_weight > 0.0:
        _set_input(bsdf, ("Coat Weight", "Clearcoat"), float(coat_weight))
        _set_input(bsdf, ("Coat Roughness", "Clearcoat Roughness"), 0.08)
    mat.diffuse_color = rgba

    nt.links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], rough_map.inputs["Value"])
    nt.links.new(rough_map.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def hardened_steel(name: str = "HardenedSteel") -> Any:
    return make_metal_material(
        name,
        (0.68, 0.71, 0.76, 1.0),
        roughness=0.20,
        metallic=0.98,
        anisotropy=0.35,
        noise_scale=55.0,
        bump_strength=0.02,
    )


def brushed_titanium(name: str = "BrushedTitanium") -> Any:
    return make_metal_material(
        name,
        (0.28, 0.30, 0.34, 1.0),
        roughness=0.30,
        metallic=0.92,
        anisotropy=0.40,
        noise_scale=60.0,
        bump_strength=0.03,
    )


def anodized_aluminum(
    name: str = "AnodizedCobalt",
    color: tuple[float, float, float, float] = (0.08, 0.28, 0.62, 1.0),
) -> Any:
    return make_metal_material(
        name,
        color,
        roughness=0.28,
        metallic=0.88,
        anisotropy=0.15,
        noise_scale=80.0,
        bump_strength=0.018,
        coat_weight=0.25,
    )


def machined_brass(name: str = "MachinedBrass") -> Any:
    return make_metal_material(
        name,
        (0.84, 0.61, 0.21, 1.0),
        roughness=0.22,
        metallic=0.97,
        anisotropy=0.32,
        noise_scale=50.0,
        bump_strength=0.022,
    )


def dark_oxide_steel(name: str = "DarkOxideSteel") -> Any:
    return make_metal_material(
        name,
        (0.06, 0.065, 0.075, 1.0),
        roughness=0.34,
        metallic=0.90,
        anisotropy=0.12,
        noise_scale=70.0,
        bump_strength=0.02,
    )


def optical_acrylic(name: str = "OpticalAcrylic") -> Any:
    """Clear precision-machined acrylic cutaway window with subtle Fresnel edge sheen."""
    mat, nt = _reset_material(name)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    fresnel = nt.nodes.new("ShaderNodeLayerWeight")
    mix = nt.nodes.new("ShaderNodeMixShader")
    ramp = nt.nodes.new("ShaderNodeValToRGB")

    fresnel.inputs["Blend"].default_value = 0.16
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.06, 0.06, 0.06, 1.0)
    ramp.color_ramp.elements[1].position = 0.88
    ramp.color_ramp.elements[1].color = (0.58, 0.58, 0.58, 1.0)

    _set_input(bsdf, ("Base Color",), (0.86, 0.94, 1.0, 1.0))
    _set_input(bsdf, ("Roughness",), 0.03)
    _set_input(bsdf, ("IOR",), 1.49)
    _set_input(bsdf, ("Transmission Weight", "Transmission"), 0.94)
    _set_input(bsdf, ("Coat Weight", "Clearcoat"), 0.35)
    mat.diffuse_color = (0.75, 0.88, 1.0, 0.25)

    nt.links.new(fresnel.outputs["Facing"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def matte_charcoal_studio(name: str = "MatteCharcoalStudio") -> Any:
    mat, nt = _reset_material(name)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    _set_input(bsdf, ("Base Color",), (0.011, 0.013, 0.018, 1.0))
    _set_input(bsdf, ("Roughness",), 0.46)
    _set_input(bsdf, ("Metallic",), 0.10)
    mat.diffuse_color = (0.025, 0.028, 0.036, 1.0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def optical_breadboard_metal(name: str = "OpticalBreadboard") -> Any:
    return make_metal_material(
        name,
        (0.035, 0.04, 0.05, 1.0),
        roughness=0.40,
        metallic=0.82,
        anisotropy=0.10,
        noise_scale=90.0,
        bump_strength=0.015,
    )


def rogers_pcb_substrate(name: str = "RogersPCB") -> Any:
    """Dark emerald-slate high-frequency RF laminate substrate with subtle woven fiberglass texture."""
    mat, nt = _reset_material(name)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    bump = nt.nodes.new("ShaderNodeBump")

    noise.inputs["Scale"].default_value = 180.0
    noise.inputs["Detail"].default_value = 4.0
    bump.inputs["Strength"].default_value = 0.015
    bump.inputs["Distance"].default_value = 0.0002

    rgba = (0.012, 0.062, 0.048, 1.0)
    _set_input(bsdf, ("Base Color",), rgba)
    _set_input(bsdf, ("Roughness",), 0.44)
    _set_input(bsdf, ("Metallic",), 0.02)
    _set_input(bsdf, ("Coat Weight", "Clearcoat"), 0.12)
    mat.diffuse_color = rgba

    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def immersion_gold_copper(name: str = "ImmersionGold") -> Any:
    return make_metal_material(
        name,
        (0.95, 0.72, 0.24, 1.0),
        roughness=0.16,
        metallic=0.99,
        anisotropy=0.20,
        noise_scale=85.0,
        bump_strength=0.012,
    )


def rf_absorber_carbon(name: str = "RFAbsorberCarbon") -> Any:
    mat, nt = _reset_material(name)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    _set_input(bsdf, ("Base Color",), (0.015, 0.018, 0.022, 1.0))
    _set_input(bsdf, ("Roughness",), 0.85)
    _set_input(bsdf, ("Metallic",), 0.0)
    mat.diffuse_color = (0.02, 0.02, 0.025, 1.0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def plasma_field_shader(
    name: str = "PlasmaField",
    *,
    r_min: float = 0.035,
    r_max: float = 0.36,
    emission_strength: float = 2.6,
) -> Any:
    """Standalone-playable radial-intensity EM radiation lobe shader using Object-space length."""
    mat, nt = _reset_material(name)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    vec_len = nt.nodes.new("ShaderNodeVectorMath")
    vec_len.operation = "LENGTH"

    norm_range = nt.nodes.new("ShaderNodeMapRange")
    norm_range.clamp = True
    norm_range.inputs["From Min"].default_value = float(r_min)
    norm_range.inputs["From Max"].default_value = float(r_max)
    norm_range.inputs["To Min"].default_value = 0.0
    norm_range.inputs["To Max"].default_value = 1.0

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "B_SPLINE"
    cr.elements[0].position = 0.0
    cr.elements[0].color = (0.02, 0.04, 0.28, 1.0)
    cr.elements[1].position = 1.0
    cr.elements[1].color = (1.0, 0.58, 0.08, 1.0)
    e1 = cr.elements.new(0.24)
    e1.color = (0.02, 0.36, 0.96, 1.0)
    e2 = cr.elements.new(0.50)
    e2.color = (0.04, 0.88, 0.86, 1.0)
    e3 = cr.elements.new(0.78)
    e3.color = (0.96, 0.12, 0.46, 1.0)

    # Opacity & emission scale smoothly with field intensity + Fresnel edge glow
    layer_w = nt.nodes.new("ShaderNodeLayerWeight")
    layer_w.inputs["Blend"].default_value = 0.35

    strength_mul = nt.nodes.new("ShaderNodeMath")
    strength_mul.operation = "MULTIPLY"
    strength_mul.inputs[1].default_value = float(emission_strength)

    strength_add = nt.nodes.new("ShaderNodeMath")
    strength_add.operation = "ADD"
    strength_add.inputs[1].default_value = 0.55

    opacity_mul = nt.nodes.new("ShaderNodeMath")
    opacity_mul.operation = "MULTIPLY"
    opacity_mul.inputs[1].default_value = 0.62

    opacity_add = nt.nodes.new("ShaderNodeMath")
    opacity_add.operation = "ADD"
    opacity_add.use_clamp = True

    fresnel_scale = nt.nodes.new("ShaderNodeMath")
    fresnel_scale.operation = "MULTIPLY"
    fresnel_scale.inputs[1].default_value = 0.34

    emission = nt.nodes.new("ShaderNodeEmission")
    transparent = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")

    nt.links.new(tex_coord.outputs["Object"], vec_len.inputs[0])
    nt.links.new(vec_len.outputs["Value"], norm_range.inputs["Value"])
    nt.links.new(norm_range.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], emission.inputs["Color"])

    nt.links.new(norm_range.outputs["Result"], strength_mul.inputs[0])
    nt.links.new(strength_mul.outputs["Value"], strength_add.inputs[0])
    nt.links.new(strength_add.outputs["Value"], emission.inputs["Strength"])

    nt.links.new(norm_range.outputs["Result"], opacity_mul.inputs[0])
    nt.links.new(layer_w.outputs["Facing"], fresnel_scale.inputs[0])
    nt.links.new(opacity_mul.outputs["Value"], opacity_add.inputs[0])
    nt.links.new(fresnel_scale.outputs["Value"], opacity_add.inputs[1])

    nt.links.new(opacity_add.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(transparent.outputs["BSDF"], mix.inputs[1])
    nt.links.new(emission.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])

    mat.diffuse_color = (0.12, 0.78, 0.95, 0.65)
    return mat


def phase_bar_shader(name: str = "PhaseBarEmission", *, emission_strength: float = 4.2) -> Any:
    """Per-object color-driven shader for 64-channel RF phase pillars & wavefront shells."""
    mat, nt = _reset_material(name)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    obj_info = nt.nodes.new("ShaderNodeObjectInfo")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    _set_input(bsdf, ("Roughness",), 0.18)
    _set_input(bsdf, ("Metallic",), 0.15)
    _set_input(bsdf, ("Emission Strength",), float(emission_strength))

    nt.links.new(obj_info.outputs["Color"], bsdf.inputs["Base Color"])
    em_in = _get_input(bsdf, ("Emission Color", "Emission"))
    if em_in is not None:
        nt.links.new(obj_info.outputs["Color"], em_in)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def callout_emissive_material(
    name: str,
    color: tuple[float, float, float, float],
    *,
    emission_strength: float = 3.8,
) -> Any:
    """Crisp self-illuminated material for 3D engineering callouts, arcs, and leader lines."""
    mat, nt = _reset_material(name)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    rgba = (float(color[0]), float(color[1]), float(color[2]), 1.0)
    em.inputs["Color"].default_value = rgba
    em.inputs["Strength"].default_value = float(emission_strength)
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    mat.diffuse_color = rgba
    return mat
