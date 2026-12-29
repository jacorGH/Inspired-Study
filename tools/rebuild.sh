#!/bin/bash
# Makes every file in data/ again, from the original sources.
#   bash tools/rebuild.sh /tmp/berea-build          downloads the sources (about 550 MB), then builds
#   bash tools/rebuild.sh /tmp/berea-build again    builds only, after a change to one of the scripts
# The results land in <folder>/build/data. Copy them over data/ and raise DATA_VERSION in berea.html.
# Needs bash, curl and Python 3. No packages to install.
set -e -o pipefail
HERE=$(cd "$(dirname "$0")" && pwd); S=$1; [ -n "$S" ] || { echo "Give a folder to work in."; exit 1; }
mkdir -p "$S"/work "$S"/build/data "$S"/src/{acai,aquifer,macula-greek,macula-hebrew/json,ubs,vrs}
cp "$HERE"/*.py "$S/work/"; cp "$HERE"/who_*.js "$S/build/"

# The exact versions Berea 2.0 was built from.
ACAI=d63ac077f8dcfaebc53ec26c483b85928341ea6c
GREEK=8423afe47b9e8f24b7772e808af45c7159a6fe7e
HEBREW=47db250bd55d0d8577f2a94fba114ef16c35b23c
UBS=cead258c2b143966d9890bbe8e38d375b5fff6a7
VERSES=519af776ab65d89a51e37f750779250f940459ef
RAW=https://raw.githubusercontent.com
get() { [ -s "$2" ] || curl -sSfL --retry 4 -o "$2" "$RAW/$1"; }

if [ "$2" != again ]; then
  echo "1/5 people, places and groups"
  for k in people deities groups places; do get BibleAquifer/ACAI/$ACAI/$k/md/00-Index.md "$S/src/acai/${k}_index.md"; done
  python3 -I "$S/work/fetch_acai.py" "$S/src/acai" $ACAI
  echo "2/5 Greek and Hebrew, word by word"
  get Clear-Bible/macula-greek/$GREEK/SBLGNT/tsv/macula-greek-SBLGNT.tsv "$S/src/macula-greek/sblgnt.tsv"
  python3 -I "$S/work/fetch_heb.py" "$S/src/macula-hebrew/json" $HEBREW
  echo "3/5 dictionaries and parallel passages"
  D=ubsicap/ubs-open-license/$UBS
  for l in en es; do
    get $D/dictionaries/greek/JSON/UBSGreekNTDic-v1.1-$l.JSON "$S/src/ubs/gk_$l.json"
    get $D/dictionaries/hebrew/JSON/UBSHebrewDic-v0.9.4-$l.JSON "$S/src/ubs/hb_$l.json"
  done
  get "$D/parallel%20passages/ParallelPassages.xml" "$S/src/ubs/ParallelPassages.xml"
  echo "4/5 verse numbering"
  get Copenhagen-Alliance/versification-specification/$VERSES/versification-mappings/standard-mappings/eng.json "$S/src/vrs/ca_eng.json"
  echo "5/5 study notes and articles"
  python3 -I "$S/work/fetch_aquifer.py" "$S"
fi

echo "building"
W=$S/work
python3 -I "$W/build_who.py" "$S" | tail -3        # who each pronoun and verb points to (tidy_who.py, roles.py)
python3 -I "$W/pack_who.py" "$S" | grep "^name"    # the wording (phrases.py), packed small
python3 -I "$W/build_people.py" "$S" | grep "^ent" # people, families, places, names (names.py)
python3 -I "$W/build_articles.py" "$S" | sed -n 1p   # which dictionary articles go with which verse
python3 -I "$W/build_par.py" "$S" | tail -1        # parallel passages
python3 -I "$W/build_words.py" "$S" | grep "KB"    # what each word means in each verse
ls -la "$S/build/data"
