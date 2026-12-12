#!/usr/bin/env bash
# Kör hela kedjan: hämtare → beräkning per region → export till ../skiss/data.json.
# Ett steg i taget (lite minne). Ett steg som misslyckas loggas, och kedjan fortsätter.
# Användning:  bash kor_kedjan.sh [region ...]   (norden alp karp kauk pyr ee export; alla om inget anges)
# Logg: logg/kedja-ÅÅÅÅ-MM-DD.log
cd "$(dirname "$0")" || exit 1
R=$PWD
mkdir -p logg
LOG=logg/kedja-$(date +%F).log
FEL=()
steg() {   # steg <mapp> <kommando ...>
  local d=$1; shift
  echo "=== $(date +%T) [$d] $*" | tee -a "$LOG"
  if ! (cd "$R/$d" && "$@") >>"$LOG" 2>&1; then
    echo "    FEL i [$d] $*" | tee -a "$LOG"; FEL+=("$d: $*")
  fi
}
py() { python3 "$@"; }

norden() {
  steg . py hamta_norden.py fmi_st kommuner wd_no osm fi_kommuner
  steg . py fetch.py
  steg . py calc.py
  steg . py week.py
  steg . py fmi.py
  steg . py nve_all.py
  steg . py ski.py
  steg . py ski_se.py
  steg . py ski_fi.py
  steg . py names_fi.py
  steg . py worldcup.py
  steg . py hamta_norden.py syd
  steg . py south_day.py
}
alp() {
  steg . py hamta_alp.py
  mkdir -p alp/at alp/it alp/si
  [ -s alp/it/bz_data.json ] || echo '{}' > alp/it/bz_data.json
  steg alp/at py ../../alp_at.py
  steg alp/it py ../../alp_bz2.py
  steg alp/it py ../../alp_pie.py
  steg alp/si py ../../alp_si.py
  steg alp py ../alp_wd.py
  steg alp py ../alp_load.py
  steg alp py build.py
}
karp() {
  steg . py hamta_karp.py imgw chmi shmu osm
  steg carp py stations.py
  steg carp py resorts.py
  steg . py hamta_karp.py fresh
  steg carp py current.py
}
kauk() {
  steg kauk py model.py
  steg kauk py addday.py
}
pyr() {
  steg . py hamta_pyr.py
  steg pyr py build.py
  steg pyr py nordic.py
}
ee() {
  steg . py hamta_ee.py
  steg ee py otepaa_day.py
}
export_() {
  # AEMET-nyckeln laddas i miljön utan att visas; saknas filen hoppas AEMET över
  if [ -f "$HOME/.config/aemet-key.env" ]; then
    steg . bash -c 'set -a; . "$HOME/.config/aemet-key.env"; set +a; python3 aemet_now.py'
  fi
  steg . py export_skiss.py
}

REG=("$@"); [ ${#REG[@]} -eq 0 ] && REG=(norden alp karp kauk pyr ee export)
echo "##### $(date) kedja: ${REG[*]}" >>"$LOG"
for r in "${REG[@]}"; do
  case $r in export) export_ ;; norden|alp|karp|kauk|pyr|ee) $r ;; *) echo "okänd region $r"; exit 2 ;; esac
done
echo "##### klart $(date +%T), ${#FEL[@]} fel" | tee -a "$LOG"
for f in "${FEL[@]}"; do echo "  FEL: $f"; done
[ ${#FEL[@]} -eq 0 ]
