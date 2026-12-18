// final run: all specs + own tests -> in1/intent/*.json, in1/INTENT.md, in1/out/summary.json
import {runAll,FACTS} from './fw.mjs';
import fs from 'fs';import {spawnSync} from 'child_process';
for(const w of ['specs1','specs2','specs3','specs4']) await import('./'+w+'.mjs');
const N=+(process.env.N||1500);
const res=await runAll(N,12345);
const H={ // hand-check verdicts (source/README read)
'td.reject_invalid':['REAL-INSIDE','Regex in tinyduration dist/index.js has no ^ or $ anchors, so junk before/after and repeated or out-of-order units are ignored. README: throws InvalidDurationError for invalid strings.','Anchor the regex (^...$) and reject duplicate/out-of-order units.'],
'cv.oracle_sat':['REAL-INSIDE','satisfies("1.1.1","1.x") is false (npm: true). compareSegments pads missing segments with "0", so partial versions behave as x.y.0 and "x" only wildcards its own slot. "*" and "x" alone throw (validateAndParse). README claims npm ranges.','Treat missing segments after a wildcard/partial range as wildcards; accept "*" / "x" / "" as any-version.'],
'cv.sat_self':['REAL-INSIDE','Same root cause as cv.oracle_sat: satisfies(v,"*") throws "Invalid argument not valid semver".','Accept "*".'],
'qs.emptykey':['REAL-INSIDE','stringify({"":"v"}) gives "=v"; parse regex needs 1+ key chars so "=v" parses as {v:""}: key and value swapped.','Parse "=v" as key "" value "v" (or have stringify skip empty keys).'],
'qs.roundtrip_proto':['DESIGN','parse uses `key in result` so keys like constructor/toString/__proto__ are dropped. Source comment says this is on purpose (security), but it also drops legit keys.','Use hasOwnProperty plus a null-prototype result object.'],
'sq.roundtrip':['REAL-INSIDE','parse sets isGlob before checking the escape flag (parse.js line 264), so an escaped \\* or \\? is reported as {op:"glob"}. quote() escapes * ? so parse(quote([s])) is not [s].','Compute isGlob only when not escaped.'],
'jp.proto':['REAL-INSIDE','get({}, "/constructor") returns Object. set() refuses constructor/prototype/__proto__ but get() has no guard (no hasOwnProperty).','Return undefined for non-own properties.'],
'jp.nulldoc':['REAL-OUTSIDE','typeof null === "object" passes the guard, then obj[x] throws a raw TypeError.','Reject null with the same "Invalid input object." error.'],
'gh.pole_neighbors':['REAL-INSIDE','neighbor() clamps latitude to +-90 so the north neighbour of a top-row cell encodes back to the SAME cell; neighbors() then lists the cell itself and duplicates.','Drop or mark non-existent polar neighbours (return null) instead of the cell itself.'],
'gh.badinput':['REAL-OUTSIDE','encode never validates: lat 100, lon 200, NaN return a hash silently.','Throw or clamp explicitly; reject NaN.'],
'js.opts_combo':['REAL-INSIDE','numbers:"hexadecimal"/"binary"/"octal" on a NEGATIVE integer gives 0x-3 / 0b-0.1 (invalid JS). README: integer literals. Fractions also give invalid output (outside: README says integers).','Emit "-0x3" (sign before prefix).'],
'pc.null_p':['REAL-OUTSIDE','validateInput accepts p="0", null, false, "" (Number(p)==0) but getPsValue tests p===0 so they return undefined instead of the minimum.','Use Number(p) in getPsValue.'],
'pc.empty':['REAL-OUTSIDE','percentile(50,[]) returns undefined with no error.','Throw or document.'],
'leb.truncated':['REAL-OUTSIDE','decode of bytes whose last byte has the continuation bit reads undefined and returns "0" (unsigned) instead of failing.','Throw on end of input.'],
'fd.lone_nocrash':['REAL-OUTSIDE','diff("\u{1F600}","\\ud83d \\ude00") (second string has lone surrogates) -> RangeError: Maximum call stack size exceeded. Infinite recursion on small input. Well-formed inputs never crashed (fd.wf_nocrash 12000 trials).','Guard the surrogate-pair helpers against lone surrogates.'],
'fd.reconstruct':['REAL-OUTSIDE','Same stack overflow, hit via lone-surrogate inputs.',''],
'fd.normalform':['REAL-OUTSIDE','Same stack overflow, hit via lone-surrogate inputs.',''],
'fd.cursor':['REAL-OUTSIDE','Same stack overflow with cursor_pos and lone surrogates.',''],
'fd.prefix':['FALSE-ALARM','diff("ab","acbcab") = [[1,"acbc"],[0,"ab"]] is a valid diff; common prefix need not be kept. My fact was wrong.',''],
'td.roundtrip':['FALSE-ALARM','{years:0,negative:true} serialises to PT0S: negative zero has no meaning. Harmless.',''],
'td.nothrow':['REAL-OUTSIDE','parse("P-1,3D...") accepts negative component values (days:-1.3). README does not list per-component signs. Same unanchored-regex family.','Reject negative components.'],
'mm.bigint':['DESIGN','Numbers beyond 2^53 are rounded to float: documented number parsing.',''],
'sc.polar':['FALSE-ALARM','sunset is null because it falls just outside the solar-day window while sunsetStart is inside; d.ts says null when the event does not occur. Flags alwaysUp/Down not required.',''],
'sq.bash_parse':['FALSE-ALARM','Only a dangling trailing backslash differs (bash treats it as line continuation). Garbage input; oracle artefact.','']
};
const own=[];for(const l of ['minimist','leb128','parse-link-header','ngeohash']){const x=spawnSync(process.execPath,['owntests.mjs',l],{encoding:'utf8',env:process.env});const m=(x.stdout||'').trim().split('\n').filter(s=>s.startsWith('{')).pop();own.push(m?JSON.parse(m):{lib:l,error:'no output'})}
const byLib={};for(const f of FACTS)(byLib[f.lib]??={facts:[],}).facts.push(f);
const sum={libs:{},verdicts:{},unreviewed:[],totalFacts:res.length,totalTrials:0,own};
for(const r of res){sum.totalTrials+=r.trials;const L=sum.libs[r.lib]??={facts:0,viol:0,real_inside:0,real_outside:0,design:0,false_alarm:0,bugs:[]};L.facts++;
 if(r.nViol){L.viol++;const h=H[r.id];if(!h){sum.unreviewed.push(r.id);continue}const [v,why,fix]=h;sum.verdicts[v]=(sum.verdicts[v]||0)+1;
  if(v==='REAL-INSIDE')L.real_inside++;else if(v==='REAL-OUTSIDE')L.real_outside++;else if(v==='DESIGN')L.design++;else L.false_alarm++;
  const e=r.viol[0];L.bugs.push({fact:r.id,verdict:v,function:r.fn,input:e.input,original_output:e.output,why_unintended:why,proposed_fix:fix,reported_reason:e.why,inside_intended_domain:v==='REAL-INSIDE'})}}
