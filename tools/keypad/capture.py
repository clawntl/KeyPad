#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Measure how a keyboard looks on a connected phone or handheld, and compare two keyboards.

Works on Windows and Linux. Needs Python 3.9+, Pillow (pip install pillow) and adb.

    python tools/keypad/capture.py tour                 guided: every screen we need, one by one
    python tools/keypad/capture.py shot letters-dark    one capture of what is on screen now
    python tools/keypad/capture.py shot popup-e --hold e    capture while a key is held down
    python tools/keypad/capture.py video key-popup      record 10 seconds, to time animations
    python tools/keypad/capture.py haptics              guided: every vibration the keyboard plays
    python tools/keypad/capture.py haptics float-dock   record one action
    python tools/keypad/capture.py jank typing          count late frames while you type
    python tools/keypad/capture.py measure picture.png  measure a screenshot you already have
    python tools/keypad/capture.py compare A.json B.json    list every difference

Everything is saved under /reference/, which git ignores. Pictures are cropped to the keyboard, and only the
keyboard's own part of the screen report is kept, so notifications and app contents are not saved.
Videos show the whole screen. Use an empty text field.

It only looks at what is on screen. It does not read any app's code or files.
"""
import argparse
import json
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

try:
    from PIL import Image, ImageChops
except ImportError:
    sys.exit("Pillow is missing. Install it with: pip install pillow   (CachyOS: sudo pacman -S python-pillow)")

ROOT = Path(__file__).resolve().parents[2]
REFERENCE = ROOT / "reference"
REMOTE_DUMP = "/data/local/tmp/keypad-dump.xml"
REMOTE_VIDEO = "/data/local/tmp/keypad-video.mp4"
HAPTICS = [
    ("key-tap", "Tap one letter three times."),
    ("key-hold", "Hold E until the accents show, slide to one, let go."),
    ("delete-hold", "Type a sentence, then hold delete until it is gone."),
    ("space-slide", "Slide along the space bar to move the cursor."),
    ("menu-open", "Open and close the menu."),
    ("menu-tile", "Tap a tile in the menu."),
    ("menu-edit", "Tap the pencil, drag one tile to a new place, let go."),
    ("float-on", "Turn floating on."),
    ("float-drag", "Drag the floating keyboard around and let go in the middle."),
    ("float-dock", "Drag it onto the exit target at the bottom, hold a moment, let go."),
    ("float-resize", "Float again. Drag a corner in and out slowly, as far as it goes both ways."),
    ("float-reset", "Tap Reset."),
    ("dock-resize", "Dock it. Use Resize and drag the top edge up and down."),
    ("suggestion", "Type hel and tap a suggestion."),
    ("emoji", "Open emoji, scroll, switch category, tap one."),
]

# android.view.HapticFeedbackConstants
HAPTIC_NAMES = {
    0: "LONG_PRESS", 1: "VIRTUAL_KEY", 3: "KEYBOARD_TAP", 4: "CLOCK_TICK", 6: "CONTEXT_CLICK", 7: "KEYBOARD_RELEASE",
    8: "VIRTUAL_KEY_RELEASE", 9: "TEXT_HANDLE_MOVE", 12: "GESTURE_START", 13: "GESTURE_END", 16: "CONFIRM", 17: "REJECT",
    21: "TOGGLE_ON", 22: "TOGGLE_OFF", 23: "GESTURE_THRESHOLD_ACTIVATE", 24: "GESTURE_THRESHOLD_DEACTIVATE",
    25: "DRAG_START", 26: "SEGMENT_TICK", 27: "SEGMENT_FREQUENT_TICK",
}

SAME_COLOUR = 4  # steps per channel that still count as the same colour

TOUR = [
    ("letters-dark", "Dark mode, portrait, empty text field, letters showing.", None),
    ("letters-light", "Switch the phone to light mode. Same field.", None),
    ("shift-on", "Back to dark mode. Tap Shift once.", None),
    ("caps-lock", "Double-tap Shift.", None),
    ("suggestions", "Turn Caps Lock off and type: hel", None),
    ("symbols-1", "Clear the text and tap ?123.", None),
    ("symbols-2", "Tap =\\<", None),
    ("popup-e", "Go back to letters. The script will hold the E key for you.", "e"),
    ("emoji", "Open the emoji panel.", None),
    ("menu-1", "Close emoji and open the menu (four squares, top left).", None),
    ("menu-2", "Swipe to the menu's second page.", None),
    ("menu-edit", "Tap the pencil, to rearrange the menu.", None),
    ("text-editing", "Leave editing. Open Text editing from the menu.", None),
    ("one-handed", "Turn on One-handed.", None),
    ("resize", "Turn One-handed off. Choose Resize.", None),
    ("clipboard", "Open the clipboard.", None),
    ("password", "Tap a password field.", None),
    ("url", "Tap a browser address bar.", None),
    ("landscape", "Turn the device to landscape, keyboard docked. On the G2, start here.", None),
    ("floating", "Turn on floating.", None),
    ("floating-resize", "Drag a corner of the floating keyboard a little, so the resize marks show.", None),
    ("floating-drag", "Drag it by the bar and keep holding, so the exit target shows. Press Enter with your other hand.", None),
    ("split", "Turn on split, if it is offered.", None),
]


# ---------- talking to the device ----------

class Adb:
    def __init__(self, serial=None):
        self.base = ["adb"] + (["-s", serial] if serial else [])

    def run(self, *args, binary=False, check=True, timeout=60):
        try:
            p = subprocess.run(self.base + list(args), capture_output=True, timeout=timeout)
        except FileNotFoundError:
            sys.exit("adb was not found. Install Android platform-tools and add it to your PATH.")
        if check and p.returncode != 0:
            sys.exit(f"adb {' '.join(args)} failed:\n{p.stderr.decode(errors='replace').strip()}")
        return p.stdout if binary else p.stdout.decode(errors="replace").strip()

    def shell(self, command, **kw):
        return self.run("shell", command, **kw)

    def info(self):
        ime = self.shell("settings get secure default_input_method")
        package = ime.split("/")[0]
        version = re.search(r"versionName=(\S+)", self.shell(f"dumpsys package {package}"))
        night = self.shell("cmd uimode night", check=False)
        return {
            "device": self.shell("getprop ro.product.model"),
            "android": self.shell("getprop ro.build.version.release"),
            "size": self.shell("wm size").splitlines()[-1].split(":")[-1].strip(),
            "density": int(self.shell("wm density").splitlines()[-1].split(":")[-1]),
            "keyboard": package,
            "version": version.group(1) if version else "unknown",
            "night": "yes" in night.lower(),
        }

    def screenshot(self):
        import io
        return Image.open(io.BytesIO(self.run("exec-out", "screencap", "-p", binary=True))).convert("RGB")

    def nodes(self):
        self.shell(f"uiautomator dump --windows {REMOTE_DUMP}", check=False)
        xml = self.run("exec-out", "cat", REMOTE_DUMP, binary=True, check=False)
        self.shell(f"rm -f {REMOTE_DUMP}", check=False)
        return keyboard_nodes(xml)


def folder(info):
    clean = lambda s: re.sub(r"[^A-Za-z0-9._-]+", "-", s)
    d = REFERENCE / clean(info["device"]) / clean(f"{info['keyboard']}-{info['version']}")
    d.mkdir(parents=True, exist_ok=True)
    return d


# ---------- the screen report ----------

def parse_bounds(text):
    n = [int(v) for v in re.findall(r"-?\d+", text or "")]
    return n if len(n) == 4 else None


def keyboard_nodes(xml):
    """Leaf items of the keyboard window. Every other window is dropped."""
    try:
        root = ET.fromstring(xml)
    except ET.ParseError:
        return []
    out = []
    for window in root.iter("window"):
        if window.get("type") != "TYPE_INPUT_METHOD":
            continue
        for node in window.iter("node"):
            box = parse_bounds(node.get("bounds"))
            if node.find("node") is not None or not box or box[2] <= box[0] or box[3] <= box[1]:
                continue
            label = node.get("content-desc") or node.get("text")
            if label:
                out.append({"label": label, "touch": box})
    return out


# ---------- measuring a picture ----------

def close(a, b, tolerance=SAME_COLOUR):
    return abs(a[0] - b[0]) <= tolerance and abs(a[1] - b[1]) <= tolerance and abs(a[2] - b[2]) <= tolerance


def hexa(c):
    return "#%02X%02X%02X" % tuple(c)


def tone(c):
    """CIE L*, which is the Material 3 tone."""
    lin = [(v / 255 / 12.92) if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in c]
    y = 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
    return round(116 * y ** (1 / 3) - 16 if y > 0.008856 else 903.3 * y, 1)


def find_region(image, nodes):
    """(left, top, right, bottom) of the keyboard and its background colour."""
    px, (w, h) = image.load(), image.size
    if nodes:
        x0 = min(n["touch"][0] for n in nodes)
        y0 = min(n["touch"][1] for n in nodes)
        x1 = min(w, max(n["touch"][2] for n in nodes))
        y1 = min(h, max(n["touch"][3] for n in nodes))
        edge = Counter()
        for n in nodes:
            a, b, c, d = n["touch"]
            for x in range(max(a, 0), min(c, w), 3):
                edge[px[x, min(max(b, 0), h - 1)]] += 1
        ground = edge.most_common(1)[0][0]
        while y0 > 0 and close(px[min(x0 + 2, w - 1), y0 - 1], ground) and close(px[x1 - 3, y0 - 1], ground):
            y0 -= 1
        return (max(x0, 0), max(y0, 0), x1, y1), ground
    # No report: a docked keyboard. Its background runs down the left edge at the bottom of the screen.
    ground = Counter(px[2, y] for y in range(h * 2 // 3, h)).most_common(1)[0][0]
    y0 = h - 1
    while y0 > 0 and (close(px[2, y0 - 1], ground) or close(px[2, max(y0 - 8, 0)], ground)):
        y0 -= 1
    return (0, y0, w, h), ground


def blobs(px, box, is_ink, smallest):
    """Connected areas inside box, as (left, top, right, bottom, pixels). Right and bottom are inclusive."""
    x0, y0, x1, y1 = box
    width = x1 - x0
    seen = bytearray(width * (y1 - y0))
    found = []
    for sy in range(y0, y1):
        for sx in range(x0, x1):
            i = (sy - y0) * width + sx - x0
            if seen[i]:
                continue
            seen[i] = 1
            if not is_ink(px[sx, sy]):
                continue
            stack, count = [(sx, sy)], 0
            l, t, r, b = sx, sy, sx, sy
            while stack:
                x, y = stack.pop()
                count += 1
                if x < l: l = x
                if x > r: r = x
                if y > b: b = y
                if y < t: t = y
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if x0 <= nx < x1 and y0 <= ny < y1:
                        j = (ny - y0) * width + nx - x0
                        if not seen[j]:
                            seen[j] = 1
                            if is_ink(px[nx, ny]):
                                stack.append((nx, ny))
            if count >= smallest:
                found.append((l, t, r, b, count))
    return found


def corner_radius(px, box, ground, fill):
    """The radius whose curve best fits the top-left corner."""
    l, t, r, b = box
    halfway = max(abs(fill[i] - ground[i]) for i in range(3)) / 2
    limit = min(r - l + 1, b - t + 1) // 2
    inset = []
    for dy in range(limit):
        x = l
        while x < l + limit and close(px[x, t + dy], ground, halfway):
            x += 1
        inset.append(x - l)
    best = (float("inf"), 0)
    for radius in range(limit + 1):
        error = 0.0
        for dy, seen in enumerate(inset):
            v = radius - dy - 0.5
            curve = radius - (max(radius * radius - v * v, 0)) ** 0.5 if v > 0 else 0
            error += (curve - seen) ** 2
        best = min(best, (error, radius))
    return best[1]


def measure(image, nodes=()):
    px = image.load()
    region, ground = find_region(image, list(nodes))
    keys = []
    for l, t, r, b, count in blobs(px, region, lambda c: not close(c, ground), 200):
        w, h = r - l + 1, b - t + 1
        solid = count / (w * h)
        fill = Counter(px[x, y] for y in range(t, b + 1, 2) for x in range(l, r + 1, 2)).most_common(1)[0][0]
        if min(w, h) < 24 or solid < 0.6 or close(fill, ground):
            continue  # a bare icon or divider, not a key
        far = lambda c, f=fill: max(abs(c[i] - f[i]) for i in range(3)) > 60
        pad = max(2, h // 20)
        parts = blobs(px, (l + pad, t + pad, r + 1 - pad, b + 1 - pad), far, 6)
        glyph = max(parts, key=lambda p: p[4], default=None)
        hint = next((p for p in parts if p is not glyph and p[0] > l + w * 0.55 and p[3] < t + h * 0.45), None)
        ink = Counter(px[x, y] for y in range(glyph[1], glyph[3] + 1) for x in range(glyph[0], glyph[2] + 1)
                      if far(px[x, y])).most_common(1)[0][0] if glyph else None
        centre = ((l + r) / 2, (t + b) / 2)
        label = next((n["label"] for n in nodes if n["touch"][0] <= centre[0] < n["touch"][2]
                      and n["touch"][1] <= centre[1] < n["touch"][3]), None)
        keys.append({
            "label": label, "x": l, "y": t, "w": w, "h": h,
            "radius": corner_radius(px, (l, t, r, b), ground, fill),
            "fill": hexa(fill), "fill_tone": tone(fill),
            "ink": hexa(ink) if ink else None, "ink_tone": tone(ink) if ink else None,
            "glyph_h": glyph[3] - glyph[1] + 1 if glyph else None,
            "hint_h": hint[3] - hint[1] + 1 if hint else None,
        })
    typical = sorted(k["h"] for k in keys)[len(keys) // 2] if keys else 0
    keys = in_rows([k for k in keys if k["h"] >= typical / 2])  # solid toolbar icons are much smaller than keys
    return {"region": list(region), "background": hexa(ground), "background_tone": tone(ground), "keys": keys}


def in_rows(keys):
    """Reading order, with row and column numbers, so keys can be matched without labels."""
    rows = []
    for k in sorted(keys, key=lambda k: k["y"] + k["h"] / 2):
        middle = k["y"] + k["h"] / 2
        if rows and abs(middle - rows[-1][0]) < k["h"] / 2:
            rows[-1][1].append(k)
        else:
            rows.append((middle, [k]))
    out = []
    for r, (_, row) in enumerate(rows):
        for c, k in enumerate(sorted(row, key=lambda k: k["x"])):
            out.append({"row": r, "col": c, **k})
    return out


def summary(result):
    print(f"  background {result['background']} (tone {result['background_tone']}), {len(result['keys'])} keys")
    for r in sorted({k["row"] for k in result["keys"]}):
        row = [k for k in result["keys"] if k["row"] == r]
        gaps = [b["x"] - a["x"] - a["w"] for a, b in zip(row, row[1:])]
        spread = lambda f: "/".join(str(v) for v in sorted({k[f] for k in row if k[f] is not None}))
        print(f"  row {r}: {len(row):2} keys  w {spread('w')}  h {spread('h')}  gap {'/'.join(map(str, sorted(set(gaps)))) or '-'}"
              f"  radius {spread('radius')}  fill {spread('fill')}  ink {spread('ink')}")


# ---------- commands ----------

def key_centre(nodes, wanted):
    for n in nodes:
        if n["label"].strip().lower() == wanted.lower():
            a, b, c, d = n["touch"]
            return (a + c) // 2, (b + d) // 2
    return None


def capture(adb, name, hold=None):
    info = adb.info()
    nodes = adb.nodes()
    if hold:
        spot = key_centre(nodes, hold)
        if not spot:
            print(f"  Couldn't find the key '{hold}' in the screen report. Hold it yourself and press Enter here.")
            input()
            image = adb.screenshot()
        else:
            adb.shell(f"input motionevent DOWN {spot[0]} {spot[1]}")
            time.sleep(0.9)
            image = adb.screenshot()
            adb.shell(f"input motionevent UP {spot[0]} {spot[1]}", check=False)
    else:
        image = adb.screenshot()
    result = {"name": name, "held": hold, **info, "screen": list(image.size), **measure(image, nodes)}
    result["touch_areas"] = nodes
    where = folder(info)
    l, t, r, b = result["region"]
    if hold:
        t = max(0, t - (b - t) // 5)  # leave room for the popup above the top row
    image.crop((l, t, r, b)).save(where / f"{name}.png")
    (where / f"{name}.json").write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"  {info['keyboard']} {info['version']} on {info['device']}: saved {where / name}.png and .json")
    if not nodes:
        print("  This keyboard didn't list its keys, so sizes come from the picture alone and keys have no names.")
    if not result["keys"]:
        print("  No keys were found in the picture. Is the keyboard open?")
    summary(result)
    return result


def tour(adb):
    print("Open an empty text field with the keyboard you want to measure. s = skip, q = stop.\n")
    for name, what, hold in TOUR:
        answer = input(f"[{name}] {what}\n  Enter when ready: ").strip().lower()
        if answer == "q":
            break
        if answer != "s":
            capture(adb, name, hold)


def video(adb, name, seconds):
    info = adb.info()
    print(f"  Recording {seconds} seconds. The whole screen is recorded, so keep private things off it.")
    adb.shell(f"screenrecord --bit-rate 20000000 --time-limit {seconds} {REMOTE_VIDEO}", timeout=seconds + 30)
    target = folder(info) / f"{name}.mp4"
    adb.run("pull", REMOTE_VIDEO, str(target), timeout=120)
    adb.shell(f"rm -f {REMOTE_VIDEO}", check=False)
    print(f"  Saved {target}. Step through it frame by frame to time an animation.")


def parse_gfxinfo(text):
    grab = lambda p: (re.search(p, text) or [None, None])[1]
    total, janky = grab(r"Total frames rendered: (\d+)"), grab(r"Janky frames: (\d+)")
    return {"frames": int(total or 0), "late_frames": int(janky or 0),
            **{f"p{p}_ms": int(v) if (v := grab(rf"\b{p}th percentile: (\d+)ms")) else None for p in (50, 90, 95, 99)}}


def jank(adb, name, seconds):
    info = adb.info()
    adb.shell(f"dumpsys gfxinfo {info['keyboard']} reset")
    print(f"  Type normally for {seconds} seconds, starting now.")
    time.sleep(seconds)
    result = {"name": name, **info, "seconds": seconds, **parse_gfxinfo(adb.shell(f"dumpsys gfxinfo {info['keyboard']}"))}
    target = folder(info) / f"jank-{name}.json"
    target.write_text(json.dumps(result, indent=1), encoding="utf-8")
    share = 100 * result["late_frames"] / result["frames"] if result["frames"] else 0
    print(f"  {result['frames']} frames, {result['late_frames']} late ({share:.1f}%), "
          f"90% within {result['p90_ms']} ms, 99% within {result['p99_ms']} ms. Saved {target}")


def parse_vibrations(text, package):
    """Vibrations this app asked for, oldest first, from 'dumpsys vibrator_manager' on Android 15 and 16."""
    found = {}
    for line in text.splitlines():
        parts = [p.strip() for p in line.split(" | ")]
        if len(parts) < 6 or not any(p.startswith(f"{package} (") for p in parts):
            continue
        when = re.search(r"\d\d-\d\d (\d\d):(\d\d):(\d\d)\.(\d{3})", parts[0])
        if not when:
            continue
        field = lambda name: next((p[len(name) + 1:].strip() for p in parts if p.startswith(name + ":")), None)
        h, m, sec, ms = map(int, when.groups())
        constant = re.search(r"constant=(-?\d+)", field("reason") or "")
        number = int(constant.group(1)) if constant else None
        found[line.strip()] = {
            "at_ms": ((h * 60 + m) * 60 + sec) * 1000 + ms,
            "constant": HAPTIC_NAMES.get(number, f"constant {number}") if constant else None,
            "status": parts[2], "duration": field("duration"), "scale": field("scale"), "usage": field("usage"),
            "effect": field("original") or field("played"),
        }
    return found


def haptics(adb, name, seconds):
    info = adb.info()
    read = lambda: parse_vibrations(adb.shell("dumpsys vibrator_manager"), info["keyboard"])
    before = read()
    print(f"  Go. Recording for {seconds} seconds.")
    time.sleep(seconds)
    new = sorted((v for k, v in read().items() if k not in before), key=lambda v: v["at_ms"])
    start = new[0]["at_ms"] if new else 0
    for v in new:
        v["at_ms"] -= start
        print(f"  +{v['at_ms']:>5} ms  {v['constant'] or 'custom effect':<28} {v['duration']}  {v['effect']}  ({v['status']})")
    if not new:
        print("  Nothing recorded. Either this action has no vibration, or this Android version logs them differently."
              " Check with key-tap, which should always show some.")
    target = folder(info) / f"haptics-{name}.json"
    target.write_text(json.dumps({"name": name, **info, "vibrations": new}, indent=1), encoding="utf-8")
    print(f"  Saved {target}")


def haptics_tour(adb, seconds):
    print("Turn on the keyboard's vibration and open a text field. s = skip, q = stop.\n")
    for name, what in HAPTICS:
        answer = input(f"[{name}] {what}\n  Press Enter, then do it: ").strip().lower()
        if answer == "q":
            break
        if answer != "s":
            haptics(adb, name, seconds)


def differences(a, b, pixels=2, steps=2):
    """Every key that differs between two captures. Positions are relative to the keyboard's bottom left."""
    out = []
    rgb = lambda h: [int(h[i:i + 2], 16) for i in (1, 3, 5)]
    off = lambda p, q: max(abs(i - j) for i, j in zip(rgb(p), rgb(q)))
    if off(a["background"], b["background"]) > steps:
        out.append(("background", "colour", a["background"], b["background"]))
    theirs = {(k["row"], k["col"]): k for k in b["keys"]}
    ours = {(k["row"], k["col"]): k for k in a["keys"]}
    for spot, k in ours.items():
        name = k["label"] or f"row {spot[0]} key {spot[1]}"
        o = theirs.get(spot)
        if not o:
            out.append((name, "missing", "present", "absent"))
            continue
        place = lambda key, cap: (key["x"] - cap["region"][0], cap["region"][3] - key["y"])
        for field, p, q in (("left", place(k, a)[0], place(o, b)[0]), ("height above bottom", place(k, a)[1], place(o, b)[1]),
                            ("width", k["w"], o["w"]), ("height", k["h"], o["h"]), ("radius", k["radius"], o["radius"]),
                            ("glyph height", k["glyph_h"], o["glyph_h"]), ("hint height", k["hint_h"], o["hint_h"])):
            if (p is None) != (q is None) or (p is not None and abs(p - q) > pixels):
                out.append((name, field, p, q))
        for field in ("fill", "ink"):
            if k[field] and o[field] and off(k[field], o[field]) > steps:
                out.append((name, field, k[field], o[field]))
    out += [(o["label"] or f"row {s[0]} key {s[1]}", "extra", "absent", "present") for s, o in theirs.items() if s not in ours]
    return out


