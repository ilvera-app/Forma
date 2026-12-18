### target mdast-util-from-markdown:fromMarkdown  | judge says delivered piece is WRONG
WISH: "from markdown"
DELIVERED: color-id:from  (library color-id)
WHAT THE EVIDENCE SAYS (the library's own tests/README, 2 checkable cases):
  - ""  ->  {"type":"root","children":[],"position":{"start"..
  - "a\nb"  ->  {"type":"root","children":[{"type":"paragraph","..
THE DELIVERED PIECE PASSES 0 of 2 cases.
  - fails: ""  (evidence wants {"type":"root","children":[],"position":{"start"..)
  - fails: "a\nb"  (evidence wants {"type":"root","children":[{"type":"paragraph","..)
NOT COVERED BY ANY EVIDENCE: only spaces, long input, non-text input, error cases
WHAT THE DOCS SAY: Turn markdown into a syntax tree.
TYPES KNOWN: no.   Cases that are only descriptive (no checkable answer): 46 call(s).
VERDICT: it breaks 2 case(s) a human wrote down. I would NOT deliver it as final.

### target color-convert:cmyk.ansi16  | judge says delivered piece is WRONG
WISH: "ansi16 cmyk"
DELIVERED: jsbi:__clz30  (library jsbi)
WHAT THE EVIDENCE SAYS (the library's own tests/README, 1 checkable cases):
  - [30,0,50,22]  ->  93
THE DELIVERED PIECE PASSES 0 of 1 cases.
  - fails: [30,0,50,22]  (evidence wants 93)
NOT COVERED BY ANY EVIDENCE: empty text, only spaces, special/unicode characters, long input, error cases
TYPES KNOWN: no.   Cases that are only descriptive (no checkable answer): 0 call(s).
VERDICT: it breaks 1 case(s) a human wrote down. I would NOT deliver it as final.

### target color-convert:hsv.hex  | judge says delivered piece is WRONG
WISH: "hex hsv"
DELIVERED: happy-codec:decodeHex  (library happy-codec)
WHAT THE EVIDENCE SAYS (the library's own tests/README, 1 checkable cases):
  - [251,80,42]  ->  "25156B"
THE DELIVERED PIECE PASSES 0 of 1 cases.
  - fails: [251,80,42]  (evidence wants "25156B")
NOT COVERED BY ANY EVIDENCE: empty text, only spaces, special/unicode characters, long input, error cases
TYPES KNOWN: no.   Cases that are only descriptive (no checkable answer): 0 call(s).
VERDICT: it breaks 1 case(s) a human wrote down. I would NOT deliver it as final.

### target color-convert:gray.hex  | judge says delivered piece is WRONG
WISH: "gray hex"
DELIVERED: @thi.ng/hex:U24  (library @thi.ng/hex)
WHAT THE EVIDENCE SAYS (the library's own tests/README, 3 checkable cases):
  - [50]  ->  "808080"
  - [100]  ->  "FFFFFF"
  - [0]  ->  "000000"
THE DELIVERED PIECE PASSES 1 of 3 cases.
  - fails: [50]  (evidence wants "808080")
  - fails: [100]  (evidence wants "FFFFFF")
NOT COVERED BY ANY EVIDENCE: empty text, only spaces, special/unicode characters, long input, error cases
TYPES KNOWN: no.   Cases that are only descriptive (no checkable answer): 0 call(s).
VERDICT: it breaks 2 case(s) a human wrote down. I would NOT deliver it as final.

### target pluralize:isSingular  | judge says delivered piece is RIGHT
WISH: "is singular"
DELIVERED: @hsworks/pluralize:isSingular  (library @hsworks/pluralize)
WHAT THE EVIDENCE SAYS (the library's own tests/README, 1 checkable cases):
  - "test"  ->  true
THE DELIVERED PIECE PASSES 1 of 1 cases.
NOT COVERED BY ANY EVIDENCE: empty text, only spaces, special/unicode characters, long input, non-text input, error cases
TYPES KNOWN: no.   Cases that are only descriptive (no checkable answer): 0 call(s).
VERDICT: it passes every case the evidence lists BUT the evidence is thin (only 1 case(s)): a look-alike could pass too. Do not trust it without a person looking.

### target is-glob:default  | judge says delivered piece is WRONG
WISH: "default"
DELIVERED: has-glob:default  (library has-glob)
WHAT THE EVIDENCE SAYS (the library's own tests/README, 101 checkable cases):
  - "abc/{a,b}.js"  ->  true
  - "abc/?(a).js"  ->  true
  - "abc/\\{a,b}.js"  ->  false
THE DELIVERED PIECE PASSES 101 of 101 cases.
NOT COVERED BY ANY EVIDENCE: empty text, only spaces, long input, error cases
WHAT THE DOCS SAY: Returns `true` if the given string looks like a glob pattern or an extglob pattern. This makes it easy to create code that only uses externa..
TYPES KNOWN: no.   Cases that are only descriptive (no checkable answer): 202 call(s).
VERDICT: it passes every case the evidence lists; edge cases are covered. Anything outside the list above is still a guess.

### target comma-separated-tokens:parse  | judge says delivered piece is RIGHT
WISH: "parse"
DELIVERED: @mulmoclaude/common:parseCsvList  (library @mulmoclaude/common)
WHAT THE EVIDENCE SAYS (the library's own tests/README, 4 checkable cases):
  - ","  ->  [""]
  - ",,"  ->  ["",""]
  - " a ,b,,d d "  ->  ["a","b","","d d"]
THE DELIVERED PIECE PASSES 0 of 4 cases.
  - fails: ","  (evidence wants [""])
  - fails: ",,"  (evidence wants ["",""])
  - fails: " a ,b,,d d "  (evidence wants ["a","b","","d d"])
NOT COVERED BY ANY EVIDENCE: empty text, only spaces, special/unicode characters, long input, non-text input, error cases
WHAT THE DOCS SAY: Parse comma-separated tokens to an array.
TYPES KNOWN: no.   Cases that are only descriptive (no checkable answer): 0 call(s).
VERDICT: it breaks 4 case(s) a human wrote down. I would NOT deliver it as final.

### target color-convert:hcg.hsv  | judge says delivered piece is WRONG
WISH: "hcg hsv"
DELIVERED: ntcjs:hsl  (library ntcjs)
WHAT THE EVIDENCE SAYS (the library's own tests/README, 1 checkable cases):
  - [96,39,64]  ->  [96,50,78]
THE DELIVERED PIECE PASSES 0 of 1 cases.
  - fails: [96,39,64]  (evidence wants [96,50,78])
NOT COVERED BY ANY EVIDENCE: empty text, only spaces, special/unicode characters, long input, error cases
TYPES KNOWN: no.   Cases that are only descriptive (no checkable answer): 0 call(s).
VERDICT: it breaks 1 case(s) a human wrote down. I would NOT deliver it as final.

### target color-convert:gray.hsl  | judge says delivered piece is WRONG
WISH: "gray hsl"
DELIVERED: ntcjs:hsl  (library ntcjs)
WHAT THE EVIDENCE SAYS (the library's own tests/README, 1 checkable cases):
  - [50]  ->  [0,0,50]
THE DELIVERED PIECE PASSES 0 of 1 cases.
  - fails: [50]  (evidence wants [0,0,50])
NOT COVERED BY ANY EVIDENCE: empty text, only spaces, special/unicode characters, long input, error cases
TYPES KNOWN: no.   Cases that are only descriptive (no checkable answer): 0 call(s).
VERDICT: it breaks 1 case(s) a human wrote down. I would NOT deliver it as final.

### target micromatch:braces  | judge says delivered piece is WRONG
WISH: "braces"
DELIVERED: fill-range:default  (library fill-range)
WHAT THE EVIDENCE SAYS (the library's own tests/README, 2 checkable cases):
  - "{a,b}"  ->  ["(a|b)"]
  - "foo/{a,b,c}/bar"  ->  ["foo/(a|b|c)/bar"]
THE DELIVERED PIECE PASSES 0 of 2 cases.
  - fails: "{a,b}"  (evidence wants ["(a|b)"])
  - fails: "foo/{a,b,c}/bar"  (evidence wants ["foo/(a|b|c)/bar"])
NOT COVERED BY ANY EVIDENCE: empty text, only spaces, long input, non-text input, error cases
TYPES KNOWN: no.   Cases that are only descriptive (no checkable answer): 3 call(s).
VERDICT: it breaks 2 case(s) a human wrote down. I would NOT deliver it as final.

### target string-width:default  | judge says delivered piece is RIGHT
WISH: "default"
DELIVERED: @oxog/string:getStringWidth  (library @oxog/string)
WHAT THE EVIDENCE SAYS (the library's own tests/README, 3 checkable cases):
  - "a"  ->  1
  - "古"  ->  2
  - "\u001b[1m古\u001b[22m"  ->  2
THE DELIVERED PIECE PASSES 2 of 3 cases.
  - fails: "\u001b[1m古\u001b[22m"  (evidence wants 2)
NOT COVERED BY ANY EVIDENCE: empty text, only spaces, long input, non-text input, error cases
WHAT THE DOCS SAY: Get the visual width of a string - the number of columns required to display it
TYPES KNOWN: yes.   Cases that are only descriptive (no checkable answer): 8 call(s).
VERDICT: it breaks 1 case(s) a human wrote down. I would NOT deliver it as final.

### target color-convert:cmyk.rgb  | judge says delivered piece is WRONG
WISH: "cmyk rgb"
DELIVERED: nvector-geodesy:fromRotationMatrix  (library nvector-geodesy)
WHAT THE EVIDENCE SAYS (the library's own tests/README, 1 checkable cases):
  - [30,0,50,22]  ->  [139,199,99]
THE DELIVERED PIECE PASSES 0 of 1 cases.
  - fails: [30,0,50,22]  (evidence wants [139,199,99])
NOT COVERED BY ANY EVIDENCE: empty text, only spaces, special/unicode characters, long input, error cases
TYPES KNOWN: no.   Cases that are only descriptive (no checkable answer): 0 call(s).
VERDICT: it breaks 1 case(s) a human wrote down. I would NOT deliver it as final.

### target color-convert:oklch.rgb  | judge says delivered piece is WRONG
WISH: "oklch rgb"
DELIVERED: colr-convert:hsl.rgb  (library colr-convert)
WHAT THE EVIDENCE SAYS (the library's own tests/README, 1 checkable cases):
  - [64,22,295]  ->  [154,101,255]
THE DELIVERED PIECE PASSES 0 of 1 cases.
  - fails: [64,22,295]  (evidence wants [154,101,255])
NOT COVERED BY ANY EVIDENCE: empty text, only spaces, special/unicode characters, long input, error cases
TYPES KNOWN: no.   Cases that are only descriptive (no checkable answer): 0 call(s).
VERDICT: it breaks 1 case(s) a human wrote down. I would NOT deliver it as final.

### target color-convert:rgb.hcg  | judge says delivered piece is WRONG
WISH: "hcg rgb"
DELIVERED: nvector-geodesy:rotationMatrixToEulerZYX  (library nvector-geodesy)
WHAT THE EVIDENCE SAYS (the library's own tests/README, 1 checkable cases):
  - [140,200,100]  ->  [96,39,65]
THE DELIVERED PIECE PASSES 0 of 1 cases.
  - fails: [140,200,100]  (evidence wants [96,39,65])
NOT COVERED BY ANY EVIDENCE: empty text, only spaces, special/unicode characters, long input, error cases
TYPES KNOWN: no.   Cases that are only descriptive (no checkable answer): 0 call(s).
VERDICT: it breaks 1 case(s) a human wrote down. I would NOT deliver it as final.

### target decamelize:default  | judge says delivered piece is RIGHT
WISH: "default"
DELIVERED: camel-kit:decamelize  (library camel-kit)
WHAT THE EVIDENCE SAYS (the library's own tests/README, 80 checkable cases):
  - ""  ->  ""
  - "A"  ->  "a"
  - "A B"  ->  "a b"
  - must FAIL (throw) on: 42
THE DELIVERED PIECE PASSES 64 of 80 cases.
  - fails: "caféMenu"  (evidence wants "café_menu")
  - fails: "phốBar"  (evidence wants "phố_bar")
  - fails: "XMLÉcole"  (evidence wants "xml_école")
NOT COVERED BY ANY EVIDENCE: only spaces, long input
WHAT THE DOCS SAY: Convert a camelized string into a lowercased one with a custom separator: unicornRainbow → unicorn_rainbow
TYPES KNOWN: yes.   Cases that are only descriptive (no checkable answer): 51 call(s).
VERDICT: it breaks 16 case(s) a human wrote down. I would NOT deliver it as final.

### target camelcase:default  | judge says delivered piece is RIGHT
WISH: "default"
DELIVERED: @cjser/camelcase__v9_0_0:  (library @cjser/camelcase__v9_0_0)
WHAT THE EVIDENCE SAYS (the library's own tests/README, 167 checkable cases):
  - "b2b_registration_request"  ->  "b2bRegistrationRequest"
  - "b2b-registration-request"  ->  "b2bRegistrationRequest"
  - "b2b_registration_b2b_request"  ->  "b2bRegistrationB2bRequest"
  - must FAIL (throw) on: 1
THE DELIVERED PIECE PASSES 167 of 167 cases.
NOT COVERED BY ANY EVIDENCE: long input
WHAT THE DOCS SAY: Convert a dash/dot/underscore/space separated string to camelCase or PascalCase: `foo-bar` → `fooBar`
TYPES KNOWN: yes.   Cases that are only descriptive (no checkable answer): 48 call(s).
VERDICT: it passes every case the evidence lists; edge cases are covered. Anything outside the list above is still a guess.

### target color-convert:hsv.hsl  | judge says delivered piece is WRONG
WISH: "hsl hsv"
DELIVERED: ntcjs:hsl  (library ntcjs)
WHAT THE EVIDENCE SAYS (the library's own tests/README, 2 checkable cases):
  - [96,50,78]  ->  [96,47,59]
  - [0,0,0]  ->  [0,0,0]
THE DELIVERED PIECE PASSES 0 of 2 cases.
  - fails: [96,50,78]  (evidence wants [96,47,59])
  - fails: [0,0,0]  (evidence wants [0,0,0])
NOT COVERED BY ANY EVIDENCE: empty text, only spaces, special/unicode characters, long input, error cases
TYPES KNOWN: no.   Cases that are only descriptive (no checkable answer): 0 call(s).
VERDICT: it breaks 2 case(s) a human wrote down. I would NOT deliver it as final.

### target color-convert:hwb.rgb  | judge says delivered piece is WRONG
WISH: "hwb rgb"
DELIVERED: colr-convert:rgb.hsl  (library colr-convert)
WHAT THE EVIDENCE SAYS (the library's own tests/README, 12 checkable cases):
  - [0,0,0]  ->  [255,0,0]
  - [0,20,40]  ->  [153,51,51]
  - [0,40,40]  ->  [153,102,102]
THE DELIVERED PIECE PASSES 0 of 12 cases.
  - fails: [0,0,0]  (evidence wants [255,0,0])
  - fails: [0,20,40]  (evidence wants [153,51,51])
  - fails: [0,40,40]  (evidence wants [153,102,102])
NOT COVERED BY ANY EVIDENCE: empty text, only spaces, special/unicode characters, long input, error cases
TYPES KNOWN: no.   Cases that are only descriptive (no checkable answer): 0 call(s).
VERDICT: it breaks 12 case(s) a human wrote down. I would NOT deliver it as final.

### target jsesc:default  | judge says delivered piece is WRONG
WISH: "default"
DELIVERED: whitescape:  (library whitescape)
WHAT THE EVIDENCE SAYS (the library's own tests/README, 12 checkable cases):
  - "\u00001"  ->  "\\x001"
  - "\u00008"  ->  "\\x008"
  - "\u00009"  ->  "\\x009"
THE DELIVERED PIECE PASSES 0 of 12 cases.
  - fails: "\u00001"  (evidence wants "\\x001")
  - fails: "\u00008"  (evidence wants "\\x008")
  - fails: "\u00009"  (evidence wants "\\x009")
NOT COVERED BY ANY EVIDENCE: empty text, only spaces, long input, error cases
WHAT THE DOCS SAY: Given some data, jsesc returns the shortest possible stringified & ASCII-safe representation of that data.
TYPES KNOWN: no.   Cases that are only descriptive (no checkable answer): 7 call(s).
VERDICT: it breaks 12 case(s) a human wrote down. I would NOT deliver it as final.

### target yaml:parse  | judge says delivered piece is RIGHT
WISH: "parse"
DELIVERED: tap-yaml:parse  (library tap-yaml)
WHAT THE EVIDENCE SAYS (the library's own tests/README, 8 checkable cases):
  - "[ ? ]"  ->  [{"":null}]
  - "[? 123]"  ->  [{"123":null}]
  - "[ 123, ? ]"  ->  [123,{"":null}]
  - must FAIL (throw) on: "&a{}"
THE DELIVERED PIECE PASSES 8 of 8 cases.
NOT COVERED BY ANY EVIDENCE: empty text, only spaces, non-text input
WHAT THE DOCS SAY: Parse `source` as a YAML stream.

Errors are not thrown, but included in the result as `{ type: 'error', message }` tokens.
TYPES KNOWN: yes.   Cases that are only descriptive (no checkable answer): 77 call(s).
VERDICT: it passes every case the evidence lists; edge cases are covered. Anything outside the list above is still a guess.
