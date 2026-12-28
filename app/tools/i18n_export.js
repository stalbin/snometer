// Gör om skissens i18n.js till appens språkfil (i18n.json).
// Det som webbläsaren räknar ut med Intl (månadsnamn, datumformat, landsnamn och pluralformer)
// räknas ut här i förväg, så att appen inte behöver något motsvarande.
// Kör: node app/tools/i18n_export.js   (från repots rot)
const fs = require("fs");
const src = fs.readFileSync("skiss/i18n.js", "utf8").replace("const APP", "globalThis.APP").replace("const LANGS", "globalThis.LANGS");
eval(src);
const COUNTRIES = ["AD","AM","AT","AZ","CH","CZ","DE","EE","ES","FI","FR","GE","IT","LI","NO","PL","SE","SI","SK"];
const out = { app: APP, order: Object.keys(LANGS).sort((a, b) => LANGS[a].name.localeCompare(LANGS[b].name, "en")), langs: {} };
for (const [k, L] of Object.entries(LANGS)) {
  const loc = L.loc, utc = { timeZone: "UTC" };
  const m = [...Array(12).keys()];
  const at = (mm, d = 23) => new Date(Date.UTC(2022, mm, d));
  const fill = (s, mm) => s.replace("23", "{d}").replace("2022", "{y}");
  const o = { ...L };
  o.monLong = m.map(i => new Intl.DateTimeFormat(loc, { month: "long", ...utc }).format(at(i, 15)));
  o.monShort = m.map(i => new Intl.DateTimeFormat(loc, { month: "short", ...utc }).format(at(i, 15)));
  o.dayFmt = m.map(i => fill(new Intl.DateTimeFormat(loc, { day: "numeric", month: "short", ...utc }).format(at(i))));
  o.shortFmt = m.map(i => fill(new Intl.DateTimeFormat(loc, { day: "numeric", month: "short", year: "numeric", ...utc }).format(at(i))));
  o.longFmt = m.map(i => fill(new Intl.DateTimeFormat(loc, { ...(L.df || { day: "numeric", month: "long", year: "numeric" }), ...utc }).format(at(i))));
  o.countries = Object.fromEntries(COUNTRIES.map(c => [c, new Intl.DisplayNames([loc], { type: "region" }).of(c) || c]));
  const pr = new Intl.PluralRules(loc);
  o.plural = [...Array(400).keys()].map(n => pr.select(n));
  const big = new Intl.NumberFormat(loc).format(1234567);
  o.nfSep = big.replace(/[0-9]/g, "").charAt(0);
  o.nf4 = /[^0-9]/.test(new Intl.NumberFormat(loc).format(1414)) ? "1" : "0";
  o.areasList = new Intl.ListFormat(loc, { type: "conjunction" }).format(Object.entries(L.G).map(([, v]) => v));
  delete o.df;
  out.langs[k] = o;
}
fs.writeFileSync("app/composeApp/src/commonMain/composeResources/files/i18n.json", JSON.stringify(out));
console.log(Object.keys(out.langs).length, "språk");
