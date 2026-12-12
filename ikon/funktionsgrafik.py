"""Play-butikens funktionsgrafik 1024×500: snökäppen och solen från ikonen, flingor, snö och ordet Snometer.
Kör: python3 funktionsgrafik.py && bash funktionsgrafik.sh"""
import math, importlib.util, sys, io, contextlib
spec = importlib.util.spec_from_file_location("rita", "rita.py"); R = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(R)   # återanvänder pole() och sun()
S, TX, TY = 0.62, -67, -99                       # ikonkoordinater → bannerkoordinater
scene = f'<g transform="matrix({S},0,0,{S},{TX},{TY})">' + R.sun(sx=753, sy=370) + R.pole() + '</g>'
fl = [(60,60,13),(170,200,10),(95,330,12),(180,90,9),(360,300,8),(540,60,8),(520,330,10),(980,60,10),(700,40,8),(860,110,7),(620,420,9),(1000,290,10),(40,430,9)]
flakes = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff"/>' for x, y, r in fl)
# säsongskurva (nov–apr) under namnet, som i appen
xs = [565 + i*425/60 for i in range(61)]
ys = [372 - 70*math.sin(math.pi*i/60)**1.6 for i in range(61)]
line = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
curve = (f'<polygon points="565,372 {line} 990,372" fill="#fff" fill-opacity="0.35"/>'
         # linjen som fylld form (ImageMagick ritar inte stroke pålitligt)
         '<polygon points="' + " ".join(f"{x:.1f},{y-3:.1f}" for x, y in zip(xs, ys)) + " " + " ".join(f"{x:.1f},{y+3:.1f}" for x, y in reversed(list(zip(xs, ys)))) + '" fill="#fff"/>')
snow = '<path d="M0,445 Q260,385 560,440 Q800,480 1024,425 L1024,500 L0,500 Z" fill="#fff"/>'
open("funktionsgrafik.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="500" viewBox="0 0 1024 500">'
    f'<rect width="1024" height="500" fill="{R.BG}"/>{scene}{flakes}{curve}{snow}</svg>\n')
