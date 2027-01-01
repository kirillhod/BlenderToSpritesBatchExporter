import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))

import stub_bpy  # noqa: E402

stub_bpy.install()

from blender_to_sprites_batch_exporter import logic  # noqa: E402


def make_settings(**overrides):
    values = {
        "camera_axis": "TOP",
        "camera_margin": 10.0,
        "pixels_per_unit": 10.0,
        "padding_mode": "PIXELS",
        "padding_pixels": 0,
        "padding_units": 0.0,
        "square_output": False,
        "min_resolution": 1,
        "max_resolution": 0,
        "resolution_multiple": 1,
        "view_top": True,
        "view_bottom": False,
        "view_front": False,
        "view_back": False,
        "view_right": False,
        "view_left": False,
        "views_migrated": True,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def make_target_item(**overrides):
    values = {
        "name": "Body",
        "override_view": False,
        "override_view_seeded": False,
        "view_top": True,
        "view_bottom": False,
        "view_front": False,
        "view_back": False,
        "view_right": False,
        "view_left": False,
        "override_framing": False,
        "override_framing_seeded": False,
        "camera_margin": 10.0,
        "padding_mode": "PIXELS",
        "padding_pixels": 16,
        "padding_units": 0.1,
        "override_resolution": False,
        "override_resolution_seeded": False,
        "pixels_per_unit": 100.0,
        "resolution_multiple": 1,
        "square_output": False,
        "min_resolution": 1,
        "max_resolution": 0,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


class PathHelpersTest(unittest.TestCase):
    def test_sanitize_filename(self):
        self.assertEqual(logic.sanitize_filename("A/B\\C"), "A_B_C")
        self.assertEqual(logic.sanitize_filename('<>:"|?*'), "untitled")
        self.assertEqual(logic.sanitize_filename("  name.  "), "name")
        self.assertEqual(logic.sanitize_filename("Sprite Name"), "Sprite Name")
        self.assertEqual(logic.sanitize_filename("\0bad"), "bad")

    def test_safe_join(self):
        self.assertEqual(logic.safe_join("//out/", "Body"), "//out/Body")
        self.assertEqual(logic.safe_join("C:\\out", "Body"), "C:/out/Body")
        self.assertEqual(logic.safe_join("", "Body"), "Body")
        self.assertEqual(logic.safe_join("//out", "", "Body"), "//out/Body")

    def test_ensure_slash(self):
        self.assertEqual(logic.ensure_slash(""), "//")
        self.assertEqual(logic.ensure_slash("C:\\out"), "C:/out/")
        self.assertEqual(logic.ensure_slash("//out/"), "//out/")

    def test_split_base(self):
        self.assertEqual(logic.split_base("//sprites/"), ("//sprites", ""))
        self.assertEqual(logic.split_base("//sprites/a.png"), ("//sprites", "a.png"))
        self.assertEqual(logic.split_base("/"), ("/", ""))
        self.assertEqual(logic.split_base("C:/x"), ("C:", "x"))

    def test_make_relative_slot(self):
        self.assertEqual(logic.make_relative_slot("//foo/bar"), "foo/bar")
        self.assertEqual(logic.make_relative_slot("C:\\foo\\bar"), "foo/bar")
        self.assertEqual(logic.make_relative_slot("../foo"), "foo")
        self.assertEqual(logic.make_relative_slot("./foo"), "foo")

    def test_slot_path_is_absolute(self):
        self.assertTrue(logic.slot_path_is_absolute("//foo"))
        self.assertTrue(logic.slot_path_is_absolute("/foo"))
        self.assertTrue(logic.slot_path_is_absolute("C:/foo"))
        self.assertFalse(logic.slot_path_is_absolute("foo/bar"))
        self.assertFalse(logic.slot_path_is_absolute(""))

    def test_unique_dirs(self):
        self.assertEqual(logic.unique_dirs(["a", "a/", "", None]), ["a/"])
        self.assertEqual(logic.unique_dirs(["a\\b", "a/b"]), ["a/b/"])

    def test_is_relative_unsaved(self):
        import bpy

        bpy.data.is_saved = False
        self.assertTrue(logic.is_relative_unsaved("//sprites/"))
        self.assertFalse(logic.is_relative_unsaved("C:/sprites/"))
        bpy.data.is_saved = True
        self.assertFalse(logic.is_relative_unsaved("//sprites/"))

    def test_ensure_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = os.path.join(tmp, "nested", "dir")
            self.assertTrue(logic.ensure_dir(target))
            self.assertTrue(os.path.isdir(target))


class FrameTest(unittest.TestCase):
    def test_top_frame(self):
        frame = logic.compute_frame(
            logic.mathutils.Vector((0, 0, 0)),
            logic.mathutils.Vector((1, 2, 0)),
            make_settings(),
        )
        self.assertEqual((frame["res_x"], frame["res_y"]), (10, 20))
        self.assertAlmostEqual(frame["ortho_scale"], 2.0)
        self.assertAlmostEqual(frame["center"][0], 0.5)
        self.assertAlmostEqual(frame["center"][1], 1.0)

    def test_front_frame(self):
        frame = logic.compute_frame(
            logic.mathutils.Vector((0, 0, 0)),
            logic.mathutils.Vector((1, 2, 3)),
            make_settings(camera_axis="FRONT"),
        )
        self.assertEqual((frame["res_x"], frame["res_y"]), (10, 30))

    def test_square_output(self):
        frame = logic.compute_frame(
            logic.mathutils.Vector((0, 0, 0)),
            logic.mathutils.Vector((1, 2, 0)),
            make_settings(square_output=True),
        )
        self.assertEqual((frame["res_x"], frame["res_y"]), (20, 20))

    def test_resolution_multiple(self):
        frame = logic.compute_frame(
            logic.mathutils.Vector((0, 0, 0)),
            logic.mathutils.Vector((1, 2, 0)),
            make_settings(resolution_multiple=8),
        )
        self.assertEqual((frame["res_x"], frame["res_y"]), (16, 24))

    def test_min_and_max_resolution(self):
        bounds_min = logic.mathutils.Vector((0, 0, 0))
        bounds_max = logic.mathutils.Vector((1, 2, 0))
        low = logic.compute_frame(bounds_min, bounds_max, make_settings(min_resolution=50))
        self.assertEqual((low["res_x"], low["res_y"]), (50, 50))
        high = logic.compute_frame(bounds_min, bounds_max, make_settings(max_resolution=15))
        self.assertEqual((high["res_x"], high["res_y"]), (10, 15))

    def test_padding_units(self):
        frame = logic.compute_frame(
            logic.mathutils.Vector((0, 0, 0)),
            logic.mathutils.Vector((1, 2, 0)),
            make_settings(padding_mode="UNITS", padding_units=0.1),
        )
        self.assertEqual((frame["res_x"], frame["res_y"]), (12, 22))

    def test_degenerate_bounds(self):
        zero = logic.mathutils.Vector((0, 0, 0))
        frame = logic.compute_frame(zero, zero.copy(), make_settings())
        self.assertEqual((frame["res_x"], frame["res_y"]), (1, 1))


class CanvasMathTest(unittest.TestCase):
    def make_bounds(self, maximum=(1, 2, 3)):
        return (
            logic.mathutils.Vector((0, 0, 0)),
            logic.mathutils.Vector(maximum),
        )

    def assertFrameEqual(self, first, second):
        for key in ("res_x", "res_y", "ortho_scale", "width", "height"):
            self.assertEqual(first[key], second[key])
        self.assertEqual(
            [first["center"][i] for i in range(3)],
            [second["center"][i] for i in range(3)],
        )

    def test_axis_frame_matches_compute_frame(self):
        bounds_min, bounds_max = self.make_bounds()
        for axis in logic.VIEW_AXES:
            with self.subTest(axis=axis):
                settings = make_settings(camera_axis=axis)
                self.assertFrameEqual(
                    logic.compute_axis_frame(
                        bounds_min, bounds_max, axis, settings
                    ),
                    logic.compute_frame(bounds_min, bounds_max, settings),
                )

    def test_collection_frame_fits_every_axis(self):
        bounds_min, bounds_max = self.make_bounds()
        settings = make_settings()
        axes = ("TOP", "FRONT", "RIGHT")
        canvas = logic.compute_collection_frame(
            bounds_min, bounds_max, axes, settings
        )
        for axis in axes:
            with self.subTest(axis=axis):
                frame = logic.compute_axis_frame(
                    bounds_min, bounds_max, axis, settings
                )
                self.assertGreaterEqual(canvas["res_x"], frame["res_x"])
                self.assertGreaterEqual(canvas["res_y"], frame["res_y"])
                self.assertGreaterEqual(
                    canvas["ortho_scale"], frame["ortho_scale"]
                )
                self.assertEqual(
                    [canvas["center"][i] for i in range(3)],
                    [frame["center"][i] for i in range(3)],
                )

    def test_one_axis_matches_the_collection_canvas(self):
        bounds_min, bounds_max = self.make_bounds()
        settings = make_settings(
            square_output=True,
            min_resolution=16,
            max_resolution=200,
            resolution_multiple=8,
        )
        self.assertFrameEqual(
            logic.compute_collection_frame(
                bounds_min, bounds_max, ("FRONT",), settings
            ),
            logic.compute_axis_frame(
                bounds_min, bounds_max, "FRONT", settings
            ),
        )

    def test_constraints_are_applied_once_to_the_collection_canvas(self):
        bounds_min, bounds_max = self.make_bounds(maximum=(100, 100, 100))
        settings = make_settings(
            square_output=True,
            min_resolution=64,
            max_resolution=200,
            resolution_multiple=8,
            pixels_per_unit=10.0,
        )
        canvas = logic.compute_collection_frame(
            bounds_min, bounds_max, ("TOP", "FRONT", "LEFT"), settings
        )
        self.assertEqual(canvas["res_x"], canvas["res_y"])
        self.assertGreaterEqual(canvas["res_x"], 64)
        self.assertLessEqual(canvas["res_x"], 200)
        self.assertEqual(canvas["res_x"] % 8, 0)

    def test_empty_axes_have_no_canvas(self):
        bounds_min, bounds_max = self.make_bounds()
        self.assertIsNone(
            logic.compute_collection_frame(
                bounds_min, bounds_max, (), make_settings()
            )
        )


class TaskExpansionTest(unittest.TestCase):
    def test_one_task_per_axis_shares_the_collection_canvas(self):
        canvas = {"res_x": 64, "res_y": 32}
        body = SimpleNamespace(
            collection="Body",
            axes=("TOP", "FRONT"),
            frame=canvas,
            output_plan="body.png",
            node_plans=["node"],
            skip_reason="",
        )
        tasks = logic.expand_tasks([body])
        self.assertEqual([task.axis for task in tasks], ["TOP", "FRONT"])
        self.assertEqual([task.collection for task in tasks], ["Body", "Body"])
        self.assertTrue(all(task.canvas is canvas for task in tasks))
        self.assertTrue(all(task.output_plan == "body.png" for task in tasks))
        self.assertTrue(all(task.node_plans == ("node",) for task in tasks))
        self.assertTrue(all(task.action is None for task in tasks))
        self.assertTrue(all(task.frame is None for task in tasks))
        self.assertTrue(all(task.target is body for task in tasks))

    def test_target_without_axes_keeps_one_skipped_task(self):
        weapon = SimpleNamespace(
            collection="Weapon",
            axes=(),
            frame=None,
            output_plan=None,
            node_plans=(),
            skip_reason="",
        )
        tasks = logic.expand_tasks([weapon])
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0].axis, "")
        self.assertEqual(tasks[0].skip_reason, "no views")

    def test_existing_skip_reason_is_kept(self):
        body = SimpleNamespace(
            collection="Body",
            axes=("TOP",),
            frame=None,
            output_plan=None,
            node_plans=(),
            skip_reason="no renderable geometry",
        )
        tasks = logic.expand_tasks([body])
        self.assertEqual(tasks[0].skip_reason, "no renderable geometry")

    def test_single_axis_string_is_not_split_into_characters(self):
        body = SimpleNamespace(
            collection="Body",
            axes="FRONT",
            frame=None,
            output_plan=None,
            node_plans=(),
            skip_reason="",
        )
        tasks = logic.expand_tasks([body])
        self.assertEqual([task.axis for task in tasks], ["FRONT"])


