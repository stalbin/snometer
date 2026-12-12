import os as _os,sys as _sys,datetime as dt; _d=_os.path.dirname(_os.path.abspath(__file__)); _sys.path[:0]=[_d,_os.path.dirname(_d)]
from daycalc import TODAY,LAST,SEAS,FIRST,END,FIRST8,RECENT
import math,json,urllib.request,datetime as dt,collections as C,statistics as S
def utm33(lat,lon):
    a=6378137.0;f=1/298.257223563;k0=0.9996;e2=f*(2-f);ep=e2/(1-e2);lon0=math.radians(15)
    p=math.radians(lat);l=math.radians(lon)
    N=a/math.sqrt(1-e2*math.sin(p)**2);T=math.tan(p)**2;Cc=ep*math.cos(p)**2;A=math.cos(p)*(l-lon0)
    M=a*((1-e2/4-3*e2**2/64-5*e2**3/256)*p-(3*e2/8+3*e2**2/32+45*e2**3/1024)*math.sin(2*p)+(15*e2**2/256+45*e2**3/1024)*math.sin(4*p)-(35*e2**3/3072)*math.sin(6*p))
    x=k0*N*(A+(1-T+Cc)*A**3/6+(5-18*T+T*T+72*Cc-58*ep)*A**5/120)+500000
    y=k0*(M+N*math.tan(p)*(A*A/2+(5-T+9*Cc+4*Cc*Cc)*A**4/24+(61-58*T+T*T+600*Cc-330*ep)*A**6/720))
    return round(x),round(y)
P={"Oslo Blindern":(59.942,10.720),"Bergen":(60.383,5.333),"Lillehammer":(61.115,10.466),"Geilo":(60.534,8.206),"Røros":(62.575,11.384),
   "Trondheim":(63.430,10.395),"Bodø":(67.280,14.405),"Tromsø Holt":(69.654,18.909),"Kautokeino":(69.012,23.041),"Kirkenes":(69.727,30.045)}
start=FIRST
for n,(la,lo) in P.items():
    x,y=utm33(la,lo)
    d=json.load(urllib.request.urlopen(f"https://gts.nve.no/api/GridTimeSeries/{x}/{y}/{FIRST}/{TODAY}/sd.json"))
    vals={start+dt.timedelta(i):v for i,v in enumerate(d["Data"]) if v!=d["NoDataValue"]}
    wk=C.defaultdict(lambda:C.defaultdict(list));win=C.defaultdict(list)
    for day,v in vals.items():
        if day>=END: continue
        s=day.year if day.month>=7 else day.year-1
        wk[day.isocalendar()[1]][s].append(v)
        if day.month in(11,12,1,2,3,4): win[s].append(v)
    avg={w:S.mean(S.mean(v) for v in ss.values()) for w,ss in wk.items()}
    today=vals[max(vals)]
    print(f"{n:15}{d['Altitude']:5} m  snitt {S.mean(S.mean(v) for v in win.values()):5.1f} cm  "+" ".join(f"v{w}:{avg[w]:4.0f}" for w in [50,2,8,14])+f"   idag ({max(vals)}): {today:.0f} cm")
