#!/usr/bin/env python3
"""The Fridge at 3 A.M. — a deterministic, stdlib-only PNG illustration.

Scene: the milk carton stands night guard, flashlight in hand, and catches
the cake mid-slice while the leftovers hold their secret meeting.  The wall
clock reads exactly three.  Everything is rasterised by hand (no image
library) so the output bytes are identical on every run.
"""
import math
import struct
import sys
import zlib
from pathlib import Path

W = H = 1024


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def blend(self, x, y, color, alpha=1.0):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            if alpha >= 1.0:
                self.px[i:i + 3] = bytes(color)
            elif alpha > 0:
                for c in range(3):
                    self.px[i + c] = int(self.px[i + c] * (1 - alpha) + color[c] * alpha)

    def rect(self, x0, y0, x1, y1, color, alpha=1.0):
        for y in range(max(0, y0), min(H, y1)):
            for x in range(max(0, x0), min(W, x1)):
                self.blend(x, y, color, alpha)

    def rrect(self, x0, y0, x1, y1, r, color, alpha=1.0):
        for y in range(max(0, y0), min(H, y1)):
            for x in range(max(0, x0), min(W, x1)):
                cx = min(max(x, x0 + r), x1 - r)
                cy = min(max(y, y0 + r), y1 - r)
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.blend(x, y, color, alpha)

    def ellipse(self, cx, cy, rx, ry, color, alpha=1.0):
        for y in range(max(0, int(cy - ry)), min(H, int(cy + ry) + 1)):
            for x in range(max(0, int(cx - rx)), min(W, int(cx + rx) + 1)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.blend(x, y, color, alpha)

    def ring(self, cx, cy, r_out, r_in, color, alpha=1.0):
        for y in range(max(0, int(cy - r_out)), min(H, int(cy + r_out) + 1)):
            for x in range(max(0, int(cx - r_out)), min(W, int(cx + r_out) + 1)):
                d2 = (x - cx) ** 2 + (y - cy) ** 2
                if r_in * r_in <= d2 <= r_out * r_out:
                    self.blend(x, y, color, alpha)

    def poly(self, pts, color, alpha=1.0):
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
            for x in range(max(0, int(min(xs))), min(W, int(max(xs)) + 1)):
                inside = False
                j = len(pts) - 1
                for i in range(len(pts)):
                    xi, yi = pts[i]; xj, yj = pts[j]
                    if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                        inside = not inside
                    j = i
                if inside:
                    self.blend(x, y, color, alpha)

    def line(self, x0, y0, x1, y1, width, color, alpha=1.0):
        r = width / 2
        for y in range(max(0, int(min(y0, y1) - r - 1)), min(H, int(max(y0, y1) + r + 2))):
            for x in range(max(0, int(min(x0, x1) - r - 1)), min(W, int(max(x0, x1) + r + 2))):
                dx, dy = x1 - x0, y1 - y0
                t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy)))
                if (x - (x0 + t * dx)) ** 2 + (y - (y0 + t * dy)) ** 2 <= r * r:
                    self.blend(x, y, color, alpha)