class NameFormattingTest(unittest.TestCase):
    def test_collection_only_for_one_view(self):
        result = logic.format_task_name("Body", "TOP", 1, "{collection}")
        self.assertEqual(result.text, "Body")
        self.assertFalse(result.errors)

    def test_axis_is_appended_for_several_views(self):
        result = logic.format_task_name("Body", "FRONT", 4, "{collection}")
        self.assertEqual(result.text, "Body_front")
        self.assertTrue(result.notes)
        self.assertIn("{axis}", result.notes[0])
        self.assertFalse(result.errors)

    def test_existing_axis_token_is_not_duplicated(self):
        result = logic.format_task_name(
            "Body", "FRONT", 4, "{collection}_{axis}"
        )
        self.assertEqual(result.text, "Body_front")
        self.assertFalse(result.notes)
        self.assertFalse(result.errors)

    def test_axis_token_is_omitted_for_one_view(self):
        result = logic.format_task_name(
            "Body", "TOP", 1, "{collection}_{axis}"
        )
        self.assertEqual(result.text, "Body")
        self.assertFalse(result.errors)

    def test_all_six_axis_tokens_are_lowercase(self):
        for axis in logic.VIEW_AXES:
            with self.subTest(axis=axis):
                result = logic.format_task_name(
                    "Body", axis, 6, "{collection}_{axis}"
                )
                self.assertEqual(result.text, "Body_" + axis.lower())

    def test_unknown_token_is_reported_by_name(self):
        result = logic.format_task_name(
            "Body", "TOP", 1, "{collection}_{bogus}"
        )
        self.assertTrue(any("bogus" in error for error in result.errors))

    def test_animation_default_appends_action_and_padded_frame(self):
        result = logic.format_task_name(
            "Body", "TOP", 1, "{collection}", action="Walk", frame=1
        )
        self.assertEqual(result.text, "Body_Walk_0001")
        self.assertTrue(any("{action}" in note for note in result.notes))
        self.assertTrue(any("{frame:04d}" in note for note in result.notes))
        self.assertFalse(result.errors)

    def test_animation_name_for_several_views(self):
        result = logic.format_task_name(
            "Body", "FRONT", 4, "{collection}", action="Walk", frame=1
        )
        self.assertEqual(result.text, "Body_Walk_front_0001")
        self.assertFalse(result.errors)

    def test_complete_animation_template_keeps_its_order(self):
        result = logic.format_task_name(
            "Body",
            "FRONT",
            4,
            "{collection}_{action}_{axis}_{frame:04d}",
            action="Walk",
            frame=1,
        )
        self.assertEqual(result.text, "Body_Walk_front_0001")
        self.assertFalse(result.notes)
        self.assertFalse(result.errors)

    def test_frame_token_without_padding(self):
        result = logic.format_task_name(
            "Body",
            "TOP",
            1,
            "{collection}_{action}_{frame}",
            action="Walk",
            frame=7,
        )
        self.assertEqual(result.text, "Body_Walk_7")
        self.assertFalse(result.errors)

    def test_action_and_frame_are_omitted_for_stills(self):
        result = logic.format_task_name(
            "Body", "TOP", 1, "{collection}_{action}_{frame:04d}"
        )
        self.assertEqual(result.text, "Body")
        self.assertFalse(result.errors)

    def test_padding_is_rejected_for_string_tokens(self):
        result = logic.format_task_name(
            "Body", "FRONT", 4, "{collection}_{axis:04d}"
        )
        self.assertTrue(any("Padding" in error for error in result.errors))

    def test_padding_on_action_is_rejected(self):
        result = logic.format_task_name(
            "Body", "TOP", 1, "{collection}_{action:04d}", action="Walk"
        )
        self.assertTrue(any("Padding" in error for error in result.errors))

    def test_template_that_resolves_to_empty_is_an_error(self):
        result = logic.format_task_name("Body", "TOP", 1, "{axis}")
        self.assertEqual(result.text, "")
        self.assertTrue(any("empty" in error for error in result.errors))

    def test_resolve_template_keeps_the_action_axis_frame_order(self):
        resolved, notes = logic.resolve_template(
            "{collection}", ("frame", "action", "axis")
        )
        self.assertEqual(
            resolved, "{collection}_{action}_{axis}_{frame:04d}"
        )
        self.assertTrue(notes)


