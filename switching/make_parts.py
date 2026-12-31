"""Writes parts.csv from the finished board, so the list always matches it. Run with KiCad's own Python in this directory."""
import csv, re, pcbnew
MPN = {"SMF4L43CA": "SMF4L43CA", "SMF5.0A": "SMF5.0A", "BAV199": "BAV199", "Voltage sensor": "2854092", "Current sensor": "2854092", "Coil": "2854102", "Feedback": "2854102", "Rail bus": "TSW-109-08-G-D-RA", "ON": "XL-2012SYGC", "OUT": "XL-2012SYGC", "FB": "XL-2012SYGC",
    "BCX53-16": "BCX53-16", "MMBT5401": "MMBT5401", "MMBT5551": "MMBT5551LT1G", "3.3k 0.5W": "RC1210FR-073K3L", "MCP39F521": "MCP39F521-E/MQ", "LTV-354T-A": "LTV-354T-A", "74HC595": "74HC595D", "74HC165": "74HC165D", "BSS138": "BSS138"}
key = lambda r: (re.sub(r"\d", "", r), int(re.sub(r"\D", "", r))); rows = {}
for f in pcbnew.LoadBoard("LMS-S.kicad_pcb").GetFootprints(): rows.setdefault((f.GetValue(), str(f.GetFPID().GetLibItemName())), []).append(f.GetReference())
with open("parts.csv", "w", newline="") as o:
    w = csv.writer(o, lineterminator="\n"); w.writerow(("Ref", "Value", "Part number", "Footprint", "Qty"))
    for (v, fp), r in sorted(rows.items(), key=lambda i: key(min(i[1], key=key))): w.writerow((",".join(sorted(r, key=key)), v, MPN.get(v, ""), fp, len(r)))
    for v, n in (("Lower part BC 17.8 UT HBUS BK", "2896241"), ("Upper part BC 17.8 OTU MKDSO KMGY", "2279732"), ("Clear lid BC 17.8 DKL S TRANS", "2896102")): w.writerow(("Case", v, "Phoenix "+n, "", 1))
