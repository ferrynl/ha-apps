import unittest
from types import SimpleNamespace
from unittest.mock import patch
from app import Controller
from modules.lighting_projects import wall_test_angles

class PhysicalFrames(unittest.TestCase):
    def test_preview_uses_the_active_rgb_step_and_expires(self):
        controller = SimpleNamespace(physical_frame=Controller.physical_frame, physical_tests={
            "lamp": ("rgb", 0, [(0, 0, 0)], 10),
            "expired": ("identify", 1, [(0, 0, 0)], 0),
        })
        for now, color in ((10, [255, 0, 0]), (12, [0, 255, 0]), (14, [0, 0, 255])):
            with patch("app.time.monotonic", return_value=now):
                self.assertEqual(Controller.physical_test_preview(controller)['["twinkly","lamp"]']["colors"], [color])
        with patch("app.time.monotonic", return_value=15):
            self.assertNotIn('["twinkly","expired"]', Controller.physical_test_preview(controller))
        with patch("app.time.monotonic", return_value=25):
            self.assertEqual(Controller.physical_test_preview(controller), {})

    def test_identification(self):
        for i,rgb in enumerate([(90,0,0),(0,90,0),(0,0,90),(90,90,0)]):
            self.assertEqual(Controller.physical_frame("identify",i,[(0,0,0)]*210,0),bytes(rgb)*210)

    def test_axes(self):
        coords=[(0,1,0),(1,0,0)]
        self.assertEqual(Controller.physical_frame("horizontal",0,coords,0),bytes([90]*3+[0]*3))
        self.assertEqual(Controller.physical_frame("vertical",0,coords,0),bytes([0]*3+[90]*3))

    def test_quarter_turn_corrects_both_physical_sweeps_without_reordering_leds(self):
        # Raw controller coordinates for displayed bottom-left, top-left, bottom-right, top-right.
        raw = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0)]
        coords = Controller.rotate_test_coordinates(raw, -90)
        dark, white = bytes(3), bytes([90] * 3)
        self.assertEqual(Controller.physical_frame("horizontal", 0, coords, 0), white + white + dark + dark)
        self.assertEqual(Controller.physical_frame("horizontal", 0, coords, 3.9), dark + dark + white + white)
        self.assertEqual(Controller.physical_frame("vertical", 0, coords, 0), dark + white + dark + white)
        self.assertEqual(Controller.physical_frame("vertical", 0, coords, 3.9), white + dark + white + dark)
        forward_x, forward_y, _ = Controller.rotate_test_coordinates(raw, 90)[0]
        self.assertAlmostEqual(forward_x, 1)
        self.assertAlmostEqual(forward_y, 0)

    def test_saved_wall_rotation_finds_the_twinkly_group_and_member_positions(self):
        group = '["group","twinkly:native:wall"]'
        member = '["twinkly","one"]'
        data = {
            "layout": {"points": [[member, [50, 50, 20, 0, 90]]]},
            "walls": {"north": {"points": [[group, [50, 50, 20, 0, -90]]]}},
        }
        self.assertEqual(wall_test_angles(data, "native:wall", ["one", "two"]), (-90, {"one": 90, "two": 0}))
        self.assertEqual(wall_test_angles(data, "another", ["one", "two"]), (None, {"one": 90, "two": 0}))

    def test_led_order(self):
        self.assertEqual(Controller.physical_frame("led",0,range(2),.125),bytes([0]*3+[90]*3))

    def test_led_order_starts_at_the_top_without_reordering_the_middle(self):
        forward = [(0,.1,0), (0,.8,0), (0,.5,0), (0,.9,0)]
        for points, top, next_led in ((forward, 0, 1), (forward[::-1], 3, 2)):
            order = Controller.led_test_order(points)
            for elapsed, expected in ((0, top), (.125, next_led)):
                frame = Controller.physical_frame("led", 0, order, elapsed)
                self.assertEqual([i for i in range(4) if frame[3*i]], [expected])
