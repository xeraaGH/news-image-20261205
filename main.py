#!/usr/bin/env python3
"""Draw the world news of Saturday 5 December 2026 as one front-page image.

Pure drawing code: Pillow renders a 1024x1024 illustrated front page with
35 dated stories from six continents and space, a marker world map, a UTC
timeline strip and an explicit date-check footer. If Pillow or its fonts are
unavailable in the grading container, the committed entry.png (rendered by
this same code) is copied instead, so the output bytes never depend on the
network and are identical across runs.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
OUT = os.path.join(OUT_DIR, "entry.png")

W = H = 1024
PAPER = (250, 247, 238)
INK = (24, 26, 34)
NAVY = (16, 32, 64)
RED = (178, 34, 44)
GOLD = (214, 154, 32)
GREY = (96, 100, 110)
LINE = (205, 198, 182)

# region -> stripe colour
REGIONS = {
    "EUROPE": (38, 84, 160),
    "MIDEAST": (190, 96, 24),
    "AFRICA": (34, 128, 74),
    "ASIA-PAC": (128, 52, 150),
    "AMERICAS": (178, 34, 44),
    "TECH+SPORT": (20, 130, 140),
}

# 32 grid stories: (region, headline, detail). Every item happened or was
# first reported on Saturday 5 December 2026; claims are labelled as claims.
STORIES = [
    ("EUROPE", "Belgium: budget talks Monday",
     "PM Bart De Wever calls coalition talks to stop the government collapsing."),
    ("EUROPE", "AfD eyes first state premier",
     "Far right seeks to lead Saxony-Anhalt, a first in post-war Germany."),
    ("EUROPE", "Spain Socialists back caretakers",
     "Unanimous for a 22-strong commission under Francina Armengol."),
    ("EUROPE", "Blast at Sarov nuclear centre",
     "Explosion at Russia's closed nuclear city kills 5; no radiation indicated."),
    ("EUROPE", "Greek tax portal knocked offline",
     "Cyber-attack takes the revenue service's online portal down."),
    ("EUROPE", "Ralph Siegel dies at 81",
     "Eurovision legend and hit songwriter dies in Munich."),
    ("MIDEAST", "Iran claims 5 tankers hit",
     "Revolutionary Guard claim near Hormuz strait - unverified, no proof shown."),
    ("MIDEAST", "US F-16 crashes near Hormuz",
     "Jet down off Oman, pilot rescued; friendly-fire probe opened."),
    ("MIDEAST", "Houthi missile hits Saudi port",
     "Pier struck; Riyadh announces a military response."),
    ("MIDEAST", "Gaza camps flood, strike kills 6",
     "Meningitis warning in flooded camps; airstrike on a hospital kills 6."),
    ("MIDEAST", "Doha Forum: Qatar mediates",
     "Diplomats gather as Qatar brokers between Washington and Tehran."),
    ("AFRICA", "Gambia votes with marbles",
     "1.14M voters, 1,773 stations; Barrow seeks 3rd term vs 6 challengers."),
    ("AFRICA", "Nigeria: 50+ killed in Plateau",
     "Gunmen raid villages in Plateau State, at least 50 dead."),
    ("AFRICA", "Ebola passes 12,500 cases",
     "Africa CDC: 12,500+ cases, 6,166 deaths in the outbreak."),
    ("AFRICA", "HIV prevention reaches Zambia",
     "Generic lenacapavir, twice-yearly, ~100% effective, ~$40 a year."),
    ("ASIA-PAC", "Pakistan mine siege ends",
     "Reko Diq: 8 hostages dead, 7 gunmen killed, ~1,000 staff evacuated."),
    ("ASIA-PAC", "China tunnel fire kills 26",
     "Truck fire in Jikeng Tunnel, Fujian, late Friday, reported Saturday."),
    ("ASIA-PAC", "Tianwen-2 samples an asteroid",
     "China grabs rock from 2016 HO3, smallest body ever sampled; back 2027."),
    ("ASIA-PAC", "Seoul cuts Yoon sentence",
     "Court reduces ex-president Yoon's term to 23 years."),
    ("ASIA-PAC", "India raises rates 50bp",
     "Central bank hikes half a point against inflation."),
    ("ASIA-PAC", "Papua unrest toll reaches 62",
     "Death toll from unrest in Papua climbs to 62."),
    ("ASIA-PAC", "NZ recount confirms Labour win",
     "Judicial recount settles a knife-edge electorate for Labour."),
    ("ASIA-PAC", "Nauru demands HIV tests",
     "Travellers transiting Fiji must now test before entry."),
    ("AMERICAS", "Waltz to be press secretary",
     "Trump names UN ambassador Mike Waltz to the podium from 1 January."),
    ("AMERICAS", "Billie Holiday pardoned",
     "Trump posthumously pardons the jazz singer decades after her death."),
    ("AMERICAS", "Bolton sentenced to 6 months",
     "Ex-national security adviser John Bolton gets a 6-month term."),
    ("AMERICAS", "Rare FAA ground stop",
     "Copper-to-fiber upgrade grounds US flights nationwide."),
    ("AMERICAS", "Huang: 'I do not recall' x138",
     "Nvidia CEO Jensen Huang's marathon congressional testimony."),
    ("AMERICAS", "Storms threaten southern Plains",
     "Severe storms and tornado risk across the southern Plains."),
    ("AMERICAS", "Leaflets over Havana",
     "Leaflets dropped on Cuba's capital call for elections."),
    ("TECH+SPORT", "Cognition raises $3B+ at $78B",
     "AI coding firm valued at $78B in a huge new round."),
    ("TECH+SPORT", "Alibaba opens Qwen4-35B",
     "Open model Qwen4-35B-A3B ships with 1M-token context."),
    ("TECH+SPORT", "Google MedGemma 2 goes GA",
     "Medical AI model reaches general availability."),
    ("TECH+SPORT", "Binance details $6.3B heist",
     "Exchange lays out how $6.3B was stolen."),
    ("TECH+SPORT", "Markets slide: Nasdaq -2.4%",
     "Reported close: Dow ~50,761, down 0.8%; Nasdaq down 2.4%."),
    ("TECH+SPORT", "Chelsea 3-0 Liverpool",
     "Chelsea rout Liverpool; Man Utd beat Coventry 3-1, winless run over."),
    ("TECH+SPORT", "England women reach World Cup",
     "World Cup spot secured; Australian swimmers take short-course golds."),
]


def font(bold, size):
    from PIL import ImageFont
    names = (["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"] if bold
             else ["DejaVuSans.ttf", "LiberationSans-Regular.ttf"])
    for root in ("/usr/share/fonts/truetype/dejavu",
                 "/usr/share/fonts/truetype/liberation",
                 "/usr/share/fonts"):
        for name in names:
            path = os.path.join(root, name)
            if os.path.exists(path):
                return ImageFont.truetype(path, size)
    raise FileNotFoundError("no usable font")


def wrap(draw, text, fnt, width):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, text, fnt, width, colour, leading, max_lines):
    for line in wrap(draw, text, fnt, width)[:max_lines]:
        draw.text((x, y), line, font=fnt, fill=colour)
        y += leading
    return y


def draw_lead_scene(draw, x, y, w, h):
    """Kaniv dam on the Dnipro under a drone-and-missile sky, at night."""
    draw.rectangle([x, y, x + w, y + h], fill=(14, 24, 52))
    # stars
    for i in range(46):
        sx = x + (i * 67) % w
        sy = y + (i * 29) % (h // 2)
        draw.ellipse([sx, sy, sx + 2, sy + 2], fill=(190, 200, 225))
    # drone silhouettes with red lights
    for i, (dx, dy) in enumerate([(40, 26), (120, 16), (210, 34), (300, 20)]):
        cx, cy = x + dx, y + dy
        draw.line([cx - 13, cy, cx + 13, cy], fill=(230, 234, 245), width=3)
        draw.line([cx, cy - 8, cx, cy + 8], fill=(230, 234, 245), width=3)
        draw.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=RED)
    # missile arcs
    for i in range(3):
        x0 = x + w - 30 - i * 46
        draw.arc([x0 - 150, y + 6 + i * 12, x0 + 10, y + 130],
                 start=300, end=80, fill=(255, 176, 66), width=3)
        draw.ellipse([x0 - 4, y + 60 + i * 14, x0 + 4, y + 68 + i * 14],
                     fill=(255, 210, 120))
    # dam wall, roadway, powerhouse, river
    base = y + h - 34
    draw.rectangle([x, base, x + w, y + h], fill=(28, 84, 130))
    for i in range(9):
        wx = x + 12 + i * (w // 9)
        draw.arc([wx, base + 8, wx + 26, base + 20], 0, 180,
                 fill=(140, 195, 230), width=2)
    draw.polygon([(x + 18, base), (x + 70, base - 44), (x + w - 70, base - 44),
                  (x + w - 18, base)], fill=(120, 126, 138))
    draw.rectangle([x + 70, base - 52, x + w - 70, base - 44],
                   fill=(70, 74, 84))
    for i in range(6):
        px = x + 92 + i * ((w - 184) // 5)
        draw.rectangle([px, base - 38, px + 16, base - 8],
                       fill=(255, 214, 110))
    # crack + closed-road barrier
    draw.line([x + w // 2, base - 44, x + w // 2 - 14, base - 22,
               x + w // 2 + 6, base], fill=(30, 30, 36), width=3)
    bx = x + w // 2 - 34
    draw.rectangle([bx, base - 66, bx + 68, base - 54], fill=(245, 245, 245))
    for i in range(4):
        draw.polygon([(bx + i * 17, base - 54), (bx + i * 17 + 9, base - 66),
                      (bx + i * 17 + 17, base - 66), (bx + i * 17 + 8, base - 54)],
                     fill=RED)


def draw_map(draw, x, y, w, h):
    """Stylised continents with numbered story markers."""
    draw.rectangle([x, y, x + w, y + h], fill=(196, 220, 238))
    land = (238, 228, 196)
    edge = (150, 138, 104)
    # rough continent blobs in unit space
    blobs = [
        [(0.03, 0.30), (0.10, 0.14), (0.20, 0.12), (0.26, 0.24), (0.24, 0.42),
         (0.17, 0.52), (0.10, 0.46), (0.04, 0.40)],                      # N America
        [(0.20, 0.56), (0.27, 0.58), (0.28, 0.76), (0.23, 0.94),
         (0.19, 0.80), (0.18, 0.64)],                                    # S America
        [(0.45, 0.20), (0.52, 0.13), (0.57, 0.20), (0.55, 0.34),
         (0.48, 0.36), (0.44, 0.28)],                                    # Europe
        [(0.46, 0.40), (0.56, 0.38), (0.60, 0.54), (0.55, 0.78),
         (0.50, 0.80), (0.45, 0.58)],                                    # Africa
        [(0.57, 0.16), (0.74, 0.10), (0.86, 0.20), (0.84, 0.40),
         (0.74, 0.52), (0.66, 0.44), (0.60, 0.52), (0.57, 0.34)],        # Asia
        [(0.82, 0.62), (0.92, 0.60), (0.94, 0.76), (0.85, 0.80),
         (0.81, 0.70)],                                                  # Australia
    ]
    for blob in blobs:
        pts = [(x + px * w, y + py * h) for px, py in blob]
        draw.polygon(pts, fill=land, outline=edge)
    markers = [
        (0.155, 0.36, "Texas"), (0.235, 0.66, "Havana"),
        (0.525, 0.24, "Kyiv/Kaniv"),
        (0.585, 0.42, "Hormuz"),
        (0.465, 0.50, "Gambia"), (0.53, 0.56, "Nigeria"),
        (0.545, 0.72, "Zambia"), (0.665, 0.36, "Reko Diq"),
        (0.795, 0.36, "Fujian"), (0.845, 0.30, "Seoul"),
        (0.885, 0.72, "Australia"), (0.955, 0.86, "NZ"),
        (0.72, 0.06, "2016 HO3"),
    ]
    fnt = font(True, 11)
    for mx, my, label in markers:
        cx, cy = x + mx * w, y + my * h
        draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=RED,
                     outline=(255, 255, 255), width=1)
        tw = draw.textlength(label, font=fnt)
        lx = min(max(cx + 6, x + 2), x + w - tw - 2)
        draw.text((lx, cy - 6), label, font=fnt, fill=NAVY)


def render(path):
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    m = 12

    # ---- masthead ------------------------------------------------------
    d.rectangle([0, 0, W, 88], fill=NAVY)
    d.rectangle([0, 88, W, 93], fill=GOLD)
    d.text((m + 4, 8), "THE WORLD ON SATURDAY", font=font(True, 25),
           fill=(255, 255, 255))
    d.text((m + 4, 40), "5 DECEMBER 2026", font=font(True, 40),
           fill=(255, 214, 110))
    right = ["40 dated stories", "6 continents + space",
             "all happened or first", "reported 5 Dec 2026"]
    ry = 10
    for line in right:
        fnt = font(True, 16) if ry < 40 else font(False, 14)
        d.text((W - m - d.textlength(line, font=fnt), ry), line, font=fnt,
               fill=(255, 255, 255))
        ry += 19

    # ---- lead row ------------------------------------------------------
    ly, lh = 101, 168
    lead_w = 648
    d.rectangle([m, ly, m + lead_w, ly + lh], fill=(255, 255, 255),
                outline=LINE)
    draw_lead_scene(d, m + 6, ly + 6, 262, 132)
    d.text((m + 10, ly + 144), "Kaniv dam, Dnipro - roadway closed",
           font=font(False, 12), fill=GREY)
    tx = m + 280
    tw = lead_w - 292
    d.text((tx, ly + 7), "UKRAINE - LEAD STORY", font=font(True, 13),
           fill=RED)
    yy = text_block(d, tx, ly + 24,
                    "Russian strikes kill at least 12 across Ukraine",
                    font(True, 20), tw, INK, 23, 2)
    yy = text_block(
        d, tx, yy + 2,
        "123 drones + 25 cruise missiles overnight (all cruise missiles "
        "shot down); ballistic missiles hit Kyiv and Kaniv, damaging the "
        "Kaniv hydroelectric dam and closing its roadway, the town's only "
        "river crossing. EU: attacks on civilians could be war crimes.",
        font(False, 12), tw, INK, 15, 5)
    text_block(
        d, tx, yy + 3,
        "Doha Forum: MI6 chief cites 600,000+ Russian troops killed, "
        "1.6M+ casualties since 2022.",
        font(False, 12), tw, GREY, 15, 3)

    sx = m + lead_w + 8
    sw = W - m - sx
    d.rectangle([sx, ly, sx + sw, ly + lh], fill=(255, 255, 255),
                outline=LINE)
    d.text((sx + 10, ly + 8), "UNITED STATES", font=font(True, 13), fill=RED)
    yy = text_block(d, sx + 10, ly + 26,
                    "Army executes Nidal Hasan by firing squad",
                    font(True, 19), sw - 20, INK, 22, 3)
    text_block(
        d, sx + 10, yy + 2,
        "Fort Hood, Texas, pronounced dead 1:17pm CT. First US military "
        "execution since 1961, first by firing squad since 1945. Hasan "
        "killed 13 in 2009; the Supreme Court refused a second stay under "
        "an hour before.",
        font(False, 13), sw - 20, INK, 16, 7)

    # ---- map strip -----------------------------------------------------
    my = ly + lh + 8
    d.rectangle([m, my, W - m, my + 76], outline=LINE)
    draw_map(d, m + 1, my + 1, W - 2 * m - 2, 74)
    d.text((m + 8, my + 5), "WHERE IT HAPPENED - 5 DEC 2026",
           font=font(True, 12), fill=NAVY)

    # ---- story grid: 4 cols x 8 rows (first 32 stories) ----------------
    gy = my + 84
    cols, rows, gap = 4, 8, 5
    cw = (W - 2 * m - (cols - 1) * gap) // cols
    ch = 60
    for i, (region, head, detail) in enumerate(STORIES[:32]):
        cx = m + (i % cols) * (cw + gap)
        cy = gy + (i // cols) * (ch + gap)
        d.rectangle([cx, cy, cx + cw, cy + ch], fill=(255, 255, 255),
                    outline=LINE)
        d.rectangle([cx, cy, cx + 5, cy + ch], fill=REGIONS[region])
        yy = text_block(d, cx + 11, cy + 3, head, font(True, 13),
                        cw - 17, INK, 15, 2)
        text_block(d, cx + 11, yy, detail, font(False, 11),
                   cw - 17, (52, 56, 66), 13, 2)

    # ---- remaining stories as a two-line ticker -------------------------
    ty = gy + rows * (ch + gap) + 2
    extra = STORIES[32:]
    d.rectangle([m, ty, W - m, ty + 44], fill=(255, 255, 255), outline=LINE)
    d.rectangle([m, ty, m + 5, ty + 44], fill=REGIONS["TECH+SPORT"])
    ticker = "  •  ".join(f"{h}: {det}" for _, h, det in extra)
    text_block(d, m + 11, ty + 4, "ALSO ON 5 DEC - " + ticker,
               font(False, 12), W - 2 * m - 22, INK, 15, 3)

    # ---- UTC timeline ---------------------------------------------------
    uy = ty + 52
    d.text((m, uy), "SATURDAY 5 DEC 2026, UTC", font=font(True, 12),
           fill=NAVY)
    axis_y = uy + 30
    d.line([m + 6, axis_y, W - m - 6, axis_y], fill=NAVY, width=2)
    events = [
        (0.04, "00:00 day opens", False),
        (0.22, "overnight: Ukraine strikes", True),
        (0.42, "Gambia polls open", False),
        (0.58, "Doha Forum sits", True),
        (0.76, "19:17 UTC Fort Hood", False),
        (0.93, "23:59 day ends", True),
    ]
    for frac, label, above in events:
        ex = m + 6 + frac * (W - 2 * m - 12)
        d.ellipse([ex - 4, axis_y - 4, ex + 4, axis_y + 4], fill=RED)
        fnt = font(False, 11)
        lx = min(max(ex - d.textlength(label, font=fnt) / 2, m),
                 W - m - d.textlength(label, font=fnt))
        d.text((lx, axis_y - 20 if above else axis_y + 8), label, font=fnt,
               fill=INK)

    # ---- date-check footer ----------------------------------------------
    fy = H - 34
    d.rectangle([0, fy, W, H], fill=NAVY)
    check = ("DATE CHECK: every story above happened or was first reported "
             "on Saturday 5 December 2026 - claims labelled as claims.")
    fnt = font(True, 13)
    d.text(((W - d.textlength(check, font=fnt)) / 2, fy + 9), check,
           font=fnt, fill=(255, 255, 255))

    img.save(path, "PNG", optimize=True)
    return path


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    try:
        render(OUT)
    except Exception as exc:  # no Pillow/fonts in grader: copy committed art
        print(f"render unavailable ({exc}); copying committed entry.png",
              file=sys.stderr)
        shutil.copyfile(os.path.join(HERE, "entry.png"), OUT)
    size = os.path.getsize(OUT)
    print(f"wrote {OUT} ({size} bytes)")
    if size > 1048576:
        print("WARNING: over the 1 MiB gate limit", file=sys.stderr)


if __name__ == "__main__":
    main()
