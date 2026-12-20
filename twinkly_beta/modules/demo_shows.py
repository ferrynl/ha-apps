"""Single-colour room choreography for Twinkly trees and individual Hue spots."""

import math
import re


DEMOS = {
    "relay": {
        "name": "Gouden estafette", "seconds": 120, "color": "#ffae42", "beat": 5.2,
        "nl": "Een gouden estafette met stijgende lichtbanen, neerwaartse veegbewegingen en vonken per boom.",
        "en": "A golden relay with rising bands, downward sweeps and sparks that vary by tree.",
    },
    "bounce": {
        "name": "IJsblauwe ricochet", "seconds": 150, "color": "#45bdeb", "beat": 4.3,
        "nl": "Lichtbanden kaatsen op verschillende hoogtes door de bomen. De spots tikken één voor één mee.",
        "en": "A narrow band bounces through the trees, with the spots ticking along one by one.",
    },
    "answer": {
        "name": "Robijn echo", "seconds": 180, "color": "#ff4265", "beat": 6.4,
        "nl": "Elke boom krijgt een andere robijnrode echo. De spots antwoorden met korte of dubbele tikken.",
        "en": "Each tree has a different ruby echo. The spots answer with short or double ticks.",
    },
    "encore": {
        "name": "Kamerfinale", "seconds": 240, "color": "#b789ff", "beat": 5.2,
        "nl": "Vier minuten met een gloeiende opening, kaatsende lichtbanen en een omgekeerde estafette.",
        "en": "Four minutes with a glowing introduction, bouncing bands and a reverse relay.",
    },
}


def targets(controller, lights):
    items = {}
    claimed = set()
    for key, group in controller.display_groups().items():
        if not re.search(r"boom|tree", group["name"], re.I):
            continue
        members = tuple(member for member in group["members"]
                        if member in controller.devices and member not in claimed)
        if members:
            claimed.update(members)
            items["group:" + key] = {"name": group["name"], "kind": "tree", "members": members,
                                     "available": all(not controller.devices[m].offline for m in members),
                                     "default": True}
    for key, device in controller.devices.items():
        if key in claimed:
            continue
        name = device.row["name"]
        items["twinkly:" + key] = {"name": name, "kind": "tree", "members": (key,),
                                  "available": not device.offline,
                                  "default": bool(re.search(r"boom|tree", name, re.I))}
    spots = {key: light for key, light in lights.items() if light["provider"] == "hue"
             and light["capabilities"].get("rgb") and light["capabilities"].get("power")
             and light["capabilities"].get("brightness")}
    living = any(light["status"] == "online" and "spot" in light["name"].casefold()
                 and re.search(r"zithoek|woonkamer|living|tv", light["name"], re.I)
                 for light in spots.values())
    for key, light in sorted(spots.items(), key=lambda entry: entry[1]["name"].casefold()):
        name = light["name"]
        spotlight = "spot" in name.casefold()
        items[key] = {"name": name, "kind": "spot", "available": light["status"] == "online",
                      "default": spotlight and (not living or bool(re.search(r"zithoek|woonkamer|living|tv", name, re.I)))}
    return items


def choreography(selected, style):
    trees = [key for key, target in selected.items() if target["kind"] == "tree"]
    spots = [key for key, target in selected.items() if target["kind"] == "spot"]
    order = [key for i in range(max(len(trees), len(spots)))
             for lane in (trees, spots) for key in lane[i:i+1]]
    if style == "bounce" and len(order) > 2:
        order += order[-2:0:-1]
    return order


def demo_frame(style, progress, pixels, color, variant=0, gain=1):
    progress = max(0, min(1, progress))
    envelope = min(1, progress * 16, (1 - progress) * 12)
    width = (.20 if style == "bounce" else .28) * (.8 + .1 * (variant % 5))
    motion = progress if style != "bounce" else 1 - abs(1 - 2 * progress)
    motif = variant % 6
    frame = bytearray()
    for pixel in range(pixels):
        x = pixel / max(1, pixels - 1)
        if motif == 1:
            x = 1 - x
        elif motif == 2:
            x = abs(2 * x - 1)
        elif motif == 3:
            x = 1 - abs(2 * x - 1)
        band = max(0.0, 1 - abs(x - motion) / width)
        if motif == 4:
            echo = max(0.0, 1 - abs(x - motion + .23) / width)
            band = max(band, .58 * echo)
        elif motif == 5:
            shimmer = .45 + .55 * math.sin(math.tau * (x * (9 + variant) - progress * 3)) ** 4
            band *= shimmer
        if style == "answer":
            wave = .18 + .82 * math.sin(math.pi * (2 * progress - (.42 + .08 * (variant % 4)) * x)) ** 4
            intensity = wave * (.4 + .6 * band)
        else:
            intensity = band ** 1.5
        intensity = .56 + .44 * intensity
        frame.extend(round(channel * intensity * envelope * gain) for channel in color)
    return bytes(frame)


class MusicResponse:
    """Follow energy changes in LedFX's existing realtime pixel stream."""

    def __init__(self):
        self.received = None
        self.average = None
        self.energy = 0.0
        self.peak_at = -10.0

    def update(self, frame, received, now):
        if not frame or now - received > 1.5:
            self.average = None
            self.energy = 0
            return
        if self.received == received:
            return
        self.received = received
        energy = sum(max(r, g, b) for r, g, b in zip(frame[::3], frame[1::3], frame[2::3]))
        energy /= 255 * (len(frame) // 3)
        previous = self.energy
        self.energy = energy
        if self.average is None:
            self.average = energy
            return
        if now - self.peak_at >= .27 and energy > self.average * 1.24 + .018 and energy > previous + .022:
            self.peak_at = now
        self.average += .15 * (energy - self.average)

    @property
    def gain(self):
        return min(1, .65 + .85 * math.sqrt(self.energy))
