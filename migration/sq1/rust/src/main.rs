// sq1 sequence runner: stdin = one JSON sequence per line, stdout = one RESULT line per sequence.
// Step compare is the SAME rule as jsrt::harness (enc of value + enc of arguments after the call; throws by name + message, engine messages by kind).
mod table;
use jsrt::harness::{decode, enc, parse_json, J};
use jsrt::*;
use std::io::{BufRead, Write};
use std::rc::Rc;

pub fn argn(a: &[Value], i: usize) -> Value { a.get(i).cloned().unwrap_or(Value::Undef) }
pub fn ty_num(v: &Value) -> Option<f64> { if let Value::Num(n) = v { Some(*n) } else { None } }
pub fn ty_str(v: &Value) -> Option<Vec<u16>> { if let Value::Str(s) = v { Some((**s).clone()) } else { None } }
pub fn ty_bool(v: &Value) -> Option<bool> { if let Value::Bool(b) = v { Some(*b) } else { None } }
pub fn ty_onum(v: &Value) -> Option<Option<f64>> { match v { Value::Undef => Some(None), Value::Num(n) => Some(Some(*n)), _ => None } }
pub fn ty_date(v: &Value) -> Option<rtlib::JsDate> {
    if let Value::Obj(o) = v { if let Kind::Date(ms) = &o.borrow().kind { return Some(rtlib::JsDate(*ms)); } }
    None
}
pub fn ty_vnum(v: &Value) -> Option<Vec<f64>> {
    if let Value::Arr(a) = v { let b = a.borrow(); if !b.extra.is_empty() { return None; } return b.v.iter().map(ty_num).collect(); }
    None
}
fn jget<'a>(o: &'a [(Vec<u16>, J)], k: &str) -> Option<&'a J> { o.iter().find(|(n, _)| String::from_utf16_lossy(n) == k).map(|(_, v)| v) }
const ENGINE: &[&str] = &[
    "is not a function", "Cannot read propert", "Cannot set propert", "is not iterable", "is not defined", "Cannot convert", "Invalid array length", "Invalid string length", "Invalid regular expression", "Maximum call stack", "is not a constructor",
    "Cannot destructure", "Reduce of empty array", "Invalid count value", "Invalid time value", "toString() radix", "Cannot create property", "Cannot assign to read only", "Cannot use 'in' operator to search for",
];
fn engine_msg(m: &str) -> bool { ENGINE.iter().any(|e| m.contains(e)) }
fn err_parts(v: &Value) -> Option<(String, String)> {
    if let Value::Obj(o) = v { if let Kind::Error(n, m) = &o.borrow().kind { return Some((n.clone(), String::from_utf16_lossy(m))); } }
    None
}
fn same_throw(a: &Value, b: &Value) -> bool {
    match (err_parts(a), err_parts(b)) {
        (Some((n1, m1)), Some((n2, m2))) => n1 == n2 && (m1 == m2 || (engine_msg(&m1) && engine_msg(&m2))),
        (None, None) => enc(a, 0) == enc(b, 0),
        _ => false,
    }
}
fn clean(s: &str) -> String { s.chars().take(300).collect::<String>().replace('\t', " ").replace('\n', "\\n") }