class OutputPlanningTest(unittest.TestCase):
    def make_output_settings(self, output_dir, **overrides):
        values = {
            "output_dir": output_dir,
            "file_format": "PNG",
            "color_mode": "RGBA",
            "color_depth": "8",
        }
        values.update(overrides)
        return SimpleNamespace(**values)

    def test_sanitize_path_component(self):
        self.assertEqual(logic.sanitize_path_component("A/B"), "A_B")
        self.assertEqual(logic.sanitize_path_component("CON"), "_CON")
        self.assertEqual(logic.sanitize_path_component("con.png"), "_con.png")
        self.assertEqual(logic.sanitize_path_component("lpt9"), "_lpt9")
        self.assertEqual(logic.sanitize_path_component(" name. "), "name")
        self.assertEqual(logic.sanitize_path_component("Sprite-Ünïcode"), "Sprite-Ünïcode")

    def test_build_output_path(self):
        base, path = logic.build_output_path("//out/", "Body", "PNG")
        self.assertEqual(base, "//out/Body")
        self.assertEqual(path, "//out/Body.png")
        base, path = logic.build_output_path("//out/", "Body.png", "PNG")
        self.assertEqual(base, "//out/Body")
        self.assertEqual(path, "//out/Body.png")
        base, path = logic.build_output_path("//out/", "CON", "JPEG")
        self.assertEqual(base, "//out/_CON")
        self.assertEqual(path, "//out/_CON.jpg")

    def test_name_template(self):
        with tempfile.TemporaryDirectory() as tmp:
            settings = self.make_output_settings(
                tmp, name_template="{collection}_sprite"
            )
            plans = logic.plan_output_paths(["Body"], settings)
            self.assertTrue(plans[0].path.endswith("Body_sprite.png"))
            self.assertFalse(plans[0].skipped)

    def test_formatted_names_skip_the_template(self):
        with tempfile.TemporaryDirectory() as tmp:
            settings = self.make_output_settings(
                tmp, name_template="{collection}_{axis}"
            )
            plans = logic.plan_output_paths(
                ["Body_front"], settings, formatted=True
            )
            self.assertTrue(plans[0].path.endswith("Body_front.png"))
            self.assertNotIn("{axis}", plans[0].path)

    def test_plan_detects_collisions(self):
        with tempfile.TemporaryDirectory() as tmp:
            settings = self.make_output_settings(tmp)
            plans = logic.plan_output_paths(["A/B", "A\\B"], settings)
            self.assertEqual(plans[0].path, plans[1].path)
            self.assertEqual(plans[1].collision_with, "A/B")
            self.assertFalse(plans[0].exists)

    def test_overwrite_policies(self):
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "Body.png"), "wb") as handle:
                handle.write(b"x")
            settings = self.make_output_settings(tmp)

            plans = logic.plan_output_paths(["Body"], settings)
            self.assertTrue(plans[0].exists)

            plans = logic.plan_output_paths(["Body"], settings)
            plans, errors, conflicts, _ = logic.apply_overwrite_policy(
                plans, "ERROR", headless=False, file_format="PNG"
            )
            self.assertEqual(len(errors), 1)
            self.assertTrue(plans[0].skipped)
            self.assertFalse(conflicts)

            plans = logic.plan_output_paths(["Body"], settings)
            plans, errors, conflicts, _ = logic.apply_overwrite_policy(
                plans, "SKIP", headless=False, file_format="PNG"
            )
            self.assertFalse(errors)
            self.assertTrue(plans[0].skipped)

            plans = logic.plan_output_paths(["Body"], settings)
            plans, errors, conflicts, _ = logic.apply_overwrite_policy(
                plans, "OVERWRITE", headless=False, file_format="PNG"
            )
            self.assertFalse(errors)
            self.assertFalse(plans[0].skipped)

            plans = logic.plan_output_paths(["Body"], settings)
            plans, errors, conflicts, _ = logic.apply_overwrite_policy(
                plans, "SUFFIX", headless=False, file_format="PNG"
            )
            self.assertFalse(errors)
            self.assertTrue(plans[0].path.endswith("Body_2.png"))

            plans = logic.plan_output_paths(["Body"], settings)
            plans, errors, conflicts, notes = logic.apply_overwrite_policy(
                plans, "ASK", headless=False, file_format="PNG"
            )
            self.assertFalse(errors)
            self.assertEqual(len(conflicts), 1)
            self.assertFalse(plans[0].skipped)

            plans = logic.plan_output_paths(["Body"], settings)
            plans, errors, conflicts, notes = logic.apply_overwrite_policy(
                plans, "ASK", headless=True, file_format="PNG"
            )
            self.assertEqual(len(errors), 1)
            self.assertTrue(notes)
            self.assertTrue(plans[0].skipped)

    def test_collision_suffix_and_skip(self):
        with tempfile.TemporaryDirectory() as tmp:
            settings = self.make_output_settings(tmp)
            plans = logic.plan_output_paths(["A/B", "A\\B"], settings)
            plans, errors, _, _ = logic.apply_overwrite_policy(
                plans, "SUFFIX", headless=False, file_format="PNG"
            )
            self.assertFalse(errors)
            self.assertNotEqual(plans[0].path, plans[1].path)
            self.assertTrue(plans[1].path.endswith("A_B_2.png"))

            plans = logic.plan_output_paths(["A/B", "A\\B"], settings)
            plans, errors, _, _ = logic.apply_overwrite_policy(
                plans, "SKIP", headless=False, file_format="PNG"
            )
            self.assertFalse(errors)
            self.assertTrue(plans[1].skipped)

            plans = logic.plan_output_paths(["A/B", "A\\B"], settings)
            plans, errors, _, _ = logic.apply_overwrite_policy(
                plans, "ERROR", headless=False, file_format="PNG"
            )
            self.assertEqual(len(errors), 1)

    def test_node_names(self):
        collisions = logic.plan_node_name_collisions(["A/B", "A\\B"])
        self.assertEqual(collisions, [("A\\B", "A/B")])

        mapping, errors, skipped = logic.resolve_node_safe_names(
            ["A/B", "A\\B"], "SUFFIX"
        )
        self.assertFalse(errors)
        self.assertEqual(mapping["A\\B"], "A_B_2")

        mapping, errors, skipped = logic.resolve_node_safe_names(
            ["A/B", "A\\B"], "SKIP"
        )
        self.assertEqual(skipped, {"A\\B"})

        mapping, errors, skipped = logic.resolve_node_safe_names(
            ["A/B", "A\\B"], "ERROR"
        )
        self.assertEqual(len(errors), 1)


class ImageSettingsTest(unittest.TestCase):
    def test_valid_png(self):
        settings = SimpleNamespace(file_format="PNG", color_mode="RGBA", color_depth="8")
        file_format, mode, depth, problems = logic.normalize_image_settings(settings)
        self.assertEqual((file_format, mode, depth), ("PNG", "RGBA", "8"))
        self.assertFalse(problems)

    def test_png_32_bit_corrected(self):
        settings = SimpleNamespace(file_format="PNG", color_mode="RGBA", color_depth="32")
        _, _, depth, problems = logic.normalize_image_settings(settings)
        self.assertEqual(depth, "16")
        self.assertEqual(len(problems), 1)

    def test_jpeg_rgba_corrected(self):
        settings = SimpleNamespace(file_format="JPEG", color_mode="RGBA", color_depth="16")
        _, mode, depth, problems = logic.normalize_image_settings(settings)
        self.assertEqual(mode, "RGB")
        self.assertEqual(depth, "8")
        self.assertEqual(len(problems), 2)


class FakeSocket:
    def __init__(self, links=()):
        self.links = list(links)


class FakeNode:
    _counter = 0

    def __init__(self, bl_idname, name, inputs=()):
        FakeNode._counter += 1
        self._pointer = FakeNode._counter
        self.bl_idname = bl_idname
        self.name = name
        self.inputs = list(inputs)
        self.node_tree = None

    def as_pointer(self):
        return self._pointer


class FakeTree:
    _counter = 0

    def __init__(self, nodes=()):
        FakeTree._counter += 1
        self._pointer = FakeTree._counter
        self.nodes = list(nodes)

    def as_pointer(self):
        return self._pointer


class NodeReachabilityTest(unittest.TestCase):
    def test_connected_nodes_only(self):
        source = FakeNode("CompositorNodeRLayers", "Render Layers")
        output = FakeNode(
            "NodeGroupOutput",
            "Group Output",
            [FakeSocket([SimpleNamespace(from_node=source)])],
        )
        connected = FakeNode("CompositorNodeOutputFile", "Connected", [FakeSocket([object()])])
        disconnected = FakeNode("CompositorNodeOutputFile", "Disconnected", [FakeSocket()])
        tree = FakeTree([output, connected, disconnected])
        scene = SimpleNamespace(compositing_node_group=tree)

        all_nodes = logic.collect_file_outputs(scene)
        self.assertEqual(set(all_nodes), {("Connected",), ("Disconnected",)})

        active = logic.collect_file_outputs(scene, reachable_only=True)
        self.assertEqual(set(active), {("Connected",)})

    def test_effects_stack_collects_every_rendered_effect(self):
        def effect(name, tree, enabled=True):
            return SimpleNamespace(
                name=name, node_group=tree, enable_for_render=enabled
            )

        first = FakeNode("CompositorNodeOutputFile", "First Output", [FakeSocket()])
        second = FakeNode("CompositorNodeOutputFile", "Second Output", [FakeSocket()])
        disabled = FakeNode("CompositorNodeOutputFile", "Disabled Output", [FakeSocket()])
        scene = SimpleNamespace(
            compositor_effects=[
                effect("One", FakeTree([first])),
                effect("Two", FakeTree([second])),
                effect("Off", FakeTree([disabled]), enabled=False),
            ]
        )

        nodes = logic.collect_file_outputs(scene)
        self.assertEqual(
            set(nodes),
            {("One", "First Output"), ("Two", "Second Output")},
        )
        self.assertIs(nodes[("Two", "Second Output")], second)


class NodePathTest(unittest.TestCase):
    def test_prefix_updates_directory_file_name_and_items(self):
        item = SimpleNamespace(name="Sprite")
        node = SimpleNamespace(
            name="File Output",
            directory="//out",
            file_name="Sprite",
            file_output_items=[item],
        )
        settings = SimpleNamespace(
            node_naming="PREFIX",
            node_override_base=False,
            output_dir="//out/",
        )
        snapshot = {
            "base_path": "//out",
            "file_name": "Sprite",
            "slot_key": "name",
            "slot_paths": ["Sprite"],
            "library": False,
        }
        target_dir, scan_dirs, needs_prefix, problems = logic.apply_node_paths(
            node, settings, "A/B", snapshot
        )
        self.assertFalse(problems)
        self.assertFalse(needs_prefix)
        self.assertEqual(target_dir, "//out/")
        self.assertEqual(node.directory, "//out/")
        self.assertEqual(node.file_name, "A_B_Sprite")
        self.assertEqual(item.name, "Sprite")

        logic.restore_node(node, snapshot)
        self.assertEqual(node.directory, "//out")
        self.assertEqual(node.file_name, "Sprite")
        self.assertEqual(item.name, "Sprite")


