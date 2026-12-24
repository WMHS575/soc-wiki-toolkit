from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--addon-root", required=True)
    parser.add_argument("--psk", required=True)
    parser.add_argument("--output-dir", required=True)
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


def ensure_material(obj: bpy.types.Object) -> None:
    material = bpy.data.materials.new(name="DebugMaterial")
    material.use_nodes = True
    bsdf = material.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None:
        bsdf.inputs["Base Color"].default_value = (0.83, 0.45, 0.28, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.85
    obj.data.materials.clear()
    obj.data.materials.append(material)


def render_views(obj: bpy.types.Object, output_dir: Path) -> dict:
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.image_settings.file_format = "PNG"
    scene.render.resolution_x = 1400
    scene.render.resolution_y = 1400
    scene.render.film_transparent = False
    scene.render.use_file_extension = True
    scene.eevee.taa_render_samples = 16
    scene.world = bpy.data.worlds.new("DebugWorld")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    if bg is not None:
        bg.inputs[0].default_value = (0.98, 0.98, 0.98, 1.0)
        bg.inputs[1].default_value = 1.0

    bbox = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    center = sum(bbox, Vector()) / len(bbox)
    min_x = min(v.x for v in bbox)
    max_x = max(v.x for v in bbox)
    min_y = min(v.y for v in bbox)
    max_y = max(v.y for v in bbox)
    min_z = min(v.z for v in bbox)
    max_z = max(v.z for v in bbox)
    span_x = max_x - min_x
    span_y = max_y - min_y
    span_z = max_z - min_z
    span = max(span_x, span_y, span_z, 1.0)

    sun_data = bpy.data.lights.new(name="Sun", type="SUN")
    sun_data.energy = 3.5
    sun = bpy.data.objects.new("Sun", sun_data)
    scene.collection.objects.link(sun)
    sun.location = Vector((center.x + span * 1.8, center.y - span * 1.6, center.z + span * 2.5))
    sun.rotation_euler = (0.8, 0.0, 0.5)

    camera_data = bpy.data.cameras.new("DebugCamera")
    camera = bpy.data.objects.new("DebugCamera", camera_data)
    scene.collection.objects.link(camera)
    scene.camera = camera

    views = {
        "iso": {
            "location": (center.x + span * 1.2, center.y - span * 1.2, center.z + span * 1.0),
            "rotation": (1.08, 0.0, 0.75),
            "type": "PERSP",
        },
        "topdown": {
            "location": (center.x, center.y, center.z + span * 2.0),
            "rotation": (0.0, 0.0, 0.0),
            "type": "ORTHO",
            "ortho_scale": span * 1.2,
        },
    }

    outputs = {}
    for name, view in views.items():
        camera.location = Vector(view["location"])
        camera.rotation_mode = "XYZ"
        camera.rotation_euler = view["rotation"]
        camera_data.type = view["type"]
        camera_data.clip_start = 0.1
        camera_data.clip_end = span * 20.0
        if view["type"] == "ORTHO":
            camera_data.ortho_scale = view["ortho_scale"]
        out_path = output_dir / f"{name}.png"
        scene.render.filepath = str(out_path)
        bpy.ops.render.render(write_still=True)
        outputs[name] = str(out_path)

    return {
        "center": [center.x, center.y, center.z],
        "span_x": span_x,
        "span_y": span_y,
        "span_z": span_z,
        "outputs": outputs,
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
    obj = import_static_mesh(Path(args.psk))
    ensure_material(obj)

    data = obj.data
    summary = {
        "object_name": obj.name,
        "vertex_count": len(data.vertices),
        "edge_count": len(data.edges),
        "polygon_count": len(data.polygons),
        "material_slots": len(obj.material_slots),
    }
    summary.update(render_views(obj, output_dir))
    (output_dir / "debug_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
