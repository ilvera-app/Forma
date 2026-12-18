//! Test harness: reads cases (inputs + outputs recorded from the REAL JavaScript) and runs the printed Rust functions on them.
use crate::builtins::construct;
use crate::*;

#[derive(Debug, Clone)]
pub enum J {
    Null,
    Bool(bool),
    Num(f64),
    Str(Vec<u16>),
    Arr(Vec<J>),
    Obj(Vec<(Vec<u16>, J)>),
}
struct P<'a> {
    b: &'a [u8],
    i: usize,
}
impl<'a> P<'a> {
    fn ws(&mut self) {
        while self.i < self.b.len() && (self.b[self.i] as char).is_ascii_whitespace() {
            self.i += 1;
        }
    }
    fn val(&mut self) -> J {
        self.ws();
        match self.b[self.i] {
            b'n' => {
                self.i += 4;
                J::Null
            }
            b't' => {
                self.i += 4;
                J::Bool(true)
            }
            b'f' => {
                self.i += 5;
                J::Bool(false)
            }
            b'"' => J::Str(self.string()),
            b'[' => {
                self.i += 1;
                let mut v = Vec::new();
                loop {
                    self.ws();
                    if self.b[self.i] == b']' {
                        self.i += 1;
                        break;
                    }
                    v.push(self.val());
                    self.ws();
                    if self.b[self.i] == b',' {
                        self.i += 1;
                    }
                }
                J::Arr(v)
            }
            b'{' => {
                self.i += 1;
                let mut v = Vec::new();
                loop {
                    self.ws();
                    if self.b[self.i] == b'}' {
                        self.i += 1;
                        break;
                    }
                    let k = self.string();
                    self.ws();
                    self.i += 1;
                    let x = self.val();
                    v.push((k, x));
                    self.ws();
                    if self.b[self.i] == b',' {
                        self.i += 1;
                    }
                }
                J::Obj(v)
            }
            _ => {
                let st = self.i;
                while self.i < self.b.len() && matches!(self.b[self.i], b'-' | b'+' | b'.' | b'e' | b'E' | b'0'..=b'9') {
                    self.i += 1;
                }
                J::Num(std::str::from_utf8(&self.b[st..self.i]).unwrap().parse().unwrap())
            }
        }
    }
    fn string(&mut self) -> Vec<u16> {
        self.i += 1;
        let mut out: Vec<u16> = Vec::new();
        let mut raw: Vec<u8> = Vec::new();
        let flush = |raw: &mut Vec<u8>, out: &mut Vec<u16>| {
            if !raw.is_empty() {
                out.extend(String::from_utf8_lossy(raw).encode_utf16());
                raw.clear();
            }
        };
        loop {
            let c = self.b[self.i];
            self.i += 1;
            match c {
                b'"' => break,
                b'\\' => {
                    flush(&mut raw, &mut out);
                    let e = self.b[self.i];
                    self.i += 1;
                    match e {
                        b'n' => out.push(10),
                        b't' => out.push(9),
                        b'r' => out.push(13),
                        b'b' => out.push(8),
                        b'f' => out.push(12),
                        b'u' => {
                            let h = std::str::from_utf8(&self.b[self.i..self.i + 4]).unwrap();
                            out.push(u16::from_str_radix(h, 16).unwrap());
                            self.i += 4;
                        }
                        o => out.push(o as u16),
                    }
                }
                _ => raw.push(c),
            }
        }
        flush(&mut raw, &mut out);
        out
    }
}
pub fn jstr(j: &J) -> String {
    match j {
        J::Null => "null".into(),
        J::Bool(b) => b.to_string(),
        J::Num(n) => n.to_string(),
        J::Str(s) => format!("\"{}\"", esc(s)),
        J::Arr(a) => format!("[{}]", a.iter().map(jstr).collect::<Vec<_>>().join(",")),
        J::Obj(o) => format!("{{{}}}", o.iter().map(|(k, v)| format!("\"{}\":{}", esc(k), jstr(v))).collect::<Vec<_>>().join(",")),
    }
}
pub fn parse_json(s: &str) -> J {
    let mut p = P { b: s.as_bytes(), i: 0 };
    p.val()
}
fn jget<'a>(o: &'a [(Vec<u16>, J)], k: &str) -> Option<&'a J> {
    o.iter().find(|(n, _)| String::from_utf16_lossy(n) == k).map(|(_, v)| v)
}
pub fn stub(name: &str) -> Value {
    match name {
        "bang" => func(|a| {
            let mut s = (*to_str(&arg(a, 0))?).clone();
            s.push('!' as u16);
            Ok(Value::Str(Rc::new(s)))
        }),
        "zero" => func(|_| Ok(Value::Num(0.0))),
        "yes" => func(|_| Ok(Value::Bool(true))),
        _ => func(|a| Ok(arg(a, 0))),
    }
}
pub fn decode(j: &J) -> Value {
    match j {
        J::Null => Value::Null,
        J::Bool(b) => Value::Bool(*b),
        J::Num(n) => Value::Num(*n),
        J::Str(s) => Value::Str(Rc::new(s.clone())),
        J::Arr(_) => Value::Undef,
        J::Obj(o) => {
            if jget(o, "u").is_some() {
                return Value::Undef;
            }
            if let Some(J::Str(n)) = jget(o, "n") {
                return Value::Num(match String::from_utf16_lossy(n).as_str() {
                    "NaN" => f64::NAN,
                    "Infinity" => f64::INFINITY,
                    "-Infinity" => f64::NEG_INFINITY,
                    _ => -0.0,
                });
            }
            if let Some(J::Arr(a)) = jget(o, "a") {
                let v = arr(a.iter().map(decode).collect());
                if let Some(J::Arr(x)) = jget(o, "x") {
                    for kv in x {
                        if let J::Arr(p) = kv {
                            if let J::Str(k) = &p[0] {
                                let _ = set(&v, &Value::Str(Rc::new(k.clone())), decode(&p[1]), true);
                            }
                        }
                    }
                }
                return v;
            }
            if let Some(J::Arr(a)) = jget(o, "o") {
                let props: Vec<(S, Value)> = a
                    .iter()
                    .map(|kv| match kv {
                        J::Arr(p) => match &p[0] {
                            J::Str(k) => (Rc::new(k.clone()), decode(&p[1])),
                            _ => unreachable!(),
                        },
                        _ => unreachable!(),
                    })
                    .collect();
                return obj(props);
            }
            if let Some(J::Str(n)) = jget(o, "f") {
                return stub(&String::from_utf16_lossy(n));
            }
            if let Some(J::Arr(e)) = jget(o, "e") {
                if let (J::Str(n), J::Str(m)) = (&e[0], &e[1]) {
                    return new_error(&String::from_utf16_lossy(n), &String::from_utf16_lossy(m));
                }
            }
            if let Some(J::Arr(r)) = jget(o, "r") {
                if let (J::Str(s), J::Str(f)) = (&r[0], &r[1]) {
                    return regex_lit(s, &String::from_utf16_lossy(f));
                }
            }
            if let Some(J::Str(d)) = jget(o, "d") {
                let _ = d;
                return construct("Date", &[Value::Num(f64::NAN)]).unwrap_or(Value::Undef);
            }
            if let Some(J::Num(d)) = jget(o, "d") {
                return construct("Date", &[Value::Num(*d)]).unwrap_or(Value::Undef);
            }
            Value::Undef
        }
    }
}
fn esc(s: &[u16]) -> String {
    let mut o = String::new();
    for c in char::decode_utf16(s.iter().cloned()) {
        match c {
            Ok(c) if (c as u32) >= 32 && (c as u32) < 127 && c != '"' && c != '\\' => o.push(c),
            Ok(c) => {
                let mut b = [0u16; 2];
                for u in c.encode_utf16(&mut b) {
                    o.push_str(&format!("\\u{:04x}", u));
                }
            }
            Err(e) => o.push_str(&format!("\\u{:04x}", e.unpaired_surrogate())),
        }
    }
    o
}
pub fn enc(v: &Value, d: usize) -> String {
    if d > 12 {
        return "U".into();
    }
    match v {
        Value::Undef => "U".into(),
        Value::Null => "N".into(),
        Value::Bool(b) => (if *b { "T" } else { "F" }).into(),
        Value::Num(n) => {
            if n.is_nan() {
                "nNaN".into()
            } else if *n == 0.0 && n.is_sign_negative() {
                "n-0".into()
            } else {
                format!("n{}", num_str(*n))
            }
        }
        Value::Str(s) => format!("s\"{}\"", esc(s)),
        Value::Func(_) | Value::Native(_) => "fn".into(),
        Value::Arr(a) => {
            let b = a.borrow();
            let mut s = format!("[{}]", b.v.iter().map(|x| enc(x, d + 1)).collect::<Vec<_>>().join(","));
            if !b.extra.is_empty() {
                s.push_str(&format!("+{{{}}}", b.extra.iter().map(|(k, x)| format!("\"{}\":{}", esc(k), enc(x, d + 1))).collect::<Vec<_>>().join(",")));
            }
            s
        }
        Value::Re(r) => format!("re/{}/{}", esc(&r.borrow().src), r.borrow().flags),
        Value::Typed(t) => format!("typed{:?}", t.borrow().data),
        Value::Obj(o) => {
            let b = o.borrow();
            match &b.kind {
                Kind::Error(n, m) => format!("err({}:{})", n, esc(m)),
                Kind::Date(ms) => format!("date{}", ms),
                _ => {
                    drop(b);
                    format!("{{{}}}", own_keys(v).iter().map(|k| format!("\"{}\":{}", esc(k), enc(&get(v, &Value::Str(k.clone())).unwrap_or(Value::Undef), d + 1))).collect::<Vec<_>>().join(","))
                }
            }
        }
    }
}
const ENGINE: &[&str] = &[
    "is not a function", "Cannot read propert", "Cannot set propert", "is not iterable", "is not defined", "Cannot convert", "Invalid array length", "Invalid string length", "Invalid regular expression", "Maximum call stack", "is not a constructor",
    "Cannot destructure", "Reduce of empty array", "Invalid count value", "Invalid time value", "toString() radix", "Cannot create property", "Cannot assign to read only", "Cannot use 'in' operator to search for",
];
fn engine_msg(m: &str) -> bool {
    ENGINE.iter().any(|e| m.contains(e))
}
fn err_parts(v: &Value) -> Option<(String, String)> {
    if let Value::Obj(o) = v {
        if let Kind::Error(n, m) = &o.borrow().kind {
            return Some((n.clone(), String::from_utf16_lossy(m)));
        }
    }
    None
}
fn same_throw(a: &Value, b: &Value) -> bool {
    match (err_parts(a), err_parts(b)) {
        (Some((n1, m1)), Some((n2, m2))) => n1 == n2 && (m1 == m2 || (engine_msg(&m1) && engine_msg(&m2))),
        (None, None) => enc(a, 0) == enc(b, 0),
        _ => false,
    }
}
pub type Fun = fn(&[Value]) -> R;
/// usage: check <cases.json> ; runs every function listed. Prints one RESULT line per function.
pub fn run(cases_path: &str, fns: &[(&str, Fun)], init: fn()) {
    // deep recursion and deeply nested values need a big stack
    std::thread::scope(|s| {
        std::thread::Builder::new().stack_size(1 << 30).spawn_scoped(s, || run_inner(cases_path, fns, init)).unwrap().join().unwrap();
    });
}
fn run_inner(cases_path: &str, fns: &[(&str, Fun)], init: fn()) {
    builtins::TEST_CLOCK.with(|c| c.set(true));
    let text = std::fs::read_to_string(cases_path).expect("cases file");
    let j = parse_json(&text);
    let top = match &j {
        J::Obj(o) => o,
        _ => panic!("cases"),
    };
    let only = std::env::args().nth(2);
    for (key, f) in fns {
        if let Some(o) = &only {
            if o != key {
                continue;
            }
        }
        let entry = match jget(top, key) {
            Some(J::Obj(e)) => e,
            _ => {
                println!("RESULT\t{}\tno-cases", key);
                continue;
            }
        };
        let cases = match jget(entry, "cases") {
            Some(J::Arr(c)) => c,
            _ => continue,
        };
        let (mut n, mut bad) = (0, 0);
        let mut first = String::new();
        for c in cases {
            let co = match c {
                J::Obj(o) => o,
                _ => continue,
            };
            init();
            let ins: Vec<Value> = match jget(co, "in") {
                Some(J::Arr(a)) => a.iter().map(decode).collect(),
                _ => vec![],
            };
            let want_after = match jget(co, "after") {
                Some(w) => enc(&decode(w), 0),
                None => String::new(),
            };
            let out_j = jget(co, "out").cloned().unwrap_or(J::Null);
            let args = ins.clone();
            let got = f(&args);
            n += 1;
            let ok = match (&got, &out_j) {
                (Err(e), J::Obj(o)) if jget(o, "throw").is_some() => same_throw(e, &decode(jget(o, "throw").unwrap())) && enc(&arr(args.clone()), 0) == want_after,
                (Ok(v), w) => !matches!(w, J::Obj(o) if jget(o, "throw").is_some()) && enc(v, 0) == enc(&decode(w), 0) && enc(&arr(args.clone()), 0) == want_after,
                _ => false,
            };
            if !ok {
                bad += 1;
                if first.is_empty() {
                    let gs = match &got {
                        Ok(v) => enc(v, 0),
                        Err(e) => format!("throw {}", enc(e, 0)),
                    };
                    let ws = match &out_j {
                        J::Obj(o) if jget(o, "throw").is_some() => format!("throw {}", enc(&decode(jget(o, "throw").unwrap()), 0)),
                        w => enc(&decode(w), 0),
                    };
                    first = format!("in={} want={} got={} raw={}", enc(&arr(ins.clone()), 0), ws, gs, jget(co, "in").map(jstr).unwrap_or_default());
                }
            }
        }
        let first: String = first.chars().take(400).collect();
        println!("RESULT\t{}\t{}\t{}\t{}", key, n, bad, first.replace('\t', " ").replace('\n', "\\n"));
    }
}
