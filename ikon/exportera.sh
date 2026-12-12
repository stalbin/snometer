# PNG i butiksstorlekar (App Store 1024 utan alfakanal, Play 512, Android adaptiv 432)
cd "$(dirname "$0")"
for s in 1024 512 180 120 48; do magick -background none snometer.svg -resize ${s}x$s -background "#1f6fb2" -alpha remove -alpha off png:snometer-$s.png; done
for f in android_forgrund android_monokrom; do magick -background none $f.svg -resize 432x432 png:$f-432.png; done
