"""Ritar Snometers ikon (snökäpp, 8° lutning) som SVG-filer. Kör: python3 rita.py && bash exportera.sh
Rotationen räknas ut till färdiga koordinater, så att alla SVG-renderare ger samma bild."""
import math
BG, RED, W, SUN = "#4fa3e0", "#e4572e", "#ffffff", "#ffd23f"   # himmelsblå bakgrund, gul sol
A = math.radians(8); CX, CY = 512, 850            # käppen lutar 8° kring snöytan
def rot(x, y):
    dx, dy = x - CX, y - CY
    return CX + dx*math.cos(A) - dy*math.sin(A), CY + dx*math.sin(A) + dy*math.cos(A)
def quad(x0, y0, x1, y1, fill):
    pts = " ".join(f"{a:.1f},{b:.1f}" for a, b in (rot(x0, y0), rot(x1, y0), rot(x1, y1), rot(x0, y1)))
    return f'<polygon points="{pts}" fill="{fill}"/>'
def pole(white=W, red=RED):
    s = [quad(478, 300, 546, 1000, white)] if white else []
    s += [quad(478, y, 546, y + 68, red) for y in range(300, 1000, 136)]
    return "".join(s)
def sun(c=SUN, sx=790, sy=215):
    """Sol med åtta strålar. Strålarna är fyllda former (inte linjer med stroke), så att alla renderare ger samma bild."""
    out = []
    for i in range(8):
        a = math.radians(45*i); ca, sa = math.cos(a), math.sin(a); w = 11
        p1 = (sx + 130*ca, sy + 130*sa); p2 = (sx + 172*ca, sy + 172*sa)
        pts = [(p1[0] - w*sa, p1[1] + w*ca), (p2[0] - w*sa, p2[1] + w*ca), (p2[0] + w*sa, p2[1] - w*ca), (p1[0] + w*sa, p1[1] - w*ca)]
        out.append('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f'" fill="{c}"/>')
        out += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{w}" fill="{c}"/>' for x, y in (p1, p2)]
    return "".join(out) + f'<circle cx="{sx}" cy="{sy}" r="105" fill="{c}"/>'
def flakes(c=W):
    return "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>' for x, y, r in [(188, 188, 26), (420, 150, 21), (700, 420, 17), (256, 427, 17),
            (100, 330, 15), (330, 300, 19), (560, 120, 14), (130, 570, 18), (390, 520, 14), (290, 690, 16),
            (860, 520, 18), (680, 610, 15), (940, 420, 13), (850, 720, 16), (470, 380, 12), (200, 790, 13)])
svg = lambda body: f'<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">{body}</svg>\n'
SNOW = '<path d="M0,940 Q512,760 1024,910 L1024,1024 L0,1024 Z" fill="{c}"/>'
# Android adaptiv ikon: motivet skalas till 2/3 kring mitten (säker zon), snön går ut till kanterna
K = 0.6; T = 512*(1 - K)   # solen flyttas också lite inåt, så att strålarna klarar en rund mask
FGSNOW = '<path d="M0,810 Q512,677 1024,790 L1024,1024 L0,1024 Z" fill="{c}"/>'
inner = lambda body: f'<g transform="matrix({K:.4f},0,0,{K:.4f},{T:.1f},{T:.1f})">{body}</g>'
open("snometer.svg", "w").write(svg(f'<rect width="1024" height="1024" fill="{BG}"/>' + sun() + pole() + flakes() + SNOW.format(c=W)))
open("android_forgrund.svg", "w").write(svg(inner(sun(sx=770, sy=240) + pole() + flakes()) + FGSNOW.format(c=W)))
open("android_bakgrund.svg", "w").write(svg(f'<rect width="1024" height="1024" fill="{BG}"/>'))
open("android_monokrom.svg", "w").write(svg(inner(sun("#000", 770, 240) + pole(white=None, red="#000") + flakes("#000")) + FGSNOW.format(c="#000")))