class PresetTest(unittest.TestCase):
    def make_settings(self, **overrides):
        values = {
            "output_dir": "//sprites/",
            "file_format": "PNG",
            "color_mode": "RGBA",
            "color_depth": "8",
            "use_transparent": True,
            "use_compositor_nodes": True,
            "node_naming": "AUTO",
            "node_override_base": False,
            "write_main_output": False,
            "nodes_connected_only": True,
            "overwrite_policy": "ASK",
            "camera_axis": "TOP",
            "view_top": True,
            "view_bottom": False,
            "view_front": False,
            "view_back": False,
            "view_right": False,
            "view_left": False,
            "views_migrated": True,
            "camera_margin": 10.0,
            "auto_cleanup_camera": True,
            "padding_mode": "PIXELS",
            "padding_pixels": 16,
            "padding_units": 0.1,
            "pixels_per_unit": 100.0,
            "resolution_multiple": 1,
            "square_output": False,
            "min_resolution": 1,
            "max_resolution": 0,
            "isolation_mode": "EXCLUDE",
            "keep_lights": True,
            "export_source": "ALL",
            "skip_empty": True,
            "export_animations": False,
            "animation_frame_step": 1,
            "name_template": "{collection}",
        }
        values.update(overrides)
        return SimpleNamespace(**values)

    def test_export_and_load_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "preset.json")
            settings = self.make_settings()
            settings.pixels_per_unit = 32.0
            settings.name_template = "{collection}_sprite"
            settings.preset_description = "My pixel preset"
            logic.export_preset(settings, path)
            values, ignored, version, description = logic.load_preset(path)
            self.assertEqual(version, logic.PRESET_VERSION)
            self.assertFalse(ignored)
            self.assertEqual(values["pixels_per_unit"], 32.0)
            self.assertEqual(values["name_template"], "{collection}_sprite")
            self.assertEqual(description, "My pixel preset")

            target = self.make_settings()
            ignored = logic.apply_preset(target, values)
            self.assertFalse(ignored)
            self.assertEqual(target.pixels_per_unit, 32.0)

    def test_animation_settings_are_preset_and_analysis_fields(self):
        for field in ("export_animations", "animation_frame_step"):
            self.assertIn(field, logic.PRESET_FIELDS)
            self.assertIn(field, logic.ANALYSIS_SETTING_ATTRS)
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "preset.json")
            settings = self.make_settings(
                export_animations=True, animation_frame_step=3
            )
            logic.export_preset(settings, path)
            values, ignored, _version, _description = logic.load_preset(path)
            self.assertFalse(ignored)
            self.assertTrue(values["export_animations"])
            self.assertEqual(values["animation_frame_step"], 3)
            target = self.make_settings()
            ignored = logic.apply_preset(target, values)
            self.assertFalse(ignored)
            self.assertTrue(target.export_animations)
            self.assertEqual(target.animation_frame_step, 3)

    def test_export_accepts_explicit_description(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "preset.json")
            settings = self.make_settings()
            logic.export_preset(settings, path, description="Custom description")
            _values, _ignored, _version, description = logic.load_preset(path)
            self.assertEqual(description, "Custom description")

    def test_legacy_camera_axis_maps_to_one_view(self):
        settings = self.make_settings()
        ignored = logic.apply_preset(settings, {"camera_axis": "FRONT"})
        self.assertFalse(ignored)
        self.assertEqual(logic.active_view_axes(settings), ["FRONT"])
        self.assertEqual(settings.camera_axis, "FRONT")

    def test_four_directions_preset_keeps_its_view_set(self):
        settings = self.make_settings()
        ignored = logic.apply_preset(
            settings, dict(logic.BUILTIN_PRESETS["4 Directions"])
        )
        self.assertFalse(ignored)
        self.assertEqual(
            logic.active_view_axes(settings),
            ["FRONT", "BACK", "RIGHT", "LEFT"],
        )
        self.assertEqual(settings.name_template, "{collection}_{axis}")
        self.assertEqual(settings.camera_axis, "FRONT")

    def test_six_directions_preset_enables_every_view(self):
        settings = self.make_settings()
        logic.apply_preset(
            settings, dict(logic.BUILTIN_PRESETS["6 Directions"])
        )
        self.assertEqual(logic.active_view_axes(settings), list(logic.VIEW_AXES))

    def test_export_preset_uses_the_first_active_view_as_camera_axis(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "preset.json")
            settings = self.make_settings(
                camera_axis="TOP",
                view_top=False,
                view_front=True,
                view_back=True,
            )
            logic.export_preset(settings, path)
            values, _ignored, _version, _description = logic.load_preset(path)
            self.assertEqual(values["camera_axis"], "FRONT")
            self.assertTrue(values["view_front"])
            self.assertTrue(values["view_back"])

    def test_unknown_fields_are_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "preset.json")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write('{"version": 1, "values": {"unknown": 1}}')
            values, ignored, version, description = logic.load_preset(path)
            self.assertEqual(version, 1)
            self.assertEqual(ignored, ["unknown"])
            self.assertEqual(values, {"unknown": 1})
            self.assertEqual(description, "")

    def test_wrong_version_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "preset.json")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write('{"version": 99, "values": {}}')
            with self.assertRaises(ValueError):
                logic.load_preset(path)


class ProblemCollectorTest(unittest.TestCase):
    def test_deduplicates_and_sorts(self):
        collector = logic.ProblemCollector()
        collector.add("WARNING", "b", "second")
        collector.add("ERROR", "a", "first")
        collector.add("WARNING", "b", "second")
        collector.add("INFO", "c", "third", collection="Body")
        items = collector.items()
        self.assertEqual([item.severity for item in items], ["ERROR", "WARNING", "INFO"])
        self.assertEqual(len(items), 3)
        self.assertEqual(collector.counts(), {"ERROR": 1, "WARNING": 1, "INFO": 1})
        self.assertTrue(items[2].as_text().startswith("[INFO] c (Body)"))


class FakeOutputFormat:
    def __init__(self, file_format="OPEN_EXR_MULTILAYER", media_type="MULTI_LAYER_IMAGE"):
        self.file_format = file_format
        self.media_type = media_type


class FakeOutputItem:
    def __init__(self, name):
        self.name = name


class FakeOutputNode:
    _counter = 0

    def __init__(self, name, file_name, directory, items=("Sprite",)):
        FakeOutputNode._counter += 1
        self.name = name
        self.file_name = file_name
        self.directory = directory
        self.format = FakeOutputFormat()
        self.file_output_items = [FakeOutputItem(item) for item in items]
        self.id_data = SimpleNamespace(library=None)
        self._key = ("node", name, FakeOutputNode._counter)

    def as_pointer(self):
        return FakeOutputNode._counter


