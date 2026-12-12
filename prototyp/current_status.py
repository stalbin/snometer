import datetime as dt
from daycalc import TODAY
T={"missing":{"sv":"Aktuella snödjupsmätningar saknas för den här platsen.","fi":"Tälle paikalle ei ole saatavilla ajantasaisia lumensyvyysmittauksia."},
   "delayed":{"sv":"Senaste mätningen är från {d} ({n} dagar sedan) vid {st}: {cm} cm.","fi":"Viimeisin mittaus on {d_fi} ({n} päivää sitten) asemalla {st}: {cm} cm."}}
def status(date=None,cm=None,station=None,maxage=2):
    if not date: return dict(state="missing",text=T["missing"])
    d=dt.date.fromisoformat(date); n=(TODAY-d).days
    if n>30: return dict(state="missing",last_date=date,text=T["missing"])
    if n<=maxage: return dict(state="fresh",date=date,cm=cm,station=station)
    f=lambda t:t.format(d=f"{d.day} {['jan','feb','mar','apr','maj','jun','jul','aug','sep','okt','nov','dec'][d.month-1]} {d.year}",d_fi=f"{d.day}.{d.month}.{d.year}",n=n,st=station,cm=round(cm))
    return dict(state="delayed",date=date,cm=cm,station=station,age_days=n,text={l:f(t) for l,t in T["delayed"].items()})
