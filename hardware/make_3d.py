"""Simple 3D shapes for the four parts KiCad has no model for. Sizes in mm, from the makers' drawings or the footprint outline.
Imported by make_schematic.py."""
import os, re
def box(cx, cy, z, w, h, d, rgb, metal=0):
    k = 1/2.54
    return (f"Transform {{ translation {cx*k:.4f} {cy*k:.4f} {(z+d/2)*k:.4f} children Shape {{ appearance Appearance {{ material Material {{ diffuseColor {rgb} specularColor {('0.6 0.6 0.6' if metal else '0.1 0.1 0.1')} shininess {0.7 if metal else 0.2} }} }} "
            f"geometry Box {{ size {w*k:.4f} {h*k:.4f} {d*k:.4f} }} }} }}\n")
METAL, BLACK, WHITE, GREEN = "0.75 0.76 0.78", "0.08 0.08 0.09", "0.93 0.93 0.9", "0.12 0.35 0.2"
def usb():
    w, h, z, t = 8.94, 3.26, 10.0, .3; s = ""
    for y in (1, -1): s += box(0, y*(h-t)/2, 0, w, t, z, METAL, 1)
    for x in (1, -1): s += box(x*(w-t)/2, 0, 0, t, h, z, METAL, 1)
    return s + box(0, 0, 0, w-t, h-t, 3.2, BLACK) + box(0, 0, 3.2, 6.7, .7, 5.6, BLACK) + "".join(box(x*.85-2.55, y*.36, 4.5, .3, .05, 4, "0.85 0.7 0.3", 1) for x in range(7) for y in (1, -1))
def rgb():
    return box(0, 0, 0, 5, 5, 1.5, WHITE) + box(0, 0, 1.5, 3.4, 3.4, .06, "0.95 0.9 0.6") + "".join(box(x*2.55, y*1.65, 0, .5, 1, .6, METAL, 1) for x in (1, -1) for y in (1, 0, -1))
def fuse1812(): return box(0, 0, .02, 3.7, 3.2, .8, GREEN) + "".join(box(x*2.05, 0, 0, .45, 3.2, .85, METAL, 1) for x in (1, -1))
def holder():
    return box(0, 0, 0, 9.7, 5, 1.2, BLACK) + "".join(box(0, y*2.25, 1.2, 9.7, .5, 2.4, BLACK) for y in (1, -1)) + "".join(box(x*3.6, 0, 1.2, 2, 3.4, 2.5, METAL, 1) for x in (1, -1)) + box(0, 0, 1.3, 5.2, 2.6, 2.4, WHITE)
SHAPES = {"USB_C_ShouHan_TYPE-C-16PLC-H10.0_Vertical": usb, "LED_RGB_Guiguang_GL5050RGB01-A": rgb, "Fuse_1812_4532Metric_Pad1.30x3.40mm_HandSolder": fuse1812, "Fuseholder_Littelfuse_Nano2_154x": holder}
def apply():
    os.makedirs("3d", exist_ok=True)
    for n, f in SHAPES.items():
        open(f"3d/{n}.wrl", "w").write("#VRML V2.0 utf8\n" + f())
        p = f"LS-parts.pretty/{n}.kicad_mod"; t = open(p).read(); path = "${KIPRJMOD}/3d/" + n + ".wrl"
        if "(model " in t: t = re.sub(r'\(model "[^"]*"', lambda _: f'(model "{path}"', t)
        else: t = t.rstrip()[:-1] + f'\t(model "{path}"\n\t\t(offset (xyz 0 0 0))\n\t\t(scale (xyz 1 1 1))\n\t\t(rotate (xyz 0 0 0))\n\t)\n)\n'
        open(p, "w").write(t)
