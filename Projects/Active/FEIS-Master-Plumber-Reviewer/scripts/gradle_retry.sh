#!/usr/bin/env bash
# gradle_retry.sh LOG TASK...: runs Gradle, and runs it again only when a library server refused or
# dropped a download. A failed test, compile error or lint finding ends the run at once: those are
# answers, and running them again could hide a fault.
set -o pipefail
log="$1"; shift
waits=(${GRADLE_RETRY_WAITS:-20 60})
for attempt in 0 1 2; do
  ./gradlew --no-daemon "$@" 2>&1 | tee "$log" && exit 0
  if grep -qE "There were failing tests|Compilation error|Lint found (errors|fatal errors)" "$log"; then exit 1; fi
  if ! grep -qE "Received status code (429|5[0-9][0-9]) from server|Read timed out|Connection reset" "$log"; then exit 1; fi
  [ "$attempt" = 2 ] && break
  echo "::warning title=Download refused::A library server refused a download. Trying again in ${waits[$attempt]} seconds."
  sleep "${waits[$attempt]}"
done
echo "::error title=Downloads refused three times::This says nothing about the code. Run it again later."
exit 1
