from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Euler, Vector


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--addon-root", required=True)
    parser.add_argument("--scene-json", required=True)
    parser.add_argument("--mesh-root", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--resolution", type=int, default=2200)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--focus-x", type=float)
    parser.add_argument("--focus-y", type=float)
    parser.add_argument("--focus-z", type=float)
    parser.add_argument("--focus-span", type=float)
    return parser.parse_args(argv)


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def register_addon(addon_root: Path) -> None:
    sys.path.insert(0, str(addon_root))
    import io_scene_psk_psa  # type: ignore

    io_scene_psk_psa.register()


def import_static_mesh(psk_path: Path):
    from io_scene_psk_psa.psk.importer import PskImportOptions, import_psk  # type: ignore
    from io_scene_psk_psa.psk.reader import read_psk  # type: ignore

    existing_names = {obj.name for obj in bpy.data.objects}
    psk = read_psk(str(psk_path))
    options = PskImportOptions()
    options.name = psk_path.stem
    options.should_import_mesh = True
    options.should_import_skeleton = False
    options.should_import_materials = False
    options.should_import_vertex_normals = True
    options.should_import_extra_uvs = False
    options.should_import_shape_keys = False
    options.should_import_vertex_colors = False
    options.scale = 1.0
    import_psk(psk, bpy.context, options)
    new_objects = [obj for obj in bpy.data.objects if obj.name not in existing_names]
    return next(obj for obj in new_objects if obj.type == "MESH")


def setup_scene(resolution: int):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.image_settings.file_format = "PNG"
    scene.render.resolution_x = resolution
    scene.render.resolution_y = resolution
    scene.render.film_transparent = False
    scene.display.shading.light = "STUDIO"
    scene.display.shading.studio_light = "studio.sl"
    scene.display.shading.color_type = "OBJECT"
    scene.display.shading.background_type = "VIEWPORT"
    scene.display.shading.background_color = (0.94, 0.94, 0.93)
    scene.display.shading.show_cavity = True
    scene.display.shading.show_specular_highlight = True
    scene.display.shading.cavity_type = "WORLD"
    scene.display.shading.curvature_ridge_factor = 1.6
    scene.display.shading.curvature_valley_factor = 0.8
    return scene


def game_asset_to_psk_path(mesh_root: Path, game_asset_path: str) -> Path:
    rel = game_asset_path.removeprefix("/Game/").replace("/", "\\")
    base = mesh_root / "Game" / Path(rel)
    psk = base.with_suffix(".psk")
    pskx = base.with_suffix(".pskx")
    if psk.exists():
        return psk
    if pskx.exists():
        return pskx
    raise FileNotFoundError(f"Missing PSK/PSKX for {game_asset_path}")


def color_for_asset(asset_path: str) -> tuple[float, float, float, float]:
    lower = asset_path.lower()
    if any(token in lower for token in ("plank", "platform", "bridge", "floor", "board", "elevator", "lift", "wall", "module", "beam", "panel")):
        return (0.79, 0.67, 0.47, 1.0)
    if any(token in lower for token in ("track", "circuit", "switch", "target")):
        return (0.68, 0.54, 0.33, 1.0)
    if any(token in lower for token in ("wheel", "gear", "cog", "machine", "piston", "counterweight", "sinker")):
        return (0.38, 0.49, 0.63, 1.0)
    if any(token in lower for token in ("saw", "blade", "danger", "trap")):
        return (0.74, 0.34, 0.30, 1.0)
    return (0.60, 0.60, 0.58, 1.0)


def is_walkable_asset(asset_path: str) -> bool:
    lower = asset_path.lower()
    return any(
        token in lower
        for token in (
            "platform",
            "plank",
            "board",
            "bridge",
            "floor",
            "lift",
            "elevator",
            "machinetrackplattform",
            "trackplattform",
            "base",
            "plankthing",
            "nailplank",
            "cart",
            "hatch",
        )
    )


def add_walkable_overlay(obj: bpy.types.Object, asset_path: str) -> None:
    if not is_walkable_asset(asset_path):
        return
    corners = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    min_x = min(v.x for v in corners)
    max_x = max(v.x for v in corners)
    min_y = min(v.y for v in corners)
    max_y = max(v.y for v in corners)
    min_z = min(v.z for v in corners)
    max_z = max(v.z for v in corners)
    span_x = max_x - min_x
    span_y = max_y - min_y
    span_z = max_z - min_z
    if span_x < 40 or span_y < 40:
        return

    overlay_height = max(span_z * 0.04, 18.0)
    bpy.ops.mesh.primitive_cube_add(location=((min_x + max_x) / 2, (min_y + max_y) / 2, max_z + overlay_height * 0.5))
    overlay = bpy.context.active_object
    overlay.name = f"walkable_{obj.name}"
    overlay.scale = Vector((max(span_x * 0.53, 1.0), max(span_y * 0.53, 1.0), overlay_height * 0.5))
    overlay.color = (0.47, 0.86, 0.53, 1.0)


