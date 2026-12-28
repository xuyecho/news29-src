#!/usr/bin/env python3
"""news-image-20261129: poster "THE WORLD IN ONE DAY" -- 29 November 2026.

Stdlib only. Draws a 1024x1024 dark poster with a 2x3 grid of the day's six
biggest stories and writes it to $MAKEFUN_OUTPUT_DIR/entry.png.
Deterministic: no time, no randomness, no network.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---- palette ---------------------------------------------------------------
BG = (13, 20, 32)        # near-black navy
PANEL = (22, 32, 46)     # card navy
BORDER = (44, 62, 85)    # card edge
AMBER = (242, 167, 27)   # masthead / accent
ORANGE = (240, 120, 40)
RED = (229, 72, 77)
WHITE = (245, 247, 250)
BODY = (208, 218, 230)
MUTED = (136, 151, 171)
TEAL = (64, 190, 170)

# ---- 5x7 bitmap font (own hand-written glyphs) -----------------------------
# Each glyph: 7 rows of 5 cells, '#' = on.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '\u2022': ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),  # bullet
}


def char_width(scale):
    return 5 * scale + scale  # glyph + 1 unit spacing


def text_width(s, scale):
    if not s:
        return 0
    return len(s) * char_width(scale) - scale


def wrap_text(s, max_chars):
    """Greedy word wrap; returns list of lines, each <= max_chars."""
    words = s.split(' ')
    lines = []
    cur = ''
    for w in words:
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= max_chars:
            cur += ' ' + w
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        r, g, b = bg
        for i in range(0, len(self.buf), 3):
            self.buf[i] = r
            self.buf[i + 1] = g
            self.buf[i + 2] = b

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.px(xx, yy, c)

    def rect_outline(self, x, y, w, h, c, t=1):
        for k in range(t):
            for xx in range(x, x + w):
                self.px(xx, y + k, c)
                self.px(xx, y + h - 1 - k, c)
            for yy in range(y, y + h):
                self.px(x + k, yy, c)
                self.px(x + w - 1 - k, yy, c)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        """Bresenham line with square thickness."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        half = t // 2
        while True:
            for a in range(-half, half + 1):
                for b in range(-half, half + 1):
                    self.px(x + a, y + b, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def polyline(self, pts, c, t=1):
        for a, b in zip(pts, pts[1:]):
            self.line(a[0], a[1], b[0], b[1], c, t)

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d2 <= r * r:
                        self.px(xx, yy, c)
                else:
                    if abs(d2 - r * r) <= r:
                        self.px(xx, yy, c)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        """Filled triangle via barycentric scan."""
        minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
        miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if d == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / d
                b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / d
                cc = 1 - a - b
                if a >= 0 and b >= 0 and cc >= 0:
                    self.px(xx, yy, c)

    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[' '])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += char_width(scale)
        return cx

    def text_centered(self, y, s, scale, c):
        x = (self.w - text_width(s, scale)) // 2
        self.text(x, y, s, scale, c)


