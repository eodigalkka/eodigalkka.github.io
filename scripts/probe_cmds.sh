#!/bin/bash
# 임시 조사: probe/cmds.txt 의 각 줄(curl 인자)을 실행해 probe/out_N.html 로 저장
mkdir -p probe; n=0; J=/tmp/cj.txt
while IFS= read -r line; do
  [ -z "$line" ] && continue
  eval "curl -sL -m 40 -k -A 'Mozilla/5.0 (Windows NT 10.0) eodigalkka.github.io' -b $J -c $J -w '\n<!--HTTP %{http_code} %{url_effective}-->' $line" > probe/out_$n.html 2>&1
  echo "$n $(wc -c < probe/out_$n.html) $(tail -c 120 probe/out_$n.html | tr '\n' ' ')"
  n=$((n+1))
done < probe/cmds.txt
