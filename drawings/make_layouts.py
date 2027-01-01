#!/usr/bin/env python3
"""The ways to run the trunk cables, and the two connectors on each box. Writes docs/images/cable-layouts.svg. Run: python3 drawings/make_layouts.py"""
import os
from grid import Page, INK
BLUE, GREY = "#0b6a8f", "#5f6b76"
p = Page(66, 39); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../docs/images/cable-layouts.svg")
def base(x): p.box(x, 6, x+4, 18, INK); p.text(x+2, 11.7, "Base unit", 14, "middle", "#fff", "bold"); p.text(x+2, 12.8, "Unité de base", 11, "middle", "#fff")
def sockets(x):
    for y in (7.5, 10.5, 13.5, 16.5): p.term(x+4, y)
def unit(x, y, n): p.box(x, y, x+2, y+2); p.text(x+1, y+1.35, str(n), 18, "middle", w="bold")
def link(x, y, n, last):   # a box with the cable going in, and out unless it is the last
    unit(x, y-1, n); p.term(x, y)
    if not last: p.term(x+2, y)
def head(x, en, fr, a, b): p.text(x, 2, en, 20, w="bold"); p.text(x, 3.2, fr, 15, c=GREY); p.text(x, 20, a, 14); p.text(x, 21, b, 14, c=GREY)
head(1, "Star", "Étoile", "One cable to each box", "Un câble pour chaque boîtier")
base(1)
for n, y in enumerate((7.5, 10.5, 13.5, 16.5), 1): p.wire(BLUE, (5, y), (15, y), w=4); unit(15, y-1, n)
sockets(1)
head(22, "Chain", "Chaîne", "The cable goes on from box to box", "Le câble continue d'un boîtier à l'autre")
base(22); p.wire(BLUE, (26, 7.5), (40, 7.5), w=4)
for n, x in enumerate((28, 32, 36, 40), 1): link(x, 7.5, n, n == 4)
sockets(22)
head(45, "Mixed", "Mixte", "Any combination of the two", "Toute combinaison des deux")
base(45); p.wire(BLUE, (49, 7.5), (60, 7.5), w=4); unit(60, 6.5, 1)
p.wire(BLUE, (49, 13.5), (60, 13.5), w=4)
for n, x in enumerate((52, 56, 60), 2): link(x, 13.5, n, n == 4)
sockets(45)
# ---- the two connectors
p.raw('<path d="M20 450H1300" stroke="#c9d1d8" stroke-width="2"/>')
p.text(1, 24.7, "Two connectors on each box", 20, w="bold"); p.text(1, 25.9, "Deux connecteurs sur chaque boîtier", 15, c=GREY)
p.box(20, 24, 34, 32, "#eef1f4"); p.text(27, 25.7, "Remote unit", 17, "middle", w="bold"); p.text(27, 26.8, "Unité à distance", 14, "middle", GREY)
p.wire(BLUE, (8, 35), (23, 35), (23, 29), (25, 29), w=6); p.wire(BLUE, (29, 29), (31, 29), (31, 35), (46, 35), w=6)
p.box(25, 28, 29, 30, "#3f9b4b"); p.text(27, 29.3, "TRUNK", 14, "middle", "#fff", "bold")
p.term(23, 32, 8); p.term(31, 32, 8); p.text(22.3, 31.3, "IN", 14, "end", w="bold"); p.text(31.7, 31.3, "OUT", 14, w="bold")
p.text(8, 34.2, "From the base unit or the box before", 14); p.text(8, 36.4, "De l'unité de base ou du boîtier précédent", 13, c=GREY)
p.text(46, 34.2, "To the next box", 14, "end"); p.text(46, 36.4, "Vers le boîtier suivant", 13, "end", GREY)
p.text(48, 26, "To take a controller out, pull its TRUNK", 14); p.text(48, 27, "plug. The boxes after it stay on.", 14)
p.text(48, 28.2, "Pour retirer un contrôleur, débranchez sa", 13, c=GREY); p.text(48, 29.1, "fiche TRUNK. Les boîtiers suivants restent", 13, c=GREY); p.text(48, 30, "sous tension.", 13, c=GREY)
p.text(48, 32, "To take a whole box out, plug its two", 14); p.text(48, 33, "cables into each other.", 14)
p.text(48, 34.2, "Pour retirer tout le boîtier, branchez ses", 13, c=GREY); p.text(48, 35.1, "deux câbles l'un dans l'autre.", 13, c=GREY)
p.save(OUT)
