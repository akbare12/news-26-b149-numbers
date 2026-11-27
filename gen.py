#!/usr/bin/env python3
"""NEWS-26 b149 — layout V145 'Mosaic L' (fresh, differs from V1-V144).
Renders entry.png 1024x1024, <=1 MiB. stdlib + PIL only (build-time).
Run: python3 gen.py  ->  entry.png next to this file.
Asserts (lessons from 140+ builds): full text, no art/text overlap per line,
no panel overlap, all text inside parent box (margin >=2px), map pins on
drawn land (pixel check on the map layer), pin spacing >=12px, pin numbers
centred per-glyph inside the dot, timeline items <=28 chars, ALSO <=2 lines.
"""
import hashlib
import os
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FD = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def F(size, bold=False):
    return ImageFont.truetype(FB if bold else FD, size)


# ---------------- palette ----------------
PAPER = (247, 243, 232)
INK = (26, 26, 26)
MUTED = (90, 86, 76)
NAVY = (24, 42, 66)
NAVY2 = (31, 78, 121)
RED = (179, 39, 30)
RED_D = (140, 28, 22)
GOLD = (176, 124, 22)
GREEN = (46, 110, 68)
CARD_BG = (255, 255, 255)
CARD_BD = (205, 198, 182)
HERO1_BG = (255, 248, 230)
HERO2_BG = (232, 240, 248)
HERO3_BG = (236, 246, 236)
SEA = (220, 233, 242)
LAND = (107, 142, 90)
LAND_BD = (70, 100, 58)
PIN_C = (179, 39, 30)

# ---------------- content ----------------
MASTHEAD_TITLE = "THE WORLD IN ONE PAGE"
MASTHEAD_DATE = "THURSDAY 26 NOVEMBER 2026"
MASTHEAD_SUB = "50 STORIES  ·  10 REGIONS  ·  ALL NEWS FROM ONE DAY"

TIMELINE = [
    "08:30 Sat - parade rerun",
    "10:00 Thu - NYC wind alert",
    "OVERNIGHT - Kyiv mall hit",
    "MORNING - Hormuz mines",
    "MIDDAY - Europe rallies",
    "29 Nov - OPEC+ talks",
]

HEROES = [
    dict(
        kicker="NEW YORK  ·  THANKSGIVING  [C]",
        head="MACY'S 100TH PARADE POSTPONED",
        deck=("First weather delay ever: storm gusts hit 60 mph, NYC wind warning "
              "from 10:00 Thu. Rescheduled Sat 28 Nov, 08:30 ET. Philadelphia's "
              "parade also cancelled."),
        why=("WHY IT MATTERS: America's most-watched holiday ritual stops for "
             "weather for the first time in a century — a sign of how extreme "
             "this East Coast storm is."),
        badge="100TH  ·  60 MPH GUSTS",
        bg=HERO1_BG, accent=RED,
    ),
    dict(
        kicker="STRAIT OF HORMUZ  ·  IRAN  [CL]",
        head="IRGC CLAIMS 2 TANKERS HIT BY MINES",
        deck=("Tehran says a supertanker with 2M barrels was hit near Khasab. "
              "Unverified; UKMTO confirms a blast 50 nm west of Dubai."),
        why=("WHY IT MATTERS: The world's busiest oil chokepoint is now a "
             "shooting gallery — Brent jumps as traders price in a wider Iran war."),
        badge="2M BARRELS",
        bg=HERO2_BG, accent=NAVY2,
    ),
    dict(
        kicker="TRADE  ·  MARKETS  [C]",
        head="TRUMP TARIFFS: MARKETS REBOUND",
        deck=("Europe and Asia rally as levies on 14 partners — China at 20% — "
             "look softer than feared and will not stack on July tariffs."),
        why=("WHY IT MATTERS: The salvo lands softer than markets feared, "
             "buying time before January hearings and a Feb/Mar rollout."),
        badge="14 PARTNERS  ·  20% CHINA  ·  STOXX +1.6%",
        bg=HERO3_BG, accent=GREEN,
    ),
]

