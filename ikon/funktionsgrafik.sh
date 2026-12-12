# Play-funktionsgrafik 1024×500 utan alfakanal, med ordet Snometer i Lato Black
cd "$(dirname "$0")"
magick -background none funktionsgrafik.svg \
  -font "Lato-Black" -pointsize 94 -fill white -gravity NorthWest -annotate +566+140 "Snometer" \
  -background "#4fa3e0" -alpha remove -alpha off png:snometer-funktionsgrafik.png