class NodeOutputPlanTest(unittest.TestCase):
    def make_node_settings(self, output_dir, **overrides):
        values = {
            "output_dir": output_dir,
            "node_override_base": True,
            "node_naming": "AUTO",
        }
        values.update(overrides)
        return SimpleNamespace(**values)

    def test_auto_uses_collection_and_socket(self):
        with tempfile.TemporaryDirectory() as tmp:
            node = FakeOutputNode("File Output", "Sprite", "//old")
            nodes = {node._key: node}
            settings = self.make_node_settings(tmp)
            plans = logic.plan_node_output_paths(["Body"], "AUTO", settings, nodes)
            self.assertEqual(len(plans), 1)
            plan = plans[0]
            self.assertEqual(plan.layout, "PREFIX")
            self.assertEqual(plan.socket_name, "Sprite")
            self.assertEqual(plan.file_name, "Body_Sprite")
            self.assertEqual(
                os.path.normpath(plan.path),
                os.path.normpath(os.path.join(tmp, "Body_Sprite.exr")),
            )
            self.assertTrue(plan.directory.endswith(os.sep) or plan.directory.endswith("/"))

    def test_auto_prefixes_every_node_with_socket(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = FakeOutputNode("Beauty", "Beauty", "//old", items=("Beauty",))
            second = FakeOutputNode("Mask", "Mask", "//old", items=("Mask",))
            nodes = {first._key: first, second._key: second}
            settings = self.make_node_settings(tmp)
            plans = logic.plan_node_output_paths(["Body"], "AUTO", settings, nodes)
            self.assertTrue(all(plan.layout == "PREFIX" for plan in plans))
            self.assertEqual(
                sorted(os.path.basename(plan.path) for plan in plans),
                ["Body_Beauty.exr", "Body_Mask.exr"],
            )

    def test_socket_name_is_used_not_node_name_or_label(self):
        with tempfile.TemporaryDirectory() as tmp:
            node = FakeOutputNode("Node Name", "Node File", "//old", items=("Socket",))
            settings = self.make_node_settings(tmp)
            plans = logic.plan_node_output_paths(
                ["Body"], "PREFIX", settings, {node._key: node}
            )
            self.assertEqual(plans[0].file_name, "Body_Socket")
            self.assertNotIn("Node Name", plans[0].file_name)
            self.assertNotIn("Node File", plans[0].file_name)

    def test_prefix_does_not_duplicate_collection_token(self):
        with tempfile.TemporaryDirectory() as tmp:
            node = FakeOutputNode("File Output", "Body", "//old", items=("Body",))
            settings = self.make_node_settings(tmp, node_naming="PREFIX")
            plans = logic.plan_node_output_paths(
                ["Body"], "PREFIX", settings, {node._key: node}
            )
            self.assertEqual(plans[0].file_name, "Body")
            self.assertTrue(any("already contains" in note for note in plans[0].notes))

    def test_apply_plan_does_not_rename_sockets(self):
        with tempfile.TemporaryDirectory() as tmp:
            node = FakeOutputNode(
                "File Output", "Sprite", "//old", items=("Beauty", "Mask")
            )
            settings = self.make_node_settings(tmp, node_naming="PREFIX")
            plans = logic.plan_node_output_paths(
                ["Body"], "PREFIX", settings, {node._key: node}
            )
            self.assertTrue(logic.apply_node_output_plan(node, plans[0]))
            self.assertEqual(node.file_name, "Body_Beauty_Mask")
            self.assertEqual([item.name for item in node.file_output_items], ["Beauty", "Mask"])

    def test_subfolder_uses_socket_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            node = FakeOutputNode("File Output", "Sprite", "//old", items=("Sprite",))
            settings = self.make_node_settings(tmp, node_naming="SUBFOLDER")
            plans = logic.plan_node_output_paths(
                ["Body"], "SUBFOLDER", settings, {node._key: node}
            )
            self.assertEqual(plans[0].file_name, "Sprite")
            self.assertEqual(
                os.path.normpath(plans[0].path),
                os.path.normpath(os.path.join(tmp, "Body", "Sprite.exr")),
            )

    def test_no_socket_does_not_use_node_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            node = FakeOutputNode("File Output", "{blend_name}", "//old", items=())
            settings = self.make_node_settings(tmp, node_naming="SUBFOLDER")
            self.assertEqual(logic.node_raw_file_name(node), "{blend_name}")
            self.assertEqual(logic.node_authored_file_name(node), "Unsaved")
            plans = logic.plan_node_output_paths(
                ["Body"], "SUBFOLDER", settings, {node._key: node}
            )
            self.assertTrue(plans[0].path.endswith("Body.exr"))
            self.assertEqual(plans[0].file_name, "Body")

    def test_single_layer_prefix_appends_socket_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            node = FakeOutputNode("Color Node", "Color", "//old", items=("Normal",))
            node.format = FakeOutputFormat("PNG", media_type="IMAGE")
            settings = self.make_node_settings(tmp, node_naming="PREFIX")
            plans = logic.plan_node_output_paths(
                ["Building_Conveyor_Horizontal"], "PREFIX", settings, {node._key: node}
            )
            self.assertEqual(len(plans), 1)
            self.assertEqual(
                os.path.basename(plans[0].path),
                "Building_Conveyor_Horizontal_Normal.png",
            )
            self.assertEqual(plans[0].file_name, "Building_Conveyor_Horizontal_")
            self.assertTrue(logic.apply_node_output_plan(node, plans[0]))
            self.assertEqual(node.file_name, "Building_Conveyor_Horizontal_")

    def test_single_layer_empty_socket_has_no_node_name_suffix(self):
        with tempfile.TemporaryDirectory() as tmp:
            node = FakeOutputNode("Color Node", "Color", "//old", items=("",))
            node.format = FakeOutputFormat("PNG", media_type="IMAGE")
            settings = self.make_node_settings(tmp, node_naming="PREFIX")
            plans = logic.plan_node_output_paths(
                ["Building_Conveyor_Horizontal"], "PREFIX", settings, {node._key: node}
            )
            self.assertEqual(
                os.path.basename(plans[0].path),
                "Building_Conveyor_Horizontal.png",
            )
            self.assertEqual(plans[0].file_name, "Building_Conveyor_Horizontal")
            self.assertNotIn("Color", plans[0].path)

    def test_single_layer_multiple_sockets_plan_separate_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            node = FakeOutputNode(
                "File Output", "Color", "//old", items=("Beauty", "Mask")
            )
            node.format = FakeOutputFormat("PNG", media_type="IMAGE")
            settings = self.make_node_settings(tmp, node_naming="PREFIX")
            plans = logic.plan_node_output_paths(
                ["Body"], "PREFIX", settings, {node._key: node}
            )
            self.assertEqual(
                sorted(os.path.basename(plan.path) for plan in plans),
                ["Body_Beauty.png", "Body_Mask.png"],
            )
            self.assertTrue(all(plan.file_name == "Body_" for plan in plans))

    def test_single_layer_subfolder_uses_socket_file_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            node = FakeOutputNode("File Output", "Color", "//old", items=("Normal",))
            node.format = FakeOutputFormat("PNG", media_type="IMAGE")
            settings = self.make_node_settings(tmp, node_naming="SUBFOLDER")
            plans = logic.plan_node_output_paths(
                ["Body"], "SUBFOLDER", settings, {node._key: node}
            )
            self.assertEqual(plans[0].file_name, "")
            self.assertEqual(
                os.path.normpath(plans[0].path),
                os.path.normpath(os.path.join(tmp, "Body", "Normal.png")),
            )

    def test_single_layer_suffix_keeps_node_file_name_consistent(self):
        with tempfile.TemporaryDirectory() as tmp:
            node = FakeOutputNode("Color Node", "Color", "//old", items=("Sprite",))
            node.format = FakeOutputFormat("PNG", media_type="IMAGE")
            settings = self.make_node_settings(tmp, node_naming="PREFIX")
            existing = os.path.join(tmp, "Body_Sprite.png")
            with open(existing, "wb") as handle:
                handle.write(b"x")
            plans = logic.plan_node_output_paths(
                ["Body"], "PREFIX", settings, {node._key: node}
            )
            plans, errors, conflicts, _notes, skipped = (
                logic.apply_node_overwrite_policy(plans, "SUFFIX")
            )
            self.assertFalse(errors)
            self.assertFalse(conflicts)
            self.assertFalse(skipped)
            plan = plans[0]
            self.assertFalse(plan.exists)
            self.assertEqual(plan.file_name, "Body_2_")
            self.assertEqual(os.path.basename(plan.path), "Body_2_Sprite.png")
            self.assertTrue(logic.apply_node_output_plan(node, plan))
            self.assertEqual(node.file_name, "Body_2_")
            actual_name = (
                node.file_name + node.file_output_items[0].name + ".png"
            )
            self.assertEqual(actual_name, os.path.basename(plan.path))

    def test_single_layer_suffix_renames_every_socket_together(self):
        with tempfile.TemporaryDirectory() as tmp:
            node = FakeOutputNode(
                "File Output", "Color", "//old", items=("Beauty", "Mask")
            )
            node.format = FakeOutputFormat("PNG", media_type="IMAGE")
            settings = self.make_node_settings(tmp, node_naming="PREFIX")
            for name in ("Body_Beauty.png", "Body_2_Mask.png"):
                with open(os.path.join(tmp, name), "wb") as handle:
                    handle.write(b"x")
            plans = logic.plan_node_output_paths(
                ["Body"], "PREFIX", settings, {node._key: node}
            )
            plans, _errors, _conflicts, _notes, _skipped = (
                logic.apply_node_overwrite_policy(plans, "SUFFIX")
            )
            self.assertEqual(
                sorted(os.path.basename(plan.path) for plan in plans),
                ["Body_3_Beauty.png", "Body_3_Mask.png"],
            )
            self.assertTrue(all(plan.file_name == "Body_3_" for plan in plans))

    def test_single_layer_suffix_uses_subfolder_when_prefix_is_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            node = FakeOutputNode("File Output", "Color", "//old", items=("Sprite",))
            node.format = FakeOutputFormat("PNG", media_type="IMAGE")
            settings = self.make_node_settings(tmp, node_naming="SUBFOLDER")
            folder = os.path.join(tmp, "Body")
            os.makedirs(folder, exist_ok=True)
            with open(os.path.join(folder, "Sprite.png"), "wb") as handle:
                handle.write(b"x")
            plans = logic.plan_node_output_paths(
                ["Body"], "SUBFOLDER", settings, {node._key: node}
            )
            self.assertEqual(plans[0].file_name, "")
            plans, _errors, _conflicts, _notes, _skipped = (
                logic.apply_node_overwrite_policy(plans, "SUFFIX")
            )
            plan = plans[0]
            self.assertFalse(plan.skipped)
            self.assertEqual(
                os.path.basename(plan.directory.rstrip("/\\")), "Body_2"
            )
            self.assertEqual(os.path.basename(plan.path), "Sprite.png")
            self.assertTrue(
                plan.path.replace("\\", "/").endswith("Body_2/Sprite.png")
            )

    def test_single_layer_suffix_skips_unrenameable_empty_prefix(self):
        with tempfile.TemporaryDirectory() as tmp:
            node = FakeOutputNode("File Output", "Color", "//old", items=("Body",))
            node.format = FakeOutputFormat("PNG", media_type="IMAGE")
            settings = self.make_node_settings(tmp, node_naming="PREFIX")
            with open(os.path.join(tmp, "Body.png"), "wb") as handle:
                handle.write(b"x")
            plans = logic.plan_node_output_paths(
                ["Body"], "PREFIX", settings, {node._key: node}
            )
            self.assertEqual(plans[0].file_name, "")
            plans, errors, _conflicts, _notes, skipped = (
                logic.apply_node_overwrite_policy(plans, "SUFFIX")
            )
            self.assertFalse(errors)
            self.assertEqual(skipped, {"Body"})
            self.assertTrue(plans[0].skipped)
            self.assertEqual(plans[0].file_name, "")
            self.assertEqual(os.path.basename(plans[0].path), "Body.png")

    def test_layout_resolution(self):
        self.assertEqual(logic.resolve_node_layout("AUTO", [object()]), "PREFIX")
        self.assertEqual(logic.resolve_node_layout("AUTO", [object(), object()]), "PREFIX")
        self.assertEqual(logic.resolve_node_layout("FILENAME", [object(), object()]), "FILENAME")
        self.assertEqual(logic.resolve_node_layout("UNKNOWN", [object()]), "PREFIX")

    def test_format_family_groups_exr(self):
        self.assertEqual(logic.format_family("OPEN_EXR"), "EXR")
        self.assertEqual(logic.format_family("OPEN_EXR_MULTILAYER"), "EXR")
        self.assertEqual(logic.format_family("PNG"), "PNG")
        self.assertEqual(logic.format_family(""), "")

    def test_node_output_format_id(self):
        node = FakeOutputNode("File Output", "Sprite", "//old")
        self.assertEqual(logic.node_output_format_id(node), "OPEN_EXR_MULTILAYER")
        node.format = FakeOutputFormat("PNG")
        self.assertEqual(logic.node_output_format_id(node), "PNG")
        self.assertEqual(logic.node_output_format_label(node), "PNG")

    def test_duplicate_node_paths_are_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = FakeOutputNode("First", "Same", "//old", items=("Sprite",))
            second = FakeOutputNode("Second", "Same", "//old", items=("Sprite",))
            settings = self.make_node_settings(tmp)
            plans = logic.plan_node_output_paths(
                ["Body"],
                "SUBFOLDER",
                settings,
                {first._key: first, second._key: second},
            )
            self.assertTrue(plans[1].collision_with)
            self.assertTrue(plans[1].notes)

    def test_ask_allow_existing_skips_conflicts(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "Body.png")
            with open(path, "wb") as handle:
                handle.write(b"x")
            settings = SimpleNamespace(
                output_dir=tmp,
                file_format="PNG",
                color_mode="RGBA",
                color_depth="8",
            )
            plans = logic.plan_output_paths(["Body"], settings)
            plans, errors, conflicts, _ = logic.apply_overwrite_policy(
                plans, "ASK", headless=False, allow_existing=True
            )
            self.assertFalse(errors)
            self.assertFalse(conflicts)
            self.assertFalse(plans[0].skipped)


class TargetOverrideTest(unittest.TestCase):
    def make_item(self, **overrides):
        return make_target_item(**overrides)

    def test_enabling_framing_copies_globals_once(self):
        settings = make_settings(
            camera_margin=25.0,
            padding_mode="UNITS",
            padding_pixels=4,
            padding_units=0.5,
        )
        item = self.make_item()
        self.assertTrue(logic.apply_override_toggle(settings, item, "framing", True))
        self.assertEqual(item.camera_margin, 25.0)
        self.assertEqual(item.padding_mode, "UNITS")
        self.assertEqual(item.padding_pixels, 4)
        self.assertEqual(item.padding_units, 0.5)
        self.assertTrue(item.override_framing_seeded)

        settings.camera_margin = 99.0
        self.assertFalse(logic.apply_override_toggle(settings, item, "framing", True))
        self.assertEqual(item.camera_margin, 25.0)

    def test_disabling_clears_seed_and_enabling_reseeds(self):
        settings = make_settings(camera_margin=25.0)
        item = self.make_item()
        logic.apply_override_toggle(settings, item, "framing", True)
        item.camera_margin = 3.0
        logic.apply_override_toggle(settings, item, "framing", False)
        self.assertFalse(item.override_framing_seeded)

        settings.camera_margin = 40.0
        self.assertTrue(logic.apply_override_toggle(settings, item, "framing", True))
        self.assertEqual(item.camera_margin, 40.0)

    def test_resolution_group_is_independent(self):
        settings = make_settings(
            pixels_per_unit=64.0,
            resolution_multiple=8,
            square_output=True,
            min_resolution=16,
            max_resolution=512,
        )
        item = self.make_item()
        self.assertTrue(
            logic.apply_override_toggle(settings, item, "resolution", True)
        )
        self.assertEqual(item.pixels_per_unit, 64.0)
        self.assertEqual(item.resolution_multiple, 8)
        self.assertTrue(item.square_output)
        self.assertEqual(item.min_resolution, 16)
        self.assertEqual(item.max_resolution, 512)
        self.assertTrue(item.override_resolution_seeded)
        self.assertFalse(item.override_framing_seeded)

    def test_unknown_group_fails(self):
        with self.assertRaises(ValueError):
            logic.apply_override_toggle(
                make_settings(), self.make_item(), "pivot", True
            )

    def test_target_override_state_keeps_order_and_fields(self):
        item = self.make_item(override_framing=True, camera_margin=25.0)
        settings = make_settings(target_items=[item])
        state = logic.target_override_state(settings, ["Body", "Missing"])
        self.assertEqual(state[0][0], "Body")
        values = dict(zip(logic.TARGET_OVERRIDE_ATTRS, state[0][1]))
        self.assertTrue(values["override_framing"])
        self.assertEqual(values["camera_margin"], 25.0)
        self.assertEqual(state[1], ("Missing", ()))

    def test_active_override_groups(self):
        item = self.make_item(override_framing=True)
        self.assertEqual(logic.active_override_groups(item), ("framing",))
        item.override_resolution = True
        self.assertEqual(
            logic.active_override_groups(item), ("framing", "resolution")
        )
        item.override_view = True
        self.assertEqual(
            logic.active_override_groups(item),
            ("view", "framing", "resolution"),
        )
        self.assertEqual(logic.active_override_groups(None), ())

    def test_enabling_view_copies_globals_once(self):
        settings = make_settings(
            view_top=False,
            view_front=True,
            view_left=True,
        )
        item = self.make_item()
        self.assertTrue(logic.apply_override_toggle(settings, item, "view", True))
        self.assertTrue(item.view_front)
        self.assertTrue(item.view_left)
        self.assertFalse(item.view_top)
        self.assertTrue(item.override_view_seeded)

        settings.view_front = False
        settings.view_back = True
        self.assertFalse(logic.apply_override_toggle(settings, item, "view", True))
        self.assertTrue(item.view_front)
        self.assertFalse(item.view_back)

    def test_disabling_view_override_clears_seed(self):
        settings = make_settings(view_front=True, view_top=False)
        item = self.make_item()
        logic.apply_override_toggle(settings, item, "view", True)
        logic.apply_override_toggle(settings, item, "view", False)
        self.assertFalse(item.override_view_seeded)
        self.assertTrue(item.view_front)

    def test_view_axes_use_global_order(self):
        settings = make_settings(
            view_top=True,
            view_bottom=False,
            view_front=True,
            view_back=True,
            view_right=False,
            view_left=True,
        )
        self.assertEqual(
            logic.view_axes_for(settings),
            ["TOP", "FRONT", "BACK", "LEFT"],
        )
        self.assertEqual(
            logic.view_axes_for(settings, self.make_item()),
            ["TOP", "FRONT", "BACK", "LEFT"],
        )

    def test_view_override_seeds_and_wins(self):
        settings = make_settings(view_top=True, view_front=False)
        item = self.make_item(override_view=True)
        self.assertEqual(
            logic.view_axes_for(settings, item),
            ["TOP"],
        )
        self.assertTrue(item.override_view_seeded)

        item.view_top = False
        item.view_right = True
        self.assertEqual(logic.view_axes_for(settings, item), ["RIGHT"])
        self.assertEqual(logic.view_axes_for(settings), ["TOP"])

    def test_empty_view_override_stays_empty(self):
        settings = make_settings(view_top=True)
        item = self.make_item(
            override_view=True,
            override_view_seeded=True,
            view_top=False,
        )
        self.assertEqual(logic.view_axes_for(settings, item), [])

    def test_legacy_axis_mirrors_a_single_view(self):
        settings = make_settings(
            view_top=False,
            view_bottom=False,
            view_front=False,
            view_back=False,
            view_right=True,
            view_left=False,
            camera_axis="TOP",
        )
        logic.sync_legacy_camera_axis(settings)
        self.assertEqual(settings.camera_axis, "RIGHT")
        self.assertFalse(logic.legacy_axis_update_suppressed())

    def test_legacy_axis_ignores_several_or_no_views(self):
        settings = make_settings(view_top=True, view_front=True, camera_axis="TOP")
        logic.sync_legacy_camera_axis(settings)
        self.assertEqual(settings.camera_axis, "TOP")

        settings.view_top = False
        settings.view_front = False
        logic.sync_legacy_camera_axis(settings)
        self.assertEqual(settings.camera_axis, "TOP")

    def test_legacy_axis_ignores_an_override(self):
        settings = make_settings(view_top=True, camera_axis="TOP")
        item = self.make_item(
            override_view=True,
            override_view_seeded=True,
            view_top=False,
            view_left=True,
        )
        logic.sync_legacy_camera_axis(settings, item)
        self.assertEqual(settings.camera_axis, "TOP")

    def test_each_legacy_axis_migrates_to_one_view(self):
        for axis in logic.VIEW_AXES:
            with self.subTest(axis=axis):
                settings = make_settings(camera_axis=axis)
                self.assertEqual(logic.apply_view_migration(settings), axis)
                self.assertEqual(logic.active_view_axes(settings), [axis])

    def test_unknown_legacy_axis_migrates_to_top(self):
        settings = make_settings(camera_axis="SIDE")
        self.assertEqual(logic.apply_view_migration(settings), "TOP")
        self.assertEqual(logic.active_view_axes(settings), ["TOP"])


class TargetResolverTest(unittest.TestCase):
    def test_no_overrides_uses_globals(self):
        settings = make_settings(
            camera_axis="FRONT",
            camera_margin=25.0,
            padding_mode="UNITS",
            padding_pixels=4,
            padding_units=0.5,
            pixels_per_unit=64.0,
            resolution_multiple=8,
            square_output=True,
            min_resolution=16,
            max_resolution=512,
        )
        item = make_target_item()
        resolved = logic.resolve_target_settings(settings, item)
        self.assertEqual(resolved.camera_axis, "FRONT")
        self.assertEqual(resolved.camera_margin, 25.0)
        self.assertEqual(resolved.padding_mode, "UNITS")
        self.assertEqual(resolved.padding_pixels, 4)
        self.assertEqual(resolved.padding_units, 0.5)
        self.assertEqual(resolved.pixels_per_unit, 64.0)
        self.assertEqual(resolved.resolution_multiple, 8)
        self.assertTrue(resolved.square_output)
        self.assertEqual(resolved.min_resolution, 16)
        self.assertEqual(resolved.max_resolution, 512)
        self.assertFalse(item.override_framing_seeded)

    def test_framing_override_only(self):
        settings = make_settings(
            camera_margin=25.0,
            padding_mode="UNITS",
            padding_pixels=4,
            pixels_per_unit=64.0,
            resolution_multiple=8,
        )
        item = make_target_item(
            override_framing=True,
            override_framing_seeded=True,
            camera_margin=3.0,
            padding_mode="PIXELS",
            padding_pixels=2,
            padding_units=9.0,
        )
        resolved = logic.resolve_target_settings(settings, item)
        self.assertEqual(resolved.camera_margin, 3.0)
        self.assertEqual(resolved.padding_mode, "PIXELS")
        self.assertEqual(resolved.padding_pixels, 2)
        self.assertEqual(resolved.padding_units, 9.0)
        self.assertEqual(resolved.pixels_per_unit, 64.0)
        self.assertEqual(resolved.resolution_multiple, 8)

    def test_resolution_override_only(self):
        settings = make_settings(
            camera_margin=25.0,
            padding_mode="UNITS",
            padding_pixels=4,
            padding_units=0.5,
            pixels_per_unit=64.0,
        )
        item = make_target_item(
            override_resolution=True,
            override_resolution_seeded=True,
            pixels_per_unit=32.0,
            resolution_multiple=4,
            square_output=True,
            min_resolution=8,
            max_resolution=256,
        )
        resolved = logic.resolve_target_settings(settings, item)
        self.assertEqual(resolved.camera_margin, 25.0)
        self.assertEqual(resolved.padding_mode, "UNITS")
        self.assertEqual(resolved.padding_pixels, 4)
        self.assertEqual(resolved.padding_units, 0.5)
        self.assertEqual(resolved.pixels_per_unit, 32.0)
        self.assertEqual(resolved.resolution_multiple, 4)
        self.assertTrue(resolved.square_output)
        self.assertEqual(resolved.min_resolution, 8)
        self.assertEqual(resolved.max_resolution, 256)

    def test_both_groups_are_independent(self):
        settings = make_settings(
            camera_margin=25.0,
            padding_pixels=4,
            pixels_per_unit=64.0,
            min_resolution=1,
        )
        item = make_target_item(
            override_framing=True,
            override_framing_seeded=True,
            camera_margin=3.0,
            padding_pixels=2,
            override_resolution=True,
            override_resolution_seeded=True,
            pixels_per_unit=32.0,
            min_resolution=8,
        )
        resolved = logic.resolve_target_settings(settings, item)
        self.assertEqual(resolved.camera_margin, 3.0)
        self.assertEqual(resolved.padding_pixels, 2)
        self.assertEqual(resolved.pixels_per_unit, 32.0)
        self.assertEqual(resolved.min_resolution, 8)

    def test_enabled_unseeded_group_is_seeded(self):
        settings = make_settings(camera_margin=25.0, padding_pixels=5)
        item = make_target_item(
            override_framing=True,
            override_framing_seeded=False,
        )
        resolved = logic.resolve_target_settings(settings, item)
        self.assertEqual(resolved.camera_margin, 25.0)
        self.assertEqual(resolved.padding_pixels, 5)
        self.assertEqual(item.camera_margin, 25.0)
        self.assertEqual(item.padding_pixels, 5)
        self.assertTrue(item.override_framing_seeded)

    def test_invalid_values_pass_through(self):
        settings = make_settings()
        item = make_target_item(
            override_resolution=True,
            override_resolution_seeded=True,
            pixels_per_unit=0.0,
            resolution_multiple=0,
            min_resolution=-5,
            max_resolution=-1,
        )
        resolved = logic.resolve_target_settings(settings, item)
        self.assertEqual(resolved.pixels_per_unit, 0.0)
        self.assertEqual(resolved.resolution_multiple, 0)
        self.assertEqual(resolved.min_resolution, -5)
        self.assertEqual(resolved.max_resolution, -1)

    def test_none_item_uses_globals(self):
        resolved = logic.resolve_target_settings(
            make_settings(camera_margin=7.0), None
        )
        self.assertEqual(resolved.camera_margin, 7.0)

    def test_view_override_does_not_replace_framing_values(self):
        settings = make_settings(camera_margin=25.0, view_top=True)
        item = make_target_item(
            override_view=True,
            override_view_seeded=True,
            view_top=False,
            view_front=True,
        )
        resolved = logic.resolve_target_settings(settings, item)
        self.assertEqual(resolved.camera_margin, 25.0)
        self.assertEqual(resolved.camera_axis, "TOP")


class AnimationTaskTest(unittest.TestCase):
    def test_expands_action_axis_frame_order(self):
        walk = SimpleNamespace(
            action=SimpleNamespace(name="Walk"), frames=(1, 2)
        )
        run = SimpleNamespace(action=SimpleNamespace(name="Run"), frames=(5,))
        target = SimpleNamespace(
            collection=SimpleNamespace(name="Body"),
            axes=("TOP", "FRONT"),
            frame="canvas",
            output_plan=None,
            node_plans=(),
            skip_reason="",
            action_plans=(walk, run),
        )

        tasks = logic.expand_tasks([target])

        self.assertEqual(
            [(task.action_name, task.axis, task.frame) for task in tasks],
            [
                ("Walk", "TOP", 1),
                ("Walk", "TOP", 2),
                ("Walk", "FRONT", 1),
                ("Walk", "FRONT", 2),
                ("Run", "TOP", 5),
                ("Run", "FRONT", 5),
            ],
        )
        self.assertTrue(all(task.canvas == "canvas" for task in tasks))
        self.assertTrue(all(task.target is target for task in tasks))

    def test_still_target_has_no_action_or_frame(self):
        target = SimpleNamespace(
            collection=SimpleNamespace(name="Body"),
            axes=("TOP", "FRONT"),
            frame="canvas",
            output_plan=None,
            node_plans=(),
            skip_reason="",
            action_plans=(),
        )

        tasks = logic.expand_tasks([target])

        self.assertEqual(
            [(task.action_name, task.axis, task.frame) for task in tasks],
            [("", "TOP", None), ("", "FRONT", None)],
        )

    def test_empty_views_or_frames_produce_one_skipped_task(self):
        no_views = SimpleNamespace(
            collection=SimpleNamespace(name="Body"),
            axes=(),
            frame="canvas",
            output_plan=None,
            node_plans=(),
            skip_reason="",
            action_plans=(),
        )
        self.assertEqual(
            logic.expand_tasks([no_views])[0].skip_reason, "no views"
        )

        empty_action = SimpleNamespace(
            action=SimpleNamespace(name="Walk"), frames=()
        )
        no_frames = SimpleNamespace(
            collection=SimpleNamespace(name="Body"),
            axes=("TOP",),
            frame="canvas",
            output_plan=None,
            node_plans=(),
            skip_reason="",
            action_plans=(empty_action,),
        )
        task = logic.expand_tasks([no_frames])[0]
        self.assertEqual(task.skip_reason, "no frames")
        self.assertIsNone(task.action)
        self.assertIsNone(task.frame)


class JobReportTest(unittest.TestCase):
    def test_reports_only_active_override_groups(self):
        result = logic.JobResult(files=["Body.png"])
        analysis = SimpleNamespace(
            resolved_layout="",
            targets=[
                SimpleNamespace(
                    name="Body",
                    override_groups=("framing", "resolution"),
                ),
                SimpleNamespace(name="Weapon", override_groups=()),
            ],
        )
        text = logic.format_job_report(result, analysis)
        self.assertIn("Body: overrides framing, resolution", text)
        self.assertNotIn("Weapon: overrides", text)

    def test_report_without_overrides_has_no_section(self):
        result = logic.JobResult()
        analysis = SimpleNamespace(
            resolved_layout="",
            targets=[SimpleNamespace(name="Body", override_groups=())],
        )
        text = logic.format_job_report(result, analysis)
        self.assertNotIn("Overrides:", text)


class ZeroTaskJobTest(unittest.TestCase):
    def test_finish_does_not_touch_camera_when_no_tasks(self):
        from unittest import mock

        from blender_to_sprites_batch_exporter.core import job as job_module

        camera = object()
        scene = SimpleNamespace(camera=camera)
        context = SimpleNamespace(scene=scene, view_layer=SimpleNamespace())
        settings = SimpleNamespace(last_report="old", auto_cleanup_camera=True)
        analysis = SimpleNamespace(
            tasks=[],
            problems=[],
            resolved_layout="",
            using_nodes=False,
            node_only=False,
            targets=[],
            node_snapshots=[],
        )
        job = job_module.BatchJob(context, settings, analysis)
        with mock.patch.object(job_module, "remove_camera") as remove:
            self.assertFalse(job.start())
            result = job.finish()
        remove.assert_not_called()
        self.assertIs(scene.camera, camera)
        self.assertIn("Status: FINISHED", settings.last_report)
        self.assertFalse(result.problems)
        self.assertFalse(logic.request_cancel())


class TargetStatusTest(unittest.TestCase):
    def test_single_still(self):
        self.assertEqual(logic.format_target_status(512, 304), "512x304")

    def test_several_views(self):
        self.assertEqual(
            logic.format_target_status(512, 512, view_count=4),
            "512x512, 4 views",
        )

    def test_several_frames(self):
        self.assertEqual(
            logic.format_target_status(512, 512, frame_count=12),
            "512x512, 12 frames",
        )

    def test_views_and_frames(self):
        self.assertEqual(
            logic.format_target_status(64, 64, view_count=6, frame_count=2),
            "64x64, 6 views, 2 frames",
        )

    def test_single_view_and_frame_are_omitted(self):
        self.assertEqual(
            logic.format_target_status(32, 48, view_count=1, frame_count=1),
            "32x48",
        )

    def test_skip_reason_wins(self):
        self.assertEqual(
            logic.format_target_status(0, 0, skip_reason="no renderable geometry"),
            "no renderable geometry",
        )

    def test_missing_size_is_empty(self):
        self.assertEqual(logic.format_target_status(0, 0), "")

    def test_animation_status_counts_actions_and_frames(self):
        self.assertEqual(
            logic.format_target_animation(1, 1, animated=True), "1 frame"
        )
        self.assertEqual(
            logic.format_target_animation(1, 6, animated=True), "6 frames"
        )
        self.assertEqual(
            logic.format_target_animation(2, 6, animated=True),
            "2 actions, 6 frames",
        )
        self.assertEqual(
            logic.format_target_animation(0, 0, animated=True), "still"
        )
        self.assertEqual(logic.format_target_animation(2, 6, animated=False), "")

    def test_update_target_status_separates_animation_from_canvas(self):
        settings = make_settings(
            export_animations=True,
            view_front=True,
            view_back=True,
            view_right=True,
        )
        settings.target_items = [
            SimpleNamespace(
                name="Body", size_status="", animation_status=""
            )
        ]
        target = SimpleNamespace(
            name="Body",
            skip_reason="",
            frame=SimpleNamespace(res_x=512, res_y=512),
            axes=("TOP", "FRONT", "BACK", "RIGHT"),
            frame_count=12,
            action_plans=(object(), object()),
        )
        logic.update_target_status(
            settings, SimpleNamespace(targets=[target])
        )
        item = settings.target_items[0]
        self.assertEqual(item.size_status, "512x512")
        self.assertEqual(item.animation_status, "2 actions, 12 frames")

    def test_view_count_is_one_before_multi_view(self):
        self.assertEqual(logic.target_view_count(make_settings()), 1)

    def test_clear_target_status(self):
        items = [
            SimpleNamespace(size_status="512x304", animation_status="3 frames"),
            SimpleNamespace(size_status="skipped", animation_status=""),
        ]
        scene = SimpleNamespace(bts_settings=SimpleNamespace(target_items=items))
        logic.clear_target_status(scene)
        self.assertEqual(
            [(item.size_status, item.animation_status) for item in items],
            [("", ""), ("", "")],
        )


class FakeActionSlot:
    def __init__(self, identifier, target_id_type="OBJECT"):
        self.identifier = identifier
        self.name_display = identifier
        self.target_id_type = target_id_type


class FakeAction:
    def __init__(self, name, start=1.0, end=1.0, slots=(), use_frame_range=False):
        self.name = name
        self.frame_start = start
        self.frame_end = end
        self.use_frame_range = use_frame_range
        self.slots = list(slots)

    @property
    def frame_range(self):
        return (self.frame_start, self.frame_end)


class FakeNlaStrip:
    def __init__(self, action, slot=None):
        self.action = action
        self.action_slot = slot


class FakeNlaTrack:
    def __init__(self, strips=(), mute=False):
        self.strips = list(strips)
        self.mute = mute


class FakeAnimationData:
    def __init__(self, action=None, slot=None, tracks=()):
        self.action = action
        self.action_slot = slot
        self.nla_tracks = list(tracks)


class FakeAnimatedOwner:
    def __init__(self, name, animation=None):
        self.name = name
        self.id_type = "OBJECT"
        self.animation_data = animation

    def animation_data_create(self):
        self.animation_data = FakeAnimationData()
        return self.animation_data

    def animation_data_clear(self):
        self.animation_data = None


class FakeAnimatedCollection:
    def __init__(self, name, objects=(), children=()):
        self.name = name
        self.objects = list(objects)
        self.children = list(children)


class AnimationDiscoveryTest(unittest.TestCase):
    def test_collects_actions_from_active_and_nla(self):
        walk_a = FakeActionSlot("OBA")
        walk_b = FakeActionSlot("OBB")
        walk = FakeAction("Walk", 10.0, 13.0, [walk_a, walk_b], True)
        run_slot = FakeActionSlot("OBN")
        run = FakeAction("Run", 2.0, 2.0, [run_slot])
        shared = FakeAnimatedOwner("Shared", FakeAnimationData(walk, walk_a))
        solo = FakeAnimatedOwner("Solo", FakeAnimationData(walk, walk_b))
        nla = FakeAnimatedOwner(
            "Nla",
            FakeAnimationData(
                None,
                None,
                [FakeNlaTrack([FakeNlaStrip(run, run_slot)], mute=True)],
            ),
        )
        still = FakeAnimatedOwner("Still", FakeAnimationData())
        collection = FakeAnimatedCollection(
            "Body",
            [shared, still],
            [FakeAnimatedCollection("Child", [solo, nla])],
        )

        refs = logic.collect_collection_actions(collection)

        self.assertEqual([ref.action.name for ref in refs], ["Run", "Walk"])
        run_ref, walk_ref = refs
        self.assertEqual(run_ref.frames, (2,))
        self.assertEqual(walk_ref.frames, (10, 11, 12, 13))
        self.assertEqual(walk_ref.owner_objects, (shared, solo))
        self.assertEqual(
            [ref.slot for ref in walk_ref.owners], [walk_a, walk_b]
        )
        self.assertEqual(run_ref.owners[0].owner, nla)
        self.assertEqual(run_ref.owners[0].slot, run_slot)
        self.assertEqual(walk_ref.notes, ())

    def test_active_slot_wins_over_nla_slot(self):
        active_slot = FakeActionSlot("Active")
        nla_slot = FakeActionSlot("Nla")
        action = FakeAction("Walk", 1.0, 1.0, [active_slot, nla_slot])
        track = FakeNlaTrack([FakeNlaStrip(action, nla_slot)])
        owner = FakeAnimatedOwner(
            "Body", FakeAnimationData(action, active_slot, [track])
        )

        refs = logic.collect_collection_actions(
            FakeAnimatedCollection("Body", [owner])
        )

        self.assertEqual(len(refs), 1)
        self.assertEqual(len(refs[0].owners), 1)
        self.assertEqual(refs[0].owners[0].slot, active_slot)

    def test_fallback_slot_and_notes(self):
        first = FakeActionSlot("First")
        second = FakeActionSlot("Second")
        ambiguous = FakeAction("Walk", 1.0, 1.0, [first, second])
        armature = FakeActionSlot("Pose", "ARMATURE")
        wrong_type = FakeAction("Pose", 1.0, 1.0, [armature])
        legacy = FakeAction("Legacy", 1.0, 1.0, [])
        owners = [
            FakeAnimatedOwner("A", FakeAnimationData(ambiguous)),
            FakeAnimatedOwner("B", FakeAnimationData(wrong_type)),
            FakeAnimatedOwner("C", FakeAnimationData(legacy)),
        ]

        refs = logic.collect_collection_actions(
            FakeAnimatedCollection("Body", owners)
        )
        by_name = {ref.action.name: ref for ref in refs}

        self.assertEqual(by_name["Walk"].owners[0].slot, first)
        self.assertTrue(
            any("2 compatible slots" in note for note in by_name["Walk"].notes)
        )
        self.assertIsNone(by_name["Pose"].owners[0].slot)
        self.assertTrue(
            any("no OBJECT slot" in note for note in by_name["Pose"].notes)
        )
        self.assertIsNone(by_name["Legacy"].owners[0].slot)
        self.assertEqual(by_name["Legacy"].notes, ())

    def test_action_frames_rounds_outward(self):
        manual = FakeAction("Manual", 10.2, 13.1, (), True)
        self.assertEqual(logic.action_frames(manual), (10, 11, 12, 13, 14))
        self.assertEqual(logic.action_frames(manual, 3), (10, 13))

        auto = FakeAction("Auto", 1.2, 5.8)
        self.assertEqual(logic.action_frames(auto), (1, 2, 3, 4, 5, 6))
        reversed_bounds = FakeAction("Reversed", 5.8, 1.2)
        self.assertEqual(
            logic.action_frames(reversed_bounds, 0), (1, 2, 3, 4, 5, 6)
        )
        self.assertEqual(logic.action_frames(FakeAction("Single", 2.0, 2.0)), (2,))
        self.assertEqual(logic.action_frames(FakeAction("Broken", None, 1.0)), ())

    def test_apply_and_restore_animation(self):
        old_slot = FakeActionSlot("Old")
        new_slot = FakeActionSlot("New")
        old_action = FakeAction("Idle", 1.0, 1.0, [old_slot])
        new_action = FakeAction("Walk", 10.0, 12.0, [new_slot])
        tracks = [FakeNlaTrack(mute=False), FakeNlaTrack(mute=True)]
        owner = FakeAnimatedOwner(
            "Body", FakeAnimationData(old_action, old_slot, tracks)
        )
        ref = logic.ActionRef(
            new_action, (logic.OwnerRef(owner, new_slot),), (10, 11, 12)
        )

        snapshot = logic.snapshot_animation([owner])
        logic.apply_action(ref)
        self.assertIs(owner.animation_data.action, new_action)
        self.assertIs(owner.animation_data.action_slot, new_slot)
        self.assertEqual(
            [track.mute for track in owner.animation_data.nla_tracks],
            [True, True],
        )

        logic.restore_animation(snapshot)
        self.assertIs(owner.animation_data.action, old_action)
        self.assertIs(owner.animation_data.action_slot, old_slot)
        self.assertEqual(
            [track.mute for track in owner.animation_data.nla_tracks],
            [False, True],
        )

    def test_apply_creates_animation_data_and_restore_clears_it(self):
        slot = FakeActionSlot("New")
        action = FakeAction("Walk", 1.0, 1.0, [slot])
        owner = FakeAnimatedOwner("Body")

        snapshot = logic.snapshot_animation([owner])
        logic.apply_action(
            logic.ActionRef(action, (logic.OwnerRef(owner, slot),), (1,))
        )
        self.assertIsNotNone(owner.animation_data)

        logic.restore_animation(snapshot)
        self.assertIsNone(owner.animation_data)

    def test_collect_leaves_animation_untouched(self):
        slot = FakeActionSlot("Slot")
        action = FakeAction("Walk", 1.0, 1.0, [slot])
        track = FakeNlaTrack(mute=True)
        owner = FakeAnimatedOwner("Body", FakeAnimationData(action, slot, [track]))
        before = (
            owner.animation_data.action,
            owner.animation_data.action_slot,
            tuple(track.mute for track in owner.animation_data.nla_tracks),
        )

        logic.collect_collection_actions(FakeAnimatedCollection("Body", [owner]))

        after = (
            owner.animation_data.action,
            owner.animation_data.action_slot,
            tuple(track.mute for track in owner.animation_data.nla_tracks),
        )
        self.assertEqual(before, after)

    def test_snapshot_deduplicates_owners(self):
        owner = FakeAnimatedOwner("Body")
        snapshot = logic.snapshot_animation([owner, logic.OwnerRef(owner)])
        self.assertEqual(len(snapshot.entries), 1)


if __name__ == "__main__":
    unittest.main()
