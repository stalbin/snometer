# Dagvärden för Otepää (GHCN Võru)
import gzip,csv,datetime as dt,json,os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),".."))
from daycalc import day,FIRST8
os.chdir(os.path.dirname(os.path.abspath(__file__)))
v={}
for r in csv.reader(gzip.open("EN000026249.csv.gz","rt")):
    if r[2]=="SNWD" and r[1]>=FIRST8 and not r[5]: v[dt.date(int(r[1][:4]),int(r[1][4:6]),int(r[1][6:]))]=int(r[3])/10
d=json.load(open("otepaa.json")); d["Otepää"]["day"]=day(v); json.dump(d,open("otepaa.json","w"),ensure_ascii=False,indent=1)
print("Otepää",d["Otepää"]["day"]["period"],d["Otepää"]["day"]["n"],"säsonger")