CARDS = [
    dict(region="GAZA  ·  MIDDLE EAST", tag="R",
         head="Hamas education official killed in Gaza strike",
         deck=("Khaled Abu Nada and his wife die in Deir al-Balah; 9 killed "
               "overnight, third straight night of strikes."),
         stat="9 KILLED"),
    dict(region="KYIV  ·  EUROPE", tag="C",
         head="Russian missiles hit Kyiv mall, 7 wounded",
         deck=("Missiles and 113 drones hit Kyiv; 18 hurt in Kryvyi Rih. "
               "Ukraine hits Savasleyka, 5 jets damaged."),
         stat="113 DRONES"),
    dict(region="BOGOR  ·  SE ASIA", tag="C",
         head="Bogor mine flood: 13 dead, 13 missing",
         deck=("Illegal gold mine floods 100 m underground after heavy rain; "
               "teams search for the missing."),
         stat="13 DEAD · 13 MISSING"),
    dict(region="JERUSALEM  ·  MIDDLE EAST", tag="R",
         head="Judge urges bribery charge on Netanyahu dropped",
         deck=("Court recommends prosecutors drop Case 4000, the only bribery "
               "count in the PM's trial."),
         stat="CASE 4000"),
    dict(region="N. KOREA  ·  E. ASIA", tag="C",
         head="Kim tours nuclear plant, urges tactical nukes",
         deck=("Kim Jong Un visits a nuclear-material plant and calls for "
               "wider tactical nuclear arms."),
         stat="TACTICAL NUKES"),
    dict(region="USA  ·  N. AMERICA", tag="C",
         head="FCC clears 1M SpaceX orbital data satellites",
         deck=("First US approval for data centres in orbit; Starmind fleet "
               "carries AI chips. Approved 25 Nov."),
         stat="1M SATELLITES"),
    dict(region="LONDON  ·  EUROPE", tag="C",
         head="UK net migration falls to 77,000",
         deck=("Lowest since 1997 outside the pandemic, ONS figures for the "
               "year to June 2026 show."),
         stat="77,000"),
    dict(region="MOSCOW  ·  EUROPE", tag="C",
         head="Russia approves record post-Soviet military budget",
         deck=("Parliament signs off the biggest defence budget since the "
               "Soviet era as the war grinds on."),
         stat="RECORD BUDGET"),
    dict(region="BANGKOK  ·  SE ASIA", tag="C",
         head="Bangkok oil depot blast injures 7",
         deck=("Explosion at a Bangkok oil depot triggers an evacuation alert; "
               "fire out in 30 minutes."),
         stat="7 HURT"),
    dict(region="BERLIN  ·  EUROPE", tag="C",
         head="Two held in Germany over synagogue plot",
         deck=("Iraqi suspects arrested in Cologne and Heidelberg over a "
               "planned synagogue attack."),
         stat="2 HELD"),
]

