# SPDX-License-Identifier: GPL-3.0-only
"""Run with: python -m unittest discover tools/keypad"""
import copy
import unittest

from PIL import Image, ImageDraw

import capture

GROUND, KEY, FUNCTION, INK = "#1F1F1F", "#393939", "#474747", "#E2E2E2"
HEAD, FOOT = '<?xml version="1.0"?><displays><display id="0">', "</display></displays>"


def drawn(offset=0, fill=KEY):
    """Two rows of keys on a 1080 px wide screen: ten letters, then a pill, a space bar and a second pill."""
    image = Image.new("RGB", (1080, 1200), "#808080")
    d = ImageDraw.Draw(image)
    d.rectangle((0, 700, 1079, 1199), fill=GROUND)
    for i in range(10):
        x = 12 + i * 107 + offset
        d.rounded_rectangle((x, 800, x + 92, 917), 18, fill=fill)
        d.rectangle((x + 40, 850, x + 50, 889), fill=INK)
        d.rectangle((x + 75, 808, x + 82, 817), fill="#C6C6C6")
    d.rounded_rectangle((12, 941, 157, 1064), 62, fill=FUNCTION)
    d.rounded_rectangle((172, 941, 906, 1064), 18, fill=KEY)
    d.rounded_rectangle((921, 941, 1067, 1064), 62, fill=FUNCTION)
    d.ellipse((300, 720, 350, 770), fill=INK)  # a solid toolbar icon, not a key
    return image


class Measure(unittest.TestCase):
    def setUp(self):
        self.result = capture.measure(drawn())

    def test_finds_keys_and_skips_icons(self):
        self.assertEqual([10, 3], [sum(k["row"] == r for k in self.result["keys"]) for r in (0, 1)])

    def test_sizes_and_colours(self):
        k = self.result["keys"][0]
        self.assertEqual((12, 800, 93, 118), (k["x"], k["y"], k["w"], k["h"]))
        self.assertAlmostEqual(18, k["radius"], delta=1)
        self.assertEqual((KEY, INK, 40, 10), (k["fill"], k["ink"], k["glyph_h"], k["hint_h"]))
        self.assertEqual((GROUND, 700), (self.result["background"], self.result["region"][1]))

    def test_pill(self):
        self.assertAlmostEqual(62, self.result["keys"][10]["radius"], delta=2)

    def test_low_contrast_corner(self):
        self.assertAlmostEqual(18, capture.measure(drawn(fill="#262626"))["keys"][0]["radius"], delta=2)

    def test_material_tones(self):
        self.assertEqual([12, 24, 30, 90], [round(capture.tone(tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))))
                                            for c in (GROUND, KEY, FUNCTION, INK)])


class ScreenReport(unittest.TestCase):
    XML = (HEAD + '<window type="TYPE_APPLICATION" bounds="[0,0][1080,2400]"><hierarchy><node text="private message" '
           'bounds="[0,0][1080,300]"/></hierarchy></window><window type="TYPE_INPUT_METHOD" bounds="[0,700][1080,1200]"><hierarchy>'
           '<node text="" content-desc="" bounds="[0,700][1080,1200]"><node text="" content-desc="q" bounds="[5,790][112,929]"/>'
           '<node text="" content-desc="gone" bounds="[0,0][0,0]"/></node></hierarchy></window>' + FOOT).encode()

    def test_keeps_only_the_keyboard(self):
        self.assertEqual([{"label": "q", "touch": [5, 790, 112, 929]}], capture.keyboard_nodes(self.XML))

    def test_names_the_key(self):
        self.assertEqual("q", capture.measure(drawn(), capture.keyboard_nodes(self.XML))["keys"][0]["label"])

    def test_bad_report(self):
        self.assertEqual([], capture.keyboard_nodes(b"ERROR: could not get idle state."))


class Compare(unittest.TestCase):
    def setUp(self):
        self.a = capture.measure(drawn())

    def test_same(self):
        self.assertEqual([], capture.differences(self.a, copy.deepcopy(self.a)))

    def test_moved_and_recoloured(self):
        found = capture.differences(self.a, capture.measure(drawn(offset=5, fill="#364248")))
        self.assertEqual({"left", "fill"}, {f[1] for f in found})
        self.assertEqual(20, len(found))

    def test_missing_key(self):
        b = copy.deepcopy(self.a)
        b["keys"].pop()
        self.assertEqual("missing", capture.differences(self.a, b)[0][1])


class Jank(unittest.TestCase):
    def test_parse(self):
        text = "Total frames rendered: 400\nJanky frames: 12 (3.00%)\n50th percentile: 7ms\n90th percentile: 11ms\n95th percentile: 14ms\n99th percentile: 32ms"
        self.assertEqual({"frames": 400, "late_frames": 12, "p50_ms": 7, "p90_ms": 11, "p95_ms": 14, "p99_ms": 32}, capture.parse_gfxinfo(text))

    def test_nothing_drawn(self):
        self.assertEqual(0, capture.parse_gfxinfo("")["frames"])


if __name__ == "__main__":
    unittest.main()