def build_scene(scene_json: Path, mesh_root: Path, limit: int) -> tuple[list[bpy.types.Object], list[dict]]:
    payload = json.loads(scene_json.read_text(encoding="utf-8"))
    instances = payload["instances"]
    if limit > 0:
        instances = instances[:limit]

    imported_cache: dict[str, bpy.types.Object] = {}
    placed_objects: list[bpy.types.Object] = []
    used_instances: list[dict] = []

    for instance in instances:
        asset = instance["game_asset_path"]
        if not asset:
            continue
        if asset not in imported_cache:
            mesh_path = game_asset_to_psk_path(mesh_root, asset)
            source_obj = import_static_mesh(mesh_path)
            source_obj.name = f"src_{Path(asset).stem}"
            source_obj.hide_render = True
            source_obj.hide_viewport = True
            imported_cache[asset] = source_obj

        source = imported_cache[asset]
        obj = source.copy()
        obj.data = source.data.copy()
        bpy.context.scene.collection.objects.link(obj)

        loc = instance["location"]
        rot = instance["rotation"]
        scale = instance["scale"]
        obj.location = Vector((loc[0], loc[1], loc[2]))
        obj.rotation_mode = "XYZ"
        obj.rotation_euler = Euler((rot[0], rot[1], rot[2]), "XYZ")
        obj.scale = Vector((scale[0], scale[1], scale[2]))
        obj.hide_render = False
        obj.hide_viewport = False
        obj.color = color_for_asset(asset)
        add_walkable_overlay(obj, asset)

        placed_objects.append(obj)
        used_instances.append(instance)

    return placed_objects, used_instances


def fit_iso_camera(scene, objects: list[bpy.types.Object], focus: tuple[float, float, float] | None = None, focus_span: float | None = None) -> dict:
    camera_data = bpy.data.cameras.new("SceneIsoCamera")
    camera = bpy.data.objects.new("SceneIsoCamera", camera_data)
    scene.collection.objects.link(camera)
    scene.camera = camera

    corners = []
    for obj in objects:
        corners.extend([obj.matrix_world @ Vector(corner) for corner in obj.bound_box])
    min_x = min(v.x for v in corners)
    max_x = max(v.x for v in corners)
    min_y = min(v.y for v in corners)
    max_y = max(v.y for v in corners)
    min_z = min(v.z for v in corners)
    max_z = max(v.z for v in corners)
    auto_center = Vector(((min_x + max_x) / 2, (min_y + max_y) / 2, (min_z + max_z) / 2))
    span_x = max_x - min_x
    span_y = max_y - min_y
    span_z = max_z - min_z
    auto_span = max(span_x, span_y, span_z, 1.0)

    center = Vector(focus) if focus is not None else auto_center
    span = max(float(focus_span), 1.0) if focus_span is not None else auto_span

    camera.location = Vector((center.x + span * 1.05, center.y - span * 1.05, center.z + span * 0.9))
    camera.rotation_mode = "XYZ"
    camera.rotation_euler = (math.radians(62), 0.0, math.radians(43))
    camera_data.type = "ORTHO"
    camera_data.ortho_scale = span * 1.35
    camera_data.clip_start = 0.1
    camera_data.clip_end = span * 20.0

    light_data = bpy.data.lights.new(name="Sun", type="SUN")
    light = bpy.data.objects.new(name="Sun", object_data=light_data)
    scene.collection.objects.link(light)
    light.location = Vector((center.x + span * 1.6, center.y - span * 1.8, center.z + span * 2.0))
    light.rotation_euler = (math.radians(48), 0.0, math.radians(32))
    light_data.energy = 3.2

    return {
        "center": [center.x, center.y, center.z],
        "auto_center": [auto_center.x, auto_center.y, auto_center.z],
        "camera_span": span,
        "span_x": span_x,
        "span_y": span_y,
        "span_z": span_z,
        "min_z": min_z,
        "max_z": max_z,
    }


def main() -> None:
    argv = sys.argv
    if "--" not in argv:
        raise SystemExit("Expected Blender args after --")
    args = parse_args(argv[argv.index("--") + 1 :])

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    reset_scene()
    register_addon(Path(args.addon_root))
    scene = setup_scene(args.resolution)
    objects, used_instances = build_scene(Path(args.scene_json), Path(args.mesh_root), args.limit)
    if not objects:
        raise RuntimeError("No objects were placed into the scene.")
    focus = None
    if args.focus_x is not None and args.focus_y is not None and args.focus_z is not None:
        focus = (args.focus_x, args.focus_y, args.focus_z)
    meta = fit_iso_camera(scene, objects, focus=focus, focus_span=args.focus_span)

    out_path = output_dir / "scene_iso.png"
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)

    summary = {
        "scene_json": args.scene_json,
        "mesh_root": args.mesh_root,
        "instance_count": len(used_instances),
        "output": str(out_path),
        **meta,
    }
    (output_dir / "render_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
