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
    parser.add_argument("--resolution", type=int, default=1600)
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
    mesh = next(obj for obj in new_objects if obj.type == "MESH")
    return mesh


def setup_scene(mesh, resolution: int):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.image_settings.file_format = "PNG"
    scene.render.resolution_x = resolution
    scene.render.resolution_y = resolution
    scene.render.film_transparent = False
    scene.render.use_file_extension = True
    scene.display.shading.light = "MATCAP"
    scene.display.shading.color_type = "SINGLE"
    scene.display.shading.single_color = (0.78, 0.76, 0.72)
    scene.display.shading.background_type = "VIEWPORT"
    scene.display.shading.background_color = (1.0, 1.0, 1.0)
    scene.display.shading.show_cavity = True

    camera_data = bpy.data.cameras.new("TopdownCamera")
    camera_obj = bpy.data.objects.new("TopdownCamera", camera_data)
    scene.collection.objects.link(camera_obj)
    scene.camera = camera_obj

    bbox = [mesh.matrix_world @ Vector(corner) for corner in mesh.bound_box]
    center = sum(bbox, Vector()) / len(bbox)
    min_x = min(v.x for v in bbox)
    max_x = max(v.x for v in bbox)
    min_y = min(v.y for v in bbox)
    max_y = max(v.y for v in bbox)
    min_z = min(v.z for v in bbox)
    max_z = max(v.z for v in bbox)
    span_x = max_x - min_x
    span_y = max_y - min_y
    span = max(span_x, span_y, 1.0)

    camera_obj.location = Vector((center.x, center.y, max_z + span * 1.8))
    camera_obj.rotation_euler = (0.0, 0.0, 0.0)
    camera_obj.rotation_mode = "XYZ"
    camera_obj.rotation_euler[0] = 0.0
    camera_obj.rotation_euler[1] = 0.0
    camera_obj.rotation_euler[2] = 0.0
    camera_data.type = "ORTHO"
    camera_data.ortho_scale = span * 1.15
    camera_data.clip_start = 0.1
    camera_data.clip_end = span * 20.0

    light_data = bpy.data.lights.new(name="Sun", type="SUN")
    light_obj = bpy.data.objects.new(name="Sun", object_data=light_data)
    scene.collection.objects.link(light_obj)
    light_obj.location = Vector((center.x + span, center.y - span, max_z + span * 2.5))
    light_obj.rotation_euler = (0.6, 0.0, 0.4)
    light_data.energy = 2.4

    return scene, center, {"span_x": span_x, "span_y": span_y, "min_z": min_z, "max_z": max_z}


def main() -> None:
    argv = sys.argv
    if "--" not in argv:
        raise SystemExit("Expected Blender args after --")
    args = parse_args(argv[argv.index("--") + 1 :])

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    reset_scene()
    register_addon(Path(args.addon_root))
    mesh = import_static_mesh(Path(args.psk))
    scene, center, meta = setup_scene(mesh, args.resolution)

    out_path = output_dir / "topdown.png"
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)

    summary = {
        "psk": args.psk,
        "output": str(out_path),
        "center": [center.x, center.y, center.z],
        **meta,
    }
    (output_dir / "render_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
