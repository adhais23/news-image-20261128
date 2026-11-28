#!/usr/bin/env python3
"""Draw THE WORLD IN ONE DAY - Saturday 28 November 2026.

A deterministic newspaper front page, 1024x1024 PNG, Python standard
library only (no Pillow, no fonts on disk, no network, no clock). Every
pixel is drawn from the fixed story list below, so two runs of this file
produce byte-identical output. Run: python3 make-image.py entry.png
"""

import struct
import sys
import zlib

W, H = 1024, 1024
PAPER = (247, 242, 231)
INK = (17, 17, 17)
RED = (163, 22, 33)
BLUE = (29, 53, 87)
GREY = (96, 92, 84)
LIGHT = (233, 226, 210)
GOLD = (176, 141, 58)
WHITE = (255, 255, 255)

# --- canvas: one RGB bytearray, row-major ---------------------------------
px = bytearray([0]) * (W * H * 3)


def fill(color):
    px[0::3] = bytes([color[0]]) * (W * H)
    px[1::3] = bytes([color[1]]) * (W * H)
    px[2::3] = bytes([color[2]]) * (W * H)


def set_pixel(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = color


def rect(x, y, w, h, color):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            px[i], px[i + 1], px[i + 2] = color


def hline(x, y, w, color, thick=1):
    rect(x, y, w, thick, color)


def vline(x, y, h, color, thick=1):
    rect(x, y, thick, h, color)


def circle(cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                set_pixel(xx, yy, color)


# --- 5x7 bitmap font (each glyph: 7 rows of 5 bits) ------------------------
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def draw_text(x, y, text, scale, color):
    cx = x
    for ch in text:
        glyph = FONT.get(ch.upper(), FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    rect(cx + col * scale, y + row * scale, scale, scale, color)
        cx += 6 * scale
    return cx


def draw_text_centered(cx, y, text, scale, color):
    draw_text(cx - text_width(text, scale) // 2, y, text, scale, color)


def wrap(text, scale, max_w):
    words, lines, cur = text.split(" "), [], ""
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


def draw_wrapped(x, y, text, scale, max_w, color, leading=None):
    lh = leading if leading is not None else 7 * scale + 2
    for line in wrap(text, scale, max_w):
        draw_text(x, y, line, scale, color)
        y += lh
    return y

# --- PNG writer (stdlib: struct + zlib, no timestamps anywhere) ------------
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def write_png(path):
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
    data += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    data += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(data)
    return len(data)


# --- layout helpers ---------------------------------------------------------
def kicker_bar(x, y, text, color=RED):
    draw_text(x, y, text, 2, color)
    hline(x, y + 16, text_width(text, 2), color, 2)


def card(x, y, w, h, kicker, headline, body, accent=RED):
    rect(x, y, w, h, WHITE)
    rect(x, y, w, 4, accent)
    hline(x + 16, y + h - 1, w - 32, LIGHT, 1)
    kicker_bar(x + 16, y + 16, kicker, accent)
    yy = draw_wrapped(x + 16, y + 42, headline, 2, w - 32, INK)
    draw_wrapped(x + 16, yy + 6, body, 2, w - 32, INK)


# --- the day's news: events reported on Saturday 28 November 2026 -----------
# Sources cross-checked against AP / Reuters reporting of the day.
LEAD_HEADLINE = "BLAST BESIDE A SCHOOL KILLS STUDENTS IN KUNAR"
LEAD_BODY = (
    "An explosion at a depot storing mining explosives beside a middle "
    "school in Asadabad killed at least seven students and wounded about "
    "100 people on Saturday morning. Officials blamed negligence at the "
    "depot, and warned the toll may rise."
)
NUMBERS = [
    ("1,246", "drones Russia said it downed"),
    ("33", "warplanes around Taiwan"),
    ("556", "EUR bn, record budget"),
    ("123", "deaths, Mackenzie verdict"),
]
STORIES = [
    ("UKRAINE WAR", "RUSSIA CLAIMS RECORD DRONE SHOOT-DOWN",
     "Moscow said its air defences shot down 1,246 Ukrainian drones "
     "overnight, including more than 400 headed for the capital - a "
     "record claim that could not be independently verified. Kyiv said "
     "nine civilians were killed, and proposed a Black Sea ceasefire "
     "for food exports.", RED),
    ("TAIWAN", "TAIWAN VOTES AS CHINA CIRCLES THE ISLAND",
     "Voters cast ballots in local elections across 22 cities and "
     "counties, plus a referendum on reversing the nuclear-free energy "
     "policy, as China sent 33 warplanes and eight warships around the "
     "island. The opposition Kuomintang held Taipei and New Taipei.", BLUE),
    ("AUSTRALIA", "VICTORIA TURNS AFTER 12 YEARS OF LABOR",
     "Australia's conservatives won a landslide in Victoria's state "
     "election, ending 12 years of Labor government. Liberal leader "
     "Jess Wilson is set to become premier.", RED),
    ("GAZA", "STRIKE KILLS TWO AID WORKERS IN GAZA CITY",
     "An Israeli strike killed two staff of the medical charity "
     "Medecins Sans Frontieres outside a clinic in Gaza City late on "
     "Friday, the charity said, bringing its staff killed in Gaza "
     "to 17.", BLUE),
]
GERMANY_HEADLINE = "RECORD BUDGET PASSES IN BERLIN"
GERMANY_BODY = (
    "The Bundestag passed a record EUR 556 billion budget for 2027 by "
    "317 votes to 260, with EUR 210.4 billion in new borrowing."
)
ALSO_TODAY = (
    "ALSO TODAY: Spain votes Sunday in a snap election - Kenya convicts "
    "cult leader Mackenzie - A Peruvian army helicopter crash kills eight "
    "- An airstrike on a Myanmar wedding kills about 20 - A tribunal "
    "rejects Argentina's bid to halt Falklands oil drilling."
)

# --- draw the front page ----------------------------------------------------
def draw():
    fill(PAPER)
    # top dateline bar
    draw_text(20, 14, "SATURDAY, 28 NOVEMBER 2026", 2, INK)
    right = "WORLD EDITION - NO. 332"
    draw_text(W - 20 - text_width(right, 2), 14, right, 2, GREY)
    hline(20, 36, W - 40, INK, 3)
    # masthead
    draw_text_centered(W // 2, 50, "THE WORLD IN ONE DAY", 7, INK)
    hline(20, 108, W - 40, RED, 3)
    draw_text_centered(
        W // 2, 118, "SIX STORIES THAT DEFINED THE DAY - FROM KUNAR TO TAIPEI",
        2, GREY)
    # lead story, full width
    lx, ly, lw, lh = 20, 140, W - 40, 258
    rect(lx, ly, lw, lh, WHITE)
    rect(lx, ly, lw, 4, RED)
    kicker_bar(lx + 16, ly + 16, "AFGHANISTAN - THE LEAD STORY", RED)
    yy = draw_wrapped(lx + 16, ly + 44, LEAD_HEADLINE, 3, 620, INK)
    hline(lx + 16, yy + 4, 620, RED, 2)
    draw_wrapped(lx + 16, yy + 14, LEAD_BODY, 2, 620, INK)
    # numbers panel on the right of the lead
    nx = lx + 652
    vline(nx, ly + 16, lh - 32, LIGHT, 2)
    nx += 18
    draw_text(nx, ly + 16, "BY THE NUMBERS", 2, BLUE)
    hline(nx, ly + 32, 300, BLUE, 2)
    ny = ly + 44
    for num, label in NUMBERS:
        draw_text(nx, ny, num, 3, RED)
        draw_wrapped(nx + 100, ny + 2, label, 2, 200, INK)
        ny += 52
    # two rows of two story cards
    positions = [(20, 412), (522, 412), (20, 654), (522, 654)]
    for (cx, cy), (kicker, headline, body, accent) in zip(positions, STORIES):
        card(cx, cy, 482, 228, kicker, headline, body, accent)
    # bottom strip: Germany + also today
    bx, by, bw, bh = 20, 896, W - 40, 116
    rect(bx, by, bw, bh, WHITE)
    rect(bx, by, bw, 4, GOLD)
    kicker_bar(bx + 16, by + 14, "GERMANY", GOLD)
    draw_text(bx + 130, by + 14, GERMANY_HEADLINE, 2, INK)
    draw_wrapped(bx + 16, by + 38, GERMANY_BODY, 2, bw - 32, INK)
    hline(bx + 16, by + 74, bw - 32, LIGHT, 1)
    draw_wrapped(bx + 16, by + 80, ALSO_TODAY, 1, bw - 32, GREY)
    draw_text(bx + 16, by + 102, "SOURCES: AP, REUTERS - ALL EVENTS REPORTED ON 28 NOVEMBER 2026",
              1, GREY)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    draw()
    n = write_png(out)
    print("wrote %s (%d bytes, %dx%d)" % (out, n, W, H))


if __name__ == "__main__":
    main()
