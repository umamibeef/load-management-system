#!/usr/bin/env python3
"""Draws the base unit: docs/images/base-box.svg (the box, to scale) and docs/images/diagram-base.svg (the wiring diagram for the inside of the door) and docs/images/diagram-trunk.svg (one trunk cable, end to end). Run: python3 make_base.py
Both sit on a grid (grid.py). In base-box one square is 10 mm, and sizes are rounded to 5 mm. French terms: TERMIUM Plus where it has them."""
import os
from grid import Page
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE + "/../docs/images")
RED, NEU, GRN, LOW, GND, INK, SOFT = "#c62828", "#7a7a7a", "#2e7d32", "#1565c0", "#37474f", "#1f2933", "#5b6770"
B_ = dict(w="bold")
PARTS = [("T1", "PoE splitter, TRENDnet TI-SG104, set to 24 V", "séparateur PoE, réglé à 24 V"), ("G1", "backup battery, Phoenix STEP-UPS 1081430", "batterie de secours"),
    ("F1", "protection of the four cables, Phoenix CBMC E4 2906031", "protection des quatre câbles"), ("F2", "protection of the controller, Phoenix PTCB E1 1135751", "protection du contrôleur"),
    ("A1", "controller, Waveshare ESP32-S3-POE-ETH-8DI-8DO", "contrôleur"), ("X1", "terminals, Phoenix PT 1,5/S-QUATTRO", "bornes"),
    ("PoE", "network cable from a 90 W PoE switch port", "câble réseau, port PoE de 90 W"), ("XS1–XS4", "M12 sockets for the trunk cables", "prises M12 des câbles de 24 V")]

def layout():
    g = Page(91, 54); t, box = g.text, g.box
    def part(x, y, X, Y, n, f, size=()): box(x, y, X, Y, f); t((x+X)/2, (y+Y)/2+(0 if size else .3), n, 17, "middle", **B_); [t((x+X)/2, (y+Y)/2+1+i, s, 13, "middle") for i, s in enumerate(size)]
    rail = lambda x, X, y: box(x, y-1.5, X, y+2, "#cfd8dc", "#90a4ae", 1)
    t(3, 3, "The base unit", 26, **B_); t(3, 4.7, "Front view with the door open. To scale: one square of the grid is 10 mm. Sizes in mm.", 16, c=SOFT)
    t(3, 7.7, "Box, 450 wide, 350 high, 160 deep", 19, **B_); t(3, 8.6, "Nothing inside is above 60 V", 14, c=SOFT)
    box(3, 9.5, 48, 44.5, "#eceff1", w=3); box(4.5, 11, 46.5, 43, "#fff", "#90a4ae")
    rail(5, 46, 25); part(6, 20.5, 23.5, 29.5, "A1", "#e3f2fd", ("controller, 175 x 90",)); part(23.5, 20.5, 34.5, 29.5, "G1", "#fff3e0", ("backup battery", "108 x 90")); part(34.5, 20.5, 38, 29.5, "F1", "#bbdefb"); box(38, 19.5, 38.5, 30, "#bbdefb"); t(38.3, 18.7, "F2", 15, "middle", **B_); part(38.5, 22, 42, 28, "X1", "#eceff1"); part(42, 20, 45, 30.5, "T1", "#fffde7")
    for x in (5.5, 45): box(x, 23, x+.5, 27.5, "#b0bec5")
    box(7, 34, 44, 37, "#f5f5f5", "#90a4ae"); t(25.5, 35.8, "wire duct", 14, "middle", SOFT)
    for x, n in ((9, "XS1"), (16, "XS2"), (23, "XS3"), (30, "XS4")): box(x-1, 44.5, x+1, 46.5, "#546e7a"); t(x, 47.7, n, 15, "middle", **B_)
    box(36, 44.5, 38, 46.5, "#cfd8dc"); t(37, 47.7, "signal", 14, "middle"); box(39, 44.5, 41, 46.5, "#a5d6a7"); t(40, 47.7, "ground", 14, "middle"); box(42, 44.5, 44, 46.5, "#90a4ae"); t(43, 47.7, "PoE", 15, "middle", **B_)
    t(3, 50, "XS1 to XS4: cables to the remote units. Signal: the shed contact. Ground: to the house ground. PoE: the network cable", 15)
    # the network cable
    t(54, 7.7, "At the network switch", 19, **B_); t(54, 8.6, "Switch and router stay powered in an outage", 14, c=SOFT)
    part(58, 12, 80, 19, "PoE switch", "#eceff1", ("port with 90 W PoE",)); g.wire(INK, (58, 15.5), (51, 15.5), (51, 45.5), (44, 45.5), w=3)
    box(54, 27, 89, 43.5, "#f7f9fa", "#b0bec5"); t(55, 28.7, "PARTS", 16, **B_)
    for i, (n, e, _) in enumerate(PARTS): t(55, 30.6+i*1.6, n, 15, **B_); t(59.5, 30.6+i*1.6, e[0].upper()+e[1:], 15)
    return g

