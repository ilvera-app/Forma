### nocomp_fresh_1.pkl (60 families, solved by some tier 58)
share solved by tier: compose 0.15, transfer-exact 0.53, transfer-mutant 0.15, scratch 0.97
reuse share (solution produced by compose or transfer, i.e. uses library): 0.68
wall seconds per family (mean / median): scratch 20.88 / 23.02; transfer 12.56 / 1.82; compose 19.08 / 19.81; full 12.46 / 1.73
   full tier, first third 7.29, last third 19.12; scratch first third 16.13, last third 22.07
   full-tier wall time vs library size: slope 0.3301 s per item [0.0413, 0.6717]
   scratch wall time vs library size (should be flat): slope 0.1754 [-0.0325, 0.4034]
cpu seconds per family (mean / median): scratch 20.74 / 22.91; transfer 12.49 / 1.80; compose 18.94 / 19.63; full 12.38 / 1.71
   full tier, first third 7.23, last third 19.03; scratch first third 15.95, last third 21.95
   full-tier cpu time vs library size: slope 0.3291 s per item [0.0414, 0.6687]
   scratch cpu time vs library size (should be flat): slope 0.1768 [-0.0283, 0.4032]
total wall: scratch-only 1253 s, full 747 s -> speedup x1.7
cost of transfer program vs scratch program (both found, n=41): transfer cheaper 0, equal 20, worse 21
transfer hit rate first half 0.73, second half 0.63; compose hit rate first half 0.10 second half 0.20
### nocomp_fresh_2.pkl (60 families, solved by some tier 58)
share solved by tier: compose 0.17, transfer-exact 0.53, transfer-mutant 0.12, scratch 0.97
reuse share (solution produced by compose or transfer, i.e. uses library): 0.65
wall seconds per family (mean / median): scratch 24.93 / 23.84; transfer 16.87 / 2.69; compose 23.28 / 23.23; full 16.69 / 1.77
   full tier, first third 14.60, last third 17.05; scratch first third 21.10, last third 29.90
   full-tier wall time vs library size: slope 0.1784 s per item [-0.0893, 0.4517]
   scratch wall time vs library size (should be flat): slope 0.2678 [-0.0055, 0.6394]
cpu seconds per family (mean / median): scratch 22.76 / 22.38; transfer 15.42 / 2.56; compose 21.23 / 22.19; full 15.25 / 1.62
   full tier, first third 13.93, last third 15.36; scratch first third 19.93, last third 27.20
   full-tier cpu time vs library size: slope 0.1390 s per item [-0.1119, 0.3877]
   scratch cpu time vs library size (should be flat): slope 0.2173 [-0.0406, 0.5630]
total wall: scratch-only 1496 s, full 1001 s -> speedup x1.5
cost of transfer program vs scratch program (both found, n=39): transfer cheaper 0, equal 8, worse 31
transfer hit rate first half 0.70, second half 0.60; compose hit rate first half 0.17 second half 0.17
### nocomp_comp_1.pkl (60 families, solved by some tier 60)
share solved by tier: compose 1.00, transfer-exact 0.22, transfer-mutant 0.00, scratch 0.20
reuse share (solution produced by compose or transfer, i.e. uses library): 1.00
wall seconds per family (mean / median): scratch 23.64 / 23.97; transfer 21.01 / 25.93; compose 0.27 / 0.24; full 0.27 / 0.24
   full tier, first third 0.20, last third 0.35; scratch first third 22.40, last third 25.34
   full-tier wall time vs library size: slope 0.0039 s per item [0.0022, 0.0055]
   scratch wall time vs library size (should be flat): slope 0.0553 [0.0151, 0.0965]
cpu seconds per family (mean / median): scratch 23.46 / 23.90; transfer 20.83 / 25.86; compose 0.26 / 0.24; full 0.26 / 0.24
   full tier, first third 0.20, last third 0.34; scratch first third 22.31, last third 25.06
   full-tier cpu time vs library size: slope 0.0038 s per item [0.0022, 0.0055]
   scratch cpu time vs library size (should be flat): slope 0.0510 [0.0114, 0.0911]
total wall: scratch-only 1418 s, full 16 s -> speedup x88.6
cost of transfer program vs scratch program (both found, n=12): transfer cheaper 1, equal 4, worse 7
transfer hit rate first half 0.23, second half 0.20; compose hit rate first half 1.00 second half 1.00
### nocomp_comp_2.pkl (35 families, solved by some tier 35)
share solved by tier: compose 1.00, transfer-exact 0.11, transfer-mutant 0.00, scratch 0.09
reuse share (solution produced by compose or transfer, i.e. uses library): 1.00
wall seconds per family (mean / median): scratch 25.99 / 25.92; transfer 25.45 / 27.97; compose 0.27 / 0.28; full 0.27 / 0.28
   full tier, first third 0.24, last third 0.32; scratch first third 25.46, last third 28.10
   full-tier wall time vs library size: slope 0.0029 s per item [-0.0002, 0.0061]
   scratch wall time vs library size (should be flat): slope 0.1097 [0.0208, 0.2194]
cpu seconds per family (mean / median): scratch 25.81 / 25.70; transfer 25.28 / 27.80; compose 0.27 / 0.28; full 0.27 / 0.28
   full tier, first third 0.24, last third 0.32; scratch first third 25.30, last third 27.89
   full-tier cpu time vs library size: slope 0.0028 s per item [-0.0002, 0.0061]
   scratch cpu time vs library size (should be flat): slope 0.1074 [0.0197, 0.2151]
total wall: scratch-only 910 s, full 10 s -> speedup x94.9
cost of transfer program vs scratch program (both found, n=3): transfer cheaper 1, equal 1, worse 1
transfer hit rate first half 0.12, second half 0.11; compose hit rate first half 1.00 second half 1.00