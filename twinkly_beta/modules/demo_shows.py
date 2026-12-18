"""Timed colour shows for the shared Twinkly realtime frame."""

import colorsys
import math


DEMOS = {
    "prism": {
        "name": "Prism Rush", "seconds": 18,
        "nl": "Regenboogbanden razen over de leds en keren steeds sneller om.",
        "en": "Rainbow bands race across the LEDs, reversing and picking up speed.",
        "es": "Bandas arcoíris recorren los LED, cambian de dirección y aceleran.",
        "de": "Regenbogenbänder rasen über die LEDs, wechseln die Richtung und werden immer schneller.",
        "colors": ["#ff396e", "#ffba3f", "#62fbae", "#43bcff", "#943fff"],
    },
    "comets": {
        "name": "Neon Comets", "seconds": 20,
        "nl": "Cyaan en magenta kometen kruisen elkaar met lange lichtsporen.",
        "en": "Cyan and magenta comets cross paths with long luminous trails.",
        "es": "Cometas cian y magenta se cruzan dejando largas estelas de luz.",
        "de": "Cyan- und magentafarbene Kometen kreuzen sich mit langen Lichtspuren.",
        "colors": ["#263683", "#22eaff", "#554aff", "#f832cd", "#fbaef0"],
    },
    "turbo": {
        "name": "Turbo Skyline", "seconds": 18,
        "nl": "Snelle kleurblokken schuiven langs elkaar als een neonstad.",
        "en": "Fast blocks of colour slide past one another like a neon skyline.",
        "es": "Bloques de color se deslizan como los letreros de una ciudad de neón.",
        "de": "Schnelle Farbblöcke gleiten aneinander vorbei wie Lichter in einer Neonstadt.",
        "colors": ["#ff4a45", "#ff9926", "#f33391", "#964afb", "#397aff"],
    },
    "rings": {
        "name": "Electric Rings", "seconds": 22,
        "nl": "Golven schieten vanuit het midden naar buiten en kaatsen terug.",
        "en": "Waves shoot out from the centre and bounce back.",
        "es": "Las ondas salen disparadas desde el centro y rebotan hacia dentro.",
        "de": "Wellen schießen von der Mitte nach außen und prallen zurück.",
        "colors": ["#332c98", "#30a8ff", "#92ffd8", "#f6d85b", "#5a36dc"],
    },
    "sparks": {
        "name": "Ruby Sparks", "seconds": 20,
        "nl": "Gouden vonken waaieren uit over een bewegende robijnrode gloed.",
        "en": "Golden sparks fan out over a moving ruby glow.",
        "es": "Chispas doradas se abren sobre un resplandor rojo rubí en movimiento.",
        "de": "Goldene Funken fächern sich über einem rubinroten Leuchten auf.",
        "colors": ["#8b184d", "#e83a42", "#ff7031", "#ffbb40", "#ffe4a3"],
    },
    "encore": {
        "name": "Room Encore", "seconds": 42,
        "nl": "De grote finale. Van jagende regenbogen naar kometen, kleurblokken, golven en gouden vonken.",
        "en": "The grand finale. Racing rainbows, comets, colour blocks, waves and golden sparks.",
        "es": "El gran final reúne arcoíris, cometas, bloques de color, ondas y chispas doradas.",
        "de": "Das große Finale verbindet rasende Regenbögen, Kometen, Farbblöcke, Wellen und goldene Funken.",
        "colors": ["#ff447b", "#8d4bff", "#2cdeff", "#ffe25a", "#ff6d36"],
    },
}
FINALE = ("prism", "comets", "turbo", "rings", "sparks")


def wave(cycles):
    return (1 + math.cos(math.tau * cycles)) / 2


def sample(style, x, t):
    if style == "prism":
        travel = 0.9 * math.sin(t * (2.1 + 0.06 * t))
        return colorsys.hsv_to_rgb((1.7 * x - travel + t * 0.28) % 1, .9, .52 + .48 * wave(4 * x - travel * 2))
    if style == "comets":
        front = (x - 1.15 * t) % .5
        back = (-x - 1.33 * t + .22) % .5
        cyan, pink = math.exp(-17 * front), math.exp(-17 * back)
        return (.09 + .87 * pink, .04 + .86 * cyan, .24 + .74 * max(cyan, pink))
    if style == "turbo":
        tile = 9 * x - t * 7
        slot = math.floor(tile)
        return colorsys.hsv_to_rgb((slot * .23 + t * .46) % 1, .86, .43 + .55 * wave(tile))
    if style == "rings":
        radius = abs(x - .5) * 2
        rings = 3.2 * radius - 2.8 * math.sin(t * 1.95)
        return colorsys.hsv_to_rgb((.58 + .17 * math.sin(rings * .8 + t * 2)) % 1, .82, .33 + .67 * wave(rings) ** 3)
    trail = wave(x * 13 - t * 3.3) ** 10 * wave(x * 7 + t * 2.5) ** 2
    glow = wave(x * 2 - t * 1.6)
    return (min(1, .32 + .39 * glow + trail), .055 + .12 * glow + .75 * trail, .095 + .48 * trail)


def demo_frame(style, elapsed, pixels):
    duration = DEMOS[style]["seconds"]
    gain = min(1, .35 + elapsed * 1.3, .25 + max(0, duration - elapsed) * .75)
    next_style, mix = None, 0
    if style == "encore":
        segment = duration / len(FINALE)
        index = min(int(elapsed / segment), len(FINALE) - 1)
        progress = elapsed - index * segment
        style = FINALE[index]
        if index + 1 < len(FINALE) and progress > segment - .9:
            next_style = FINALE[index + 1]
            mix = (progress - segment + .9) / .9
    frame = bytearray()
    for pixel in range(pixels):
        x = pixel / max(1, pixels - 1)
        rgb = sample(style, x, elapsed)
        if next_style:
            rgb = tuple(a + (b - a) * mix for a, b in zip(rgb, sample(next_style, x, elapsed)))
        frame.extend(round(255 * gain * channel) for channel in rgb)
    return bytes(frame)