# 37 ALSO items, all 26 Nov, all verified (kanon + Reuters/BBC live 27 Nov).
# No hero badge numbers here (no 60 mph / $93.8 / 2M / 14 partners /
# 20% China / +1.6% STOXX), no 'Bangchak', no 186/161/720.
ALSO = [
    ("C", "Eisenkot seals first Israel coalition deal"),
    ("R", "Merz warns Russia's ambitions go beyond Ukraine"),
    ("R", "UK on alert over drone threat to airbases"),
    ("C", "Norse Atlantic suspends all flights, warns of bankruptcy"),
    ("C", "Poundland collapses into administration, 11,000 jobs at risk"),
    ("C", "Malaysia sues Google for $146m over harmful content"),
    ("C", "Kenya court halts US-backed Ebola facility"),
    ("R", "Belarus offers to fly Zelensky to Moscow; he refuses"),
    ("R", 'Kushner calls Putin a "grandmaster of politics"'),
    ("C", "Estonia decides to close border"),
    ("C", "Copernicus confirms longest stretch above 2°C warming"),
    ("R", "Nvidia halts AI server shipments to four countries"),
    ("C", "US Bitcoin funds hit record $4.94bn"),
    ("R", "Two Italians killed in Iranian drone attack in Kuwait"),
    ("C", "Guinea-Bissau delays elections to Nov 2028"),
    ("C", "Iraq closes two Kurdistan border crossings"),
    ("C", "Kenyan cult leader Mackenzie convicted on terror charges"),
    ("R", "Trump asks Putin to 'pull back' aggression in Europe"),
    ("C", "Thanksgiving storm knocks out power, disrupts East Coast flights"),
    ("R", "US chip curbs threaten Chinese AI model development"),
    ("C", "Australia sets working-holiday visa quotas from Mar 2027"),
    ("C", "Canary Islands migrant arrivals break single-day record"),
    ("R", "Global brands shift $254m orders from Bangladesh to India"),
    ("C", "NY court upholds Mamdani rent freeze"),
    ("R", "Musk pledges two SpaceX shares for every US child"),
    ("C", "Iraq PM cracks down on two powerful armed factions"),
    ("C", "DR Congo Ebola cases pass 12,000"),
    ("R", "Myanmar says it will not fully comply with ICJ orders"),
    ("C", "US urges citizens to leave Iran"),
    ("C", "UK signs £8bn Babcock deal to upgrade nuclear sub facilities"),
    ("C", "ECB names Hernandez de Cos to succeed Lagarde"),
    ("R", "Pakistan, Saudi Arabia, Turkey plan Islamabad defence talks"),
    ("C", "Saudi coalition intercepts two Houthi missiles toward Riyadh"),
    ("C", "Qatar and Egypt discuss strengthening Gaza ceasefire"),
    ("R", "Israel military says ready to attack Iran alone"),
    ("R", "S&P puts Nvidia rating on downgrade watch"),
    ("C", "Diesel tanker sinks off Ibiza, 1 dead"),
]

DATECHECK_L1 = ("NOT 26 NOV: COP31 failed 22 Nov · Shenzhou-24 launch "
                "25 Nov · Cairo tanker, 31 killed, 25 Nov")
DATECHECK_L2 = ("Cartagena hostages freed 25 Nov · Australia-Solomon pact "
                "25 Nov · UK energy +26% 25 Nov · Huawei convicted 24 Nov")

FOOTER = ("REGIONS: N. AMERICA · LATIN AMERICA · EUROPE · MIDDLE EAST · AFRICA "
          "· S. ASIA · E. ASIA · SE ASIA · OCEANIA · GLOBAL — SOURCES: REUTERS "
          "· AP · BBC · CNN · ONS · FCC · UKMTO")

# Map: 320x96 layer. Continents drawn as recognisable polygons (incl. Java).
MAP_W, MAP_H = 320, 96
LAND_POLYS = [
    # North America
    [(6, 14), (22, 6), (48, 8), (64, 12), (74, 20), (66, 28), (58, 36),
     (52, 44), (40, 50), (28, 44), (16, 36), (8, 26)],
    # Greenland
    [(76, 4), (88, 2), (92, 8), (82, 12)],
    # South America
    [(72, 52), (88, 48), (100, 54), (96, 68), (88, 86), (80, 78), (72, 62)],
    # Africa
    [(140, 42), (162, 36), (180, 40), (188, 52), (182, 68), (170, 84),
     (158, 80), (146, 60), (138, 50)],
    # Eurasia (with Middle-East bulge)
    [(140, 16), (160, 8), (195, 6), (230, 8), (262, 14), (282, 22),
     (276, 34), (260, 38), (248, 44), (236, 46), (224, 42), (208, 38),
     (190, 36), (172, 30), (156, 26), (144, 22)],
    # India
    [(222, 44), (232, 42), (236, 54), (226, 58)],
    # SE Asia
    [(244, 46), (256, 44), (260, 54), (250, 58)],
    # Sumatra
    [(248, 62), (258, 58), (262, 64), (252, 68)],
    # Java — MUST exist (Bogor pin sits on it)
    [(264, 66), (282, 64), (284, 68), (266, 70)],
    # Japan
    [(284, 22), (290, 20), (292, 28), (286, 30)],
    # Australia
    [(268, 72), (292, 68), (300, 78), (288, 88), (272, 84)],
    # UK
    [(138, 22), (143, 20), (145, 26), (140, 28)],
]
# pins: (card_no, x, y) on the 320x96 map layer
PINS = [
    (1, 226, 40),   # Gaza
    (2, 196, 26),   # Kyiv
    (3, 273, 67),   # Bogor (Java)
    (4, 240, 44),   # Jerusalem
    (5, 272, 26),   # N. Korea
    (6, 44, 38),    # USA
    (7, 141, 24),   # London
    (8, 210, 20),   # Moscow
    (9, 252, 50),   # Bangkok
    (10, 172, 26),  # Berlin
]
MAP_LEGEND_L1 = "1 GAZA · 2 KYIV · 3 BOGOR · 4 JERUSALEM · 5 N. KOREA"
MAP_LEGEND_L2 = "6 USA · 7 LONDON · 8 MOSCOW · 9 BANGKOK · 10 BERLIN"

