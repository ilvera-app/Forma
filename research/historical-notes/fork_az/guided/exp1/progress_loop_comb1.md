R1 selfplay: 48 tasks solved 29 method {'engine': 21, 'mitm': 8} cost mean 4.97 max 18 variants median 12.0 mean 10.2 bad 0 store 2863 macs [('min', 'not'), ('or', 'shl:2'), ('xor', 'shr:2'), ('or', 'shr:1'), ('or', 'shr:2'), ('max', 'neg')] opstat {'forms': [352, 20], 'swap': [386, 40], 'law': [360, 187], 'recomb': [393, 15], 'resyn': [361, 11], 'mitm': [123, 8], 'resid': [324, 0], 'shannon': [27, 0], 'atoms': [8, 0]} (35s)
R1 train: pool rows 113411 loss 1.168 (17s)
R1 TEST NET: 95/240 cost 3.64 nvar 1.0 bad 0 methods {'engine': 95} (66s)
R1 TEST COMB: 120/240 cost 5.34 nvar 10.5 bad 0 methods {'mitm': 48, 'engine': 72} (101s)
R1 done 3.6 min
R2 selfplay: 48 tasks solved 29 method {'engine': 19, 'mitm': 10} cost mean 6.21 max 17 variants median 12.0 mean 12.0 bad 0 store 3179 macs [('min', 'not'), ('or', 'shr:1'), ('or', 'shl:2'), ('xor', 'shr:1'), ('or', 'shr:2'), ('and', 'shr:2')] opstat {'law': [715, 363], 'forms': [78, 9], 'resyn': [66, 11], 'swap': [171, 37], 'recomb': [50, 2], 'mitm': [126, 10], 'resid': [504, 0], 'shannon': [42, 0], 'atoms': [14, 0]} (35s)
R2 train: pool rows 120768 loss 1.400 (6s)
R2 TEST NET: 93/240 cost 3.81 nvar 1.0 bad 0 methods {'engine': 93} (65s)
R2 TEST COMB: 124/240 cost 5.57 nvar 10.0 bad 0 methods {'engine': 74, 'mitm': 50} (101s)
R2 done 3.4 min
R3 selfplay: 48 tasks solved 30 method {'engine': 23, 'mitm': 7} cost mean 5.57 max 21 variants median 12.0 mean 11.6 bad 0 store 3480 macs [('min', 'not'), ('or', 'shr:1'), ('xor', 'shr:1'), ('xor', 'shr:2'), ('or', 'shl:2'), ('or', 'shr:2')] opstat {'mitm': [116, 7], 'law': [711, 316], 'resyn': [241, 6], 'swap': [321, 30], 'forms': [179, 17], 'recomb': [95, 9], 'resid': [360, 0], 'shannon': [30, 0], 'atoms': [9, 0]} (31s)
R3 train: pool rows 127375 loss 1.475 (6s)
R3 TEST NET: 95/240 cost 3.64 nvar 1.0 bad 0 methods {'engine': 95} (69s)
R3 TEST COMB: 122/240 cost 5.81 nvar 10.0 bad 0 methods {'mitm': 48, 'engine': 74} (101s)
R3 done 3.5 min