fn run_seq(line: &str, tab: &[(&'static str, &'static str, &'static str, table::TF)]) -> String {
    let j = parse_json(line);
    let o = match &j { J::Obj(o) => o, _ => return "bad\t-1\tnot an object".into() };
    let lib = match jget(o, "lib") { Some(J::Str(s)) => String::from_utf16_lossy(s), _ => String::new() };
    let form = match jget(o, "form") { Some(J::Str(s)) => String::from_utf16_lossy(s), _ => "dyn".into() };
    let steps = match jget(o, "steps") { Some(J::Arr(a)) => a.clone(), _ => vec![] };
    let want = match jget(o, "want") { Some(J::Arr(a)) => a.clone(), _ => vec![] };
    table::init(&lib);
    let mut outs: Vec<Value> = vec![];
    let mut argss: Vec<Vec<Value>> = vec![];
    for (si, st) in steps.iter().enumerate() {
        let so = match st { J::Obj(o) => o, _ => return format!("bad\t{}\tstep", si) };
        let fk = match jget(so, "fn") { Some(J::Str(s)) => String::from_utf16_lossy(s), _ => String::new() };
        let pick = |fm: &str| tab.iter().find(|(l, k, f, _)| *l == lib && *k == fk && *f == fm).map(|x| x.3);
        let f = if form == "typed" { pick("typed").or_else(|| pick("dyn")) } else { pick("dyn") };
        let f = match f { Some(f) => f, None => return format!("nofn\t{}\t{}", si, fk) };
        let mut args: Vec<Value> = vec![];
        if let Some(J::Arr(a)) = jget(so, "args") {
            for sp in a {
                let spo = match sp { J::Obj(o) => o, _ => return format!("bad\t{}\targ", si) };
                if let Some(w) = jget(spo, "v") { args.push(decode(w)); continue; }
                let r = match jget(spo, "r") { Some(J::Arr(r)) => r.clone(), _ => return format!("bad\t{}\tref", si) };
                let n = |x: &J| if let J::Num(n) = x { *n as usize } else { 0 };
                let (s, which, ai) = (n(&r[0]), n(&r[1]), n(&r[2]));
                let mut v = if which == 0 { outs[s].clone() } else { argss[s].get(ai).cloned().unwrap_or(Value::Undef) };
                if let Some(J::Arr(p)) = jget(spo, "p") {
                    for k in p {
                        let kv = match k { J::Str(s) => Value::Str(Rc::new(s.clone())), J::Num(x) => Value::Num(*x), _ => Value::Undef };
                        v = get(&v, &kv).unwrap_or(Value::Undef);
                    }
                }
                args.push(v);
            }
        }
        let got = match f(&args) { Some(g) => g, None => return format!("typedskip\t{}\t{}", si, fk) };
        let after = enc(&arr(args.clone()), 0);
        let w = match want.get(si) { Some(J::Obj(w)) => w, _ => return format!("same\t{}\tno-want", si) };
        let out_j = jget(w, "out").cloned().unwrap_or(J::Null);
        let want_after = jget(w, "after").map(|x| enc(&decode(x), 0)).unwrap_or_default();
        let ok = match (&got, &out_j) {
            (Err(e), J::Obj(o)) if jget(o, "throw").is_some() => same_throw(e, &decode(jget(o, "throw").unwrap())) && after == want_after,
            (Ok(v), w) => !matches!(w, J::Obj(o) if jget(o, "throw").is_some()) && enc(v, 0) == enc(&decode(w), 0) && after == want_after,
            _ => false,
        };
        if !ok {
            let gs = match &got { Ok(v) => enc(v, 0), Err(e) => format!("throw {}", enc(e, 0)) };
            let ws = match &out_j { J::Obj(o) if jget(o, "throw").is_some() => format!("throw {}", enc(&decode(jget(o, "throw").unwrap()), 0)), w => enc(&decode(w), 0) };
            let kind = if gs != ws { "out" } else { "after" };
            return format!("diff\t{}\t{}\t{}\twant={}\tgot={}\twantAfter={}\tgotAfter={}", si, fk, kind, clean(&ws), clean(&gs), clean(&want_after), clean(&after));
        }
        outs.push(match got { Ok(v) => v, Err(_) => Value::Undef });
        argss.push(args);
    }
    format!("same\t{}\tall", steps.len())
}
fn main() {
    std::panic::set_hook(Box::new(|_| {}));
    std::thread::scope(|s| {
        std::thread::Builder::new().stack_size(1 << 30).spawn_scoped(s, || {
            builtins::TEST_CLOCK.with(|c| c.set(true));
            let tab = table::table();
            let stdin = std::io::stdin();
            let mut out = std::io::stdout();
            for line in stdin.lock().lines() {
                let line = match line { Ok(l) => l, Err(_) => break };
                if line.trim().is_empty() { continue; }
                let id: String = line.chars().take(0).collect();
                let r = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| run_seq(&line, &tab)));
                let r = match r { Ok(s) => s, Err(_) => "crash\t-1\tpanic".into() };
                let _ = writeln!(out, "R\t{}{}", id, r);
                let _ = out.flush();
            }
        }).unwrap().join().unwrap();
    });
}
