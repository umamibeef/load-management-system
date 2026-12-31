#!/usr/bin/env python3
"""Draws the wiring diagrams that go inside the box, one for each type of load: docs/images/diagram-*.svg. Run: python3 make_diagrams.py
Left: how the parts are wired, terminal to terminal, in the same order as the box. All of it sits on a grid (grid.py). Right: the same circuit as a schematic. In SHEETS, English|French; no bar means that it reads the same in both. French terms: TERMIUM Plus where it has them."""
import os
from grid import Page
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE + "/../docs/images")
RED, PUR, NEU, GRN, LOW, INK, SOFT = "#c62828", "#6a1b9a", "#7a7a7a", "#2e7d32", "#1565c0", "#1f2933", "#5b6770"
MARK = "Use the torque marked on the contactor|Serrer au couple indiqué sur le contacteur"
WIRE, SIZE, LEGS = "Copper, sized for the breaker|Cuivre, calibre selon le disjoncteur", "☐ DP40C3P-2, ≤ 40 A &#160; &#160; ☐ DP60C3P-2, > 40 A", "L1 + L2"

SHEETS = {
 "120v": dict(en="120 V load", fr="Charge de 120 V", ex="Freezer, sump pump, lights / Congélateur, pompe de puisard, éclairage", v240=0, n=1, load="plain", rows=(
    ("Breaker", "Disjoncteur", "1-pole, 15 or 20 A|Unipolaire, 15 ou 20 A"), ("Contactor K1", "Contacteur", "ABB DP30C3P-1, 120 V coil|ABB DP30C3P-1, bobine de 120 V"), ("Largest load", "Charge maximale", "The breaker's rating. 80% of it when it runs 3 hours or more|Calibre du disjoncteur. 80 % si elle fonctionne 3 heures ou plus"),
    ("Circuit wire", "Fil du circuit", "Copper: 14 AWG at 15 A, 12 AWG at 20 A|Cuivre : 14 AWG à 15 A, 12 AWG à 20 A"), ("Leg", "Phase", "☐ L1 &#160; &#160; ☐ L2"))),
 "heating": dict(en="240 V heating load", fr="Charge chauffante de 240 V", ex="Water heater, baseboard heaters / Chauffe-eau, plinthes chauffantes", v240=1, n=0, load="heat", rows=(
    ("Breaker", "Disjoncteur", "2-pole, 15 to 60 A|Bipolaire, 15 à 60 A"), ("Contactor K1", "Contacteur", SIZE), ("Largest load", "Charge maximale", "80% of the breaker's rating when it runs 3 hours or more|80 % du calibre du disjoncteur si elle fonctionne 3 heures ou plus"),
    ("Circuit wire", "Fil du circuit", WIRE), ("Leg", "Phase", LEGS))),
 "motor": dict(en="240 V motor load", fr="Charge à moteur de 240 V", ex="Heat pump, pump, compressor / Thermopompe, pompe, compresseur", v240=1, n=0, load="motor", rows=(
    ("Breaker", "Disjoncteur", "2-pole, 15 to 60 A, as on the load's nameplate|Bipolaire, 15 à 60 A, selon la plaque signalétique"), ("Contactor K1", "Contacteur", "☐ DP40C3P-2: 40 A running, 240 A starting|40 A en marche, 240 A au démarrage"), ("", "", "☐ DP60C3P-2: 60 A running, 360 A starting|60 A en marche, 360 A au démarrage"),
    ("Circuit wire", "Fil du circuit", "Copper, as on the load's nameplate|Cuivre, selon la plaque signalétique"), ("Leg", "Phase", LEGS))),
 "ev": dict(en="Electric vehicle charging station", fr="Borne de recharge pour véhicules électriques", ex="Wired in, or on a receptacle without neutral / Raccordée, ou sur une prise sans neutre", v240=1, n=0, load="ev", rows=(
    ("Breaker", "Disjoncteur", "2-pole, up to 60 A|Bipolaire, 60 A au plus"), ("Contactor K1", "Contacteur", SIZE), ("Largest load", "Charge maximale", "80% of the breaker: 48 A on 60 A, 32 A on 40 A|80 % du disjoncteur : 48 A sur 60 A, 32 A sur 40 A"),
    ("Circuit wire", "Fil du circuit", WIRE), ("Leg", "Phase", LEGS))),
 "range": dict(en="240 V range or dryer, with neutral", fr="Cuisinière ou sécheuse de 240 V, avec neutre", ex="Any 240 V load with a neutral / Toute charge de 240 V avec neutre", v240=1, n=1, load="range", rows=(
    ("Breaker", "Disjoncteur", "2-pole, 30 to 60 A|Bipolaire, 30 à 60 A"), ("Contactor K1", "Contacteur", SIZE), ("Neutral", "Neutre", "Straight through its terminal. Never switched|Passe directement par sa borne. Jamais coupé"),
    ("Circuit wire", "Fil du circuit", WIRE), ("Leg", "Phase", LEGS))),
}

