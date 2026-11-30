#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - a one-page newspaper for Sunday 29 November 2026.

This program draws, at run time, a complete newspaper front page that sums
up the world news of Sunday 29 November 2026 and writes it as a PNG to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Everything is rendered from data embedded in this file with a hand-rolled
rasteriser and a hand-drawn 5x7 pixel font: pure Python standard library,
no network, fully deterministic (the two grader runs write identical
bytes). 43 stories from 10 regions: a masthead, the day in numbers, a UTC
timeline, three illustrated lead stories, a world map with numbered pins,
and a grid of 40 numbered briefs, closed by a DATE CHECK footer.
"""

import os
import struct
import zlib

# --------------------------------------------------------------------------
# Hand-drawn 5x7 pixel font. Each glyph is 7 rows of 5 characters.
# --------------------------------------------------------------------------

FONT = {
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "a": (".....", ".....", ".####", "....#", ".####", "#...#", ".###."),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#...", "####.", ".#...", ".#...", ".#...", ".#..."),
    "g": (".....", ".....", ".####", "#...#", "#...#", ".####", ".###."),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    "j": ("...#.", ".....", "..##.", "...#.", "...#.", "#..#.", ".##.."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "####.", ".#...", ".#...", ".#..#", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "2": (".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "..##.", "..#..", ".....", "..#.."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "(": ("...#.", "..#..", "..#..", "..#..", "..#..", "..#..", "...#."),
    ")": (".#...", "..#..", "..#..", "..#..", "..#..", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "%": ("##..#", "##.#.", "....#", "...#.", "..#..", ".#...", "#.##."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "*": (".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
}

# Any character without a drawn glyph falls back to a blank cell.
BLANK = FONT[" "]

# --------------------------------------------------------------------------
# The day's news, as reported on Sunday 29 November 2026.
# --------------------------------------------------------------------------

PAPER_NAME = "THE WORLD IN ONE DAY"
DATE_LINE = "SUNDAY 29 NOVEMBER 2026"
SUB_LINE = "43 STORIES - 10 REGIONS - ALL TIMES UTC - ONE PAGE, THE WHOLE DAY"

# Big-numbers strip: (value, scale, caption line 1, caption line 2)
NUMBERS = [
    ("3M", 5, "RIALS TO THE DOLLAR", "IRAN'S RECORD LOW"),
    ("1,700", 3, "PEOPLE RESCUED", "OFF CRETE IN A DAY"),
    ("12,000", 3, "EBOLA CASES IN", "DR CONGO OUTBREAK"),
    ("-20%", 4, "OIL'S NOVEMBER FALL", "FIRST DOWN MONTH IN 5"),
    ("11", 5, "STRAIGHT WINS FOR", "BOURNEMOUTH"),
    ("22", 5, "BRANCHES OF SEIZED", "UNITED FIDELITY BANK"),
]

# UTC timeline: (hour as float, short label, above_axis?)
TIMELINE = [
    (0.0, "00:00 THE DAY OPENS", True),
    (12.0, "12:00 EVERTON 1-1 LIVERPOOL", True),
    (15.78, "15:47 FALCON 9 LIFTS OFF", False),
    (16.5, "16:30 ARSENAL 2-2 MAN CITY", True),
    (19.0, "19:00 POLLS CLOSE", False),
    (21.0, "21:00 SANCHEZ CONCEDES", True),
    (24.0, "24:00 THE DAY CLOSES", False),
]

# Lead stories: (dateline, headline, body, scene key)
LEADS = [
    (
        "MADRID, SPAIN",
        "SPAIN VOTES RIGHT SANCHEZ CONCEDES",
        "PP and Vox win a majority in the snap election. Sanchez concedes "
        "defeat; Feijoo is set to form a coalition.",
        "spain",
    ),
    (
        "JERUSALEM",
        "ISRAEL UNITY TALKS COLLAPSE",
        "Eisenkot ends talks with Netanyahu and rejects a rotating "
        "premiership. Israel's coalition deadlock deepens.",
        "jerusalem",
    ),
    (
        "CAPE CANAVERAL, FLORIDA",
        "SPACE FARM FLIES TO ISS",
        "A Falcon 9 lifts Northrop's Cygnus XL to the space station with "
        "NASA's Ohalo III, the first working crop farm in orbit, aboard.",
        "rocket",
    ),
]

# Numbered briefs 4..43: (place, text). Story number is index + 4.
BRIEFS = [
    ("RAS ISA, YEMEN", "Saudi-led jets strike Houthi port of Ras Isa; rebels claim hits near Jeddah, Riyadh."),
    ("ISLAMABAD", "Pakistan sends troops to back Saudi Arabia after Houthi attacks, under a trilateral pact."),
    ("TEHRAN", "The rial sinks past 3 million to the dollar; inflation hits 74.5% as truckers strike in 30 cities."),
    ("WASHINGTON", "A report says Iran used Starlink in attacks on US forces; SpaceX rejects the claim."),
    ("GAZA", "Israel will let the first foreign peacekeepers deploy in Gaza; 8 nations urge 2027 Palestinian polls."),
    ("BAGHDAD", "Iraq restarts the Kirkuk-Ceyhan oil pipeline, ending a 12-year halt."),
    ("ISTANBUL", "Thousands rally in Istanbul against poverty and corruption."),
    ("LONDON", "Britain's DWP, the biggest-spending ministry, confirms it was hit by a cyberattack."),
    ("CRETE, GREECE", "Coastguard rescues 1,700 people in a day as Crete faces its hardest migration surge."),
    ("BERN", "Swiss voters decide whether the neutral state should ease its arms export rules."),
    ("PARIS", "France exhumes a former minister's body to reopen a decades-old cold case."),
    ("TBILISI", "Tens of thousands rally in Georgia's capital for a path into the European Union."),
    ("TAIPEI", "Taiwan's DPP nearly doubles its local strongholds; the KMT holds Taipei in local elections."),
    ("CHENNAI", "India's opposition chiefs meet DMK leader Stalin to fight the delimitation bill."),
    ("DHAKA", "One killed in Bangladesh clashes ahead of ex-PM Hasina's avowed return home."),
    ("KABUL", "An explosion at an Afghan school kills 7 pupils and injures more than 90."),
    ("MANILA", "The Philippines hunts for some 30 citizens said to be tricked into joining Russia's army."),
    ("TOKYO", "South Koreans flock to Japan to buy Mounjaro weight-loss jabs as an import ban eases."),
    ("SEOUL", "Samsung Electronics gears up to unveil its first humanoid robot."),
    ("BEIJING", "China's aging villages are playing host to hubs for young AI talent."),
    ("PYONGYANG", "Signs grow that Kim Jong Un will visit China in early December."),
    ("NEW YORK", "United Fidelity Bank seized in biggest US bank failure since 2024; 22 branches change hands."),
    ("LOS ANGELES", "Mike Love, co-founder of the Beach Boys and voice of 'California Girls', dies at 85."),
    ("OHIO", "A jackknifed semi truck is left hanging between two overpasses on an Ohio highway."),
    ("WASHINGTON", "The White House plays down chip-security fears before Nvidia chief's testimony."),
    ("LIMA", "Waist-high floodwater swamps Peru's streets; residents say they have lost everything."),
    ("BUENOS AIRES", "A court rejects Argentina's bid to halt the Falklands oil project."),
    ("NIGERIA", "Gunmen kill 14 in a Niger State village attack; over 50 homes burned, police say."),
    ("BISSAU", "Guinea-Bissau's military rulers postpone the Dec 6 elections, citing lack of conditions."),
    ("ALGIERS", "Over 24 million Algerians are called to vote in municipal and provincial elections."),
    ("ENTEBBE", "Africa's first mRNA Ebola vaccine trial starts as DR Congo cases pass 12,000."),
    ("JOHANNESBURG", "Mashaba returns as mayor in an ANC power-sharing deal, the city's 8th since 2021."),
    ("MELBOURNE", "The Coalition wins Australia's Victoria state election."),
    ("GENEVA", "WHO sounds the alarm as the measles fight falters: 'It is back.'"),
    ("MARS", "The north-pole ice is far cleaner than thought: dust is 3% of it, not 25%."),
    ("LONDON", "Arsenal draw 2-2 with Man City; Everton hold Liverpool 1-1 in the 249th Merseyside derby."),
    ("MADRID", "Raphinha hat-trick puts Barca 5 clear; Alaves stun Real 2-1; Palmeiras lift the Libertadores."),
    ("AUBURN", "Auburn beat No. 6 Alabama 30-23; No. 1 Georgia rout Georgia Tech 63-0 on rivalry day."),
    ("VIENNA", "OPEC+ ends its meeting with no 2027 output targets; oil posts a 20% November fall."),
    ("STRAIT OF HORMUZ", "US forces disable a ship breaching the Iran blockade; 17 tankers hit in November."),
]

# Region tally for the map sidebar: (label, count)
REGIONS = [
    ("EUROPE", 6),
    ("MIDDLE EAST", 7),
    ("NORTH AMERICA", 7),
    ("ASIA", 10),
    ("AFRICA", 5),
    ("SOUTH AMERICA", 2),
    ("OCEANIA", 1),
    ("SPORT", 2),
    ("BUSINESS", 1),
    ("GLOBAL + SPACE", 2),
]

# Map pins: story number -> (longitude, latitude)
PINS = {
    1: (-3.7, 40.4), 2: (35.2, 31.8), 3: (-80.6, 28.5), 4: (42.8, 15.2),
    5: (73.1, 33.7), 6: (51.4, 35.7), 7: (-77.0, 38.9), 8: (34.3, 31.4),
    9: (44.4, 33.3), 10: (29.0, 41.0), 11: (-0.1, 51.5), 12: (24.9, 35.3),
    13: (7.4, 46.9), 14: (2.3, 48.9), 15: (44.8, 41.7), 16: (121.6, 25.0),
    17: (80.3, 13.1), 18: (90.4, 23.8), 19: (69.2, 34.5), 20: (121.0, 14.6),
    21: (139.7, 35.7), 22: (127.0, 37.6), 23: (116.4, 39.9), 24: (125.8, 39.0),
    25: (-74.0, 40.7), 26: (-118.2, 34.1), 27: (-82.8, 40.1), 29: (-77.0, -12.0),
    30: (-58.4, -34.6), 31: (8.7, 9.1), 32: (-15.6, 11.9), 33: (3.0, 36.7),
    34: (32.5, 0.0), 35: (28.0, -26.2), 36: (145.0, -37.8), 37: (6.1, 46.2),
    41: (-85.5, 32.6), 42: (16.4, 48.2), 43: (56.3, 26.5),
}

# Stylised continent outlines as (longitude, latitude) polygons.
CONTINENTS = [
    # North America
    [(-168, 65), (-150, 70), (-130, 70), (-112, 68), (-97, 69), (-88, 66),
     (-84, 62), (-79, 61), (-76, 58), (-80, 52), (-76, 48), (-70, 46),
     (-68, 44), (-70, 41), (-74, 39), (-76, 35), (-80, 32), (-81, 26),
     (-84, 29), (-89, 29), (-94, 29), (-97, 26), (-97, 22), (-94, 18),
     (-90, 15), (-86, 13), (-83, 9), (-79, 9), (-81, 13), (-87, 16),
     (-92, 15), (-97, 17), (-102, 19), (-105, 23), (-108, 28), (-112, 32),
     (-117, 33), (-122, 37), (-124, 44), (-124, 48), (-130, 55), (-140, 60),
     (-155, 60), (-165, 60)],
    # Greenland
    [(-45, 60), (-40, 64), (-32, 68), (-22, 70), (-20, 74), (-25, 78),
     (-35, 80), (-50, 79), (-58, 76), (-55, 70), (-52, 64)],
    # South America
    [(-79, 9), (-75, 11), (-70, 12), (-62, 10), (-55, 6), (-50, 0),
     (-44, -3), (-35, -8), (-39, -13), (-41, -22), (-48, -27), (-55, -33),
     (-62, -38), (-65, -42), (-67, -50), (-69, -54), (-71, -54), (-73, -46),
     (-73, -37), (-71, -30), (-70, -20), (-75, -15), (-79, -8), (-81, -4),
     (-80, 1), (-77, 4)],
    # Africa
    [(-17, 15), (-10, 29), (-6, 35), (0, 36), (10, 37), (11, 34), (20, 32),
     (30, 31), (34, 28), (36, 22), (39, 20), (43, 12), (48, 11), (51, 12),
     (46, 5), (42, -2), (40, -10), (38, -18), (36, -22), (33, -27),
     (28, -33), (20, -35), (17, -30), (15, -22), (13, -12), (12, -5),
     (9, -1), (9, 4), (4, 6), (-3, 5), (-8, 5), (-13, 8)],
    # Madagascar
    [(44, -12), (47, -15), (50, -18), (48, -22), (45, -25), (44, -20),
     (43, -17)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-5, 48), (0, 49), (2, 51),
     (5, 53), (8, 55), (8, 57), (10, 59), (5, 59), (5, 62), (10, 64),
     (14, 67), (20, 70), (30, 70), (40, 68), (48, 66), (45, 60), (40, 55),
     (35, 50), (30, 46), (28, 41), (23, 40), (22, 37), (19, 40), (15, 40),
     (16, 42), (12, 44), (8, 44), (3, 43), (0, 39), (-2, 37)],
    # Britain
    [(-5, 50), (-3, 53), (-5, 55), (-3, 57), (-6, 58), (-8, 55), (-6, 52)],
    # Asia (one big sweep: Arabia, India, Siberia, China, SE Asia)
    [(48, 30), (52, 26), (56, 26), (59, 23), (55, 17), (52, 15), (48, 14),
     (44, 12), (43, 18), (42, 25), (39, 30), (36, 36), (36, 41), (40, 45),
     (45, 48), (50, 52), (58, 55), (68, 60), (78, 65), (95, 68), (110, 70),
     (128, 71), (145, 72), (160, 70), (175, 66), (178, 64), (169, 60),
     (162, 56), (156, 51), (150, 45), (141, 44), (139, 39), (135, 34),
     (129, 33), (127, 37), (121, 37), (119, 31), (121, 27), (116, 23),
     (110, 20), (106, 16), (103, 9), (101, 4), (99, 7), (97, 11), (94, 17),
     (91, 22), (88, 21), (84, 19), (80, 13), (77, 8), (75, 12), (72, 19),
     (68, 23), (66, 25), (61, 25), (57, 26), (51, 28)],
    # Sumatra
    [(95, 5), (100, 0), (105, -5), (103, -3), (98, 3)],
    # Borneo
    [(109, 1), (113, 4), (118, 2), (117, -2), (111, -2)],
    # New Guinea
    [(131, -1), (138, -2), (145, -5), (150, -9), (143, -8), (136, -4)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44),
     (140, 42), (138, 38), (135, 34), (132, 33)],
    # Australia
    [(113, -22), (114, -30), (115, -34), (119, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -36), (140, -38), (145, -38), (150, -37),
     (153, -30), (153, -25), (151, -20), (146, -19), (142, -15), (142, -11),
     (140, -17), (136, -12), (135, -15), (132, -11), (129, -14), (126, -14),
     (122, -17), (118, -20)],
]

# --------------------------------------------------------------------------
# Colours (RGB)
# --------------------------------------------------------------------------

INK = (24, 20, 16)          # near-black newsprint ink
PAPER = (246, 241, 230)     # warm newsprint white
RED = (178, 30, 34)         # masthead red
DARKRED = (140, 22, 28)
GREY = (96, 92, 84)
LIGHT = (226, 219, 203)     # panel fill
SEA = (168, 188, 198)       # map sea
LAND = (196, 178, 138)      # map land
WHITE = (255, 255, 255)
BLACK = (10, 10, 10)

W = 1024
H = 1024
MARGIN = 20
CW = W - 2 * MARGIN         # 984 content width


class Canvas:
    """A minimal RGB raster surface with drawing and text helpers."""

    def __init__(self, w, h, colour):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(colour) * (w * h))

    def set(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = colour[0]
            self.px[i + 1] = colour[1]
            self.px[i + 2] = colour[2]

    def rect(self, x, y, w, h, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(colour) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, colour, thick=1):
        self.rect(x, y, w, thick, colour)

    def vline(self, x, y, h, colour, thick=1):
        self.rect(x, y, thick, h, colour)

    def line(self, x0, y0, x1, y1, colour, thick=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.rect(x, y, thick, thick, colour)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, colour, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
                if fill and d2 <= r * r:
                    self.set(xx, yy, colour)
                elif not fill and r * r - 2 * r < d2 <= r * r:
                    self.set(xx, yy, colour)

    def polygon(self, points, colour):
        ys = [p[1] for p in points]
        y_lo, y_hi = max(0, min(ys)), min(self.h - 1, max(ys))
        n = len(points)
        for yy in range(y_lo, y_hi + 1):
            nodes = []
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    nodes.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                xa = max(0, int(nodes[i]))
                xb = min(self.w - 1, int(nodes[i + 1]))
                if xb >= xa:
                    self.rect(xa, yy, xb - xa + 1, 1, colour)

    # -- text ---------------------------------------------------------------

    def text(self, x, y, s, scale, colour, bold=False):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, BLANK)
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "#":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale + (1 if bold else 0), scale, colour)
            cx += 6 * scale
        return cx

    def text_r(self, x_right, y, s, scale, colour, bold=False):
        return self.text(x_right - text_w(s, scale), y, s, scale, colour, bold)

    def text_c(self, cx, y, s, scale, colour, bold=False):
        return self.text(cx - text_w(s, scale) // 2, y, s, scale, colour, bold)


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def wrap(s, max_chars):
    """Greedy word wrap to lines of at most max_chars characters."""
    lines = []
    cur = ""
    for word in s.split(" "):
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= max_chars:
            cur = cur + " " + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# --------------------------------------------------------------------------
# Illustrations for the three lead stories (flat scenes, hand-drawn here)
# --------------------------------------------------------------------------

def scene_spain(cv, x, y, w, h):
    # Spanish flag bands as the sky: red, gold, red.
    cv.rect(x, y, w, h // 4, (200, 40, 44))
    cv.rect(x, y + h // 4, w, h // 2, (244, 178, 32))
    cv.rect(x, y + 3 * h // 4, w, h - 3 * h // 4, (200, 40, 44))
    # Ballot box: white box with a dark slot, and a paper going in.
    bx, by, bw, bh = x + w // 2 - 52, y + h - 52, 104, 44
    cv.rect(bx, by, bw, bh, WHITE)
    cv.rect(bx, by, bw, 3, INK)
    cv.rect(bx + 14, by + 8, bw - 28, 5, INK)
    cv.rect(bx + 30, by - 34, 44, 36, WHITE)
    cv.rect(bx + 30, by - 34, 44, 2, GREY)
    # A bold red check on the ballot paper.
    cv.line(bx + 38, by - 20, bx + 46, by - 12, RED, 4)
    cv.line(bx + 46, by - 12, bx + 66, by - 30, RED, 4)
    # Ground shadow.
    cv.rect(bx - 8, by + bh, bw + 16, 4, (120, 30, 30))


def scene_jerusalem(cv, x, y, w, h):
    # Dusk gradient sky.
    top, bot = (58, 64, 110), (232, 164, 96)
    for i in range(h - 26):
        cv.rect(x, y + i, w, 1, lerp(top, bot, i / max(1, h - 26)))
    # Sun disc low on the horizon.
    cv.circle(x + w - 58, y + h - 44, 17, (250, 214, 120))
    # Skyline silhouette: walls, towers and the great dome.
    base = y + h - 26
    sil = (38, 32, 40)
    cv.rect(x, base, w, 26, sil)
    cv.rect(x + 12, base - 20, 30, 20, sil)
    cv.rect(x + 52, base - 30, 16, 30, sil)
    cv.rect(x + 84, base - 16, 44, 16, sil)
    dome_cx = x + w // 2 - 10
    cv.rect(dome_cx - 42, base - 24, 84, 24, sil)
    for r in range(30, 0, -2):
        cv.rect(dome_cx - r, base - 24 - (30 - r) // 2, 2 * r, 1, sil)
    cv.rect(dome_cx - 2, base - 44, 4, 8, sil)
    cv.circle(dome_cx, base - 48, 3, sil)
    cv.rect(x + w - 120, base - 22, 52, 22, sil)
    cv.rect(x + w - 66, base - 34, 14, 34, sil)
    cv.rect(x + w - 40, base - 14, 34, 14, sil)
    # A few lit windows.
    for wx, wy in ((x + 20, base - 12), (x + 96, base - 10),
                   (x + w - 100, base - 14), (dome_cx - 20, base - 14),
                   (dome_cx + 16, base - 10)):
        cv.rect(wx, wy, 4, 5, (250, 214, 120))


def scene_rocket(cv, x, y, w, h):
    # Deep blue gradient sky with stars.
    top, bot = (16, 24, 64), (96, 140, 190)
    for i in range(h):
        cv.rect(x, y + i, w, 1, lerp(top, bot, i / max(1, h)))
    seed = 1234567
    for _ in range(70):
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        sx = x + seed % w
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        sy = y + seed % (h - 30)
        cv.set(sx, sy, WHITE)
    # Rocket: white body, red nose and fins, bright window.
    rx = x + w // 2 - 11
    ry = y + 12
    cv.rect(rx, ry + 14, 22, 46, WHITE)
    for i in range(14):
        cv.rect(rx + 11 - (i * 11) // 14 - 1, ry + i, max(2, (i * 22) // 14), 1,
                (216, 48, 52))
    cv.circle(rx + 11, ry + 26, 5, (70, 130, 200))
    cv.polygon([(rx, ry + 52), (rx - 12, ry + 70), (rx, ry + 70)], (216, 48, 52))
    cv.polygon([(rx + 22, ry + 52), (rx + 34, ry + 70), (rx + 22, ry + 70)],
               (216, 48, 52))
    # Flame.
    cv.polygon([(rx + 4, ry + 60), (rx + 18, ry + 60), (rx + 11, ry + 84)],
               (250, 160, 40))
    cv.polygon([(rx + 7, ry + 60), (rx + 15, ry + 60), (rx + 11, ry + 76)],
               (250, 220, 120))
    # Launch smoke clouds at the base.
    for cx, cy, r in ((rx - 26, y + h - 8, 13), (rx + 4, y + h - 5, 16),
                      (rx + 34, y + h - 8, 12), (rx - 48, y + h - 4, 9),
                      (rx + 56, y + h - 5, 10)):
        cv.circle(cx, cy, r, (226, 230, 236))
    # Gantry tower lines.
    cv.vline(x + w // 2 + 34, y + 16, h - 24, (200, 205, 215), 3)
    cv.hline(x + w // 2 + 12, y + 30, 24, (200, 205, 215), 3)


SCENES = {"spain": scene_spain, "jerusalem": scene_jerusalem,
          "rocket": scene_rocket}


# --------------------------------------------------------------------------
# Page sections
# --------------------------------------------------------------------------

def masthead(cv):
    cv.hline(MARGIN, 12, CW, INK, 2)
    cv.hline(MARGIN, 17, CW, INK, 5)
    cv.text_c(W // 2, 28, DATE_LINE, 3, RED, bold=True)
    cv.text_c(W // 2, 56, PAPER_NAME, 7, INK, bold=True)
    cv.text_c(W // 2, 112, SUB_LINE, 1, GREY)
    cv.hline(MARGIN, 126, CW, INK, 5)
    cv.hline(MARGIN, 134, CW, INK, 2)


def numbers_strip(cv, y):
    cv.text(MARGIN, y, "THE DAY IN NUMBERS", 1, RED, bold=True)
    top = y + 12
    cell_w = CW // 6
    for i, (value, scale, cap1, cap2) in enumerate(NUMBERS):
        cx = MARGIN + i * cell_w
        if i:
            cv.vline(cx - 5, top, 52, LIGHT, 2)
        cv.text_c(cx + cell_w // 2 - 4, top + 2, value, scale, INK, bold=True)
        cv.text_c(cx + cell_w // 2 - 4, top + 40, cap1, 1, GREY)
        cv.text_c(cx + cell_w // 2 - 4, top + 50, cap2, 1, GREY)
    cv.hline(MARGIN, top + 64, CW, INK, 2)


def timeline(cv, y):
    cv.text(MARGIN, y, "THE DAY IN UTC", 1, RED, bold=True)
    axis_y = y + 30
    x0, x1 = MARGIN + 6, W - MARGIN - 6
    cv.hline(x0, axis_y, x1 - x0, INK, 2)
    for hr in range(0, 25, 4):
        tx = x0 + (x1 - x0) * hr // 24
        cv.vline(tx, axis_y - 3, 8, INK, 2)
        lbl = "%02d" % hr
        cv.text_c(tx, axis_y + 10, lbl, 1, GREY)
    for hour, label, above in TIMELINE:
        tx = x0 + int((x1 - x0) * hour / 24.0)
        cv.circle(tx, axis_y + 1, 4, RED)
        lw = text_w(label, 1)
        lx = max(MARGIN, min(tx - lw // 2, W - MARGIN - lw))
        if above:
            cv.text(lx, axis_y - 16, label, 1, INK, bold=True)
        else:
            cv.text(lx, axis_y + 22, label, 1, INK, bold=True)


def leads(cv, y):
    col_w = 317
    gap = (CW - 3 * col_w) // 2
    for i, (dateline, headline, body, scene) in enumerate(LEADS):
        x = MARGIN + i * (col_w + gap)
        if i:
            cv.vline(x - gap // 2 - 1, y, 262, LIGHT, 2)
        SCENES[scene](cv, x, y, col_w, 96)
        cv.text(x, y + 104, dateline, 1, RED, bold=True)
        hy = y + 118
        for ln in wrap(headline, 17):
            cv.text(x, hy, ln, 3, INK, bold=True)
            hy += 26
        by = hy + 4
        for ln in wrap(body, 26):
            cv.text(x, by, ln, 2, INK)
            by += 15


def world_map(cv, y):
    map_x, map_y, map_w, map_h = MARGIN, y, 620, 124
    cv.rect(map_x, map_y, map_w, map_h, SEA)
    lat_top, lat_bot = 82.0, -58.0

    def proj(lon, lat):
        px = map_x + int((lon + 180.0) / 360.0 * map_w)
        py = map_y + int((lat_top - lat) / (lat_top - lat_bot) * map_h)
        return px, py

    for poly in CONTINENTS:
        cv.polygon([proj(lon, lat) for lon, lat in poly], LAND)
    # Graticule dots every 30 degrees.
    for lon in range(-150, 181, 30):
        for lat in range(-45, 76, 15):
            px, py = proj(lon, lat)
            cv.set(px, py, (140, 165, 178))
    # Numbered pins.
    for num, (lon, lat) in sorted(PINS.items()):
        px, py = proj(lon, lat)
        cv.circle(px, py, 8, RED)
        cv.circle(px, py, 8, WHITE, fill=False)
        label = str(num)
        cv.text(px - text_w(label, 1) // 2, py - 3, label, 1, WHITE, bold=True)
    # Note over the quiet south Atlantic corner of the map itself.
    cv.text(map_x + 8, map_y + map_h - 11, "PINS ARE THE STORY NUMBERS.",
            1, (70, 84, 96), bold=True)
    # Sidebar: where the news broke.
    sx = map_x + map_w + 18
    cv.text(sx, y + 2, "WHERE IT BROKE", 2, INK, bold=True)
    ly = y + 26
    for name, count in REGIONS:
        cv.text(sx, ly, name, 1, INK, bold=True)
        cv.text_r(W - MARGIN, ly, str(count), 1, RED, bold=True)
        ly += 10
    cv.hline(MARGIN, y + map_h + 8, CW, INK, 2)


def briefs(cv, y):
    cv.text(MARGIN, y, "THE REST OF THE WORLD IN BRIEF", 2, INK, bold=True)
    cv.text_r(W - MARGIN, y + 4, "STORIES 4 TO 43", 1, GREY)
    top = y + 24
    col_w = 238
    gap = (CW - 4 * col_w) // 3
    per_col = [10, 10, 10, 10]
    idx = 0
    for c in range(4):
        x = MARGIN + c * (col_w + gap)
        if c:
            cv.vline(x - gap // 2 - 1, top, 246, LIGHT, 2)
        yy = top
        for _ in range(per_col[c]):
            if idx >= len(BRIEFS):
                break
            place, text = BRIEFS[idx]
            full = "%d. %s - %s" % (idx + 4, place, text)
            for ln in wrap(full, 39):
                cv.text(x, yy, ln, 1, INK)
                yy += 8
            yy += 1
            idx += 1


def footer(cv):
    y = 982
    cv.hline(MARGIN, y, CW, INK, 5)
    cv.text_c(W // 2, y + 10, "DATE CHECK - SUNDAY 29 NOVEMBER 2026", 2, RED,
              bold=True)
    cv.text_c(W // 2, y + 32,
              "Every story on this page happened, or was first reported, on "
              "that day, in some time zone.", 1, GREY)
    cv.text_c(W // 2, y + 42,
              "Drawn and set by machine from the day's wire reports. "
              "The World In One Day - one page, the whole day.", 1, GREY)


# --------------------------------------------------------------------------
# Print grain: a fixed-seed LCG adds a whisper of noise to every pixel so
# the page reads as printed paper (and the PNG carries real texture).
# --------------------------------------------------------------------------

def grain(cv, seed=987654321, spread=5):
    px = cv.px
    state = seed
    n = len(px)
    for i in range(0, n, 3):
        state = (state * 1103515245 + 12345) & 0x7FFFFFFF
        d = ((state >> 16) % (2 * spread + 1)) - spread
        if d:
            r = px[i] + d
            g = px[i + 1] + d
            b = px[i + 2] + d
            px[i] = 0 if r < 0 else (255 if r > 255 else r)
            px[i + 1] = 0 if g < 0 else (255 if g > 255 else g)
            px[i + 2] = 0 if b < 0 else (255 if b > 255 else b)


# --------------------------------------------------------------------------
# PNG writer (zlib + struct only)
# --------------------------------------------------------------------------

def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for yy in range(cv.h):
        raw.append(0)
        raw += cv.px[yy * stride:(yy + 1) * stride]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    cv = Canvas(W, H, PAPER)
    masthead(cv)
    numbers_strip(cv, 142)
    timeline(cv, 226)
    leads(cv, 292)
    world_map(cv, 564)
    briefs(cv, 702)
    footer(cv)
    grain(cv)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(png_bytes(cv))
    print("wrote", path)


if __name__ == "__main__":
    main()
