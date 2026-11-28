#!/usr/bin/env python3
"""News image for Saturday 28 November 2026.

A newspaper front page drawn from scratch with the Python standard
library only (no network, no third-party packages). The program renders
the page into an RGB buffer and encodes a deterministic 1024x1024 PNG
to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).

Stories are the real events of 28 November 2026, taken from Reuters,
AP and AFP reporting of that day; the sources are named in the footer.
"""

import hashlib
import math
import os
import struct
import sys
import zlib

W, H = 1024, 1024

PAPER = (247, 243, 234)
INK = (28, 28, 28)
RED = (178, 34, 34)
BLUE = (30, 58, 95)
GREY = (110, 105, 95)
CARD = (255, 255, 255)
BORDER = (198, 190, 176)
GOLD = (176, 141, 60)
GREEN = (46, 110, 70)

# ---------------------------------------------------------------- font: 5x7
# Each glyph is 7 rows of 5 cells; '#' is ink, '.' is empty.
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
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11110", "01000", "01000", "01000", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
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
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def wrap_text(s, max_w, scale):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines = []
    for raw in s.split("\n"):
        words = raw.split(" ")
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(color)

    def fill_rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.buf[i:i + len(row)] = row

    def hline(self, x, y, w, color):
        self.fill_rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.fill_rect(x, y, 1, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx, dy = x1 - x0, y1 - y0
        steps = max(abs(dx), abs(dy), 1)
        for i in range(steps + 1):
            self.set(x0 + round(dx * i / steps), y0 + round(dy * i / steps), color)

    def circle(self, cx, cy, r, color, filled=False):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            if filled:
                self.hline(cx - dx, cy + dy, 2 * dx + 1, color)
            else:
                self.set(cx - dx, cy + dy, color)
                self.set(cx + dx, cy + dy, color)
        if not filled:
            for dx in range(-r, r + 1):
                dy = int(math.sqrt(max(0, r * r - dx * dx)))
                self.set(cx + dx, cy - dy, color)
                self.set(cx + dx, cy + dy, color)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT['?'])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, color)
            cx += 6 * scale
        return cx

    def text_centered(self, cx, y, s, scale, color):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, color)

    def para(self, x, y, s, scale, color, max_w, leading=None):
        if leading is None:
            leading = 7 * scale + 4
        for line in wrap_text(s, max_w, scale):
            self.text(x, y, line, scale, color)
            y += leading
        return y


# ---------------------------------------------------------------- PNG
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


def encode_png(canvas):
    raw = bytearray()
    row_len = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.buf[y * row_len:(y + 1) * row_len]
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def validate_png(data):
    """Self-check: magic, chunk CRCs, IHDR size, IEND last. Raises on failure."""
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "bad PNG magic"
    pos, seen_iend, dims = 8, False, None
    while pos < len(data):
        assert pos + 8 <= len(data), "truncated chunk header"
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        typ = data[pos + 4:pos + 8]
        assert pos + 12 + length <= len(data), "truncated chunk %r" % typ
        body = data[pos + 8:pos + 8 + length]
        crc = struct.unpack(">I", data[pos + 8 + length:pos + 12 + length])[0]
        assert zlib.crc32(typ + body) & 0xFFFFFFFF == crc, "CRC fail %r" % typ
        if typ == b"IHDR":
            dims = struct.unpack(">II", body[:8])
        if typ == b"IEND":
            seen_iend = True
            assert pos + 12 + length == len(data), "trailing bytes after IEND"
        pos += 12 + length
    assert seen_iend, "missing IEND"
    assert dims == (W, H), "wrong dimensions %r" % (dims,)
    return dims