def wiring():
    g = Page(126, 72); t, p, box, term = g.text, g.wire, g.box, g.term
    box(1, 1, 125, 71, w=3); box(1, 1, 125, 5, "#eef2f4", w=3)
    t(2, 2.7, "WIRING DIAGRAM / SCHÉMA DE CÂBLAGE", 26, **B_); t(2, 4.2, "LMS-B", 17); t(124, 2.7, "Base unit / Unité de base", 26, "end", **B_); t(124, 4.2, "24 V DC, 2.3 A", 17, "end")
    box(9, 9, 112, 53.5, "#f7fafd", INK, 2.5); t(9, 8, "Inside the box / Dans le boîtier", 18, **B_)
    # shed signal
    p(RED, (4, 11), (41, 11), (41, 15), (44, 15)); p(LOW, (4, 18), (14, 18)); g.contact(4, 14.5, LOW, True, g=.55, h=.95); p(LOW, (4, 11), (4, 14)); p(LOW, (4, 15), (4, 18)); term(4, 11); term(4, 18)
    t(2, 21, "Shed signal", 15, **B_); t(2, 22, "Signal de", 13, c=SOFT); t(2, 22.9, "délestage", 13, c=SOFT); t(2, 24.5, "closed: may run", 12); t(2, 25.3, "fermé : marche", 12, c=SOFT); t(2, 26.6, "open: shed", 12); t(2, 27.4, "ouvert : délestage", 12, c=SOFT)
    # 24 V
    p(RED, (34, 17), (44, 17)); p(RED, (48, 16), (60, 16))
    for i, y in enumerate((20, 22, 24, 26)): p(RED, (55, y), (60, y)); t(54.5, y+.3, f"XS{i+1}: 2", 13, "end")
    p(RED, (68, 14), (76, 14)); p(RED, (68, 21), (76, 21)); p(RED, (90, 20), (99, 20), w=4)
    # GND
    for y in (29, 31, 33): p(GND, (34, y), (44, y))
    p(GND, (68, 31), (69, 31), (69, 35.5), (57, 35.5), (57, 29), (48, 29)); p(GND, (68, 16), (70.5, 16), (70.5, 37), (56, 37), (56, 31), (48, 31)); p(GND, (76, 34), (72, 34), (72, 38.5), (55, 38.5), (55, 33), (48, 33)); p(GND, (90, 24), (99, 24), w=4)
    p(GRN, (48, 39), (50, 39), (50, 39.5), w=3); g.ground(50, 39.5, GRN); t(51, 40.4, "plate and house ground", 12); t(51, 41.3, "plaque et terre de la maison", 12, c=SOFT)
    # CAN
    p(LOW, (34, 35), (39, 35), (39, 42), (44, 42)); p(LOW, (34, 37), (37, 37), (37, 48), (44, 48)); p(LOW, (44, 44), (42, 44), (42, 46), (44, 46)); box(41.5, 44.5, 42.5, 45.5); t(41, 45.3, "120 Ω", 14, "end")
    # A1
    box(14, 13, 34, 38, "#fffdf2", w=2.5); t(23, 21.5, "A1", 18, "middle", **B_); t(23, 22.8, "controller / contrôleur", 15, "middle"); term(18, 38); t(18, 37.2, "Ethernet", 13, "middle")
    for y, s in ((17, "24 V +"), (29, "24 V −"), (31, "COM"), (33, "CAN GND"), (35, "CANH"), (37, "CANL")): term(34, y); t(33.4, y+.3, s, 13, "end")
    term(14, 18); t(14.6, 18.3, "DI1", 13)
    # X1
    box(44, 13, 48, 19, "#eceff1", w=2.5); box(44, 27, 48, 50, "#eceff1", w=2.5); t(46, 12.3, "X1", 17, "middle", **B_)
    for a, b in ((14, 18), (28, 40), (41, 45), (45, 49)): box(44.5, a, 47.5, b, "#fff", "#90a4ae", 1.5, edge=False)
    for y, s in ((16, "+"), (34, "GND"), (43, "H"), (47, "L")): t(46, y+.3, s, 14, "middle")
    for y, s in ((35, "3"), (37, "1"), (43, "4"), (47, "5")): term(48, y); t(48.6, y+.3, f"XS1–XS4: {s}", 13)
    for q in ((44, 15), (44, 17), (48, 16), (44, 29), (44, 31), (44, 33), (48, 29), (48, 31), (48, 33), (48, 39), (44, 42), (44, 44), (44, 46), (44, 48)): term(*q)
    # F2, F1
    box(60, 12, 68, 17); t(64, 14.3, "F2", 17, "middle", **B_); t(64, 15.4, "1 A", 14, "middle"); term(60, 16); term(68, 14); term(68, 16); t(60.6, 16.3, "OUT", 13); t(67.4, 14.3, "IN", 13, "end"); t(67.4, 16.3, "GND", 13, "end")
    box(60, 18.5, 68, 33); t(64, 25.5, "F1", 17, "middle", **B_); t(64, 26.7, "4 × 1 A", 14, "middle"); term(68, 21); term(68, 31); t(67.4, 21.3, "IN+", 13, "end"); t(67.4, 31.3, "IN−", 13, "end"); [(term(60, y), t(60.6, y+.3, str(i+1), 13)) for i, y in enumerate((20, 22, 24, 26))]
    # G1
    box(76, 12, 90, 40, "#fff3e0", w=2.5); t(83, 24.5, "G1", 18, "middle", **B_); t(83, 25.8, "backup battery", 15, "middle"); t(83, 26.8, "batterie de secours", 14, "middle"); t(83, 29.5, "Set the dial to ∞", 13, "middle", SOFT); t(83, 30.4, "Régler le sélecteur à ∞", 13, "middle", SOFT)
    p(LOW, (80, 12), (80, 14), (86, 14), (86, 12)); term(80, 12); term(86, 12); t(80, 11.3, "R1", 13, "middle"); t(86, 11.3, "R2", 13, "middle"); t(83, 15.2, "link stays in / laisser le cavalier", 12, "middle", SOFT)
    for y, s in ((14, "+"), (21, "+"), (34, "−")): term(76, y); t(76.6, y+.3, s, 15)
    t(76.6, 19.5, "OUT", 13); t(89.4, 18.5, "IN", 13, "end")
    for y, s in ((20, "+"), (24, "−")): term(90, y); t(89.4, y+.3, s, 15, "end")
    # PoE splitter and switch
    box(99, 12, 110, 32, "#fffde7", w=2.5); t(104.5, 15, "T1", 18, "middle", **B_); t(104.5, 16.3, "PoE splitter", 15, "middle"); t(104.5, 17.3, "séparateur PoE", 14, "middle", SOFT); t(104.8, 26.5, "DIP 1 down, DIP 2 up", 12, "middle"); t(104.8, 27.4, "DIP 1 en bas, DIP 2 en haut", 12, "middle", SOFT)
    for y, s in ((20, "24 V +"), (24, "24 V −")): term(99, y); t(99.6, y+.3, s, 14)
    term(110, 22); t(109.4, 22.3, "PoE IN", 13, "end"); term(104, 32); t(104, 31.2, "DATA", 13, "middle")
    p(INK, (110, 22), (115, 22), w=5); box(115, 17, 124, 27, "#fff", w=2.5); t(119.5, 20, "PoE switch", 15, "middle", **B_); t(119.5, 21, "90 W port", 14, "middle"); t(119.5, 23, "Commutateur", 13, "middle", SOFT); t(119.5, 23.9, "port PoE de 90 W", 13, "middle", SOFT)
    p(INK, (104, 32), (104, 52), (18, 52), (18, 38), w=4); t(91, 51.3, "network data / données réseau", 13, "middle")
    # sockets
    box(62, 41.5, 83, 50.5, "#fff", SOFT); t(62.8, 43, "XS1–XS4, M12, pins / broches", 15, **B_)
    for i, s in enumerate(("1 shield / blindage", "2 &#160;+24 V", "3 GND", "4 CANH", "5 CANL")): t(62.8, 44.5+i*1.2, s, 14)
    # key and warning
    box(2, 55, 124, 57, "#eef2f4"); t(2.6, 56.3, "PARTS / PIÈCES", 16, **B_)
    for i, (n, e, f) in enumerate(PARTS): x = 2.6+i//4*63; t(x, 58.4+i % 4*1.3, n, 15, **B_); t(x+5, 58.4+i % 4*1.3, f"{e} / {f}", 14)
    box(2, 64, 124, 69, "#fff", "#d98200", 3); t(2.8, 65.3, "⚠ WARNING / AVERTISSEMENT", 18, **B_)
    t(2.8, 66.7, "The battery keeps the 24 V on when the network cable is unplugged. To turn everything off: turn the dial of G1 to Service, then unplug the network cable from T1.", 15.5)
    t(2.8, 68, "La batterie maintient le 24 V quand le câble réseau est débranché. Pour tout couper : réglez le sélecteur de G1 à Service, puis débranchez le câble réseau de T1.", 15.5)
    return g

