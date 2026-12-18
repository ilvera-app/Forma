| lib | function | PV3 | PV4 | tier | model check agree/total | plants (REFUTED/UNKNOWN/PROVEN..) | note |
|---|---|---|---|---|---|---|---|
| word-wrap | trimEnd | PROVEN | PROVEN | PROVEN-2 (cvc5 confirmed 20/20 goals) | A 200/200  B 200/200 | REFUTED:5 |  |
| word-wrap | trimTabAndSpaces | UNKNOWN | UNKNOWN |  |  |  | unsupported: string method split |
| word-wrap | identity | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 200/200  B 200/200 |  |  |
| compare-versions | isWildcard | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 200/200  B 200/200 | REFUTED:3 |  |
| compare-versions | forceType | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 0/200  B 0/200 | PROVEN:2 |  |
| compare-versions | assertValidOperator | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 200/200  B 200/200 | UNKNOWN:1 REFUTED:3 |  |
| compare-versions | validateStrict | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 0/200  B 0/200 | UNKNOWN:1 |  |
| content-type | isTypeValid | BOUNDED | BOUNDED |  |  |  |  |
| content-type | isTokenValid | PROVEN | PROVEN | PROVEN-1 (z3 only; no PV4 dump of this proof) |  | UNKNOWN:2 BOUNDED:1 REFUTED:2 |  |
| content-type | isTokenCode | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 200/200  B 200/200 | REFUTED:1 PROVEN:3 |  |
| content-type | parameterValue | UNKNOWN | UNKNOWN |  |  |  | solver: timeout on 18 of 49 goals |
| content-type | unescapeQuotedPairs | PROVEN | PROVEN | PROVEN-1 (z3 only; no PV4 dump of this proof) | A 106/200  B 106/200 | UNKNOWN:4 |  |
| range-parser | parsePos | UNKNOWN | UNKNOWN |  |  |  | solver: timeout on 17 of 17 goals |
| parse-link-header | checkHeader | PROVEN | PROVEN | PROVEN-2 (cvc5 confirmed 2/2 goals) | A 200/200  B 200/200 | PROVEN:2 UNKNOWN:2 REFUTED:1 |  |
| tinyduration | r | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 200/200  B 200/200 | REFUTED:1 |  |
| fast-diff | diff_commonPrefix | UNKNOWN | UNKNOWN |  |  |  | solver: timeout on 3 of 5 goals |
| fast-diff | diff_commonOverlap_ | UNKNOWN | UNKNOWN |  |  |  | unsupported: time limit |
| fast-diff | diff_commonSuffix | UNKNOWN | UNKNOWN |  |  |  | solver: timeout on 5 of 7 goals |
| fast-diff | is_surrogate_pair_start | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 200/200  B 200/200 | REFUTED:2 |  |
| fast-diff | is_surrogate_pair_end | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 200/200  B 200/200 | REFUTED:2 |  |
| fast-diff | starts_with_pair_end | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 0/200  B 0/200 | PROVEN:1 REFUTED:1 |  |
| fast-diff | ends_with_pair_start | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 0/200  B 0/200 | REFUTED:2 UNKNOWN:1 |  |
| minimist | isNumber | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 0/200  B 0/200 | REFUTED:2 PROVEN:2 |  |
| strip-json-comments | stripWithoutWhitespace | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 200/200  B 200/200 |  |  |
| jsesc | fourHexEscape | PROVEN | PROVEN | PROVEN-2 (cvc5 confirmed 1/1 goals) | A 200/200  B 200/200 | REFUTED:3 |  |
| jsesc | isString | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 200/200  B 200/200 | REFUTED:1 |  |
| jsesc | isNumber | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 200/200  B 200/200 | REFUTED:1 |  |
| color-diff | degrees | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 200/200  B 200/200 | REFUTED:3 |  |
| color-diff | radians | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 200/200  B 200/200 | REFUTED:3 |  |
| color-diff | hpF | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 0/200  B 0/200 | REFUTED:5 |  |
| color-diff | dhpF | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 200/200  B 200/200 | PROVEN:1 REFUTED:4 |  |
| color-diff | aHpF | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 200/200  B 200/200 | REFUTED:5 |  |
| color-diff | xyzToLab | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) |  | REFUTED:5 |  |
| markdown-table | defaultStringLength | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 200/200  B 200/200 |  |  |
| markdown-table | serialize | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 8/200  B 8/200 |  |  |
| ngeohash | encode_int | BOUNDED | BOUNDED |  |  |  |  |
| ngeohash | decode_bbox_int | UNKNOWN | UNKNOWN |  |  |  | solver: timeout on 1 of 1 goals |
| ngeohash | get_bit | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 0/200  B 0/200 | REFUTED:1 PROVEN:1 |  |
| ngeohash | decode_int | UNKNOWN | UNKNOWN |  |  |  | solver: timeout on 1 of 1 goals |
| ngeohash | neighbor_int | UNKNOWN | UNKNOWN |  |  |  | solver: timeout on 9 of 9 goals |
| ngeohash | bboxes_int | UNKNOWN | UNKNOWN |  |  |  | unsupported: rust atom [ |
| ngeohash | ensure_valid_lon | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 200/200  B 200/200 | REFUTED:3 UNKNOWN:1 |  |
| ngeohash | ensure_valid_lat | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 200/200  B 200/200 | REFUTED:2 PROVEN:2 |  |
| suncalc | fromJulian | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 0/200  B 0/200 | REFUTED:5 |  |
| suncalc | toDays | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 0/200  B 0/200 | REFUTED:5 |  |
| suncalc | deltaT | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 200/200  B 200/200 | UNKNOWN:5 |  |
| suncalc | toDaysTT | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 0/200  B 0/200 | REFUTED:4 UNKNOWN:1 |  |
| suncalc | azimuth | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 0/200  B 0/200 |  |  |
| suncalc | altitude | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 0/200  B 0/200 | REFUTED:3 |  |
| suncalc | siderealTime | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 200/200  B 200/200 | REFUTED:3 |  |
| suncalc | astroRefraction | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 0/200  B 0/200 | UNKNOWN:1 REFUTED:2 |  |
| suncalc | sunCoords | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 0/200  B 0/200 | REFUTED:3 |  |
| suncalc | getPosition | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 0/200  B 0/200 |  |  |
| suncalc | observerAngle | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 200/200  B 200/200 | REFUTED:3 |  |
| suncalc | wrapPi | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 200/200  B 200/200 | REFUTED:3 |  |
| suncalc | solarTransit | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 0/200  B 0/200 |  |  |
| suncalc | civilMidnight | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 0/200  B 0/200 |  |  |
| suncalc | nutationObliquity | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 0/200  B 0/200 | REFUTED:3 |  |
| suncalc | moonCoords | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 0/200  B 0/200 |  |  |
| suncalc | getMoonPosition | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 0/200  B 0/200 |  |  |
| suncalc | getMoonIllumination | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) |  |  |  |
| suncalc | hoursLater | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 0/200  B 0/200 | REFUTED:3 |  |
| suncalc | moonHeight | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 0/200  B 0/200 |  |  |
| suncalc | refineMoonCross | UNKNOWN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) |  |  |  |
| suncalc | moonHourAngle | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 0/200  B 0/200 |  |  |
| percentile | lessThanZeroError | PROVEN | PROVEN | PROVEN-2 (cvc5 confirmed 1/1 goals) | A 7/200  B 7/200 | REFUTED:2 |  |
| percentile | greaterThanHundredError | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 200/200  B 200/200 | REFUTED:2 |  |
| percentile | nanError | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 200/200  B 200/200 | REFUTED:2 |  |
| percentile | validateInput | UNKNOWN | UNKNOWN |  |  |  |  |
| percentile | getPsValue | PROVEN | PROVEN | PROVEN-2 (no solver goal: same term on both sides) | A 200/200  B 200/200 | REFUTED:3 |  |

NOW: {'PROVEN': 57, 'UNKNOWN': 11, 'BOUNDED': 2}; PROVEN-2: 55, PROVEN-1: 2