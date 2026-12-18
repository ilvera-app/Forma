| lib | function | public | before | now | how / why |
|---|---|---|---|---|---|
| word-wrap | trimEnd |  | UNKNOWN | PROVEN | loop-invariant  |
| word-wrap | trimTabAndSpaces |  | NEW | UNKNOWN |  unsupported: string method split |
| word-wrap | identity |  | PROVEN | PROVEN |   |
| compare-versions | isWildcard |  | PROVEN | PROVEN |   |
| compare-versions | forceType |  | UNKNOWN | PROVEN |   |
| compare-versions | assertValidOperator |  | NEW | PROVEN |   |
| compare-versions | validateStrict | yes | PROVEN | PROVEN |   |
| content-type | isTypeValid | yes | UNKNOWN | BOUNDED | summaries: isTokenCode,is_token_code  |
| content-type | isTokenValid | yes | UNKNOWN | PROVEN | loop-invariant  |
| content-type | isTokenCode |  | PROVEN | PROVEN |   |
| content-type | parameterValue |  | NEW | UNKNOWN | summaries: isTokenCode,is_token_code solver: timeout on 18 of 49 goals |
| content-type | unescapeQuotedPairs |  | UNKNOWN | PROVEN | loop-invariant  |
| range-parser | parsePos |  | UNKNOWN | UNKNOWN |  solver: timeout on 17 of 17 goals |
| parse-link-header | checkHeader |  | PROVEN | PROVEN |   |
| tinyduration | r |  | PROVEN | PROVEN |   |
| fast-diff | diff_commonPrefix |  | UNKNOWN | UNKNOWN | summaries: is_surrogate_pair_start solver: timeout on 3 of 5 goals |
| fast-diff | diff_commonOverlap_ |  | NEW | UNKNOWN |  unsupported: time limit |
| fast-diff | diff_commonSuffix |  | UNKNOWN | UNKNOWN | summaries: is_surrogate_pair_end solver: timeout on 5 of 7 goals |
| fast-diff | is_surrogate_pair_start |  | PROVEN | PROVEN |   |
| fast-diff | is_surrogate_pair_end |  | PROVEN | PROVEN |   |
| fast-diff | starts_with_pair_end |  | UNKNOWN | PROVEN |   |
| fast-diff | ends_with_pair_start |  | UNKNOWN | PROVEN |   |
| minimist | isNumber |  | PROVEN | PROVEN |   |
| strip-json-comments | stripWithoutWhitespace |  | PROVEN | PROVEN |   |
| jsesc | fourHexEscape |  | UNKNOWN | PROVEN |   |
| jsesc | isString |  | PROVEN | PROVEN |   |
| jsesc | isNumber |  | PROVEN | PROVEN |   |
| color-diff | degrees |  | PROVEN | PROVEN |   |
| color-diff | radians |  | PROVEN | PROVEN |   |
| color-diff | hpF |  | PROVEN | PROVEN |   |
| color-diff | dhpF |  | PROVEN | PROVEN |   |
| color-diff | aHpF |  | PROVEN | PROVEN |   |
| color-diff | xyzToLab |  | UNKNOWN | PROVEN |   |
| markdown-table | defaultStringLength |  | PROVEN | PROVEN |   |
| markdown-table | serialize |  | NEW | PROVEN |   |
| ngeohash | encode_int | yes | NOT-RUN | BOUNDED |   |
| ngeohash | decode_bbox_int | yes | UNKNOWN | UNKNOWN |  solver: timeout on 1 of 1 goals |
| ngeohash | get_bit |  | PROVEN | PROVEN |   |
| ngeohash | decode_int | yes | NEW | UNKNOWN | summaries: get_bit solver: timeout on 1 of 1 goals |
| ngeohash | neighbor_int | yes | NEW | UNKNOWN |  solver: timeout on 9 of 9 goals |
| ngeohash | bboxes_int | yes | NEW | UNKNOWN |  unsupported: rust atom [ |
| ngeohash | ensure_valid_lon |  | UNKNOWN | PROVEN |   |
| ngeohash | ensure_valid_lat |  | PROVEN | PROVEN |   |
| suncalc | fromJulian |  | UNKNOWN | PROVEN |   |
| suncalc | toDays |  | UNKNOWN | PROVEN |   |
| suncalc | deltaT |  | UNKNOWN | PROVEN |   |
| suncalc | toDaysTT |  | UNKNOWN | PROVEN |   |
| suncalc | azimuth |  | NOT-RUN | PROVEN |   |
| suncalc | altitude |  | PROVEN | PROVEN |   |
| suncalc | siderealTime |  | PROVEN | PROVEN |   |
| suncalc | astroRefraction |  | PROVEN | PROVEN |   |
| suncalc | sunCoords |  | UNKNOWN | PROVEN |   |
| suncalc | getPosition | yes | UNKNOWN | PROVEN |   |
| suncalc | observerAngle |  | PROVEN | PROVEN |   |
| suncalc | wrapPi |  | UNKNOWN | PROVEN |   |
| suncalc | solarTransit |  | UNKNOWN | PROVEN |   |
| suncalc | civilMidnight |  | UNKNOWN | PROVEN |   |
| suncalc | nutationObliquity |  | UNKNOWN | PROVEN |   |
| suncalc | moonCoords |  | UNKNOWN | PROVEN |   |
| suncalc | getMoonPosition | yes | UNKNOWN | PROVEN |   |
| suncalc | getMoonIllumination | yes | UNKNOWN | PROVEN |   |
| suncalc | hoursLater |  | UNKNOWN | PROVEN |   |
| suncalc | moonHeight |  | UNKNOWN | PROVEN |   |
| suncalc | refineMoonCross |  | UNKNOWN | UNKNOWN |  unsupported: time limit |
| suncalc | moonHourAngle |  | UNKNOWN | PROVEN |   |
| percentile | lessThanZeroError |  | PROVEN | PROVEN |   |
| percentile | greaterThanHundredError |  | PROVEN | PROVEN |   |
| percentile | nanError |  | PROVEN | PROVEN |   |
| percentile | validateInput |  | NEW | UNKNOWN |   |
| percentile | getPsValue |  | PROVEN | PROVEN |   |

NOW: {'PROVEN': 56, 'UNKNOWN': 12, 'BOUNDED': 2} of 70
PUBLIC: {'PROVEN': 5, 'BOUNDED': 2, 'UNKNOWN': 4} of 11
BEFORE (pv2): {'UNKNOWN': 31, 'NEW': 9, 'PROVEN': 28, 'NOT-RUN': 2}