# ---- procedural icons (drawn in a square region, centre cx,cy, size s) ------
def icon_ballot(cv, cx, cy, s):
    # ballot box: body + lid + slot + paper slip with check
    bw, bh = int(s * 0.52), int(s * 0.46)
    bx, by = cx - bw // 2, cy - bh // 2 + int(s * 0.16)
    cv.rect_outline(bx, by, bw, bh, AMBER, 3)
    cv.hline(bx, by, bw, AMBER, 3)
    # paper slip rising from the slot, bottom tucked into the box
    pw, ph = int(s * 0.34), int(s * 0.42)
    px, py = cx - pw // 2, by - ph + 14
    cv.rect(px, py, pw, ph, WHITE)
    cv.line(px + 6, py + ph - 12, px + pw // 2 - 2, py + ph - 4, AMBER, 4)
    cv.line(px + pw // 2 - 2, py + ph - 4, px + pw - 7, py + 8, AMBER, 4)
    # slot: dark gap in the lid on both sides of the slip
    cv.hline(bx + 4, by + 1, px - bx - 4, BG, 3)
    cv.hline(px + pw, by + 1, bx + bw - px - pw - 4, BG, 3)


def icon_burst(cv, cx, cy, s):
    # explosion starburst: 8 spikes + hot core
    import math
    r1 = int(s * 0.48)
    r2 = int(s * 0.20)
    for k in range(8):
        a = math.pi * k / 4.0
        a2 = a + math.pi / 8.0
        x1 = cx + int(r1 * math.cos(a))
        y1 = cy + int(r1 * math.sin(a))
        x2 = cx + int(r2 * math.cos(a2))
        y2 = cy + int(r2 * math.sin(a2))
        x3 = cx + int(r2 * math.cos(a - math.pi / 8.0))
        y3 = cy + int(r2 * math.sin(a - math.pi / 8.0))
        cv.triangle(x1, y1, x2, y2, x3, y3, ORANGE if k % 2 else RED)
    cv.circle(cx, cy, int(s * 0.16), AMBER)
    cv.circle(cx, cy, int(s * 0.08), WHITE)


def icon_drone(cv, cx, cy, s):
    # quadcopter: 4 arms, 4 rotors, body
    arm = int(s * 0.34)
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        rx, ry = cx + dx * arm, cy + dy * arm
        cv.line(cx, cy, rx, ry, AMBER, 4)
        cv.circle(rx, ry, int(s * 0.13), AMBER)
        cv.circle(rx, ry, int(s * 0.06), BG)
    bw, bh = int(s * 0.34), int(s * 0.20)
    cv.rect(cx - bw // 2, cy - bh // 2, bw, bh, WHITE)
    cv.circle(cx, cy, int(s * 0.05), RED)


def icon_quake(cv, cx, cy, s):
    # seismic zigzag (bigger swing) + jagged cracked ground below it
    pts = []
    x = cx - int(s * 0.44)
    y = cy - int(s * 0.14)
    step = int(s * 0.11)
    amps = (0, -28, 32, -18, 42, -36, 22, -10, 0)
    for a in amps:
        pts.append((x, y + a))
        x += step
    cv.polyline(pts, AMBER, 4)
    gy = cy + int(s * 0.30)
    crack = [(cx - int(s * 0.44), gy), (cx - int(s * 0.30), gy + 8),
             (cx - int(s * 0.16), gy - 6), (cx - int(s * 0.02), gy + 10),
             (cx + int(s * 0.12), gy - 4), (cx + int(s * 0.26), gy + 8),
             (cx + int(s * 0.44), gy)]
    cv.polyline(crack, TEAL, 3)


def icon_school(cv, cx, cy, s):
    # school building + small blast above the roof
    bw, bh = int(s * 0.58), int(s * 0.34)
    bx, by = cx - bw // 2, cy + int(s * 0.16)
    cv.triangle(bx - 6, by, cx, by - int(s * 0.22), bx + bw + 6, by, AMBER)
    cv.rect(bx, by, bw, bh, WHITE)
    dw = int(bw * 0.20)
    cv.rect(cx - dw // 2, by + bh - int(bh * 0.45), dw, int(bh * 0.45), BG)
    ww = int(bw * 0.18)
    for wx in (bx + int(bw * 0.12), bx + bw - int(bw * 0.12) - ww):
        cv.rect(wx, by + int(bh * 0.18), ww, int(bh * 0.28), BG)
    # blast above the roof peak: hot core + radiating rays
    bx2, by2 = cx + int(s * 0.30), by - int(s * 0.30)
    cv.circle(bx2, by2, int(s * 0.13), ORANGE)
    cv.circle(bx2, by2, int(s * 0.06), RED)
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        cv.line(bx2 + dx * int(s * 0.13), by2 + dy * int(s * 0.13),
                bx2 + dx * int(s * 0.22), by2 + dy * int(s * 0.22), ORANGE, 3)


def icon_check_slip(cv, cx, cy, s):
    # ballot slip with a big check + seal circle
    pw, ph = int(s * 0.44), int(s * 0.62)
    px, py = cx - pw // 2 - int(s * 0.06), cy - ph // 2
    cv.rect_outline(px, py, pw, ph, WHITE, 3)
    cv.hline(px + 8, py + 14, pw - 16, MUTED, 2)
    cv.hline(px + 8, py + 24, pw - 16, MUTED, 2)
    cv.line(px + 8, py + ph - 22, px + pw // 2 - 4, py + ph - 10, AMBER, 5)
    cv.line(px + pw // 2 - 4, py + ph - 10, px + pw - 8, py + 12, AMBER, 5)
    # seal with "6"
    sx, sy = cx + int(s * 0.28), cy + int(s * 0.24)
    cv.circle(sx, sy, int(s * 0.16), AMBER)
    cv.text(sx - 9, sy - 11, "6", 3, BG)


# ---- the six stories --------------------------------------------------------
# (tag, headline, body, source, icon)
STORIES = [
    ("EUROPE \u2022 ELECTION", "SPAIN VOTES TODAY",
     "38.6M VOTERS DECIDE; PP LEADS POLLS, VOX MAY JOIN GOVT",
     "REUTERS", icon_ballot),
    ("ASIA \u2022 MYANMAR", "WEDDING HIT BY AIRSTRIKE",
     "21 KILLED IN MOE BYE, 5 CHILDREN; ABOUT 60 DEAD IN 3 DAYS",
     "AFP / BBC", icon_burst),
    ("WAR \u2022 DRONES", "460 DRONES AT MOSCOW",
     "RUSSIA CLAIMS 1,246 DOWNED; STRIKE ON NIZHYN KILLS 7",
     "KYIV INDEPENDENT", icon_drone),
    ("USA \u2022 DISASTER", "LA SHAKEN BY 5.0 QUAKE",
     "BIGGEST SINCE 2014; 40+ AFTERSHOCKS, NO MAJOR DAMAGE",
     "USGS / CNN", icon_quake),
    ("ASIA \u2022 AFGHANISTAN", "BLAST AT AFGHAN SCHOOL",
     "10 KILLED, 110 HURT NEAR SCHOOL IN KUNAR",
     "ANI", icon_school),
    ("ASIA \u2022 TAIWAN", "TAIWAN'S LOCAL ELECTIONS",
     "DPP GAINS 6 CITY SEATS; KMT KEEPS TAIPEI",
     "ANI", icon_check_slip),
]


def draw_card(cv, x, y, w, h, story):
    tag, headline, body, source, icon_fn = story
    cv.rect(x, y, w, h, PANEL)
    cv.rect_outline(x, y, w, h, BORDER, 2)
    cv.rect(x, y, w, 4, AMBER)  # amber top edge
    # icon, left column (vertically centred)
    icon_fn(cv, x + 82, y + h // 2 + 2, 132)
    # text, right column (block vertically centred with the icon)
    tx = x + 168
    tw = w - 168 - 16
    max_head = tw // char_width(2)
    hl = wrap_text(headline, max_head)
    max_body = tw // char_width(1)
    bl = wrap_text(body, max_body)[:3]
    block_h = 7 + 15 + len(hl) * 17 + 10 + len(bl) * 11
    ty = y + (h - block_h) // 2
    cv.text(tx, ty, tag, 1, AMBER)
    hy = ty + 22
    for ln in hl:
        cv.text(tx, hy, ln, 2, WHITE)
        hy += 17
    by = hy + 10
    for ln in bl:
        cv.text(tx, by, ln, 1, BODY)
        by += 11
    cv.text(tx, y + h - 26, "SOURCE: " + source, 1, MUTED)


def draw_poster(cv):
    cv.rect(0, 0, W, H, BG)
    # masthead
    cv.text(24, 30, "SUNDAY EDITION \u2022 SIX STORIES FROM AROUND THE WORLD", 1, AMBER)
    cv.text(24, 52, "29 NOVEMBER 2026", 7, WHITE)
    cv.text(24, 116, "THE WORLD IN ONE DAY", 3, AMBER)
    cv.hline(24, 168, 976, AMBER, 3)
    # grid 2 x 3 (cards 238 tall, 14 gap; footer clears the last row)
    cw, ch, gx, gy = 476, 238, 24, 14
    for i, story in enumerate(STORIES):
        col, row = i % 2, i // 2
        draw_card(cv, 24 + col * (cw + gx), 188 + row * (ch + gy),
                  cw, ch, story)
    # footer
    cv.text_centered(958, "SOURCES: REUTERS \u2022 AFP \u2022 BBC \u2022 USGS \u2022 ANI", 1, MUTED)


def png_bytes(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        start = y * cv.w * 3
        raw += cv.buf[start:start + cv.w * 3]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    cv = Canvas(W, H, BG)
    draw_poster(cv)
    data = png_bytes(cv)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
