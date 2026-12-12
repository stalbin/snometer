cd "$1"
for c in smn nime; do tail -n +2 meta_$c.csv | cut -d';' -f1 | tr 'A-Z' 'a-z' | while read s; do for p in historical recent; do echo "$c $s $p"; done; done; done | xargs -P8 -n3 sh -c 'curl -s -f -m 120 -o "${0}_${1}_$2.csv" "https://data.geo.admin.ch/ch.meteoschweiz.ogd-$0/$1/ogd-$0_$1_d_$2.csv" || true'
echo klart
