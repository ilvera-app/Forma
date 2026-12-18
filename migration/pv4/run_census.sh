cd /c/Users/ilver/Desktop/AI/sx1
rm -f data/census.jsonl
seq 0 180 | xargs -P 2 -I{} sh -c 'timeout 90 python census_one.py {} 3 >> data/census.jsonl 2>/dev/null || echo "{\"i\":{},\"st\":\"timeout\",\"why\":\"90s\"}" >> data/census.jsonl'
echo done > data/census.done
