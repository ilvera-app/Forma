// T4 DOMAIN HINTS (proposal, written by hand from in1/intent/*.json "intended_domain" and the library's own README/JSDoc).
// Key = lib/function. Value = type terms of the parameters (same term format as obs.json). Used as seeds that override the fuzz-derived ones,
// because the cp1 recordings contain many junk inputs (strings, records of every shape) that are outside any intended domain.
const rgbaN = { rec: { R: { opt: 'num' }, G: { opt: 'num' }, B: { opt: 'num' }, A: { opt: 'num' }, r: { opt: 'num' }, g: { opt: 'num' }, b: { opt: 'num' }, a: { opt: 'num' } } };
export const DOMAIN = {
  'fast-diff/remove_empty_tuples': [{ vec: { tup: ['num', 'str'] } }],
  'color-diff/normalize': [rgbaN],
  'color-diff/rgbaToLab': [rgbaN, { opt: rgbaN }],
  // PR5: markdown-table README: align is a string (or null/undefined; null stays outside the typed domain)
  'markdown-table/toAlignment': [{ opt: 'str' }],
  // PR5: ngeohash JSDoc: latitude/longitude Number|String (numeric domain taken, as the T3 union rule does), numberOfChars Number (optional)
  // PR5: tinyduration s(number, component): a duration field (number or absent) and a unit letter
  // PR5: tinyduration README: serialize(duration) with optional number fields years..seconds and optional negative flag
  'tinyduration/serialize': [{ rec: { years: { opt: 'num' }, months: { opt: 'num' }, weeks: { opt: 'num' }, days: { opt: 'num' }, hours: { opt: 'num' }, minutes: { opt: 'num' }, seconds: { opt: 'num' }, negative: { opt: 'bool' } } }],
  'tinyduration/s': [{ opt: 'num' }, 'str'],
  // PR5: range-parser README: format({ type, ranges: [{ start, end }] })
  'range-parser/format': [{ rec: { type: 'str', ranges: { vec: { rec: { start: 'num', end: 'num' } } } } }],
  'ngeohash/encode': ['num', 'num', { opt: 'num' }],
  'ngeohash/bboxes': ['num', 'num', 'num', 'num', { opt: 'num' }],
};
