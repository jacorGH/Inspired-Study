#!/bin/bash
# Runs every check. The first run downloads about 60 MB of free texts and takes a few minutes.
#   bash tests/run.sh            needs Node with Playwright and Chromium, Python 3, curl
cd "$(dirname "$0")"; export BEREA_TEST=${BEREA_TEST:-/tmp/berea-test}; mkdir -p "$BEREA_TEST/logs"; bad=0
one() { n=$1; shift; if "$@" > "$BEREA_TEST/logs/$n.log" 2>&1; then echo "ok    $n  $(tail -1 "$BEREA_TEST/logs/$n.log")"; else echo "FAIL  $n  (see $BEREA_TEST/logs/$n.log)"; bad=1; fi; }
one check python3 -I check.py
rm -rf "$BEREA_TEST/seeded"; one new-user node seed.js
one word node t_word.js
for size in "440 956" "390 844" "375 667" "667 331"; do set -- $size
  one "study-en-$1" node t_tour.js en $1 $2; one "study-es-$1" node t_tour.js es $1 $2; one "notes-pane-$1" node t_pane.js $1 $2; done
one flows-390 node t_flows.js 390 844; one flows-375 node t_flows.js 375 667
one views-en node t_views.js en; one views-es node t_views.js es
one downloads node t_library.js; one session node t_study.js; one offline node t_offline.js; one extras node t_extras.js; one writing node t_writing.js; one home node t_home.js; one autosave node t_autosave.js; one rest node t_rest.js; one upgrade node t_upgrade.js
one sweep node t_sweep.js 150
echo; [ $bad = 0 ] && echo "All passed. Now look at the pictures in $BEREA_TEST/shots." || echo "Something failed."
exit $bad
