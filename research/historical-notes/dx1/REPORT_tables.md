### D2 net oracle ablations (400 items, net K96 R4 unless noted)

| variant | b0 | b1 | b2 | b3 | solved | n | net time/item |
|---|---|---|---|---|---|---|---|
| base (nothing given) | 97% | 79% | 38% | 33% | 61.8% (+-2.4) | 400 | 0.74 s |
| true root token | 97% | 87% | 49% | 29% | 65.5% (+-2.4) | 400 | 0.65 s |
| true tokens depth<=1 (root+children) | 100% | 94% | 60% | 38% | 73.0% (+-2.2) | 400 | 0.55 s |
| true tokens depth<=2 | 100% | 100% | 82% | 56% | 84.5% (+-1.8) | 400 | 0.40 s |
| all true except largest root-child subtree | 99% | 92% | 61% | 36% | 72.0% (+-2.2) | 400 | 0.49 s |
| all true except one random subtree | 100% | 93% | 77% | 61% | 82.8% (+-1.9) | 400 | 0.39 s |
| 12 rows visible | 94% | 79% | 41% | 28% | 60.5% (+-2.4) | 400 | 0.70 s |
| ALL rows visible | 97% | 81% | 42% | 27% | 61.8% (+-2.4) | 400 | 0.69 s |
| 4x samples (K 384) | 97% | 88% | 54% | 33% | 68.0% (+-2.3) | 400 | 1.54 s |
| 16 rounds | 97% | 86% | 50% | 38% | 67.8% (+-2.3) | 400 | 1.55 s |

### D3/D4 search (400 items)

| method | b0 | b1 | b2 | b3 | solved | n | time/item |
|---|---|---|---|---|---|---|---|
| enum bottom-up, all-rows signature, 0.6 s cap | 96% | 66% | 34% | 27% | 55.8% (+-2.5) | 400 | 0.30 s |
| enum, all-rows signature, 2 s cap | 96% | 73% | 41% | 33% | 60.8% (+-2.4) | 400 | 0.85 s |
| enum, 6 visible rows + counterexamples, 2 s cap | 98% | 74% | 42% | 30% | 61.0% (+-2.4) | 400 | 0.32 s |
| enum, 6 rows + cex, 0.6 s cap | 98% | 66% | 32% | 24% | 55.0% (+-2.5) | 400 | 0.10 s |
| enum, 6 rows + cex, 6 s cap | 98% | 78% | 44% | 34% | 63.5% (+-2.4) | 400 | 0.92 s |
| guided (heuristic score), 0.6 s | 96% | 61% | 38% | 34% | 57.2% (+-2.5) | 400 | 0.29 s |
| guided (learned scorer), 0.6 s | 95% | 63% | 36% | 32% | 56.5% (+-2.5) | 400 | 0.29 s |
| guided (learned, per-size beam), 0.6 s | 96% | 64% | 34% | 28% | 55.5% (+-2.5) | 400 | 0.30 s |
| guided (heuristic), 2 s | 96% | 70% | 45% | 37% | 62.0% (+-2.4) | 400 | 0.83 s |
| guided (learned), 2 s | 96% | 72% | 40% | 37% | 61.2% (+-2.4) | 400 | 0.84 s |
| guided (learned, per-size beam), 2 s | 96% | 74% | 44% | 38% | 63.0% (+-2.4) | 400 | 0.83 s |

### D4b sketch-and-fill (net R=2 writes whole programs, enumeration repairs one subtree), 400 items; net sampling time 0.35 s is NOT in the fill time

| variant | b0 | b1 | b2 | b3 | solved | n | fill time/item |
|---|---|---|---|---|---|---|---|
| fill pool size<=4 | 97% | 95% | 64% | 42% | 74.5% (+-2.2) | 400 | 0.07 s |
| fill size<=5, 20 samples | 97% | 94% | 58% | 45% | 73.5% (+-2.2) | 400 | 0.32 s |
| fill size<=5, 40 samples | 97% | 96% | 64% | 50% | 76.8% (+-2.1) | 400 | 0.35 s |
| fill size<=5, 60 samples | 97% | 95% | 67% | 50% | 77.2% (+-2.1) | 400 | 0.35 s |
| fill size<=6, 60 samples | 97% | 95% | 74% | 53% | 79.8% (+-2.0) | 400 | 0.70 s |
| fill size<=7, 60 samples (5 s cap) | 97% | 96% | 72% | 52% | 79.2% (+-2.0) | 400 | 1.56 s |
| fill size<=5, 8 rows in pool | 97% | 95% | 68% | 48% | 77.0% (+-2.1) | 400 | 0.31 s |
| fill size<=6, 8 rows in pool | 97% | 96% | 70% | 48% | 77.8% (+-2.1) | 400 | 0.70 s |

sk_h6 outcome: {'net': 203, 'unsolved': 70, 'repaired': 116, 'accepted wrong': 11}
