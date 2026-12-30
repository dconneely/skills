#!/bin/sh
# Test /src as it is, then with each change in /mutants laid over it. Prints one line for each:
# the change's name, Gradle's exit code and how many tests ran.
set -u
for change in original $(ls /mutants 2>/dev/null); do
  rm -rf /work/src /work/build && mkdir -p /work && cp -R /src/. /work/
  [ "$change" = original ] || cp -R "/mutants/$change/." /work/
  (cd /work && gradle --offline --console=plain test > /tmp/log 2>&1)
  code=$?
  ran=$(cat /work/build/test-results/test/*.xml 2>/dev/null | grep -c '<testcase')
  echo "RESULT $change $code $ran"
  if [ "$change" = original ] && [ "$code" -ne 0 ]; then tail -n 60 /tmp/log; exit 0; fi
done
