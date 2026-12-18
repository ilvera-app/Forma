# CLEAN1 hand check (my own reading), T1, twin+vote, size all, 20 random successes per variant (seed 5). Raw pieces: handcheck_raw.txt
real = same job, written independently. flagged = probe coincidence (different job) or lineage/near copy.
a_wide: 15/20 real. Flagged: numericString<=isNumber (different job), lz-string compressToUTF16 (fork), path join and posix.dirname (Node path ports), iconv _canonicalizeEncoding<=headerKey (coincidence).
b_D: 15/20 real. Flagged: jsonPatchPathConverter<=getVanityStub, path join (Node port), isFullWidth<=isVariableWidth, html-entities encode<=apos, underscore isFinite<=underscore-plus (fork).
c_D: 14/20 real (70%). Flagged: change-case split<=Texts.words (minified copy), path isAbsolute (Node port), arrayify<=normalizeClassName, underscore isFinite (fork), ramda complement<=hasJongseong, xml nmToken<=isClauseSlotName.
d_D: 14/20 real (70%). Flagged: nanomatch not<=toPath, flow-parser replaceInArray<=enclose, path isAbsolute, radash diff<=unicode.toArray, pluralize isSingular (rewrite of same lib), path extname.
Note: the copy filter (d) does NOT remove these (path ports, forks) because the family test is source similarity >50% and they are rewrites. Probe coincidences (different job, same answers on probes) are NOT removed by any trust level: PROVE1 audits fresh inputs per unit, not whether a TARGET and its twin are the same job.
