# Additional diagnostic after the timed run

Registered after inspecting the 778-block training ledger, before reading the comparison results. The primary overnight selection remains fixed. No further optimizer updates or new training data.

All 778 student blocks began at the original parent because none cleared the internal monitor. The selected student is the last partial block, with only 168 gradient updates. The selected uniform control is block 550, with 1,760 updates. Reporting 1,367,688 updates as consecutive learning for either export would be wrong.

Test if information shared across the saved blocks can be recovered. For each strategy separately, take the elementwise arithmetic mean of every completed block's weights, weighted by that block's actual update count. Include the last partial block proportionally. Verify identical input normalization and parameter shapes, every hash, inherited weights and total count. Average in float64 and store in the original runtime precision. Keep these exploratory exports separate from the primary comparison. Use the same grouped development judge, ordinary coding replay and additional cases. The two averages cannot retroactively qualify the timed trial. Report regardless of outcome and leave the default untouched.