fs.mkdirSync((process.env.FORMA_MIGRATION_ROOT + '/in1/intent'),{recursive:true});
for(const lib of Object.keys(sum.libs)){const fs_=res.filter(r=>r.lib===lib).map(r=>({id:r.id,function:r.fn,fact:r.text,source:r.source,confidence:r.conf,domain:r.domain,trials:r.trials,violations:r.nViol,status:r.nViol?(H[r.id]?H[r.id][0]:'UNREVIEWED'):'holds'}));
 const o={library:lib,format:'in1-intent-v1',use_for_gate:'bugs[].input marks an intended difference: new==old is NOT required there; new must follow proposed_fix or the owner decides',intended_domain:[...new Set(fs_.map(f=>f.domain))],facts:fs_,bugs:sum.libs[lib].bugs,own_tests:own.find(o=>o.lib===lib)||null};
 fs.writeFileSync((process.env.FORMA_MIGRATION_ROOT + '/in1/intent/')+lib+'.json',JSON.stringify(o,null,1))}
fs.writeFileSync((process.env.FORMA_MIGRATION_ROOT + '/in1/out/summary.json'),JSON.stringify(sum,null,1));
let md='# IN1 INTENT (MODEL.md section 24)\n\nGenerated by in1/ts/build.mjs. Per-library files: in1/intent/<lib>.json.\n\n| library | facts | violated | real inside | real outside | design | false alarm |\n|---|---|---|---|---|---|---|\n';
for(const [k,L] of Object.entries(sum.libs))md+=`| ${k} | ${L.facts} | ${L.viol} | ${L.real_inside} | ${L.real_outside} | ${L.design} | ${L.false_alarm} |\n`;
md+='\nVerdicts: '+JSON.stringify(sum.verdicts)+'\nUnreviewed: '+JSON.stringify(sum.unreviewed)+'\nOwn tests: '+own.map(o=>`${o.lib} ${o.assertions} assertions, ${o.failed?o.failed.length:'?'} failed`).join('; ')+'\n\n## Suspected bugs (intended differences)\n';
for(const L of Object.values(sum.libs))for(const b of L.bugs)if(b.verdict.startsWith('REAL'))md+=`\n- [${b.verdict}] ${b.function} (${b.fact}): input ${String(b.input).slice(0,120)} -> ${String(b.original_output).slice(0,120)}\n  why: ${b.why_unintended}\n  fix: ${b.proposed_fix}\n`;
fs.writeFileSync((process.env.FORMA_MIGRATION_ROOT + '/in1/INTENT.md'),md);
console.log(JSON.stringify({facts:sum.totalFacts,trials:sum.totalTrials,verdicts:sum.verdicts,unreviewed:sum.unreviewed,own:own.map(o=>[o.lib,o.assertions,o.failed&&o.failed.length])}));
for(const [k,L] of Object.entries(sum.libs))console.log(k,L.facts,'viol',L.viol,'in',L.real_inside,'out',L.real_outside,'design',L.design,'fa',L.false_alarm);