# ---------------------------------------------------------------- artwork
def draw_globe(c, x, y, r):
    """Simple line globe: circle, meridians, and three land blobs."""
    c.circle(x, y, r, BLUE)
    c.circle(x, y, r - 2, BLUE)
    for k in (-2, -1, 0, 1, 2):
        off = k * r // 3
        half = int(math.sqrt(max(0, r * r - off * off)))
        c.hline(x - half, y + off, 2 * half + 1, BLUE)
    for k in (-1, 0, 1):
        off = k * r // 2
        half = int(math.sqrt(max(0, r * r - off * off)))
        c.vline(x + off, y - half, 2 * half + 1, BLUE)
    for bx, by, br in ((x - r // 3, y - r // 3, r // 5),
                       (x + r // 4, y + r // 6, r // 4),
                       (x - r // 6, y + r // 2, r // 6)):
        c.circle(bx, by, br, GREEN, filled=True)


def draw_page():
    c = Canvas(W, H, PAPER)
    M = 36
    CW = W - 2 * M

    # ---- masthead: ends y=122
    c.text_centered(W // 2, 24, "THE WORLD", 8, INK)
    c.text_centered(W // 2, 88, "SATURDAY, 28 NOVEMBER 2026", 3, RED)
    c.hline(M, 118, CW, INK)
    c.hline(M, 122, CW, INK)

    # ---- lead story: y 134..322
    ly = 134
    c.text(M, ly, "AFGHANISTAN AND MYANMAR", 2, RED)
    ly += 22
    ly = c.para(M, ly, "SCHOOLS HIT IN AFGHANISTAN AND MYANMAR", 4, INK, 700)
    ly += 8
    lead = ("An explosion beside a middle school in Asadabad, Afghanistan, "
            "killed seven students and injured nearly 100 people on Saturday. "
            "Hours later, a Myanmar airstrike hit a school in Magway Region, "
            "killing at least 30 people, among them an infant and "
            "schoolchildren, the opposition said.")
    ly = c.para(M, ly, lead, 2, INK, 700)
    assert ly <= 320, "lead overflows: ends %d" % ly
    draw_globe(c, 880, 215, 72)
    c.text(806, 300, "TWO SCHOOLS,", 2, BLUE)
    c.text(806, 316, "ONE DAY", 2, BLUE)
    c.hline(M, 330, CW, INK)

    # ---- six story cards, 2 columns x 3 rows: y 342..858
    cards = [
        ("UKRAINE", "RECORD DRONE NIGHT OVER RUSSIA",
         "Russia said it downed 1,246 Ukrainian drones overnight, a record "
         "claim. Kyiv offered a Black Sea ceasefire."),
        ("TAIWAN", "TAIWAN VOTES AS CHINA SENDS JETS",
         "Taiwan voted in local elections and a nuclear-power referendum, as "
         "China sent 33 warplanes and eight warships around the island."),
        ("AUSTRALIA", "VICTORIA TURNS AFTER 12 YEARS",
         "Labor lost Victoria after 12 years in power. Liberal leader Jess "
         "Wilson is set to become the state's first popularly elected woman "
         "premier."),
        ("GAZA", "ISRAEL ADMITS STRIKE THAT KILLED MSF STAFF",
         "The Israeli army confirmed its Gaza City strike killed two Doctors "
         "Without Borders staff outside a clinic late on Friday."),
        ("KENYA", "CULT LEADER GUILTY OVER 123 DEATHS",
         "A Mombasa court found doomsday preacher Paul Mackenzie guilty of "
         "the manslaughter of 123 followers he told to fast to death."),
        ("SPAIN", "SPAIN VOTES AS 14 DIE AT SEA",
         "Spain votes on Sunday in a snap election, with the conservatives "
         "ahead. Fourteen died on a migrant boat off the Canary Islands."),
    ]
    cw = (CW - 20) // 2
    ch = 168
    gy = 342
    for i, (kicker, head, body) in enumerate(cards):
        col, row = i % 2, i // 2
        x = M + col * (cw + 20)
        y = gy + row * (ch + 10)
        assert len(wrap_text(head, cw - 28, 3)) <= 2, "headline too long: %s" % head
        assert len(wrap_text(body, cw - 28, 2)) <= 4, "body too long: %s" % body
        c.fill_rect(x, y, cw, ch, CARD)
        c.fill_rect(x, y, cw, 4, RED if row == 0 else BLUE if row == 1 else GOLD)
        c.hline(x, y + ch - 1, cw, BORDER)
        c.vline(x, y, ch, BORDER)
        c.vline(x + cw - 1, y, ch, BORDER)
        c.text(x + 14, y + 14, kicker, 2, RED)
        yy = c.para(x + 14, y + 36, head, 3, INK, cw - 28)
        c.para(x + 14, yy + 4, body, 2, INK, cw - 28)

    # ---- also on the day: y 868..998
    sy = 868
    c.text(M, sy, "ALSO ON THE DAY", 2, RED)
    c.hline(M, sy + 20, CW, BORDER)
    strip = [
        ("GERMANY", "Bundestag passes a record EUR 556 billion budget for 2027."),
        ("ISRAEL", "Netanyahu offers to go second in a unity deal with Eisenkot."),
        ("MOTOR RACING", "George Russell takes Qatar Grand Prix pole for Mercedes."),
        ("FOOTBALL", "Brentford rout Manchester United 4-0 at Old Trafford."),
        ("PERU", "Army helicopter crash kills eight in the remote VRAEM valley."),
        ("HEALTH", "Uganda starts Africa's first mRNA Ebola vaccine trial."),
    ]
    colw = (CW - 20) // 2
    for i, (tag, item) in enumerate(strip):
        col, row = i % 2, i // 2
        x = M + col * (colw + 20)
        y = sy + 30 + row * 34
        assert len(wrap_text(tag + " - " + item, colw - 16, 2)) <= 2, \
            "strip item too long: %s" % item
        c.fill_rect(x, y + 2, 8, 8, RED)
        c.para(x + 16, y, tag + " - " + item, 2, INK, colw - 16, leading=16)

    # ---- footer
    c.text_centered(W // 2, 1004,
                    "Sources: Reuters, AP, AFP. Events of 28 November 2026.",
                    2, GREY)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    data = encode_png(draw_page())
    validate_png(data)
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes, %dx%d, sha256 %s)"
          % (path, len(data), W, H, hashlib.sha256(data).hexdigest()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
