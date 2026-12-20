"""Room demo target selection, cue order and fixed-colour frames."""
from types import SimpleNamespace
import asyncio
import unittest
from unittest.mock import patch

from app import Controller

from modules.demo_shows import DEMOS, MusicResponse, choreography, demo_frame, targets


class RoomDemoTest(unittest.TestCase):
    def test_selects_individual_living_room_spots_and_trees(self):
        controller = SimpleNamespace(
            devices={
                "large": SimpleNamespace(row={"name": "Grote boom"}, offline=False),
                "wall": SimpleNamespace(row={"name": "Muur"}, offline=False),
                "small": SimpleNamespace(row={"name": "Kleine boom"}, offline=True),
            },
            display_groups=lambda: {},
        )
        def spot(name):
            return {"name": name, "provider": "hue", "status": "online",
                    "capabilities": {"rgb": True, "power": True, "brightness": True}}

        items = targets(controller, {"spot": spot("Hue spot zithoek 1"), "wc": spot("WC Spot 1")})
        self.assertTrue(items["twinkly:large"]["default"])
        self.assertFalse(items["twinkly:wall"]["default"])
        self.assertFalse(items["twinkly:small"]["available"])
        self.assertTrue(items["spot"]["default"])
        self.assertFalse(items["wc"]["default"])

    def test_cues_alternate_and_bounce_without_double_endpoints(self):
        selected = {name: {"kind": "tree" if name.startswith("tree") else "spot"}
                    for name in ("tree1", "tree2", "spot1", "spot2")}
        self.assertEqual(choreography(selected, "relay"), ["tree1", "spot1", "tree2", "spot2"])
        self.assertEqual(choreography(selected, "bounce"),
                         ["tree1", "spot1", "tree2", "spot2", "tree2", "spot1"])

    def test_each_pattern_uses_one_color_and_goes_black_between_cues(self):
        color = (100, 50, 0)
        for style in ("relay", "bounce", "answer"):
            self.assertEqual(demo_frame(style, 0, 120, color), bytes(360))
            self.assertEqual(demo_frame(style, 1, 120, color), bytes(360))
            middle = demo_frame(style, .32, 120, color)
            self.assertTrue(any(middle))
            self.assertFalse(any(middle[2::3]))
            self.assertTrue(all(abs(r - 2 * g) <= 1 for r, g in zip(middle[::3], middle[1::3])))

    def test_the_entire_tree_stays_visible_during_the_cue(self):
        for style in ("relay", "bounce", "answer"):
            for variant in range(6):
                frame = demo_frame(style, .5, 120, (200, 80, 40), variant, .65)
                self.assertGreaterEqual(min(frame[::3]), 70)
                self.assertGreater(max(frame[::3]), min(frame[::3]))

    def test_trees_have_distinct_motion_in_the_same_color(self):
        frames = {demo_frame("relay", .36, 120, (120, 40, 0), variant) for variant in range(6)}
        self.assertEqual(len(frames), 6)
        self.assertTrue(all(not any(frame[2::3]) for frame in frames))
        self.assertTrue(all(demo["beat"] >= 4 and demo["seconds"] >= 120 for demo in DEMOS.values()))

    def test_ledfx_energy_marks_peaks_and_drops_stale_data(self):
        response = MusicResponse()
        response.update(bytes([18, 12, 4]) * 120, 10.0, 10.0)
        low = response.gain
        response.update(bytes([180, 90, 14]) * 120, 10.4, 10.4)
        self.assertEqual(response.peak_at, 10.4)
        self.assertGreater(response.gain, low)
        response.update(bytes([180, 90, 14]) * 120, 10.4, 12.0)
        self.assertEqual(response.energy, 0)


class RoomPlaybackTest(unittest.IsolatedAsyncioTestCase):
    async def test_twinkly_relay_blacks_out_trees_and_restores_hue(self):
        controller = Controller.__new__(Controller)
        for field in ("physical_tests", "group_routes", "patterns", "sequence_devices"):
            setattr(controller, field, {})
        controller.edit = asyncio.Lock()
        controller.music = set()
        controller.sequence_stop = asyncio.Event()
        controller.sequence_status = None
        controller.demo_pending = "relay"
        controller.demo_cue = None
        controller.demo_error = None
        calls = []

        class Tree:
            row = {"leds": 2}
            mapping = (0, 3)
            layout = None

            def send(self, frame):
                calls.append("tree-black" if not any(frame) else "tree-color")

            def command(self, action, value):
                calls.append(action)

            async def run(self, method, *args):
                method(*args)
                return True

        async def hue(spot, operation, value=None):
            calls.append(operation)
            if operation == "snapshot":
                return {"on": {"on": True}}
            if operation == "on":
                self.assertIsNone(controller.demo_cue)
                self.assertEqual(value, ((255, 174, 66), 30))
                controller.sequence_stop.set()

        controller.devices = {"tree": Tree()}
        controller.demo_hue = (None, hue)
        selected = {
            "tree": {"name": "Boom", "kind": "tree", "members": ("tree",)},
            "spot": {"name": "Spot", "kind": "spot"},
        }
        with patch.dict(DEMOS["relay"], {"beat": .001}):
            await controller.play_room_demo("relay", selected, 40)
        self.assertEqual(calls, ["snapshot", "off", "tree-black", "tree-black", "on", "off", "stop", "restore"])
        self.assertFalse(controller.patterns)
        self.assertIsNone(controller.demo_pending)
        self.assertIsNone(controller.demo_error)