# ---------------- registries & helpers ----------------
TEXTS = []   # (x0, y0, x1, y1, label, parent)
ART = []     # (x0, y0, x1, y1, label)
PANELS = []  # (x0, y0, x1, y1, label)
PARENTS = {}  # label -> (x0, y0, x1, y1)


def reg_panel(x0, y0, x1, y1, label):
    PANELS.append((x0, y0, x1, y1, label))
    PARENTS[label] = (x0, y0, x1, y1)


def reg_art(x0, y0, x1, y1, label):
    ART.append((x0, y0, x1, y1, label))


def reg_text(x0, y0, x1, y1, label, parent):
    TEXTS.append((x0, y0, x1, y1, label, parent))


def overlap(a, b):
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


def wrap(d, text, font, max_w):
    """Greedy wrap; returns list of lines, all words preserved."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(d, text, font, x, y, max_w, line_h, color, parent, label,
                 max_lines=None):
    """Draw wrapped text; register every line box; assert words preserved."""
    lines = wrap(d, text, font, max_w)
    if max_lines is not None:
        assert len(lines) <= max_lines, \
            f"{label}: {len(lines)} lines > {max_lines}: {text!r}"
    # completeness: joined lines must carry every word of the source
    assert " ".join(lines).split() == text.split(), \
        f"{label}: text lost in wrap: {text!r}"
    for i, ln in enumerate(lines):
        ly = y + i * line_h
        bb = d.textbbox((x, ly), ln, font=font, anchor="la")
        d.text((x, ly), ln, font=font, fill=color, anchor="la")
        reg_text(bb[0], bb[1], bb[2], bb[3], f"{label}[{i}]", parent)
    return y + len(lines) * line_h


def draw_single(d, text, font, x, y, color, parent, label, anchor="la"):
    bb = d.textbbox((x, y), text, font=font, anchor=anchor)
    d.text((x, y), text, font=font, fill=color, anchor=anchor)
    reg_text(bb[0], bb[1], bb[2], bb[3], label, parent)
    return bb


def chip(d, x, y, text, font, fg, bg, parent, label, pad_x=6, pad_y=3):
    w = int(d.textlength(text, font=font)) + 2 * pad_x
    h = font.size + 2 * pad_y
    d.rectangle([x, y, x + w, y + h], fill=bg)
    bb = d.textbbox((x + pad_x, y + pad_y), text, font=font, anchor="la")
    d.text((x + pad_x, y + pad_y), text, font=font, fill=fg, anchor="la")
    reg_text(bb[0], bb[1], bb[2], bb[3], label, parent)
    return x + w


# ---------------- map layer ----------------
def build_map_layer():
    layer = Image.new("RGBA", (MAP_W, MAP_H), SEA + (255,))
    ld = ImageDraw.Draw(layer)
    for poly in LAND_POLYS:
        ld.polygon(poly, fill=LAND + (255,), outline=LAND_BD + (255,))
    return layer


def check_pins(layer):
    """Every pin centre must sit on a drawn land pixel; pins >=12px apart;
    pin circles fully inside the layer with >=2px margin."""
    for (n, px, py) in PINS:
        assert 8 <= px <= MAP_W - 8 and 8 <= py <= MAP_H - 8, \
            f"pin {n} too close to map edge"
        assert layer.getpixel((px, py))[:3] == LAND, \
            f"pin {n} at ({px},{py}) is NOT on drawn land"
    for i, (n1, x1, y1) in enumerate(PINS):
        for (n2, x2, y2) in PINS[i + 1:]:
            dist = ((x1 - x2) ** 2 + (y1 - y2) ** 2) ** 0.5
            assert dist >= 12, f"pins {n1},{n2} only {dist:.1f}px apart"


def check_pin_numbers(d, origin):
    """Pin numbers centred per-glyph: every glyph ink box inside the dot."""
    font = F(7, bold=True)
    r = 6
    for (n, px, py) in PINS:
        cx, cy = origin[0] + px, origin[1] + py
        s = str(n)
        total = d.textlength(s, font=font)
        x = cx - total / 2
        for ch in s:
            bb = d.textbbox((x, cy - 4), ch, font=font, anchor="la")
            assert bb[0] >= cx - r + 1 and bb[2] <= cx + r - 1, \
                f"pin {n} glyph {ch!r} overflows dot horizontally"
            assert bb[1] >= cy - r + 1 and bb[3] <= cy + r - 1, \
                f"pin {n} glyph {ch!r} overflows dot vertically"
            x += d.textlength(ch, font=font)
        reg_text(int(cx - total / 2), cy - 4, int(cx + total / 2), cy + 4,
                 f"pinnum:{n}", "map")

# ---------------- render ----------------
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    reg_panel(2, 2, 1022, 62, "masthead")
    d.rectangle([2, 2, 1022, 62], fill=NAVY)
    draw_single(d, MASTHEAD_TITLE, F(28, True), 14, 8, (247, 243, 232),
                "masthead", "masthead:title")
    draw_single(d, MASTHEAD_DATE, F(20, True), 1010, 10, (232, 196, 106),
                "masthead", "masthead:date", anchor="ra")
    draw_single(d, MASTHEAD_SUB, F(11), 14, 42, (200, 205, 218),
                "masthead", "masthead:sub")
    draw_single(d, "THURSDAY EDITION", F(11, True), 1010, 42, (200, 205, 218),
                "masthead", "masthead:ed", anchor="ra")

    # ---- timeline strip ----
    reg_panel(2, 64, 1022, 88, "timeline")
    d.rectangle([2, 64, 1022, 88], fill=(232, 226, 210))
    for t in TIMELINE:
        assert len(t) <= 28, f"timeline item too long ({len(t)}): {t!r}"
    for i, t in enumerate(TIMELINE):
        x0 = 2 + i * 170
        d.ellipse([x0 + 10, 73, x0 + 18, 81], fill=RED)
        draw_single(d, t, F(9, True), x0 + 24, 72, INK, "timeline",
                    f"timeline:{i}")

    # ---- heroes (V145 Mosaic L: H1 wide top, H2/H3 split below) ----
    # H1
    reg_panel(2, 90, 640, 210, "hero1")
    h = HEROES[0]
    d.rectangle([2, 90, 640, 210], fill=h["bg"], outline=CARD_BD)
    d.rectangle([2, 90, 640, 96], fill=h["accent"])
    draw_single(d, h["kicker"], F(10, True), 14, 100, h["accent"],
                "hero1", "h1:kicker")
    draw_single(d, h["head"], F(24, True), 14, 112, INK, "hero1", "h1:head")
    draw_wrapped(d, h["deck"], F(11), 14, 140, 470, 13, INK, "hero1",
                 "h1:deck", max_lines=2)
    draw_wrapped(d, h["why"], F(10), 14, 168, 470, 11, MUTED, "hero1",
                 "h1:why", max_lines=2)
    chip(d, 14, 192, h["badge"], F(10, True), (255, 255, 255), h["accent"],
         "hero1", "h1:badge")
    # H1 art: parade balloon + skyline (right column, text stays x<=484)
    d.ellipse([516, 100, 596, 168], fill=(214, 92, 84), outline=RED_D)
    d.ellipse([536, 118, 576, 150], fill=(232, 196, 106))
    d.rectangle([544, 168, 568, 182], fill=(120, 84, 52))
    d.rectangle([508, 176, 628, 204], fill=(90, 96, 110))
    d.rectangle([520, 186, 540, 204], fill=(247, 243, 232))
    d.rectangle([560, 182, 584, 204], fill=(247, 243, 232))
    d.rectangle([600, 188, 618, 204], fill=(247, 243, 232))
    reg_art(516, 100, 596, 182, "h1:balloon")
    reg_art(508, 176, 628, 204, "h1:skyline")

    # H2 / H3
    for idx, (x0, x1) in enumerate([(2, 510), (514, 1022)]):
        h = HEROES[idx + 1]
        key = f"hero{idx + 2}"
        reg_panel(x0, 214, x1, 322, key)
        d.rectangle([x0, 214, x1, 322], fill=h["bg"], outline=CARD_BD)
        d.rectangle([x0, 214, x1, 220], fill=h["accent"])
        ix = x0 + 12
        draw_single(d, h["kicker"], F(9, True), ix, 224, h["accent"],
                    key, f"{key}:kicker")
        draw_single(d, h["head"], F(17, True), ix, 236, INK, key,
                    f"{key}:head")
        draw_wrapped(d, h["deck"], F(11), ix, 258, 380, 12, INK, key,
                     f"{key}:deck", max_lines=2)
        draw_wrapped(d, h["why"], F(10), ix, 282, 380, 11, MUTED, key,
                     f"{key}:why", max_lines=2)
        chip(d, ix, 304, h["badge"], F(10, True), (255, 255, 255),
             h["accent"], key, f"{key}:badge")
        if idx == 0:
            # tanker + mines + waves (right corner, headline ink ends < 404)
            d.rectangle([406, 238, 494, 250], fill=(60, 60, 60))
            d.rectangle([470, 228, 492, 238], fill=(90, 90, 90))
            d.ellipse([410, 224, 418, 232], fill=INK)
            d.ellipse([440, 220, 448, 228], fill=INK)
            d.line([404, 256, 500, 256], fill=NAVY2, width=2)
            d.line([404, 260, 500, 260], fill=NAVY2, width=2)
            reg_art(406, 228, 494, 250, "h2:tanker")
            reg_art(410, 220, 448, 232, "h2:mines")
            reg_art(404, 256, 500, 260, "h2:waves")
        else:
            # rebound chart bars + arrow (right corner)
            base = 250
            for j, bh in enumerate([14, 20, 12, 26, 34]):
                bx = 920 + j * 20
                d.rectangle([bx, base - bh, bx + 12, base], fill=GREEN)
            d.line([918, 246, 1010, 222], fill=RED, width=3)
            d.polygon([(1010, 222), (998, 222), (1006, 232)], fill=RED)
            reg_art(918, 216, 1012, 252, "h3:chart")

    # ---- 10 cards: 5 cols x 2 rows ----
    xs = [2, 207, 412, 617, 822]
    ys = [324, 438]
    for ci, c in enumerate(CARDS):
        cx, cy = xs[ci % 5], ys[ci // 5]
        key = f"card{ci + 1}"
        reg_panel(cx, cy, cx + 200, cy + 110, key)
        d.rectangle([cx, cy, cx + 200, cy + 110], fill=CARD_BG,
                    outline=CARD_BD)
        acc = RED if c["tag"] == "R" else NAVY2
        d.rectangle([cx, cy, cx + 200, cy + 4], fill=acc)
        draw_single(d, c["region"], F(9, True), cx + 8, cy + 9, MUTED,
                    key, f"{key}:region")
        draw_single(d, f"[{c['tag']}]", F(9, True), cx + 192, cy + 9, RED,
                    key, f"{key}:tag", anchor="ra")
        draw_wrapped(d, c["head"], F(11, True), cx + 8, cy + 24, 184, 13,
                     INK, key, f"{key}:head", max_lines=2)
        draw_wrapped(d, c["deck"], F(10), cx + 8, cy + 52, 184, 12, INK,
                     key, f"{key}:deck", max_lines=3)
        chip(d, cx + 8, cy + 92, c["stat"], F(9, True), (255, 255, 255),
             acc, key, f"{key}:stat")

    # ---- map panel ----
    reg_panel(2, 554, 330, 700, "map")
    d.rectangle([2, 554, 330, 700], fill=(238, 242, 246), outline=CARD_BD)
    draw_single(d, "WORLD MAP — 10 STORIES PINNED", F(11, True), 10, 560,
                NAVY, "map", "map:title")
    layer = build_map_layer()
    check_pins(layer)
    img.paste(layer, (7, 574), layer)
    d = ImageDraw.Draw(img)
    for (n, px, py) in PINS:
        cx, cy = 7 + px, 574 + py
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=PIN_C,
                  outline=(255, 255, 255))
        reg_art(cx - 6, cy - 6, cx + 6, cy + 6, f"pin:{n}")
    check_pin_numbers(d, (7, 574))
    for (n, px, py) in PINS:
        cx, cy = 7 + px, 574 + py
        s = str(n)
        font = F(7, True)
        total = d.textlength(s, font=font)
        d.text((cx - total / 2, cy - 4), s, font=font, fill=(255, 255, 255),
               anchor="la")
    draw_single(d, MAP_LEGEND_L1, F(8), 10, 674, INK, "map", "map:leg1")
    draw_single(d, MAP_LEGEND_L2, F(8), 10, 684, INK, "map", "map:leg2")

    # ---- DATE CHECK panel ----
    reg_panel(334, 554, 1022, 700, "datecheck")
    d.rectangle([334, 554, 1022, 700], fill=(253, 238, 232), outline=CARD_BD)
    draw_single(d, "DATE CHECK — NOT 26 NOVEMBER", F(13, True), 346, 566,
                RED, "datecheck", "dc:head")
    draw_single(d, DATECHECK_L1, F(10), 346, 592, INK, "datecheck", "dc:l1")
    draw_single(d, DATECHECK_L2, F(10), 346, 610, INK, "datecheck", "dc:l2")
    draw_single(d, "[C] CONFIRMED  ·  [R] REPORTED  ·  [CL] CLAIM — EVERY "
                "STORY CARRIES ONE TAG", F(10, True), 346, 640, NAVY,
                "datecheck", "dc:legend")
    draw_single(d, "50 STORIES: 3 HEROES + 10 CARDS + 37 ALSO  ·  10 REGIONS",
                F(10), 346, 662, MUTED, "datecheck", "dc:count")

    # ---- ALSO: 37 items, 3 columns ----
    reg_panel(2, 702, 1022, 998, "also")
    d.rectangle([2, 702, 1022, 998], fill=CARD_BG, outline=CARD_BD)
    draw_single(d, "ALSO TODAY — 37 MORE STORIES", F(13, True), 10, 708,
                NAVY, "also", "also:head")
    draw_single(d, "ALL 26 NOVEMBER", F(10, True), 1014, 710, MUTED, "also",
                "also:note", anchor="ra")
    col_x = [8, 344, 680]
    col_w = 330
    for i, (tag, text) in enumerate(ALSO):
        col = 0 if i < 13 else (1 if i < 25 else 2)
        row = i if col == 0 else (i - 13 if col == 1 else i - 25)
        x = col_x[col]
        y = 726 + row * 21
        n = i + 1
        tcol = GREEN if tag == "C" else (NAVY2 if tag == "R" else RED)
        prefix = f"{n} [{tag}] "
        pfont = F(9, True)
        pw = int(d.textlength(prefix, font=pfont))
        d.text((x, y), prefix, font=pfont, fill=tcol, anchor="la")
        pbb = d.textbbox((x, y), prefix, font=pfont, anchor="la")
        reg_text(pbb[0], pbb[1], pbb[2], pbb[3], f"also:{n}:prefix", "also")
        lines = wrap(d, text, F(9), col_w - pw)
        assert len(lines) <= 2, f"ALSO {n} wraps to {len(lines)} lines"
        assert " ".join(lines).split() == text.split(), f"ALSO {n} lost text"
        for li, ln in enumerate(lines):
            # hanging indent: continuation lines align under the text,
            # not under the "N [TAG]" prefix
            lx = x + pw
            ly = y + li * 10
            bb = d.textbbox((lx, ly), ln, font=F(9), anchor="la")
            d.text((lx, ly), ln, font=F(9), fill=INK, anchor="la")
            reg_text(bb[0], bb[1], bb[2], bb[3], f"also:{n}[{li}]", "also")

    # ---- footer ----
    reg_panel(2, 1000, 1022, 1022, "footer")
    d.rectangle([2, 1000, 1022, 1022], fill=NAVY)
    draw_single(d, FOOTER, F(8), 512, 1006, (220, 224, 230), "footer",
                "footer:text", anchor="ma")

    # ---------------- global asserts ----------------
    assert len(CARDS) == 10 and len(ALSO) == 37, "story counts wrong"
    assert len(TIMELINE) == 6
    tl_labels = [t.split(" - ")[0] for t in TIMELINE]
    assert len(set(tl_labels)) == len(tl_labels), \
        f"timeline labels not unique: {tl_labels}"
    # panels: no overlap
    for i, p in enumerate(PANELS):
        for q in PANELS[i + 1:]:
            assert not overlap(p, q), f"panels overlap: {p[4]} vs {q[4]}"
    # every text inside its parent box, margin >= 2px
    for (x0, y0, x1, y1, label, parent) in TEXTS:
        pr = PARENTS[parent]
        assert x0 >= pr[0] + 2 and y0 >= pr[1] + 2, \
            f"text {label} escapes parent {parent} top/left: {(x0, y0)}"
        assert x1 <= pr[2] - 2 and y1 <= pr[3] - 2, \
            f"text {label} escapes parent {parent} bottom/right: {(x1, y1)}"
    # art vs text: zero intersection per line (pin numbers exempt: checked
    # per-glyph inside their dot instead)
    for (x0, y0, x1, y1, label, _parent) in TEXTS:
        if label.startswith("pinnum:"):
            continue
        for a in ART:
            assert not overlap((x0, y0, x1, y1), a), \
                f"text {label} overlaps art {a[4]}"
    # content bans / counts across all rendered strings
    alltext = " ".join([h["kicker"] + " " + h["head"] + " " + h["deck"] + " "
                        + h["why"] + " " + h["badge"] for h in HEROES])
    alltext += " ".join([c["region"] + " " + c["head"] + " " + c["deck"] + " "
                         + c["stat"] for c in CARDS])
    also_text = " ".join(t for _tg, t in ALSO)
    for bad in ("186", "161", "720", "Bangchak", "third senior Hamas official"):
        assert bad not in alltext and bad not in also_text, f"banned: {bad}"
    for bad in ("60 mph", "$93.8", "2M", "14 partners", "20% China",
                "+1.6% STOXX"):
        assert bad not in also_text, f"hero stat repeated in ALSO: {bad}"
    # DATE CHECK carries ONLY the seven banned-date items; the banned
    # phrases must not appear anywhere else (heroes/cards/ALSO).
    dc_text = DATECHECK_L1 + " " + DATECHECK_L2
    for phrase in ("COP31 failed", "Shenzhou-24 launch",
                   "Cairo tanker, 31 killed", "Cartagena hostages freed",
                   "Australia-Solomon pact", "UK energy +26%",
                   "Huawei convicted"):
        assert phrase in dc_text, f"DATE CHECK missing: {phrase}"
    for bad in ("tariffs announced", "Ras Tanura"):
        assert bad not in dc_text, f"banned phrase in DATE CHECK: {bad}"
        assert bad not in alltext and bad not in also_text, \
            f"banned phrase outside DATE CHECK: {bad}"
    assert alltext.count("Philadelphia") == 1
    assert "Kryvyi Rih" in alltext
    assert 'grandmaster of politics' in also_text
    # every ALSO item carries a literal tag (checked by construction) and
    # every card carries one too
    assert all(c["tag"] in ("C", "R", "CL") for c in CARDS)
    assert all(tg in ("C", "R", "CL") for tg, _t in ALSO)

    img.save(OUT, optimize=True)
    data = open(OUT, "rb").read()
    assert img.size == (1024, 1024), img.size
    assert len(data) <= 1024 * 1024, f"entry.png {len(data)} bytes > 1 MiB"
    print(f"OK entry.png {len(data)} bytes "
          f"sha256={hashlib.sha256(data).hexdigest()} "
          f"stories=50 regions=10 panels={len(PANELS)} "
          f"texts={len(TEXTS)} art={len(ART)}")


if __name__ == "__main__":
    main()