def draw(key, d):
    g = Page(100, 70); v240, ntr = d["v240"], d["n"]; C2 = PUR if v240 else NEU; motor = key == "motor"; both = v240 and ntr
    t, p, box, term, dot = g.text, g.wire, g.box, g.term, g.dot; B_ = dict(w="bold")
    box(1, 1, 99, 69, w=3); box(1, 1, 99, 5, "#eef2f4", w=3)
    t(2, 2.7, "WIRING DIAGRAM / SCHÉMA DE CÂBLAGE", 26, **B_); t(2, 4.2, "LMS-R &#160; &#160; Channel / Canal: ______", 17)
    t(98, 2.7, f"{d['en']} / {d['fr']}", 26, "end", **B_); t(98, 4.2, d["ex"], 17, "end")
    # ---- wiring, left. One column for each big wire, one row for each pair of terminals
    G, N, L2, L1 = 5, (8 if v240 else 10) if ntr else None, 12 if v240 else None, 16; hot = [(L1, RED, "L1")] + ([(L2, PUR, "L2")] if v240 else [])
    box(2, 13, 52, 47, "#fff7f5", "none"); box(52, 13, 65, 47, "#f2f7fc", "none"); box(2, 13, 65, 47, "none", SOFT, dash=True); p(SOFT, (52, 13), (52, 47), w=4)
    t(19, 46.3, "Inside the box / Dans le boîtier", 15, c=SOFT); t(51.3, 46.3, "LINE VOLTAGE / TENSION DU SECTEUR", 15, "end", RED, "bold"); t(64.5, 46.3, "24 V, CLASS 2 / CLASSE 2", 15, "end", LOW, "bold"); t(52, 12.6, "partition / cloison", 15, "middle", SOFT)
    box(2, 6, 18, 11, dash=True, c=SOFT); t(19, 7, "Panel / Panneau", 17, **B_); t(19, 8.2, f"{'2' if v240 else '1'}-pole breaker / Disjoncteur {'bipolaire' if v240 else 'unipolaire'}"); t(19, 9.4, "Breaker no. / N° ______    ______ A")
    for x, c, n in hot:
        p(c, (x, 6), (x, 7), w=6); p(c, (x, 9), (x, 21), w=6); term(x, 7); term(x, 9); g.raw(f'<path d="M{x*20+10} 138Q{x*20+30} 160 {x*20+10} 182" fill="none" stroke="{INK}" stroke-width="3"/>'); t(x-.5, 10.6, n, 17, "end", c, "bold")
    if v240: p(INK, (13, 8), (17, 8), w=1.5, dash=True)
    p(GRN, (G, 8), (G, 24), w=5); p(GRN, (G, 26), (G, 49), w=5); box(G-1, 7, G+1, 8, GRN); t(G-.5, 10.6, "G", 17, "end", GRN, "bold")
    box(G-1, 23, G+1, 27, "#e8f5e9", GRN); p(GRN, (G, 24), (G, 26), w=4); term(G, 24); term(G, 26); p(GRN, (4, 25), (3, 25), (3, 28), w=3); g.ground(3, 28, GRN); t(3.1, 29.6, "plate", 13, "middle"); t(3.1, 30.4, "plaque", 13, "middle")
    if ntr:
        p(NEU, (N, 8), (N, 21), w=6); p(NEU, (N, 27), (N, 49), w=6); box(N-1, 7, N+1, 8, NEU); t(N-.5, 10.6, "N", 17, "end", NEU, "bold"); box(N-1, 20, N+1 if v240 else 13, 28, "#f3f3f3", NEU); p(NEU, (N, 21), (N, 27), w=5); t(N+.4, 29, "TB", 15, **B_)
        if not v240: p(NEU, (10, 21), (12, 21), w=5); term(11, 21); term(12, 21)
        term(N, 21); term(N, 27)
    box(10 if v240 else 14, 20, 26, 32, "#fffdf2", w=2.5); t(26, 18.5, "Contactor", 17, "end", **B_); t(26, 19.5, "Contacteur K1", 17, "end", **B_)
    for x, c, n in hot: p(c, (x, 21), (x, 31), w=6); g.contact(x, 26, c, True, g=.55, h=.95); p(INK, (x, 21), (x+1, 21), w=4); term(x, 21); term(x, 31); term(x+1, 21, 5); p(c, (x, 31), (x, 49), w=6); term(x, 31)
    if v240: p(INK, (13, 26), (15, 26), w=1.5, dash=True)
    p(INK, (17, 26), (19, 26), (19, 30), (21, 30), w=1.5, dash=True)
    p(INK, (26, 23), (23, 23), (23, 27), (26, 27)); g.coil(23, 25, "K1"); term(26, 23); term(26, 27); t(25.5, 22.7, "A2", 15, "end"); t(25.5, 28, "A1", 15, "end")
    p(INK, (26, 29), (22, 29), (22, 31), (26, 31)); g.contact(22, 30, vert=True, nc=True); term(26, 29); term(26, 31); t(25.5, 30.3, "NC", 15, "end")
    # taps, fuses, voltage sensor
    p(RED, (17, 21), (17, 17), (29, 17)); p(RED, (33, 17), (42, 17), dash=True); p(RED, (33, 17), (33, 19), (36, 19), (36, 21))
    if v240: p(PUR, (13, 21), (13, 15), (29, 15)); p(PUR, (33, 15), (42, 15), dash=True); p(PUR, (33, 15), (33, 14), (28, 14), (28, 23), (26, 23)); g.fuse(29, 15, 33, PUR, "F2")
    else: p(NEU, (12, 21), (12, 15), (42, 15), dash=True); p(NEU, (11, 21), (11, 14), (28, 14), (28, 23), (26, 23)); term(11, 21); term(12, 21)
    g.fuse(29, 17, 33, RED, "F1"); [term(x+1, 21, 5) for x, *_ in hot]; term(26, 23)
    box(42, 14, 48, 18, dash=True); t(45, 15.8, "T1", 17, "middle", **B_); t(45, 16.8, "voltage / tension", 14, "middle")
    for x, y, s, f, a, e in ((42, 15, "blue", "bleu", "end", -.5), (42, 17, "brown", "brun", "end", -.5), (48, 15, "white", "blanc", "start", .5), (48, 17, "black", "noir", "start", .5)): z = y-1.2 if y == 15 else y+.8; t(x+e, z, s, 14, a); t(x+e, z+.8, f, 14, a)
    # override switch and relay
    for y in (21, 27): p(RED, (36, y), (41, y))
    p(RED, (36, 27), (26, 27)); term(26, 27); box(35, 20, 37, 28); g.mark(INK, (36, 21), (36, 22.5)); g.mark(INK, (36, 27), (36, 25.5), (36.8, 22.7)); term(36, 21); term(36, 27); t(34.5, 23.4, "S1", 17, "end", **B_); t(34.5, 24.4, "override switch", 13, "end"); t(34.5, 25.3, "commande man.", 13, "end")
    box(41, 20, 49, 28); t(45, 19.6, "Relay / Relais K2", 16, "middle", **B_); p(INK, (41, 21), (43, 21), (43, 27), (41, 27)); g.contact(43, 24, vert=True); p(INK, (49, 21), (47, 21), (47, 27), (49, 27)); g.coil(47, 24, "K2")
    for x, y, s, a, e in ((41, 21, "11", "end", -.5), (41, 27, "14", "end", -.5), (49, 21, "A1", "start", .5), (49, 27, "A2", "start", .5)): t(x+e, y-.4, s, 15, a)
    # wires to the switching module
    for y, x, k in ((15, 48, 1), (17, 48, 1), (21, 49, 0), (27, 49, 0), (29, 26, 0), (31, 26, 0), (35, 17, 1), (37, 17, 1)): p(LOW, (x, y), (55, y), dash=bool(k)); x > 17 and term(x, y)
    for x, y in ((42, 15), (42, 17), (41, 21), (41, 27)): term(x, y)
    ring = lambda x, y: g.raw(f'<ellipse cx="{x*20}" cy="{y*20}" rx="30" ry="26" fill="none" stroke="{INK}" stroke-width="6"/>')
    ring(L1, 36); t(18.5, 34.5, "T2", 17, **B_); t(20, 33.5, "current: label side up" + ("" if both else ", towards the breaker"), 14); t(20, 34.5, "courant : étiquette vers le haut" + ("" if both else ", côté disjoncteur"), 14)
    if both:
        p(LOW, (13, 41), (31, 41), (31, 35), dash=True); p(LOW, (13, 43), (34, 43), (34, 37), dash=True); p(RED, (L1, 40), (L1, 44), w=6); ring(L2, 42); t(18.5, 40.5, "T3", 17, **B_); t(20, 39.5, "label side down", 14); t(20, 40.5, "étiquette vers le bas", 14)
        for x, y in ((31, 35), (34, 37)): g.connector(x, y)
        t(35.5, 40, "Lever connectors join T2 and T3,", 14); t(35.5, 41, "+ to + and − to −", 14); t(35.5, 42.5, "Connecteurs à levier entre T2 et T3,", 14); t(35.5, 43.5, "+ avec + et − avec −", 14)
    box(55, 14, 64, 38, w=2.5); t(59.5, 23.7, "Switching", 17, "middle", **B_); t(59.5, 24.7, "module LMS-S", 17, "middle", **B_); t(59.5, 25.8, "Module de commutation", 14, "middle")
    for y, s in ((15, "VOLTAGE +"), (17, "VOLTAGE −"), (21, "COIL OUT"), (27, "COIL GND"), (29, "FEEDBACK COM"), (31, "FEEDBACK FB"), (35, "CURRENT +"), (37, "CURRENT −")): term(55, y); t(55.8, y+.3, s, 15)
    p(LOW, (60, 38), (60, 41), w=5); box(55, 41, 64, 44, w=2.5); t(59.5, 42.2, "LMS-C", 16, "middle", **B_); t(59.5, 43.3, "controller / contrôleur", 14, "middle")
    # the load
    box(2, 48, 18, 56, dash=True); t(19, 49.3, "Load / Charge", 17, **B_); t(19, 50.5, d["en"]); t(19, 51.7, d["fr"])
    a, b = L2 if v240 else N, L1; m = (a+b)//2 if v240 else 13; low = dict(heat=(52, 52), motor=(52, 52), ev=(51, 51), plain=(51, 51), range=(52, 52))[d["load"]][0]
    p(GRN, (G, 49), (G, 52)); g.ground(G, 52, GRN); p(RED, (b, 49), (b, low)); p(C2, (a, 49), (a, low))
    zig = lambda: g.mark(INK, (a, 52), (a+.4, 52), *[(a+.4+(b-a-.8)/12*(i+.5), 52+(.5 if i % 2 else -.5)) for i in range(12)], (b-.4, 52), (b, 52), w=2)  # heating element: a lead at each end, six peaks up and six down
    if d["load"] == "heat": zig(); t(m, 54, "elements / éléments", 14, "middle")
    if d["load"] == "motor": p(INK, (a, 52), (b, 52)); g.coil(m, 52, "M", 24); t(m, 54.4, "motor / moteur", 14, "middle")
    if d["load"] == "ev": box(a-1, 51, b+1, 53); t(m, 52.3, "charger / borne", 14, "middle"); t(m, 54.4, "to the car", 14, "middle"); t(m, 55.3, "vers l'auto", 14, "middle")
    if d["load"] == "plain": box(a-1, 51, b+1, 53); t(13, 52.3, "load / charge", 16, "middle")
    if d["load"] == "range": zig(); p(NEU, (N, 49), (N, 54), (11, 54)); p(RED, (b, 52), (b, 54), (15, 54)); box(11, 53, 15, 55); t(13, 54.3, "120 V", 15, "middle"); dot(b, 52, RED)
    for x in (G, N, L2, L1): x and term(x, 49)
    # ---- ladder, right
    A, B = 70, 95; t(67, 7, "SCHEMATIC / SCHÉMA DE PRINCIPE", 18, **B_); p(RED, (A, 9), (A, 17), w=4); p(C2, (B, 9), (B, 17 if v240 else 24), w=4); t(A, 8.6, "L1", 17, "middle", RED, "bold"); t(B, 8.6, "L2" if v240 else "N", 17, "middle", C2, "bold")
    p(INK, (A, 11), (B, 11), w=4); dot(A, 11); dot(B, 11)
    for x in (74, 90)[:1+v240]: g.contact(x, 11); t(x, 9.9, "K1", 16, "middle", **B_)
    box(78, 10, 86, 12); t(82, 11.3, {"heat": "heater / chauffage", "motor": "motor / moteur", "ev": "charger / borne", "plain": "load / charge", "range": "load / charge"}[d["load"]], 15, "middle")
    if both: p(NEU, (82, 12), (82, 14), (84, 14), w=4); t(84.5, 14, "N: never switched", 14, c=NEU); t(84.5, 14.9, "jamais coupé", 14, c=NEU)
    p(RED, (A, 17), (71, 17)); p(RED, (74, 17), (76, 17)); p(INK, (76, 17), (90 if v240 else B, 17)); g.fuse(71, 17, 74, RED, "F1"); dot(A, 17, RED); g.contact(79, 17); t(79, 15.9, "K2", 16, "middle", **B_); t(77.9, 16.6, "11", 13, "end"); t(80.1, 16.6, "14", 13); g.coil(86, 17, "K1"); t(84.8, 16.6, "A1", 13, "end"); t(87.2, 16.6, "A2", 13)
    if v240: p(PUR, (90, 17), (91, 17)); p(PUR, (94, 17), (B, 17)); g.fuse(91, 17, 94, PUR, "F2"); dot(B, 17, PUR)
    else: dot(B, 17); dot(B, 24)
    p(INK, (76, 17), (76, 20), (78, 20)); p(INK, (80, 20), (82, 20), (82, 17)); g.mark(INK, (78, 20), (79.9, 19.2)); term(78, 20, 4); term(80, 20, 4); t(76.6, 21.4, "S1 override / commande manuelle", 15)
    p(INK, (76, 20), (76, 24), (90 if v240 else B, 24), dash=True); v240 and p(INK, (90, 24), (90, 17), dash=True); box(80, 23, 84, 25, dash=True); t(82, 24.3, "T1", 16, "middle", **B_); [dot(x, y) for x, y in ((76, 17), (82, 17), (76, 20)) + (((90, 17),) if v240 else ())]
    p(SOFT, (67, 27), (98, 27), w=1.5, dash=True); t(67, 28.2, "24 V, CLASS 2 / CLASSE 2: MODULE TERMINALS / BORNES DU MODULE", 15, c=LOW, w="bold")
    for y, l, r, n in ((30, "COIL OUT", "COIL GND", ""), (33, "FEEDBACK COM", "FEEDBACK FB", ""), (36, "VOLTAGE +", "VOLTAGE −", "T1"), (39, "CURRENT +", "CURRENT −", "T2, T3" if both else "T2")):
        p(LOW, (75, y), (89, y), dash=bool(n)); term(75, y); term(89, y); t(74.2, y+.3, l, 15, "end"); t(89.8, y+.3, r, 15)
        if n: box(80, y-1, 84, y+1, dash=True); t(82, y+.3, n, 16, "middle", **B_)
    g.coil(82, 30, "K2"); g.contact(82, 33, nc=True); t(83.3, 32.5, "K1", 16, **B_)
    # ---- this circuit
    y = 41; box(67, y, 98, y+2, "#eef2f4"); t(67.6, y+1.3, "THIS CIRCUIT / CE CIRCUIT", 17, **B_); y += 2
    rows = list(d["rows"]) + [("Contactor screws", "Vis du contacteur", MARK), ("Fuses F1, F2" if v240 else "Fuse F1", "Fusibles" if v240 else "Fusible", "______ A, class CC, 600 V|______ A, classe CC, 600 V"), ("Size for the outage limit", "Puissance", "____________ W"),
        ("Size while starting", "Au démarrage", "____________ W" + ("" if motor else ", 0 without a motor|0 sans moteur")), ("Rest time", "Temps de repos", "30 s, or 300 s if the compressor has no delay of its own|30 s, ou 300 s si le compresseur n'a pas sa propre temporisation" if motor else "30 s or more|30 s ou plus"), ("Priority", "Priorité", "______")]
    for e, f, s in rows: box(67, y, 98, y+2, "#fff", "#aab4ba", 1); t(67.6, y+.9, e, 15, **B_); t(67.6, y+1.7, f, 14, c=SOFT); a, _, b = s.partition("|"); t(77.4, y+(.9 if b else 1.3), a, 14.5); b and t(77.4, y+1.7, b, 14, c=SOFT); y += 2
    # ---- legend and warning
    box(2, 57, 65, 59, "#eef2f4"); t(2.6, 58.3, "PARTS / PIÈCES", 16, **B_)
    L = [("K1", "contactor / contacteur"), ("K2", "relay, 24 V / relais, Phoenix PLC-RSC-24DC/21"), ("F1, F2" if v240 else "F1", "fuse / fusible"), ("S1", "override switch / commutateur de commande manuelle"), ("T1", "voltage transformer / transformateur de tension"), ("T2, T3" if both else "T2", "current transformer / transformateur de courant"), ("NC", "opens when K1 is on / contact repos")] + ([("TB", "neutral terminal / borne du neutre")] if ntr else [])
    for i, (n, s) in enumerate(L): x = 2.6+i//3*21.5; t(x, 60.3+i % 3*1.2, n, 15, **B_); t(x+3, 60.3+i % 3*1.2, s, 14.5)
    g.raw(f'<path d="M912 1251H956" stroke="{INK}" stroke-width="2.5" stroke-dasharray="9 6"/>'); t(48.6, 62.8, "only with metering / avec comptage seulement", 14.5)
    box(2, 64, 65, 68, "#fff", "#d98200", 3); t(2.8, 65.2, "⚠ WARNING / AVERTISSEMENT", 18, **B_)
    t(2.8, 66.4, f"Turn off the breaker and test for voltage. F1, {'F2, ' if v240 else ''}S1 and the contactor's line side stay live when K1 is off.", 15.5); t(2.8, 67.4, f"Coupez le disjoncteur et vérifiez l'absence de tension. F1, {'F2, ' if v240 else ''}S1 et le côté disjoncteur du contacteur restent sous tension quand K1 est ouvert.", 15.5)
    g.save(f"diagram-{key}.svg")

for k, d in SHEETS.items(): draw(k, d)
