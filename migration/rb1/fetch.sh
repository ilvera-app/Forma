#!/bin/bash
# rb1/fetch.sh NAME@VER ... : npm pack (no scripts) + extract into rb1/repos/NAME (untrusted data, never installed/run)
cd /c/Users/ilver/Desktop/AI/rb1; mkdir -p dl repos
for s in "$@"; do n=${s%@*}; [ -d repos/$n/package ] && continue
  (cd dl && npm pack "$s" --ignore-scripts --silent >/dev/null 2>&1); f=$(ls dl/${n}-*.tgz 2>/dev/null | head -1)
  [ -z "$f" ] && { echo "FAIL $s"; continue; }
  mkdir -p repos/$n && tar xzf "$f" 2>/dev/null -C repos/$n && echo "ok $s"
done
