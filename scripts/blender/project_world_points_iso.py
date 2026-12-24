from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Euler, Vector


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--points-json", required=True)
    parser.add_argument("--output-json", required=True)
    parser.add_argument("--resolution", type=int, default=2400)
    parser.add_argument("--focus-x", type=float, required=True)
    parser.add_argument("--focus-y", type=float, required=True)
    parser.add_argument("--focus-z", type=float, required=True)
    parser.add_argument("--focus-span", type=float, required=True)
    return parser.parse_args(argv)


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def build_camera(scene: bpy.types.Scene, focus: tuple[float, float, float], span: float) -> bpy.types.Object:
    camera_data = bpy.data.cameras.new("ProjectionCamera")
    camera = bpy.data.objects.new("ProjectionCamera", camera_data)
    scene.collection.objects.link(camera)
    scene.camera = camera

    center = Vector(focus)
    camera.location = Vector((center.x + span * 1.05, center.y - span * 1.05, center.z + span * 0.9))
    camera.rotation_mode = "XYZ"
    camera.rotation_euler = Euler((math.radians(62), 0.0, math.radians(43)), "XYZ")
    camera_data.type = "ORTHO"
    camera_data.ortho_scale = span * 1.35
    camera_data.clip_start = 0.1
    camera_data.clip_end = span * 20.0
    return camera


def main() -> None:
    argv = sys.argv
    if "--" not in argv:
        raise SystemExit("Expected Blender args after --")
    args = parse_args(argv[argv.index("--") + 1 :])

    points = json.loads(Path(args.points_json).read_text(encoding="utf-8"))
    if not isinstance(points, list):
        raise SystemExit("points-json must be a list")

    reset_scene()
    scene = bpy.context.scene
    scene.render.resolution_x = args.resolution
    scene.render.resolution_y = args.resolution

    camera = build_camera(scene, (args.focus_x, args.focus_y, args.focus_z), args.focus_span)
    bpy.context.view_layer.update()

    projected: list[dict] = []
    for point in points:
        world = Vector(point["location"][:3])
        coords = world_to_camera_view(scene, camera, world)
        px = coords.x * args.resolution
        py = (1.0 - coords.y) * args.resolution
        projected.append(
            {
                **point,
                "screen_x": round(px, 2),
                "screen_y": round(py, 2),
                "visible": bool(0.0 <= coords.x <= 1.0 and 0.0 <= coords.y <= 1.0 and coords.z >= 0.0),
                "camera_depth": round(coords.z, 6),
            }
        )

    Path(args.output_json).write_text(json.dumps(projected, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"count": len(projected), "output": args.output_json}, ensure_ascii=False))


if __name__ == "__main__":
    main()
