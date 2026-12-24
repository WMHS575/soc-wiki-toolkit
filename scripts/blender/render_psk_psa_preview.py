from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--addon-root", required=True)
    parser.add_argument("--psk", required=True)
    parser.add_argument("--psa", required=True)
    parser.add_argument("--sequence-name", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--sample-count", type=int, default=8)
    parser.add_argument("--resolution", type=int, default=512)
    return parser.parse_args(argv)


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def register_addon(addon_root: Path) -> None:
    sys.path.insert(0, str(addon_root))
    import io_scene_psk_psa  # type: ignore

    io_scene_psk_psa.register()


def import_psk(psk_path: Path):
    from io_scene_psk_psa.psk.importer import PskImportOptions, import_psk  # type: ignore
    from io_scene_psk_psa.psk.reader import read_psk  # type: ignore

    existing_names = {obj.name for obj in bpy.data.objects}
    psk = read_psk(str(psk_path))
    options = PskImportOptions()
    options.name = psk_path.stem
    options.should_import_mesh = True
    options.should_import_skeleton = True
    options.should_import_materials = False
    options.should_import_vertex_normals = True
    options.should_import_extra_uvs = False
    options.should_import_shape_keys = False
    options.should_import_vertex_colors = False
    options.scale = 1.0
    import_psk(psk, bpy.context, options)
    new_objects = [obj for obj in bpy.data.objects if obj.name not in existing_names]
    armature = next(obj for obj in new_objects if obj.type == "ARMATURE")
    mesh = next(obj for obj in new_objects if obj.type == "MESH")
    return armature, mesh


def import_psa(psa_path: Path, armature, sequence_name: str):
    from io_scene_psk_psa.psa.importer import PsaImportOptions, import_psa  # type: ignore
    from io_scene_psk_psa.psa.reader import PsaReader  # type: ignore

    reader = PsaReader(str(psa_path))
    options = PsaImportOptions()
    options.sequence_names = [sequence_name]
    options.should_use_fake_user = False
    options.should_stash = False
    options.should_overwrite = True
    options.should_write_keyframes = True
    options.should_write_metadata = True
    options.should_convert_to_samples = False
    options.should_use_config_file = True
    options.bone_mapping_mode = "CASE_INSENSITIVE"
    options.fps_source = "SEQUENCE"
    import_psa(bpy.context, reader, armature, options)
    action = bpy.data.actions.get(sequence_name)
    if action is None:
        raise RuntimeError(f"Failed to import action: {sequence_name}")
    armature.animation_data_create()
    armature.animation_data.action = action
    return action


def look_at(camera_obj, target: Vector) -> None:
    direction = target - camera_obj.location
    camera_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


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

    camera_data = bpy.data.cameras.new("PreviewCamera")
    camera_obj = bpy.data.objects.new("PreviewCamera", camera_data)
    scene.collection.objects.link(camera_obj)
    scene.camera = camera_obj

    bbox = [mesh.matrix_world @ Vector(corner) for corner in mesh.bound_box]
    center = sum(bbox, Vector()) / len(bbox)
    extents = [abs(v[i] - center[i]) for v in bbox for i in range(3)]
    radius = max(extents) if extents else 1.0
    radius = max(radius, 0.5)

    camera_obj.location = Vector((center.x + radius * 2.1, center.y - radius * 3.3, center.z + radius * 1.2))
    look_at(camera_obj, center + Vector((0.0, 0.0, radius * 0.4)))
    camera_data.lens = 55

    return scene, center, radius


def sampled_frames(frame_start: float, frame_end: float, sample_count: int) -> list[int]:
    start = int(math.floor(frame_start))
    end = int(math.ceil(frame_end))
    if end <= start:
        return [start]
    if sample_count <= 1:
        return [start]
    step = (end - start) / float(sample_count - 1)
    values = sorted({int(round(start + step * i)) for i in range(sample_count)})
    if values[-1] != end:
        values.append(end)
    return values


def render_frames(scene, frames: list[int], output_dir: Path) -> list[dict[str, object]]:
    output_dir.mkdir(parents=True, exist_ok=True)
    rendered = []
    for idx, frame in enumerate(frames, start=1):
        scene.frame_set(frame)
        filepath = output_dir / f"frame_{idx:02d}_{frame:04d}.png"
        scene.render.filepath = str(filepath)
        bpy.ops.render.render(write_still=True)
        rendered.append({"frame": frame, "path": str(filepath)})
    return rendered


def main() -> None:
    argv = sys.argv
    if "--" not in argv:
        raise SystemExit("Expected Blender args after --")
    args = parse_args(argv[argv.index("--") + 1 :])

    output_dir = Path(args.output_dir)
    reset_scene()
    register_addon(Path(args.addon_root))
    armature, mesh = import_psk(Path(args.psk))
    action = import_psa(Path(args.psa), armature, args.sequence_name)
    scene, center, radius = setup_scene(mesh, args.resolution)

    scene.frame_start = int(math.floor(action.frame_range[0]))
    scene.frame_end = int(math.ceil(action.frame_range[1]))
    frames = sampled_frames(action.frame_range[0], action.frame_range[1], args.sample_count)
    rendered = render_frames(scene, frames, output_dir)

    summary = {
        "sequence_name": args.sequence_name,
        "psk": args.psk,
        "psa": args.psa,
        "action_frame_range": [float(action.frame_range[0]), float(action.frame_range[1])],
        "sampled_frames": frames,
        "camera_radius": radius,
        "center": [center.x, center.y, center.z],
        "rendered_frames": rendered,
    }
    (output_dir / "render_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