# Tiny 5x7 bitmap font, only the glyphs this picture needs.
FONT = {
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    ":": ["00000", "00100", "00100", "00000", "00100", "00100", "00000"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
}


def text(cv, s, x, y, scale, color, alpha=1.0):
    for ch in s:
        glyph = FONT[ch]
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    cv.rect(x + gx * scale, y + gy * scale,
                            x + (gx + 1) * scale, y + (gy + 1) * scale, color, alpha)
        x += 6 * scale


def eyes(cv, cx, cy, gap, r, look_x, look_y, lid=0.0):
    for sgn in (-1, 1):
        ex = cx + sgn * gap
        cv.ellipse(ex, cy, r, r * 1.18, (252, 252, 248))
        cv.ellipse(ex + look_x, cy + look_y, r * 0.42, r * 0.5, (28, 30, 46))
        cv.ellipse(ex + look_x + r * 0.16, cy + look_y - r * 0.2, r * 0.14, r * 0.14, (255, 255, 255))
        if lid:
            cv.rect(int(ex - r), int(cy - r * 1.2), int(ex + r), int(cy - r * 1.2 + lid * r), (40, 44, 66))


def paint():
    cv = Canvas()
    # --- night kitchen around the open fridge -------------------------------
    for y in range(H):
        t = y / H
        cv.rect(0, y, W, y + 1, (int(10 + 14 * t), int(14 + 18 * t), int(34 + 30 * t)))
    for sx, sy, sr in [(60, 120, 3), (950, 90, 3), (40, 500, 2), (975, 430, 2), (70, 880, 3), (960, 820, 3)]:
        cv.ellipse(sx, sy, sr, sr, (190, 205, 235), 0.7)

    # --- fridge cavity -------------------------------------------------------
    cv.rrect(86, 48, 938, 978, 42, (196, 222, 228))                 # outer shell
    cv.rrect(112, 74, 912, 952, 34, (38, 74, 92))                   # cold interior
    for y in range(74, 952):                                        # interior gradient
        t = (y - 74) / 878
        cv.rect(112, y, 912, y + 1,
                (int(52 - 26 * t), int(102 - 44 * t), int(122 - 46 * t)), 0.85)
    cv.poly([(112, 74), (196, 140), (196, 886), (112, 952)], (70, 128, 148), 0.55)   # left wall
    cv.poly([(912, 74), (828, 140), (828, 886), (912, 952)], (70, 128, 148), 0.55)   # right wall
    cv.poly([(112, 74), (912, 74), (828, 140), (196, 140)], (92, 152, 168), 0.6)     # ceiling
    cv.poly([(112, 952), (912, 952), (828, 886), (196, 886)], (26, 54, 70), 0.8)     # floor

    # bulb + glow
    for r in range(330, 40, -10):
        cv.ellipse(512, 150, r, r * 0.72, (255, 238, 170), 0.018)
    cv.rrect(468, 96, 556, 132, 16, (240, 244, 238))
    cv.ellipse(512, 138, 30, 17, (255, 246, 196))

    # shelves
    for sy in (318, 640, 886):
        cv.rect(196, sy, 828, sy + 12, (168, 208, 216), 0.9)
        cv.rect(196, sy + 12, 828, sy + 20, (20, 44, 60), 0.55)

    # --- top shelf: sleepy jars and eggs ------------------------------------
    for jx, jc, lid in [(250, (214, 96, 84), (150, 52, 48)), (338, (120, 186, 96), (70, 122, 62))]:
        cv.rrect(jx, 226, jx + 66, 318, 14, jc)
        cv.rrect(jx - 4, 208, jx + 70, 230, 8, lid)
        cv.rect(jx + 10, 240, jx + 20, 306, (255, 255, 255), 0.28)
        cv.line(jx + 16, 272, jx + 28, 278, 5, (30, 34, 52))       # closed eyes
        cv.line(jx + 40, 278, jx + 52, 272, 5, (30, 34, 52))
    cv.rrect(436, 282, 612, 318, 10, (226, 214, 190))              # egg tray
    for i in range(4):
        ex = 462 + i * 42
        cv.ellipse(ex, 272, 19, 25, (248, 240, 222))
        cv.line(ex - 8, 268, ex - 2, 272, 4, (60, 58, 70))
        cv.line(ex + 3, 272, ex + 9, 268, 4, (60, 58, 70))
    text(cv, "Z", 636, 216, 5, (210, 228, 245), 0.85)
    text(cv, "Z", 676, 182, 7, (210, 228, 245), 0.6)

    # --- clock: exactly 3:00 --------------------------------------------------
    cv.ellipse(752, 222, 76, 76, (18, 34, 50), 0.45)
    cv.ellipse(746, 216, 76, 76, (248, 246, 238))
    cv.ring(746, 216, 76, 66, (44, 58, 84))
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        cv.line(746 + 56 * math.sin(a), 216 - 56 * math.cos(a),
                746 + 63 * math.sin(a), 216 - 63 * math.cos(a), 5, (44, 58, 84))
    cv.line(746, 216, 746, 168, 9, (30, 36, 58))                   # minute hand up
    cv.line(746, 216, 788, 216, 11, (214, 70, 70))                 # hour hand on 3
    cv.ellipse(746, 216, 9, 9, (30, 36, 58))

    # --- flashlight beam (under the actors) ----------------------------------
    cv.poly([(700, 448), (440, 500), (440, 652), (700, 504)], (255, 240, 176), 0.42)
    cv.poly([(700, 460), (478, 522), (478, 630), (700, 494)], (255, 246, 200), 0.38)

    # --- leftovers' meeting, left of the cake ---------------------------------
    # noodle takeout box
    cv.poly([(214, 470), (330, 470), (314, 640), (230, 640)], (246, 240, 226))
    cv.poly([(214, 470), (330, 470), (322, 516), (222, 516)], (222, 84, 76))
    cv.ellipse(272, 556, 20, 15, (222, 84, 76))
    cv.line(244, 532, 300, 532, 6, (120, 118, 108))
    eyes(cv, 272, 500, 20, 13, 6, 3)
    cv.ellipse(272, 600, 10, 12, (70, 44, 44))                     # shocked O mouth
    cv.line(330, 540, 382, 500, 13, (246, 240, 226))               # pointing arm
    cv.ellipse(386, 497, 13, 13, (246, 240, 226))
    # soup container with lid ajar
    cv.rrect(352, 540, 452, 640, 16, (150, 196, 222))
    cv.poly([(346, 544), (458, 524), (462, 546), (350, 566)], (96, 148, 188))
    cv.rect(352, 586, 452, 640, (110, 164, 204))
    eyes(cv, 402, 574, 19, 12, 6, 2)
    cv.line(388, 608, 416, 602, 6, (40, 52, 74))                   # flat, judging mouth
    # broccoli witness behind
    cv.rect(300, 420, 322, 486, (96, 160, 84))
    for bx, by, br in [(278, 410, 34), (322, 392, 40), (358, 418, 32), (318, 432, 36)]:
        cv.ellipse(bx, by, br, br * 0.86, (66, 150, 78))
    for bx, by in [(300, 398), (340, 410), (318, 378)]:
        cv.ellipse(bx, by, 12, 10, (104, 190, 104))
    eyes(cv, 320, 424, 17, 11, 5, 3)

    # meeting "minutes" card on the shelf
    cv.poly([(238, 652), (330, 644), (336, 676), (244, 684)], (250, 248, 238))
    for i in range(3):
        cv.line(252, 656 + i * 8, 318 - i * 14, 652 + i * 8, 4, (120, 128, 142))

    # --- the cake, caught ------------------------------------------------------
    cv.ellipse(548, 648, 128, 24, (16, 36, 52), 0.4)              # shadow
    cv.ellipse(548, 632, 122, 26, (232, 238, 242))                 # plate
    cv.ellipse(548, 626, 104, 20, (198, 214, 222))
    cv.rrect(462, 516, 634, 628, 18, (246, 178, 196))              # cake body
    cv.ellipse(548, 518, 86, 26, (252, 206, 220))                 # frosting top
    for dx in (486, 530, 576, 614):                                # drips
        cv.rrect(dx, 528, dx + 18, 566 + (dx % 3) * 8, 9, (252, 206, 220))
    cv.rect(462, 584, 634, 600, (252, 226, 232))                    # cream layer
    # the missing slice: dark wedge + crumb trail
    cv.poly([(548, 518), (634, 556), (634, 628), (560, 628)], (250, 226, 196))
    cv.poly([(548, 518), (634, 556), (622, 570), (554, 538)], (246, 178, 196))
    cv.line(566, 584, 632, 592, 10, (252, 240, 244))
    cv.line(548, 518, 560, 628, 7, (214, 140, 164))
    for cx, cy, cr in [(640, 636, 7), (664, 644, 5), (618, 646, 5), (688, 638, 4)]:
        cv.ellipse(cx, cy, cr, cr * 0.7, (238, 196, 150))
    cv.ellipse(512, 486, 17, 17, (216, 44, 70))                    # cherry
    cv.line(512, 472, 530, 452, 5, (70, 120, 70))
    cv.ellipse(506, 480, 5, 5, (255, 190, 200))
    eyes(cv, 520, 556, 22, 15, 8, -2)                              # guilty side-eye at milk
    cv.line(492, 532, 514, 540, 7, (90, 50, 66))                   # worried brows
    cv.line(548, 540, 526, 532, 7, (90, 50, 66))
    cv.ellipse(520, 596, 12, 9, (120, 60, 76))                     # small guilty mouth
    for cx, cy in [(486, 592), (500, 602), (556, 600)]:            # crumbs on its face
        cv.ellipse(cx, cy, 5, 4, (238, 196, 150))
    cv.ellipse(452, 528, 10, 16, (150, 210, 245))                  # sweat drop
    cv.poly([(452, 502), (442, 526), (462, 526)], (150, 210, 245))

    # --- milk carton, night guard ----------------------------------------------
    cv.ellipse(782, 652, 92, 20, (16, 36, 52), 0.4)
    cv.poly([(716, 640), (716, 392), (782, 330), (848, 392), (848, 640)], (250, 250, 246))
    cv.poly([(716, 392), (782, 330), (848, 392)], (84, 140, 214))  # gable roof
    cv.poly([(782, 330), (848, 392), (782, 392)], (62, 112, 186))
    cv.rect(716, 560, 848, 640, (84, 140, 214))                    # blue band
    text(cv, "MILK", 724, 584, 5, (255, 255, 255))
    eyes(cv, 782, 452, 24, 16, -8, 4)                              # staring at the cake
    cv.line(744, 424, 774, 436, 9, (40, 52, 84))                   # stern brows
    cv.line(820, 424, 790, 436, 9, (40, 52, 84))
    cv.line(762, 508, 802, 508, 8, (40, 52, 84))                   # flat guard mouth
    cv.ellipse(822, 528, 15, 15, (246, 196, 76))                   # guard badge
    cv.ellipse(822, 528, 7, 7, (214, 158, 40))
    # arm + flashlight aimed at the cake
    cv.line(724, 520, 686, 486, 20, (250, 250, 246))
    cv.poly([(660, 448), (706, 470), (694, 502), (648, 480)], (52, 60, 82))
    cv.ellipse(656, 464, 15, 19, (255, 244, 190))
    # other arm raised: halt!
    cv.line(842, 520, 884, 448, 20, (250, 250, 246))
    cv.ellipse(888, 440, 17, 21, (250, 250, 246))
    for fx in (-12, -4, 4, 12):
        cv.line(888 + fx, 428, 888 + fx, 402, 8, (250, 250, 246))

    # --- bottom shelf: cheese asleep, bottles on watch --------------------------
    cv.poly([(268, 886), (268, 796), (430, 886)], (246, 196, 76))  # cheese wedge
    cv.poly([(268, 796), (430, 886), (268, 886)], (250, 212, 104))
    for hx, hy, hr in [(316, 856, 17), (366, 868, 12), (300, 824, 10)]:
        cv.ellipse(hx, hy, hr, hr * 0.8, (222, 166, 52))
    cv.line(330, 838, 348, 844, 6, (90, 66, 30))
    cv.line(372, 844, 390, 838, 6, (90, 66, 30))
    text(cv, "Z", 420, 752, 6, (210, 228, 245), 0.8)
    for bx, bc in [(560, (120, 190, 140)), (640, (230, 140, 90)), (720, (150, 170, 230))]:
        cv.rrect(bx, 760, bx + 56, 886, 14, bc)
        cv.rect(bx + 16, 724, bx + 40, 764, bc)
        cv.rrect(bx + 13, 712, bx + 43, 728, 5, (240, 240, 236))
        cv.rect(bx + 8, 800, bx + 48, 848, (250, 248, 240), 0.85)
        eyes(cv, bx + 28, 822, 11, 8, -3, -2)

    # cold mist along the floor
    for mx, my, mr in [(300, 920, 130), (540, 934, 160), (760, 920, 130)]:
        cv.ellipse(mx, my, mr, 26, (200, 228, 240), 0.13)
    return cv


def encode_png(cv):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def main(argv):
    dest = Path(argv[1]) if len(argv) > 1 else Path("/output/entry.png")
    data = encode_png(paint())
    # gate self-check before writing anything
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    assert len(data) <= 1_048_576, f"over 1 MiB: {len(data)}"
    assert W <= 1024 and H <= 1024
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    print(f"wrote {dest} ({W}x{H}, {len(data)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