def compare(first, second):
    a, b = (json.loads(Path(p).read_text(encoding="utf-8")) for p in (first, second))
    if a["screen"] != b["screen"]:
        sys.exit(f"Different screens ({a['screen']} and {b['screen']}). Compare captures from the same device and rotation.")
    found = differences(a, b)
    for name, field, p, q in found:
        print(f"  {name:<14} {field:<20} {p} -> {q}")
    print(f"{len(found)} differences over 2 px or 2 colour steps." if found else "No differences over 2 px or 2 colour steps.")
    pictures = [Path(p).with_suffix(".png") for p in (first, second)]
    if all(p.exists() for p in pictures):
        one, two = (Image.open(p).convert("RGB") for p in pictures)
        w, h = max(one.width, two.width), max(one.height, two.height)
        canvas = [Image.new("RGB", (w, h)) for _ in range(2)]
        for c, i in zip(canvas, (one, two)):
            c.paste(i, (0, h - i.height))
        target = Path(second).with_name(f"{Path(second).stem}-difference.png")
        ImageChops.difference(*canvas).point(lambda v: min(255, v * 4)).save(target)
        print(f"Difference picture (black means identical): {target}")
    return 1 if found else 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--serial", help="device to use, from 'adb devices'")
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("tour")
    s = sub.add_parser("shot"); s.add_argument("name"); s.add_argument("--hold", metavar="KEY")
    s = sub.add_parser("video"); s.add_argument("name"); s.add_argument("--seconds", type=int, default=10)
    s = sub.add_parser("jank"); s.add_argument("name"); s.add_argument("--seconds", type=int, default=20)
    s = sub.add_parser("haptics"); s.add_argument("name", nargs="?"); s.add_argument("--seconds", type=int, default=8)
    s = sub.add_parser("measure"); s.add_argument("picture")
    s = sub.add_parser("compare"); s.add_argument("first"); s.add_argument("second")
    a = p.parse_args()
    if a.command == "compare":
        sys.exit(compare(a.first, a.second))
    if a.command == "measure":
        image = Image.open(a.picture).convert("RGB")
        result = {"name": Path(a.picture).stem, "screen": list(image.size), **measure(image)}
        summary(result)
        target = Path(a.picture).with_suffix(".json")
        target.write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"  Saved {target}")
        return
    adb = Adb(a.serial)
    if a.command == "tour":
        tour(adb)
    elif a.command == "shot":
        capture(adb, a.name, a.hold)
    elif a.command == "video":
        video(adb, a.name, a.seconds)
    elif a.command == "haptics":
        haptics(adb, a.name, a.seconds) if a.name else haptics_tour(adb, a.seconds)
    elif a.command == "jank":
        jank(adb, a.name, a.seconds)


if __name__ == "__main__":
    main()
