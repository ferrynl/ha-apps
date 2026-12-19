"""Single-colour room choreography for Twinkly trees and individual Hue spots."""

import math
import re


DEMOS = {
    "relay": {
        "name": "Gouden estafette", "seconds": 20, "color": "#ffae42", "beat": .82,
        "nl": "Een gouden veeg trekt door één boom en springt dan naar de volgende lamp.",
        "en": "A golden sweep climbs one tree before jumping to the next light.",
    },
    "bounce": {
        "name": "IJsblauwe ricochet", "seconds": 22, "color": "#45bdeb", "beat": .68,
        "nl": "Een smalle lichtband kaatst door de bomen. De spots tikken één voor één mee.",
        "en": "A narrow band bounces through the trees, with the spots ticking along one by one.",
    },
    "answer": {
        "name": "Robijn echo", "seconds": 24, "color": "#ff4265", "beat": 1.12,
        "nl": "Elke boom geeft twee rode pulsen. Eén spot antwoordt, dan is de volgende aan de beurt.",
        "en": "Each tree pulses red twice. A single spot answers before the next turn.",
    },
    "encore": {
        "name": "Kamerfinale", "seconds": 42, "color": "#b789ff", "beat": .9,
        "nl": "Van een langzame veeg naar korte sprongen en een omgekeerde estafette. Steeds één boom of spot.",
        "en": "A slow sweep builds into short jumps and a reverse relay, one tree or spot at a time.",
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


def demo_frame(style, progress, pixels, color):
    progress = max(0, min(1, progress))
    envelope = min(1, progress * 12, (1 - progress) * 9)
    frame = bytearray()
    for pixel in range(pixels):
        x = pixel / max(1, pixels - 1)
        if style == "answer":
            level = .15 + .85 * math.sin(2 * math.pi * progress) ** 2
        else:
            head = 2 * progress if style == "bounce" else progress
            head = 2 - head if head > 1 else head
            width = .20 if style == "bounce" else .28
            level = max(0.0, 1 - abs(x - head) / width) ** 1.5
        frame.extend(round(channel * level * envelope) for channel in color)
    return bytes(frame)