def trunk():
    g = Page(120, 65); t, p, box, term = g.text, g.wire, g.box, g.term; Y = (14, 25, 29, 35, 40); C = (RED, GND, GRN, LOW, LOW)
    box(1, 1, 119, 64, w=3); box(1, 1, 119, 5, "#eef2f4", w=3)
    t(2, 2.7, "ONE TRUNK CABLE, END TO END / UN CÂBLE, D'UN BOUT À L'AUTRE", 26, **B_); t(2, 4.2, "24 V and CAN. Every trunk cable is wired like this / 24 V et CAN. Tous les câbles ont ce câblage", 17)
    box(3, 9, 46, 49, "#f7fafd", INK, 2.5); t(3, 8, "Base unit / Unité de base", 18, **B_); box(84, 9, 113, 49, "#f7fafd", INK, 2.5); t(84, 8, "Remote unit / Unité distante", 18, **B_)
    for y, c in zip(Y, C): p(c, (34, y), (44, y)); p(c, (86, y), (92, y)); p(c, (105, y), (111, y))
    # into the blocks
    p(RED, (18, 14), (26, 14)); p(GND, (18, 25), (26, 25)); t(17.5, 14.3, "G1, backup battery: +", 14, "end"); t(17.5, 15.2, "batterie de secours", 13, "end", SOFT); t(17.5, 25.3, "G1, backup battery: −", 14, "end"); t(17.5, 26.2, "batterie de secours", 13, "end", SOFT)
    p(GND, (11, 33), (11, 29), (26, 29)); p(LOW, (18, 35), (26, 35)); p(LOW, (18, 42), (26, 42)); p(LOW, (26, 37), (24, 37), (24, 40), (26, 40)); box(23.5, 37.5, 24.5, 39.5); t(23, 38.8, "120 Ω", 14, "end")
    box(5, 33, 18, 46, "#fffdf2", w=2.5); t(10, 38, "A1", 17, "middle", **B_); t(10, 39.2, "controller", 14, "middle"); t(10, 40.1, "contrôleur", 13, "middle", SOFT); t(11.5, 43.9, "second 120 Ω inside: jumper on", 12, "middle"); t(11.5, 44.8, "deuxième 120 Ω : cavalier en place", 12, "middle", SOFT)
    term(11, 33); t(11, 34.3, "CAN GND", 13, "middle"); term(18, 35); term(18, 42); t(17.4, 35.3, "CANH", 13, "end"); t(17.4, 42.3, "CANL", 13, "end")
    for y, Z, a, b in ((12, 21.5, "F1", "1 A each"), (23.5, 32.5, "GND", ""), (33.5, 38.5, "H", ""), (38.5, 43.5, "L", "")): box(26, y, 34, Z, "#bbdefb" if a == "F1" else "#eceff1", w=2); t(30, (y+Z)/2+.3, a, 16, "middle", **B_); b and t(30, (y+Z)/2+1.4, b, 13, "middle")
    for q in ((26, 14), (26, 25), (26, 29), (26, 35), (26, 37), (26, 40), (26, 42)): term(*q)
    for y in Y: term(34, y)
    for y, s in ((16, "XS2: 2"), (18, "XS3: 2"), (20, "XS4: 2"), (27, "XS2–XS4: 3"), (31, "XS2–XS4: 1"), (37, "XS2–XS4: 4"), (42, "XS2–XS4: 5")): term(34, y); t(34.6, y+.3, s, 13)
    t(25.5, 17, "+24 V", 13, "end"); t(25.5, 31, "bridged", 13, "end"); t(25.5, 31.9, "pontées", 13, "end", SOFT)
    # the cable: a pair for power, a pair for CAN, and the shield around both
    box(57, 23, 73, 37, "#eceff1", GRN, 3, dash=True)
    p(GRN, (48, 29), (57, 29)); p(GRN, (73, 29), (82, 29))
    for c, a, x, y in ((RED, 14, 54, 26), (GND, 25, 52, 27), (LOW, 35, 54, 32), (LOW, 40, 55.5, 33)): X = {54: 76, 52: 78, 55.5: 74.5}[x]; p(c, (48, a), (x, a), (x, y), (58, y)); p(c, (72, y), (X, y), (X, a), (82, a))
    for y, c, d in ((26, RED, GND), (32, LOW, LOW)):
        for k, col in ((0, c), (1, d)): g.mark(col, *[(58+14/16*i, y+((i//2+k) % 2 if i % 2 == 0 else ((i//2+k) % 2))) for i in range(17)])
    t(65, 25, "twisted pair / paire torsadée", 13, "middle"); t(65, 31, "twisted pair, 120 Ω / paire torsadée", 13, "middle"); t(65, 35.6, "shield / blindage", 13, "middle", GRN)
    t(65, 21.9, "Cable, up to 100 m / Câble, 100 m au plus", 15, "middle", **B_);
    # the two connectors and the board
    for x, n, lx, an in ((44, "XS1", 45.5, "end"), (82, "IN / ENTRÉE", 84.5, "start"), (111, "OUT / SORTIE", 112.5, "end")):
        box(x, 12, x+4, 43, "#546e7a"); t(lx, 11, n, 15, an, **B_)
        for y, k in zip(Y, "23145"): term(x, y); term(x+4, y); t(x+2, y+.35, k, 17, "middle", "#fff", "bold")
    box(92, 12, 105, 46, "#fffdf2", w=2.5); t(98.5, 18.5, "LMS-C", 18, "middle", **B_); t(98.5, 19.8, "controller", 14, "middle"); t(98.5, 20.7, "contrôleur", 13, "middle", SOFT); t(98.5, 31.6, "TRUNK plug: two wires", 12, "middle"); t(98.5, 32.4, "in each clamp", 12, "middle"); t(98.5, 33.3, "deux fils par borne", 12, "middle", SOFT)
    for y, s in zip(Y, ("2 24V", "3 GND", "1 SHLD", "4 CANH", "5 CANL")): g.mark(INK, (92, y), (95.5, y), w=1.5); g.mark(INK, (101.5, y), (105, y), w=1.5); term(92, y); term(105, y); t(98.5, y+.3, s, 14, "middle")
    t(98.5, 43, "echo absorber on the board", 13, "middle"); t(98.5, 43.9, "120 Ω + 4.7 nF", 13, "middle"); t(98.5, 44.8, "absorbeur sur la carte", 13, "middle", SOFT)
    for i, (e, f) in enumerate((("CAN ends at the base unit: two 120 Ω across H and L, one in A1 and one on the terminals. Add no resistor in a remote unit.", "Le CAN se termine à l'unité de base : deux 120 Ω entre H et L, une dans A1 et une sur les bornes. N'ajoutez aucune résistance dans une unité distante."),
        ("The shield joins GND at the base unit only. Connect it to pin 1 at both ends of every cable. Keep +24 V and GND on one pair, and CANH and CANL on the other.", "Le blindage est relié au GND à l'unité de base seulement. Reliez-le à la broche 1 aux deux extrémités de chaque câble. Gardez le +24 V et le GND sur une paire, CANH et CANL sur l'autre."),
        ("The next remote unit plugs into OUT, with the same kind of cable. On the last one, close OUT with an M12 cap. Never join wires along a cable, and never form a loop.", "L'unité suivante se branche à SORTIE, avec le même type de câble. À la dernière, fermez SORTIE avec un capuchon M12. Ne raccordez jamais de fils le long d'un câble et ne formez jamais de boucle."))):
        y = 52.5+i*3.5; t(3, y, f"{i+1}", 18, **B_); t(5, y-.3, e, 15.5); t(5, y+.8, f, 14, c=SOFT)
    return g

if __name__ == "__main__": layout().save("base-box.svg"); wiring().save("diagram-base.svg"); trunk().save("diagram-trunk.svg")
