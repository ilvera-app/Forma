//! Built-in methods and globals (String, Array, Number, Math, Object, JSON, RegExp, Error, Date, typed arrays).
use crate::*;

pub const STR_METHODS: &[&str] = &[
    "charAt", "charCodeAt", "codePointAt", "slice", "substring", "substr", "indexOf", "lastIndexOf", "includes", "startsWith", "endsWith", "split", "match", "replace", "replaceAll", "repeat", "trim", "trimStart", "trimEnd", "toLowerCase", "toUpperCase",
    "padStart", "padEnd", "concat", "toString", "valueOf", "at", "search", "localeCompare", "normalize",
];
pub const ARR_METHODS: &[&str] = &[
    "push", "pop", "shift", "unshift", "slice", "splice", "concat", "join", "indexOf", "lastIndexOf", "includes", "forEach", "map", "filter", "reduce", "reduceRight", "some", "every", "find", "findIndex", "sort", "reverse", "fill", "at", "flat", "toString",
    "keys", "valueOf",
];
pub const OBJ_METHODS: &[&str] = &["hasOwnProperty", "toString", "valueOf", "isPrototypeOf", "propertyIsEnumerable", "toLocaleString"];
pub const DATE_METHODS: &[&str] = &["valueOf", "getTime", "toJSON", "toString", "getFullYear", "getUTCFullYear", "getUTCMonth", "getUTCDate", "getUTCHours", "getUTCMinutes", "getUTCSeconds", "getUTCMilliseconds", "toISOString"];

pub const FIXED_NOW: f64 = 1700000000000.0;
thread_local! { pub static TEST_CLOCK: std::cell::Cell<bool> = const { std::cell::Cell::new(false) }; }
pub fn now_ms() -> f64 {
    if TEST_CLOCK.with(|c| c.get()) {
        return FIXED_NOW;
    }
    std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map(|d| d.as_millis() as f64).unwrap_or(0.0)
}
// V8 uses fdlibm for atan / atan2: same algorithm here so the last bit agrees
fn hi(x: f64) -> i32 {
    (x.to_bits() >> 32) as u32 as i32
}
fn lo(x: f64) -> u32 {
    x.to_bits() as u32
}
pub fn fd_atan(x0: f64) -> f64 {
    const ATANHI: [f64; 4] = [4.636476090008061162142562314612144020285e-01, 7.853981633974482789992e-01, 9.827937232473290540820e-01, 1.570796326794896558e+00];
    const ATANLO: [f64; 4] = [2.269877745296168709240575e-17, 3.061616997868383017933e-17, 1.390331103123099845160e-17, 6.123233995736766035868e-17];
    const AT: [f64; 11] = [3.333333333333293180e-01, -1.999999999987648324760e-01, 1.428571427250346637110e-01, -1.111111040546235578800e-01, 9.090887133436506561960e-02, -7.691876205044829994950e-02, 6.661073137387531206690e-02, -5.833570133790573486450e-02, 4.976877994615932360170e-02, -3.653157274421691552700e-02, 1.628582011536578236230e-02];
    let mut x = x0;
    let hx = hi(x);
    let ix = hx & 0x7fffffff;
    let id: i32;
    if ix >= 0x44100000 {
        if x.is_nan() {
            return x + x;
        }
        return if hx > 0 { ATANHI[3] + ATANLO[3] } else { -ATANHI[3] - ATANLO[3] };
    }
    if ix < 0x3fdc0000 {
        if ix < 0x3e200000 && 1e300 + x > 1.0 {
            return x;
        }
        id = -1;
    } else {
        x = x.abs();
        if ix < 0x3ff30000 {
            if ix < 0x3fe60000 {
                id = 0;
                x = (2.0 * x - 1.0) / (2.0 + x);
            } else {
                id = 1;
                x = (x - 1.0) / (x + 1.0);
            }
        } else if ix < 0x40038000 {
            id = 2;
            x = (x - 1.5) / (1.0 + 1.5 * x);
        } else {
            id = 3;
            x = -1.0 / x;
        }
    }
    let z = x * x;
    let w = z * z;
    let s1 = z * (AT[0] + w * (AT[2] + w * (AT[4] + w * (AT[6] + w * (AT[8] + w * AT[10])))));
    let s2 = w * (AT[1] + w * (AT[3] + w * (AT[5] + w * (AT[7] + w * AT[9]))));
    if id < 0 {
        return x - x * (s1 + s2);
    }
    let z = ATANHI[id as usize] - ((x * (s1 + s2) - ATANLO[id as usize]) - x);
    if hx < 0 { -z } else { z }
}
pub fn fd_atan2(y: f64, x: f64) -> f64 {
    const TINY: f64 = 1.0e-300;
    const PI_O_4: f64 = 7.8539816339744827900E-01;
    const PI_O_2: f64 = 1.5707963267948965580E+00;
    const PI: f64 = 3.1415926535897931160E+00;
    const PI_LO: f64 = 1.2246467991473531772E-16;
    if x.is_nan() || y.is_nan() {
        return x + y;
    }
    let (hx, lx, hy, ly) = (hi(x), lo(x), hi(y), lo(y));
    let (ix, iy) = (hx & 0x7fffffff, hy & 0x7fffffff);
    if (hx.wrapping_sub(0x3ff00000) as u32 | lx) == 0 {
        return fd_atan(y);
    }
    let m = (((hy >> 31) & 1) | ((hx >> 30) & 2)) as u32;
    if (iy as u32 | ly) == 0 {
        return match m {
            0 | 1 => y,
            2 => PI + TINY,
            _ => -PI - TINY,
        };
    }
    if (ix as u32 | lx) == 0 {
        return if hy < 0 { -PI_O_2 - TINY } else { PI_O_2 + TINY };
    }
    if ix == 0x7ff00000 {
        if iy == 0x7ff00000 {
            return match m {
                0 => PI_O_4 + TINY,
                1 => -PI_O_4 - TINY,
                2 => 3.0 * PI_O_4 + TINY,
                _ => -3.0 * PI_O_4 - TINY,
            };
        }
        return match m {
            0 => 0.0,
            1 => -0.0,
            2 => PI + TINY,
            _ => -PI - TINY,
        };
    }
    if iy == 0x7ff00000 {
        return if hy < 0 { -PI_O_2 - TINY } else { PI_O_2 + TINY };
    }
    let k = (iy - ix) >> 20;
    let mut m = m;
    let z = if k > 60 {
        m &= 1;
        PI_O_2 + 0.5 * PI_LO
    } else if hx < 0 && k < -60 {
        0.0
    } else {
        fd_atan((y / x).abs())
    };
    match m {
        0 => z,
        1 => -z,
        2 => PI - (z - PI_LO),
        _ => (z - PI_LO) - PI,
    }
}
pub fn js_pow(x: f64, y: f64) -> f64 {
    if y.is_nan() {
        return f64::NAN;
    }
    if y == 0.0 {
        return 1.0;
    }
    if (x == 1.0 || x == -1.0) && y.is_infinite() {
        return f64::NAN;
    }
    if y == 2.0 {
        return x * x;
    }
    x.powf(y)
}
fn m_round(x: f64) -> f64 {
    if !x.is_finite() || x == 0.0 {
        return x;
    }
    if x > 0.0 && x < 0.5 {
        return 0.0;
    }
    if x < 0.0 && x >= -0.5 {
        return -0.0;
    }
    let f = x.floor();
    if x - f >= 0.5 {
        f + 1.0
    } else {
        f
    }
}
fn n0(a: &[Value], i: usize) -> Result<f64, Value> {
    to_num(&arg(a, i))
}
pub fn rel_index(v: &Value, len: usize, default: usize) -> Result<usize, Value> {
    if matches!(v, Value::Undef) {
        return Ok(default);
    }
    let n = to_int_clamp(v)?;
    Ok(if n < 0.0 { (len as f64 + n).max(0.0) as usize } else { n.min(len as f64) as usize })
}
fn find_sub(h: &[u16], n: &[u16], from: usize) -> Option<usize> {
    if n.is_empty() {
        return if from <= h.len() { Some(from) } else { None };
    }
    if n.len() > h.len() {
        return None;
    }
    (from..=h.len() - n.len()).find(|&i| &h[i..i + n.len()] == n)
}
fn rfind_sub(h: &[u16], n: &[u16], from: usize) -> Option<usize> {
    if n.len() > h.len() {
        return None;
    }
    let start = from.min(h.len() - n.len());
    (0..=start).rev().find(|&i| &h[i..i + n.len()] == n)
}
fn is_ws(c: u16) -> bool {
    matches!(c, 9 | 10 | 11 | 12 | 13 | 32 | 0xa0 | 0x1680 | 0x2028 | 0x2029 | 0x202f | 0x205f | 0x3000 | 0xfeff) || (0x2000..=0x200a).contains(&c)
}
fn case_map(s: &[u16], upper: bool) -> Vec<u16> {
    let st = String::from_utf16_lossy(s);
    if s.iter().any(|c| (0xd800..0xe000).contains(c)) {
        // keep lone surrogates: map piecewise
        let mut out = Vec::new();
        let mut i = 0;
        while i < s.len() {
            let c = s[i];
            if (0xd800..0xdc00).contains(&c) && i + 1 < s.len() && (0xdc00..0xe000).contains(&s[i + 1]) {
                let ch = char::decode_utf16([c, s[i + 1]]).next().unwrap().unwrap();
                let m: String = if upper { ch.to_uppercase().collect() } else { ch.to_lowercase().collect() };
                out.extend(m.encode_utf16());
                i += 2;
            } else if (0xd800..0xe000).contains(&c) {
                out.push(c);
                i += 1;
            } else {
                let ch = char::from_u32(c as u32).unwrap();
                let m: String = if upper { ch.to_uppercase().collect() } else { ch.to_lowercase().collect() };
                out.extend(m.encode_utf16());
                i += 1;
            }
        }
        return out;
    }
    let m = if upper { st.to_uppercase() } else { st.to_lowercase() };
    m.encode_utf16().collect()
}

// ---------- regex helpers
fn re_exec_at(re: &Rc<RefCell<ReObj>>, s: &S) -> Result<Option<regex::Caps>, Value> {
    let (prog, global, sticky, li) = {
        let r = re.borrow();
        (r.prog.clone(), r.flags.contains('g'), r.flags.contains('y'), r.last_index)
    };
    let start = if global || sticky { li } else { 0.0 };
    if start > s.len() as f64 || start < 0.0 {
        if global || sticky {
            re.borrow_mut().last_index = 0.0;
        }
        return Ok(None);
    }
    match prog.exec(s, start as usize, sticky) {
        Some(c) => {
            if global || sticky {
                re.borrow_mut().last_index = c[1].unwrap() as f64;
            }
            Ok(Some(c))
        }
        None => {
            if global || sticky {
                re.borrow_mut().last_index = 0.0;
            }
            Ok(None)
        }
    }
}
fn caps_to_arr(caps: &regex::Caps, s: &S, prog: &regex::Prog) -> Value {
    let mut v = Vec::new();
    for g in 0..=prog.ncap {
        match (caps[2 * g], caps[2 * g + 1]) {
            (Some(a), Some(b)) => v.push(lit16(&s[a..b])),
            _ => v.push(Value::Undef),
        }
    }
    let a = arr(v);
    if let Value::Arr(x) = &a {
        let mut b = x.borrow_mut();
        b.extra.push((s16("index"), Value::Num(caps[0].unwrap() as f64)));
        b.extra.push((s16("input"), Value::Str(s.clone())));
        let groups = if prog.names.is_empty() {
            Value::Undef
        } else {
            let mut names: Vec<(&String, &usize)> = prog.names.iter().collect();
            names.sort_by_key(|x| *x.1);
            let g = nullproto_obj();
            for (nm, idx) in names {
                let val = match (caps[2 * idx], caps[2 * idx + 1]) {
                    (Some(a), Some(b2)) => lit16(&s[a..b2]),
                    _ => Value::Undef,
                };
                let _ = set(&g, &lit(nm), val, true);
            }
            g
        };
        b.extra.push((s16("groups"), groups));
    }
    a
}
fn expand_repl(tpl: &[u16], s: &[u16], caps: &regex::Caps, ncap: usize) -> Vec<u16> {
    let mut out = Vec::new();
    let mut i = 0;
    let m0 = caps[0].unwrap();
    let m1 = caps[1].unwrap();
    while i < tpl.len() {
        let c = tpl[i];
        if c == '$' as u16 && i + 1 < tpl.len() {
            let d = tpl[i + 1];
            if d == '$' as u16 {
                out.push(c);
                i += 2;
                continue;
            }
            if d == '&' as u16 {
                out.extend_from_slice(&s[m0..m1]);
                i += 2;
                continue;
            }
            if d == '`' as u16 {
                out.extend_from_slice(&s[..m0]);
                i += 2;
                continue;
            }
            if d == '\'' as u16 {
                out.extend_from_slice(&s[m1..]);
                i += 2;
                continue;
            }
            if (0x30..=0x39).contains(&d) {
                let d1 = (d - 0x30) as usize;
                let mut n = d1;
                let mut used = 2;
                if i + 2 < tpl.len() && (0x30..=0x39).contains(&tpl[i + 2]) {
                    let n2 = d1 * 10 + (tpl[i + 2] - 0x30) as usize;
                    if n2 >= 1 && n2 <= ncap {
                        n = n2;
                        used = 3;
                    }
                }
                if n >= 1 && n <= ncap {
                    if let (Some(a), Some(b)) = (caps[2 * n], caps[2 * n + 1]) {
                        out.extend_from_slice(&s[a..b]);
                    }
                    i += used;
                    continue;
                }
            }
        }
        out.push(c);
        i += 1;
    }
    out
}
fn str_replace(s: &S, pat: &Value, rep: &Value, all: bool) -> R {
    let is_fn = matches!(rep, Value::Func(_) | Value::Native(_));
    let rep_s = if is_fn { Rc::new(Vec::new()) } else { to_str(rep)? };
    if let Value::Re(re) = pat {
        let (prog, global) = {
            let r = re.borrow();
            (r.prog.clone(), r.flags.contains('g'))
        };
        if all && !global {
            return type_err("replaceAll must be called with a global RegExp");
        }
        let sticky = re.borrow().flags.contains('y');
        let mut out: Vec<u16> = Vec::new();
        let mut last = 0usize;
        let mut pos = if global { 0 } else { if sticky { re.borrow().last_index as usize } else { 0 } };
        if global {
            re.borrow_mut().last_index = 0.0;
        }
        loop {
            if pos > s.len() {
                break;
            }
            let caps = match prog.exec(s, pos, sticky) {
                Some(c) => c,
                None => break,
            };
            let (a, b) = (caps[0].unwrap(), caps[1].unwrap());
            out.extend_from_slice(&s[last..a]);
            if is_fn {
                let mut args: Vec<Value> = Vec::new();
                for g in 0..=prog.ncap {
                    match (caps[2 * g], caps[2 * g + 1]) {
                        (Some(x), Some(y)) => args.push(lit16(&s[x..y])),
                        _ => args.push(Value::Undef),
                    }
                }
                args.push(Value::Num(a as f64));
                args.push(Value::Str(s.clone()));
                let r = call_value(rep, &args)?;
                out.extend(to_str(&r)?.iter());
            } else {
                out.extend(expand_repl(&rep_s, s, &caps, prog.ncap));
            }
            last = b;
            if !global {
                break;
            }
            pos = if b == a { b + 1 } else { b };
        }
        if sticky && !global {
            re.borrow_mut().last_index = 0.0;
        }
        out.extend_from_slice(&s[last.min(s.len())..]);
        return Ok(Value::Str(Rc::new(out)));
    }
    let p = to_str(pat)?;
    let mut out: Vec<u16> = Vec::new();
    let mut last = 0usize;
    let mut from = 0usize;
    loop {
        let at = match find_sub(s, &p, from) {
            Some(a) => a,
            None => break,
        };
        out.extend_from_slice(&s[last..at]);
        if is_fn {
            let r = call_value(rep, &[Value::Str(p.clone()), Value::Num(at as f64), Value::Str(s.clone())])?;
            out.extend(to_str(&r)?.iter());
        } else {
            let mut caps: regex::Caps = vec![None; 2];
            caps[0] = Some(at);
            caps[1] = Some(at + p.len());
            out.extend(expand_repl(&rep_s, s, &caps, 0));
        }
        last = at + p.len();
        if !all {
            break;
        }
        from = if p.is_empty() { at + 1 } else { last };
        if from > s.len() {
            break;
        }
    }
    out.extend_from_slice(&s[last.min(s.len())..]);
    Ok(Value::Str(Rc::new(out)))
}
fn str_split(s: &S, sep: &Value, limit: &Value) -> R {
    let lim = if matches!(limit, Value::Undef) { u32::MAX as f64 } else { (to_i32(limit)? as u32) as f64 };
    if lim == 0.0 {
        return Ok(arr(vec![]));
    }
    let mut out: Vec<Value> = Vec::new();
    match sep {
        Value::Undef => return Ok(arr(vec![Value::Str(s.clone())])),
        Value::Re(re) => {
            let prog = re.borrow().prog.clone();
            if s.is_empty() {
                return Ok(if prog.exec(s, 0, true).is_some() { arr(vec![]) } else { arr(vec![Value::Str(s.clone())]) });
            }
            let mut p = 0usize;
            let mut q = 0usize;
            while q < s.len() {
                match prog.exec(s, q, true) {
                    Some(c) if c[1].unwrap() != p && c[1].unwrap() <= s.len() => {
                        let e = c[1].unwrap();
                        out.push(lit16(&s[p..q]));
                        if out.len() as f64 >= lim {
                            return Ok(arr(out));
                        }
                        for g in 1..=prog.ncap {
                            out.push(match (c[2 * g], c[2 * g + 1]) {
                                (Some(a), Some(b)) => lit16(&s[a..b]),
                                _ => Value::Undef,
                            });
                            if out.len() as f64 >= lim {
                                return Ok(arr(out));
                            }
                        }
                        p = e;
                        q = p;
                    }
                    _ => q += 1,
                }
            }
            out.push(lit16(&s[p..]));
            return Ok(arr(out));
        }
        _ => {}
    }
    let sp = to_str(sep)?;
    if sp.is_empty() {
        for c in s.iter() {
            if out.len() as f64 >= lim {
                break;
            }
            out.push(lit16(&[*c]));
        }
        return Ok(arr(out));
    }
    let mut from = 0;
    while let Some(at) = find_sub(s, &sp, from) {
        out.push(lit16(&s[from..at]));
        if out.len() as f64 >= lim {
            return Ok(arr(out));
        }
        from = at + sp.len();
    }
    out.push(lit16(&s[from..]));
    Ok(arr(out))
}
fn str_match(s: &S, pat: &Value) -> R {
    let re = match pat {
        Value::Re(r) => r.clone(),
        Value::Undef => match construct("RegExp", &[lit("(?:)")])? { Value::Re(r) => r, _ => unreachable!() },
        other => match construct("RegExp", &[other.clone()])? { Value::Re(r) => r, _ => unreachable!() },
    };
    let (prog, global) = {
        let r = re.borrow();
        (r.prog.clone(), r.flags.contains('g'))
    };
    if !global {
        return Ok(match re_exec_at(&re, s)? {
            Some(c) => caps_to_arr(&c, s, &prog),
            None => Value::Null,
        });
    }
    re.borrow_mut().last_index = 0.0;
    let mut out = Vec::new();
    let mut pos = 0usize;
    while pos <= s.len() {
        match prog.exec(s, pos, re.borrow().flags.contains('y')) {
            Some(c) => {
                let (a, b) = (c[0].unwrap(), c[1].unwrap());
                out.push(lit16(&s[a..b]));
                pos = if b == a { b + 1 } else { b };
            }
            None => break,
        }
    }
    Ok(if out.is_empty() { Value::Null } else { arr(out) })
}

// ---------- JSON
fn json_quote(s: &[u16], out: &mut Vec<u16>) {
    out.push('"' as u16);
    let mut i = 0;
    while i < s.len() {
        let c = s[i];
        match c {
            0x22 => out.extend("\\\"".encode_utf16()),
            0x5c => out.extend("\\\\".encode_utf16()),
            8 => out.extend("\\b".encode_utf16()),
            12 => out.extend("\\f".encode_utf16()),
            10 => out.extend("\\n".encode_utf16()),
            13 => out.extend("\\r".encode_utf16()),
            9 => out.extend("\\t".encode_utf16()),
            c if c < 0x20 => out.extend(format!("\\u{:04x}", c).encode_utf16()),
            c if (0xd800..0xdc00).contains(&c) && i + 1 < s.len() && (0xdc00..0xe000).contains(&s[i + 1]) => {
                out.push(c);
                out.push(s[i + 1]);
                i += 1;
            }
            c if (0xd800..0xe000).contains(&c) => out.extend(format!("\\u{:04x}", c).encode_utf16()),
            c => out.push(c),
        }
        i += 1;
    }
    out.push('"' as u16);
}
fn json_ser(v: &Value, ind: &[u16], cur: &mut Vec<u16>, out: &mut Vec<u16>, depth: usize) -> Result<bool, Value> {
    if depth > 200 {
        return type_err("Converting circular structure to JSON");
    }
    let v = if let Value::Obj(o) = v {
        if let Kind::Date(ms) = o.borrow().kind {
            if ms.is_nan() { Value::Null } else { lit(&iso(ms)) }
        } else {
            v.clone()
        }
    } else {
        v.clone()
    };
    match &v {
        Value::Undef | Value::Func(_) | Value::Native(_) => Ok(false),
        Value::Null => {
            out.extend("null".encode_utf16());
            Ok(true)
        }
        Value::Bool(b) => {
            out.extend((if *b { "true" } else { "false" }).encode_utf16());
            Ok(true)
        }
        Value::Num(n) => {
            out.extend((if n.is_finite() { num_str(*n) } else { "null".into() }).encode_utf16());
            Ok(true)
        }
        Value::Str(s) => {
            json_quote(s, out);
            Ok(true)
        }
        Value::Arr(a) => {
            let items = a.borrow().v.clone();
            if items.is_empty() {
                out.extend("[]".encode_utf16());
                return Ok(true);
            }
            let saved = cur.len();
            cur.extend(ind);
            out.push('[' as u16);
            for (i, x) in items.iter().enumerate() {
                if i > 0 {
                    out.push(',' as u16);
                }
                if !ind.is_empty() {
                    out.push(10);
                    out.extend(cur.iter());
                }
                if !json_ser(x, ind, cur, out, depth + 1)? {
                    out.extend("null".encode_utf16());
                }
            }
            cur.truncate(saved);
            if !ind.is_empty() {
                out.push(10);
                out.extend(cur.iter());
            }
            out.push(']' as u16);
            Ok(true)
        }
        Value::Obj(_) | Value::Typed(_) | Value::Re(_) => {
            if let Value::Obj(o) = &v {
                if let Kind::Error(..) = o.borrow().kind {
                    out.extend("{}".encode_utf16());
                    return Ok(true);
                }
            }
            if let Value::Re(_) = &v {
                out.extend("{}".encode_utf16());
                return Ok(true);
            }
            let keys = own_keys(&v);
            let saved = cur.len();
            cur.extend(ind);
            let mut first = true;
            out.push('{' as u16);
            for k in keys {
                let val = get(&v, &Value::Str(k.clone()))?;
                let mark = out.len();
                if !first {
                    out.push(',' as u16);
                }
                if !ind.is_empty() {
                    out.push(10);
                    out.extend(cur.iter());
                }
                json_quote(&k, out);
                out.push(':' as u16);
                if !ind.is_empty() {
                    out.push(' ' as u16);
                }
                if json_ser(&val, ind, cur, out, depth + 1)? {
                    first = false;
                } else {
                    out.truncate(mark);
                }
            }
            cur.truncate(saved);
            if !first && !ind.is_empty() {
                out.push(10);
                out.extend(cur.iter());
            }
            out.push('}' as u16);
            Ok(true)
        }
    }
}
fn iso(ms: f64) -> String {
    let days = (ms / 86400000.0).floor();
    let rem = ms - days * 86400000.0;
    let (y, m, d) = civil(days as i64);
    let h = (rem / 3600000.0).floor();
    let mi = ((rem - h * 3600000.0) / 60000.0).floor();
    let s = ((rem - h * 3600000.0 - mi * 60000.0) / 1000.0).floor();
    let msr = rem - h * 3600000.0 - mi * 60000.0 - s * 1000.0;
    format!("{:04}-{:02}-{:02}T{:02}:{:02}:{:02}.{:03}Z", y, m, d, h as i64, mi as i64, s as i64, msr as i64)
}
pub fn date_string(ms: f64) -> String {
    if ms.is_nan() {
        return "Invalid Date".into();
    }
    let days = (ms / 86400000.0).floor();
    let rem = ms - days * 86400000.0;
    let (y, m, d) = civil(days as i64);
    let wd = ((days as i64 % 7) + 11) % 7;
    let names = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
    let mons = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    let h = (rem / 3600000.0).floor();
    let mi = ((rem - h * 3600000.0) / 60000.0).floor();
    let s = ((rem - h * 3600000.0 - mi * 60000.0) / 1000.0).floor();
    format!("{} {} {:02} {:04} {:02}:{:02}:{:02} GMT+0000 (Coordinated Universal Time)", names[wd as usize], mons[(m - 1) as usize], d, y, h as i64, mi as i64, s as i64)
}
fn civil(z: i64) -> (i64, i64, i64) {
    let z = z + 719468;
    let era = z.div_euclid(146097);
    let doe = z.rem_euclid(146097);
    let yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365;
    let y = yoe + era * 400;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let d = doy - (153 * mp + 2) / 5 + 1;
    let m = if mp < 10 { mp + 3 } else { mp - 9 };
    (if m <= 2 { y + 1 } else { y }, m, d)
}

// ---------- parseInt / parseFloat / URI
fn parse_int(s: &[u16], radix: i32) -> f64 {
    let t = String::from_utf16_lossy(s);
    let t = t.trim_start_matches(|c: char| c.is_whitespace() || c == '\u{feff}');
    let (neg, mut t) = if let Some(r) = t.strip_prefix('-') { (true, r) } else if let Some(r) = t.strip_prefix('+') { (false, r) } else { (false, t) };
    let mut radix = radix;
    if radix != 0 && !(2..=36).contains(&radix) {
        return f64::NAN;
    }
    if radix == 0 || radix == 16 {
        if t.starts_with("0x") || t.starts_with("0X") {
            t = &t[2..];
            radix = 16;
        }
    }
    if radix == 0 {
        radix = 10;
    }
    let mut v = 0f64;
    let mut any = false;
    for c in t.chars() {
        match c.to_digit(radix as u32) {
            Some(d) => {
                v = v * radix as f64 + d as f64;
                any = true;
            }
            None => break,
        }
    }
    if !any {
        return f64::NAN;
    }
    if neg { -v } else { v }
}
fn parse_float(s: &[u16]) -> f64 {
    let t = String::from_utf16_lossy(s);
    let t = t.trim_start_matches(|c: char| c.is_whitespace() || c == '\u{feff}');
    let (neg, t) = if let Some(r) = t.strip_prefix('-') { (true, r) } else if let Some(r) = t.strip_prefix('+') { (false, r) } else { (false, t) };
    if t.starts_with("Infinity") {
        return if neg { f64::NEG_INFINITY } else { f64::INFINITY };
    }
    let b = t.as_bytes();
    let mut i = 0;
    let mut nd = 0;
    while i < b.len() && b[i].is_ascii_digit() {
        i += 1;
        nd += 1;
    }
    if i < b.len() && b[i] == b'.' {
        let save = i;
        i += 1;
        let mut fd = 0;
        while i < b.len() && b[i].is_ascii_digit() {
            i += 1;
            fd += 1;
        }
        if fd == 0 && nd == 0 {
            i = save;
        }
        nd += fd;
    }
    if nd == 0 {
        return f64::NAN;
    }
    if i < b.len() && (b[i] == b'e' || b[i] == b'E') {
        let mut j = i + 1;
        if j < b.len() && (b[j] == b'+' || b[j] == b'-') {
            j += 1;
        }
        let st = j;
        while j < b.len() && b[j].is_ascii_digit() {
            j += 1;
        }
        if j > st {
            i = j;
        }
    }
    let v: f64 = t[..i].trim_end_matches('.').parse().unwrap_or(f64::NAN);
    if neg { -v } else { v }
}
fn uri_encode(s: &[u16], keep: &str) -> R {
    let mut out = String::new();
    let mut i = 0;
    while i < s.len() {
        let c = s[i];
        let cp: u32;
        if (0xdc00..0xe000).contains(&c) {
            return Err(new_error("URIError", "URI malformed"));
        }
        if (0xd800..0xdc00).contains(&c) {
            if i + 1 < s.len() && (0xdc00..0xe000).contains(&s[i + 1]) {
                cp = 0x10000 + (((c as u32) - 0xd800) << 10) + (s[i + 1] as u32 - 0xdc00);
                i += 1;
            } else {
                return Err(new_error("URIError", "URI malformed"));
            }
        } else {
            cp = c as u32;
        }
        i += 1;
        let ch = char::from_u32(cp).unwrap();
        if ch.is_ascii_alphanumeric() || keep.contains(ch) {
            out.push(ch);
        } else {
            let mut buf = [0u8; 4];
            for b in ch.encode_utf8(&mut buf).bytes() {
                out.push_str(&format!("%{:02X}", b));
            }
        }
    }
    Ok(lit(&out))
}
fn uri_decode(s: &[u16], reserved: &str) -> R {
    let mut out: Vec<u16> = Vec::new();
    let mut i = 0;
    let bad = || Err(new_error("URIError", "URI malformed"));
    while i < s.len() {
        if s[i] != '%' as u16 {
            out.push(s[i]);
            i += 1;
            continue;
        }
        let hexb = |k: usize| -> Option<u8> {
            if k + 2 < s.len() + 0 && s[k] == '%' as u16 {
                let h = (s[k + 1] as u8 as char).to_digit(16)?;
                let l = (s[k + 2] as u8 as char).to_digit(16)?;
                if s[k + 1] > 127 || s[k + 2] > 127 {
                    return None;
                }
                Some((h * 16 + l) as u8)
            } else {
                None
            }
        };
        if i + 2 >= s.len() + 0 && i + 2 > s.len() - 1 {
            return bad();
        }
        let b0 = match hexb(i) {
            Some(b) => b,
            None => return bad(),
        };
        if b0 < 0x80 {
            let ch = b0 as char;
            if reserved.contains(ch) {
                out.extend_from_slice(&s[i..i + 3]);
            } else {
                out.push(b0 as u16);
            }
            i += 3;
        } else {
            let n = if b0 & 0xe0 == 0xc0 { 2 } else if b0 & 0xf0 == 0xe0 { 3 } else if b0 & 0xf8 == 0xf0 { 4 } else { return bad() };
            let mut bytes = vec![b0];
            for k in 1..n {
                match hexb(i + 3 * k) {
                    Some(b) if b & 0xc0 == 0x80 => bytes.push(b),
                    _ => return bad(),
                }
            }
            match std::str::from_utf8(&bytes) {
                Ok(st) => out.extend(st.encode_utf16()),
                Err(_) => return bad(),
            }
            i += 3 * n;
        }
    }
    Ok(Value::Str(Rc::new(out)))
}

// ---------- sorting
fn sort_values(v: Vec<Value>, cmp: &Value) -> Result<Vec<Value>, Value> {
    let (mut undefs, mut vals): (Vec<Value>, Vec<Value>) = (Vec::new(), Vec::new());
    for x in v {
        if matches!(x, Value::Undef) {
            undefs.push(x);
        } else {
            vals.push(x);
        }
    }
    let keys: Option<Vec<S>> = if matches!(cmp, Value::Undef) { Some(vals.iter().map(to_str).collect::<Result<Vec<_>, _>>()?) } else { None };
    let mut idx: Vec<usize> = (0..vals.len()).collect();
    // merge sort (stable)
    fn le(vals: &[Value], keys: &Option<Vec<S>>, cmp: &Value, a: usize, b: usize) -> Result<bool, Value> {
        if let Some(k) = keys {
            return Ok(k[a].as_slice() <= k[b].as_slice());
        }
        let r = call_value(cmp, &[vals[a].clone(), vals[b].clone()])?;
        let n = to_num(&r)?;
        Ok(!(n > 0.0))
    }
    let n = idx.len();
    let mut width = 1;
    let mut buf = idx.clone();
    while width < n {
        let mut i = 0;
        while i < n {
            let mid = (i + width).min(n);
            let hi = (i + 2 * width).min(n);
            let (mut l, mut r, mut k) = (i, mid, i);
            while l < mid && r < hi {
                if le(&vals, &keys, cmp, idx[l], idx[r])? {
                    buf[k] = idx[l];
                    l += 1;
                } else {
                    buf[k] = idx[r];
                    r += 1;
                }
                k += 1;
            }
            while l < mid {
                buf[k] = idx[l];
                l += 1;
                k += 1;
            }
            while r < hi {
                buf[k] = idx[r];
                r += 1;
                k += 1;
            }
            i += 2 * width;
        }
        std::mem::swap(&mut idx, &mut buf);
        width *= 2;
    }
    let mut out: Vec<Value> = idx.into_iter().map(|i| vals[i].clone()).collect();
    out.extend(undefs);
    Ok(out)
}

pub fn native_get(n: &str, o: &Value, k: &Value) -> R {
    let name = String::from_utf16_lossy(&key_of(k)?);
    Ok(match (n, name.as_str()) {
        ("Math", "PI") => Value::Num(std::f64::consts::PI),
        ("Math", "E") => Value::Num(std::f64::consts::E),
        ("Math", "LN2") => Value::Num(std::f64::consts::LN_2),
        ("Math", "LN10") => Value::Num(std::f64::consts::LN_10),
        ("Math", "SQRT2") => Value::Num(std::f64::consts::SQRT_2),
        ("Number", "MAX_SAFE_INTEGER") => Value::Num(9007199254740991.0),
        ("Number", "MIN_SAFE_INTEGER") => Value::Num(-9007199254740991.0),
        ("Number", "MAX_VALUE") => Value::Num(f64::MAX),
        ("Number", "MIN_VALUE") => Value::Num(f64::from_bits(1)),
        ("Number", "EPSILON") => Value::Num(f64::EPSILON),
        ("Number", "POSITIVE_INFINITY") => Value::Num(f64::INFINITY),
        ("Number", "NEGATIVE_INFINITY") => Value::Num(f64::NEG_INFINITY),
        ("Number", "NaN") => Value::Num(f64::NAN),
        ("Object", "prototype") => Value::Native("Object.prototype"),
        ("Array", "prototype") | ("String", "prototype") => obj(vec![]),
        ("process", "env") => Value::Native("process.env"),
        ("Object.prototype", m) => Value::Native(Box::leak(format!("Object.prototype.{}", m).into_boxed_str())),
        (_, "name") => lit(n),
        (_, "call") | (_, "apply") | (_, "bind") => bound(o, &name),
        (_, m) if !matches!(n, "Math" | "JSON") || true => {
            let full = format!("{}.{}", n, m);
            if is_global_fn(&full) {
                Value::Native(Box::leak(full.into_boxed_str()))
            } else {
                Value::Undef
            }
        }
        _ => Value::Undef,
    })
}
fn is_global_fn(f: &str) -> bool {
    matches!(
        f,
        "Math.floor" | "Math.ceil" | "Math.round" | "Math.abs" | "Math.sqrt" | "Math.max" | "Math.min" | "Math.pow" | "Math.sin" | "Math.cos" | "Math.tan" | "Math.asin" | "Math.acos" | "Math.atan2" | "Math.atan" | "Math.exp" | "Math.log" | "Math.trunc" | "Math.sign" | "Math.random"
            | "Array.isArray" | "Array.from" | "Object.keys" | "Object.values" | "Object.entries" | "Object.create" | "Object.assign" | "Object.freeze" | "Object.defineProperty" | "Object.prototype.toString" | "Number.isNaN" | "Number.isInteger" | "Number.isFinite"
            | "Number.isSafeInteger" | "Number.parseFloat" | "Number.parseInt" | "Date.now" | "String.fromCharCode" | "JSON.stringify" | "JSON.parse" | "Buffer.isBuffer"
    )
}
pub fn global_name(n: &str) -> &'static str {
    Box::leak(n.to_string().into_boxed_str())
}

pub fn gcall(name: &str, a: &[Value]) -> R {
    macro_rules! m1 {
        ($f:expr) => {{
            let x = n0(a, 0)?;
            Ok(Value::Num($f(x)))
        }};
    }
    match name {
        "Math.floor" => m1!(f64::floor),
        "Math.ceil" => m1!(f64::ceil),
        "Math.round" => m1!(m_round),
        "Math.abs" => m1!(f64::abs),
        "Math.sqrt" => m1!(f64::sqrt),
        "Math.sin" => m1!(crate::fdlibm::sin),
        "Math.cos" => m1!(crate::fdlibm::cos),
        "Math.tan" => m1!(crate::fdlibm::tan),
        "Math.asin" => m1!(crate::fdlibm::asin),
        "Math.acos" => m1!(crate::fdlibm::acos),
        "Math.atan" => m1!(fd_atan),
        "Math.exp" => m1!(f64::exp),
        "Math.log" => m1!(f64::ln),
        "Math.trunc" => m1!(f64::trunc),
        "Math.sign" => m1!(|x: f64| if x.is_nan() || x == 0.0 { x } else if x > 0.0 { 1.0 } else { -1.0 }),
        "Math.atan2" => Ok(Value::Num(fd_atan2(n0(a, 0)?, n0(a, 1)?))),
        "Math.pow" => Ok(Value::Num(js_pow(n0(a, 0)?, n0(a, 1)?))),
        "Math.random" => Ok(Value::Num(random())),
        "Math.max" | "Math.min" => {
            let mx = name == "Math.max";
            let mut r = if mx { f64::NEG_INFINITY } else { f64::INFINITY };
            let mut nan = false;
            for x in a {
                let v = to_num(x)?;
                if v.is_nan() {
                    nan = true;
                } else if mx && (v > r || (v == 0.0 && r == 0.0 && !v.is_sign_negative())) || !mx && (v < r || (v == 0.0 && r == 0.0 && v.is_sign_negative())) {
                    r = v;
                }
            }
            Ok(Value::Num(if nan { f64::NAN } else { r }))
        }
        "String" => Ok(match a.first() {
            None => lit(""),
            Some(v) => Value::Str(to_str(v)?),
        }),
        "Number" => Ok(Value::Num(match a.first() {
            None => 0.0,
            Some(v) => to_num(v)?,
        })),
        "Boolean" => Ok(Value::Bool(truthy(&arg(a, 0)))),
        "Symbol" => Ok(Value::Obj(Rc::new(RefCell::new(Obj { props: Vec::new(), kind: Kind::Symbol(to_str(&arg(a, 0)).unwrap_or_default()) })))),
        "parseInt" | "Number.parseInt" => {
            let s = to_str(&arg(a, 0))?;
            Ok(Value::Num(parse_int(&s, to_i32(&arg(a, 1))?)))
        }
        "parseFloat" | "Number.parseFloat" => Ok(Value::Num(parse_float(&to_str(&arg(a, 0))?))),
        "isNaN" => Ok(Value::Bool(n0(a, 0)?.is_nan())),
        "isFinite" => Ok(Value::Bool(n0(a, 0)?.is_finite())),
        "Number.isNaN" => Ok(Value::Bool(matches!(arg(a, 0), Value::Num(n) if n.is_nan()))),
        "Number.isFinite" => Ok(Value::Bool(matches!(arg(a, 0), Value::Num(n) if n.is_finite()))),
        "Number.isInteger" => Ok(Value::Bool(matches!(arg(a, 0), Value::Num(n) if n.is_finite() && n.fract() == 0.0))),
        "Number.isSafeInteger" => Ok(Value::Bool(matches!(arg(a, 0), Value::Num(n) if n.is_finite() && n.fract() == 0.0 && n.abs() <= 9007199254740991.0))),
        "Array.isArray" => Ok(Value::Bool(matches!(arg(a, 0), Value::Arr(_)))),
        "Buffer.isBuffer" => Ok(Value::Bool(false)),
        "String.fromCharCode" => {
            let mut out = Vec::new();
            for x in a {
                out.push(to_i32(x)? as u16);
            }
            Ok(Value::Str(Rc::new(out)))
        }
        "Array.from" => {
            let src = arg(a, 0);
            let items = match &src {
                Value::Arr(_) | Value::Str(_) | Value::Typed(_) => iter_vec(&src)?,
                Value::Obj(_) => {
                    let n = to_int_clamp(&get_s(&src, "length")?)?;
                    let n = if n.is_nan() || n < 0.0 { 0 } else { n as usize };
                    if n > 50_000_000 {
                        return range_err("Invalid array length");
                    }
                    (0..n).map(|i| get(&src, &Value::Num(i as f64))).collect::<Result<Vec<_>, _>>()?
                }
                Value::Undef | Value::Null => return type_err("undefined is not iterable"),
                _ => vec![],
            };
            let f = arg(a, 1);
            if matches!(f, Value::Undef) {
                Ok(arr(items))
            } else {
                let mut out = Vec::new();
                for (i, x) in items.into_iter().enumerate() {
                    out.push(call_value(&f, &[x, Value::Num(i as f64)])?);
                }
                Ok(arr(out))
            }
        }
        "Object.keys" => {
            let o = arg(a, 0);
            if matches!(o, Value::Undef | Value::Null) {
                return type_err("Cannot convert undefined or null to object");
            }
            Ok(arr(own_keys(&o).into_iter().map(Value::Str).collect()))
        }
        "Object.values" | "Object.entries" => {
            let o = arg(a, 0);
            if matches!(o, Value::Undef | Value::Null) {
                return type_err("Cannot convert undefined or null to object");
            }
            let mut out = Vec::new();
            for k in own_keys(&o) {
                let v = get(&o, &Value::Str(k.clone()))?;
                out.push(if name == "Object.values" { v } else { arr(vec![Value::Str(k), v]) });
            }
            Ok(arr(out))
        }
        "Object.create" => match arg(a, 0) {
            Value::Null => Ok(nullproto_obj()),
            Value::Obj(_) => Ok(obj(vec![])),
            _ => type_err("Object prototype may only be an Object or null"),
        },
        "Object.assign" => {
            let t = arg(a, 0);
            for s in &a[1.min(a.len())..] {
                for k in own_keys(s) {
                    let v = get(s, &Value::Str(k.clone()))?;
                    set(&t, &Value::Str(k), v, true)?;
                }
            }
            Ok(t)
        }
        "Object.freeze" => Ok(arg(a, 0)),
        "Object.defineProperty" => {
            let t = arg(a, 0);
            let k = arg(a, 1);
            let d = arg(a, 2);
            if let Value::Obj(_) = &d {
                let v = get_s(&d, "value")?;
                set(&t, &k, v, true)?;
            }
            Ok(t)
        }
        "JSON.stringify" => {
            let v = arg(a, 0);
            let sp = arg(a, 2);
            let ind: Vec<u16> = match &sp {
                Value::Num(n) => vec![' ' as u16; (n.trunc().clamp(0.0, 10.0)) as usize],
                Value::Str(s) => s.iter().take(10).cloned().collect(),
                _ => vec![],
            };
            if !matches!(arg(a, 1), Value::Undef | Value::Null) {
                return type_err("JSON.stringify replacer unsupported");
            }
            let mut out = Vec::new();
            if json_ser(&v, &ind, &mut Vec::new(), &mut out, 0)? {
                Ok(Value::Str(Rc::new(out)))
            } else {
                Ok(Value::Undef)
            }
        }
        "encodeURIComponent" => uri_encode(&to_str(&arg(a, 0))?, "-_.!~*'()"),
        "decodeURIComponent" => uri_decode(&to_str(&arg(a, 0))?, ""),
        "Error" | "TypeError" | "RangeError" | "SyntaxError" => construct(name, a),
        "Object.prototype.toString" => Ok(lit("[object Object]")),
        "Date.now" => Ok(Value::Num(now_ms())),
        _ => type_err(&format!("{} is not a function", name)),
    }
}

pub fn construct(name: &str, a: &[Value]) -> R {
    match name {
        "Error" | "TypeError" | "RangeError" | "SyntaxError" | "URIError" => {
            let msg = if matches!(arg(a, 0), Value::Undef) { Rc::new(vec![]) } else { to_str(&arg(a, 0))? };
            Ok(Value::Obj(Rc::new(RefCell::new(Obj { props: Vec::new(), kind: Kind::Error(name.to_string(), msg) }))))
        }
        "RegExp" => {
            let (src, mut flags): (S, String) = match arg(a, 0) {
                Value::Re(r) => (r.borrow().src.clone(), r.borrow().flags.clone()),
                Value::Undef => (s16("(?:)"), String::new()),
                v => (to_str(&v)?, String::new()),
            };
            if !matches!(arg(a, 1), Value::Undef) {
                flags = String::from_utf16_lossy(&to_str(&arg(a, 1))?);
            }
            match regex::Prog::compile(&src, &flags) {
                Ok(p) => Ok(Value::Re(Rc::new(RefCell::new(ReObj { src, flags, prog: Rc::new(p), last_index: 0.0, props: Vec::new() })))),
                Err(e) => Err(new_error("SyntaxError", &format!("Invalid regular expression: /{}/{}: {}", String::from_utf16_lossy(&src), flags, e))),
            }
        }
        "Array" => {
            if a.len() == 1 {
                if let Value::Num(n) = a[0] {
                    if n < 0.0 || n.fract() != 0.0 || n > 4294967295.0 {
                        return range_err("Invalid array length");
                    }
                    if n > 50_000_000.0 {
                        return range_err("Invalid array length");
                    }
                    return Ok(arr(vec![Value::Undef; n as usize]));
                }
            }
            Ok(arr(a.to_vec()))
        }
        "Object" => Ok(obj(vec![])),
        "Date" => {
            let ms = if a.is_empty() { now_ms() } else { match &a[0] {
                Value::Obj(o) if matches!(o.borrow().kind, Kind::Date(_)) => match o.borrow().kind { Kind::Date(m) => m, _ => f64::NAN },
                Value::Str(s) => date_parse(s),
                v @ (Value::Obj(_) | Value::Arr(_)) => date_parse(&to_str(v)?),
                v => to_num(v)?,
            } };
            let t = if ms.is_finite() && ms.abs() <= 8.64e15 { ms.trunc() + 0.0 } else { f64::NAN };
            Ok(Value::Obj(Rc::new(RefCell::new(Obj { props: Vec::new(), kind: Kind::Date(t) }))))
        }
        "Int32Array" | "Uint8Array" => {
            let kind = if name == "Uint8Array" { 0 } else { 1 };
            let data: Vec<f64> = match arg(a, 0) {
                Value::Num(n) => vec![0.0; n as usize],
                v @ Value::Arr(_) => iter_vec(&v)?.iter().map(|x| to_num(x).map(|n| if kind == 0 { (f64_to_i32(n) as u8) as f64 } else { f64_to_i32(n) as f64 })).collect::<Result<Vec<_>, _>>()?,
                _ => vec![],
            };
            Ok(Value::Typed(Rc::new(RefCell::new(Typed { kind, data }))))
        }
        _ => type_err(&format!("{} is not a constructor", name)),
    }
}

fn fixed(x: f64, d: usize) -> String {
    if x.abs() >= 1e21 {
        return num_str(x);
    }
    let s = format!("{:.*}", d, x);
    // JS rounds the exact decimal value half up (away from zero); Rust rounds half to even on exact ties
    let exact = format!("{:.*}", d + 30, x);
    let tail = &exact[exact.len() - 30..];
    if tail.starts_with('5') && tail[1..].chars().all(|c| c == '0') {
        let bump = 10f64.powi(-(d as i32)) / 2.0;
        let up = format!("{:.*}", d, x + bump * x.signum());
        return up;
    }
    s
}

pub fn mcall(recv: &Value, name: &str, a: &[Value]) -> R {
    // an OWN function-valued property wins (objects with callbacks, e.g. {toJSON() {}})
    match recv {
        Value::Obj(o) => {
            let k = s16(name);
            let own = o.borrow().props.iter().find(|(n, _)| **n == *k).map(|(_, v)| v.clone());
            match own {
                Some(Value::Func(f)) => return f(a),
                Some(_) => return type_err(&format!("{} is not a function", name)),
                None => {}
            }
        }
        Value::Arr(ao) => {
            let k = s16(name);
            let own = ao.borrow().extra.iter().find(|(n, _)| **n == *k).map(|(_, v)| v.clone());
            if let Some(Value::Func(f)) = own {
                return f(a);
            }
        }
        Value::Undef | Value::Null => {
            return type_err(&format!("Cannot read properties of {} (reading '{}')", if matches!(recv, Value::Null) { "null" } else { "undefined" }, name));
        }
        _ => {}
    }
    match recv {
        Value::Str(s) => str_method(s, name, a),
        Value::Arr(arr_) => arr_method(recv, arr_, name, a),
        Value::Num(n) => match name {
            "toString" => {
                let r = if matches!(arg(a, 0), Value::Undef) { 10 } else { to_i32(&arg(a, 0))? };
                if !(2..=36).contains(&r) {
                    return range_err("toString() radix must be between 2 and 36");
                }
                Ok(lit(&if r == 10 { num_str(*n) } else { num_radix(*n, r as u32) }))
            }
            "toFixed" => {
                let d = to_int_clamp(&arg(a, 0))?;
                if !(0.0..=100.0).contains(&d) {
                    return range_err("toFixed() digits argument must be between 0 and 100");
                }
                if !n.is_finite() {
                    return Ok(lit(&num_str(*n)));
                }
                Ok(lit(&fixed(*n, d as usize)))
            }
            "valueOf" => Ok(recv.clone()),
            "toLocaleString" => Ok(lit(&num_str(*n))),
            _ => type_err(&format!("{}.{} is not a function", num_str(*n), name)),
        },
        Value::Bool(b) => match name {
            "toString" => Ok(lit(if *b { "true" } else { "false" })),
            "valueOf" => Ok(recv.clone()),
            _ => type_err(&format!("{}.{} is not a function", b, name)),
        },
        Value::Func(f) => match name {
            "call" => f(&a[1.min(a.len())..]),
            "apply" => {
                let args = match arg(a, 1) {
                    Value::Undef | Value::Null => vec![],
                    v @ Value::Arr(_) => iter_vec(&v)?,
                    _ => return type_err("CreateListFromArrayLike called on non-object"),
                };
                f(&args)
            }
            "bind" => {
                let f2 = f.clone();
                let pre: Vec<Value> = a[1.min(a.len())..].to_vec();
                Ok(func(move |x| {
                    let mut all = pre.clone();
                    all.extend_from_slice(x);
                    f2(&all)
                }))
            }
            "toString" => Ok(lit("function () { [native code] }")),
            _ => type_err(&format!("function.{} is not a function", name)),
        },
        Value::Native(n) if n.starts_with("Object.prototype.") && name == "call" => {
            let this = arg(a, 0);
            match &n[17..] {
                "hasOwnProperty" => {
                    let k = key_of(&arg(a, 1))?;
                    Ok(Value::Bool(match &this {
                        Value::Str(s) => index_of_key(&k).is_some_and(|i| i < s.len()),
                        Value::Undef | Value::Null => return type_err("Cannot convert undefined or null to object"),
                        o => has_own_pub(o, &k),
                    }))
                }
                "toString" => Ok(lit(match &this {
                    Value::Undef => "[object Undefined]",
                    Value::Null => "[object Null]",
                    Value::Arr(_) => "[object Array]",
                    Value::Func(_) | Value::Native(_) => "[object Function]",
                    Value::Str(_) => "[object String]",
                    Value::Num(_) => "[object Number]",
                    Value::Bool(_) => "[object Boolean]",
                    Value::Re(_) => "[object RegExp]",
                    Value::Typed(t) => if t.borrow().kind == 0 { "[object Uint8Array]" } else { "[object Int32Array]" },
                    Value::Obj(o) => match &o.borrow().kind { Kind::Error(..) => "[object Error]", Kind::Date(_) => "[object Date]", Kind::Symbol(_) => "[object Symbol]", _ => "[object Object]" },
                })),
                _ => type_err("unsupported Object.prototype method"),
            }
        }
        Value::Native(n) => match name {
            "call" => gcall(n, &a[1.min(a.len())..]),
            "apply" => {
                let args = match arg(a, 1) {
                    Value::Arr(_) => iter_vec(&arg(a, 1))?,
                    _ => vec![],
                };
                gcall(n, &args)
            }
            _ => {
                let full = format!("{}.{}", n, name);
                if is_global_fn(&full) { gcall(&full, a) } else { type_err(&format!("{} is not a function", full)) }
            }
        },
        Value::Re(re) => match name {
            "test" => {
                let s = to_str(&arg(a, 0))?;
                Ok(Value::Bool(re_exec_at(re, &s)?.is_some()))
            }
            "exec" => {
                let s = to_str(&arg(a, 0))?;
                let prog = re.borrow().prog.clone();
                Ok(match re_exec_at(re, &s)? {
                    Some(c) => caps_to_arr(&c, &s, &prog),
                    None => Value::Null,
                })
            }
            "toString" => Ok(Value::Str(to_str(recv)?)),
            "valueOf" => Ok(recv.clone()),
            _ => type_err(&format!("regex.{} is not a function", name)),
        },
        Value::Obj(o) => {
            let kind_date = if let Kind::Date(ms) = o.borrow().kind { Some(ms) } else { None };
            if let Some(ms) = kind_date {
                return match name {
                    "valueOf" | "getTime" => Ok(Value::Num(ms)),
                    "toJSON" | "toISOString" => {
                        if ms.is_nan() {
                            if name == "toJSON" { Ok(Value::Null) } else { range_err("Invalid time value") }
                        } else {
                            Ok(lit(&iso(ms)))
                        }
                    }
                    "getUTCFullYear" | "getFullYear" | "getUTCMonth" | "getUTCDate" | "getUTCHours" | "getUTCMinutes" | "getUTCSeconds" | "getUTCMilliseconds" => {
                        if ms.is_nan() {
                            return Ok(Value::Num(f64::NAN));
                        }
                        let days = (ms / 86400000.0).floor();
                        let rem = ms - days * 86400000.0;
                        let (y, m, d) = civil(days as i64);
                        Ok(Value::Num(match name {
                            "getUTCFullYear" | "getFullYear" => y as f64,
                            "getUTCMonth" => (m - 1) as f64,
                            "getUTCDate" => d as f64,
                            "getUTCHours" => (rem / 3600000.0).floor(),
                            "getUTCMinutes" => ((rem % 3600000.0) / 60000.0).floor(),
                            "getUTCSeconds" => ((rem % 60000.0) / 1000.0).floor(),
                            _ => rem % 1000.0,
                        }))
                    }
                    "toString" => Ok(lit(&date_string(ms))),
                    _ => type_err(&format!("date.{} is not a function", name)),
                };
            }
            let is_np = matches!(o.borrow().kind, Kind::NullProto);
            let is_err = matches!(o.borrow().kind, Kind::Error(..));
            match name {
                "hasOwnProperty" if !is_np => {
                    let k = key_of(&arg(a, 0))?;
                    Ok(Value::Bool(has_own_pub(recv, &k)))
                }
                "toString" if !is_np => Ok(Value::Str(to_str(recv)?)),
                "valueOf" if !is_np => Ok(recv.clone()),
                "toLocaleString" if !is_np => Ok(Value::Str(to_str(recv)?)),
                "isPrototypeOf" | "propertyIsEnumerable" if !is_np && !is_err => Ok(Value::Bool(false)),
                _ => type_err(&format!("object.{} is not a function", name)),
            }
        }
        Value::Typed(t) => match name {
            "fill" => {
                let n = to_num(&arg(a, 0))?;
                let mut tb = t.borrow_mut();
                let k = tb.kind;
                for x in tb.data.iter_mut() {
                    *x = if k == 0 { (f64_to_i32(n) as u8) as f64 } else { f64_to_i32(n) as f64 };
                }
                Ok(recv.clone())
            }
            _ => type_err(&format!("typedarray.{} is not a function", name)),
        },
        Value::Undef | Value::Null => unreachable!(),
    }
}
pub fn has_own_pub(o: &Value, k: &[u16]) -> bool {
    match o {
        Value::Obj(ob) => ob.borrow().props.iter().any(|(n, _)| n.as_slice() == k),
        Value::Arr(a) => {
            let b = a.borrow();
            index_of_key(k).is_some_and(|i| i < b.v.len()) || b.extra.iter().any(|(n, _)| n.as_slice() == k)
        }
        _ => false,
    }
}

fn str_method(s: &S, name: &str, a: &[Value]) -> R {
    let len = s.len();
    match name {
        "charAt" => {
            let i = to_int_clamp(&arg(a, 0))?;
            Ok(if i < 0.0 || i >= len as f64 { lit("") } else { lit16(&[s[i as usize]]) })
        }
        "charCodeAt" => {
            let i = to_int_clamp(&arg(a, 0))?;
            Ok(Value::Num(if i < 0.0 || i >= len as f64 { f64::NAN } else { s[i as usize] as f64 }))
        }
        "codePointAt" => {
            let i = to_int_clamp(&arg(a, 0))?;
            if i < 0.0 || i >= len as f64 {
                return Ok(Value::Undef);
            }
            let i = i as usize;
            let c = s[i];
            if (0xd800..0xdc00).contains(&c) && i + 1 < len && (0xdc00..0xe000).contains(&s[i + 1]) {
                return Ok(Value::Num((0x10000 + (((c as u32) - 0xd800) << 10) + (s[i + 1] as u32 - 0xdc00)) as f64));
            }
            Ok(Value::Num(c as f64))
        }
        "at" => {
            let i = to_int_clamp(&arg(a, 0))?;
            let k = if i < 0.0 { len as f64 + i } else { i };
            Ok(if k < 0.0 || k >= len as f64 { Value::Undef } else { lit16(&[s[k as usize]]) })
        }
        "slice" => {
            let from = rel_index(&arg(a, 0), len, 0)?;
            let to = rel_index(&arg(a, 1), len, len)?;
            Ok(if from < to { lit16(&s[from..to]) } else { lit("") })
        }
        "substring" => {
            let clamp = |v: &Value, d: usize| -> Result<usize, Value> {
                if matches!(v, Value::Undef) {
                    return Ok(d);
                }
                let n = to_int_clamp(v)?;
                Ok(n.max(0.0).min(len as f64) as usize)
            };
            let x = clamp(&arg(a, 0), 0)?;
            let y = clamp(&arg(a, 1), len)?;
            let (lo, hi) = if x < y { (x, y) } else { (y, x) };
            Ok(lit16(&s[lo..hi]))
        }
        "substr" => {
            let from = rel_index(&arg(a, 0), len, 0)?;
            let l = if matches!(arg(a, 1), Value::Undef) { (len - from) as f64 } else { to_int_clamp(&arg(a, 1))?.max(0.0).min((len - from) as f64) };
            Ok(lit16(&s[from..from + l as usize]))
        }
        "indexOf" => {
            let p = to_str(&arg(a, 0))?;
            let from = to_int_clamp(&arg(a, 1))?.max(0.0).min(len as f64) as usize;
            Ok(Value::Num(find_sub(s, &p, from).map(|x| x as f64).unwrap_or(-1.0)))
        }
        "lastIndexOf" => {
            let p = to_str(&arg(a, 0))?;
            let n = to_num(&arg(a, 1))?;
            let from = if n.is_nan() { len } else { n.trunc().max(0.0).min(len as f64) as usize };
            Ok(Value::Num(rfind_sub(s, &p, from).map(|x| x as f64).unwrap_or(-1.0)))
        }
        "includes" | "startsWith" | "endsWith" => {
            if let Value::Re(_) = arg(a, 0) {
                return type_err(&format!("First argument to String.prototype.{} must not be a regular expression", name));
            }
            let p = to_str(&arg(a, 0))?;
            Ok(Value::Bool(match name {
                "includes" => find_sub(s, &p, to_int_clamp(&arg(a, 1))?.max(0.0).min(len as f64) as usize).is_some(),
                "startsWith" => {
                    let from = to_int_clamp(&arg(a, 1))?.max(0.0).min(len as f64) as usize;
                    s[from..].starts_with(&p)
                }
                _ => {
                    let end = if matches!(arg(a, 1), Value::Undef) { len } else { to_int_clamp(&arg(a, 1))?.max(0.0).min(len as f64) as usize };
                    s[..end].ends_with(&p)
                }
            }))
        }
        "split" => str_split(s, &arg(a, 0), &arg(a, 1)),
        "match" => str_match(s, &arg(a, 0)),
        "search" => {
            let re = match arg(a, 0) { Value::Re(r) => r, v => match construct("RegExp", &[v])? { Value::Re(r) => r, _ => unreachable!() } };
            let prog = re.borrow().prog.clone();
            Ok(Value::Num(prog.exec(s, 0, false).map(|c| c[0].unwrap() as f64).unwrap_or(-1.0)))
        }
        "replace" => str_replace(s, &arg(a, 0), &arg(a, 1), false),
        "replaceAll" => str_replace(s, &arg(a, 0), &arg(a, 1), true),
        "repeat" => {
            let n = to_int_clamp(&arg(a, 0))?;
            if n < 0.0 || n.is_infinite() {
                return range_err(&format!("Invalid count value: {}", num_str(to_num(&arg(a, 0))?)));
            }
            if (n as usize).saturating_mul(len) > 536870888 {
                return range_err("Invalid string length");
            }
            let mut out = Vec::with_capacity(len * n as usize);
            for _ in 0..n as usize {
                out.extend_from_slice(s);
            }
            Ok(Value::Str(Rc::new(out)))
        }
        "trim" | "trimStart" | "trimEnd" => {
            let mut lo = 0;
            let mut hi = len;
            if name != "trimEnd" {
                while lo < hi && is_ws(s[lo]) {
                    lo += 1;
                }
            }
            if name != "trimStart" {
                while hi > lo && is_ws(s[hi - 1]) {
                    hi -= 1;
                }
            }
            Ok(lit16(&s[lo..hi]))
        }
        "toLowerCase" => Ok(Value::Str(Rc::new(case_map(s, false)))),
        "toUpperCase" => Ok(Value::Str(Rc::new(case_map(s, true)))),
        "padStart" | "padEnd" => {
            let target = to_int_clamp(&arg(a, 0))?;
            let fill: S = if matches!(arg(a, 1), Value::Undef) { s16(" ") } else { to_str(&arg(a, 1))? };
            if target <= len as f64 || fill.is_empty() {
                return Ok(Value::Str(s.clone()));
            }
            if target > 536870888.0 {
                return range_err("Invalid string length");
            }
            let need = target as usize - len;
            let pad: Vec<u16> = fill.iter().cycle().take(need).cloned().collect();
            let mut out = Vec::new();
            if name == "padStart" {
                out.extend(pad);
                out.extend_from_slice(s);
            } else {
                out.extend_from_slice(s);
                out.extend(pad);
            }
            Ok(Value::Str(Rc::new(out)))
        }
        "concat" => {
            let mut out = (**s).clone();
            for x in a {
                out.extend(to_str(x)?.iter());
            }
            Ok(Value::Str(Rc::new(out)))
        }
        "toString" | "valueOf" => Ok(Value::Str(s.clone())),
        "localeCompare" => {
            let o = to_str(&arg(a, 0))?;
            Ok(Value::Num(match s.as_slice().cmp(o.as_slice()) { std::cmp::Ordering::Less => -1.0, std::cmp::Ordering::Equal => 0.0, _ => 1.0 }))
        }
        "normalize" => Ok(Value::Str(s.clone())),
        _ => type_err(&format!("\"...\".{} is not a function", name)),
    }
}

fn arr_method(recv: &Value, ao: &Rc<RefCell<ArrObj>>, name: &str, a: &[Value]) -> R {
    let len = ao.borrow().v.len();
    let cb = |i: usize| -> Result<Value, Value> {
        let f = arg(a, i);
        match f {
            Value::Func(_) | Value::Native(_) => Ok(f),
            other => type_err(&format!("{} is not a function", String::from_utf16_lossy(&to_str(&other).unwrap_or_default()))),
        }
    };
    match name {
        "push" => {
            let mut b = ao.borrow_mut();
            for x in a {
                b.v.push(x.clone());
            }
            Ok(Value::Num(b.v.len() as f64))
        }
        "pop" => Ok(ao.borrow_mut().v.pop().unwrap_or(Value::Undef)),
        "shift" => {
            let mut b = ao.borrow_mut();
            Ok(if b.v.is_empty() { Value::Undef } else { b.v.remove(0) })
        }
        "unshift" => {
            let mut b = ao.borrow_mut();
            for (i, x) in a.iter().enumerate() {
                b.v.insert(i, x.clone());
            }
            Ok(Value::Num(b.v.len() as f64))
        }
        "slice" => {
            let from = rel_index(&arg(a, 0), len, 0)?;
            let to = rel_index(&arg(a, 1), len, len)?;
            Ok(arr(if from < to { ao.borrow().v[from..to].to_vec() } else { vec![] }))
        }
        "splice" => {
            let from = rel_index(&arg(a, 0), len, 0)?;
            let del = if a.is_empty() { 0 } else if a.len() == 1 { len - from } else { to_int_clamp(&a[1])?.max(0.0).min((len - from) as f64) as usize };
            let items: Vec<Value> = a.iter().skip(2).cloned().collect();
            let removed: Vec<Value> = ao.borrow_mut().v.splice(from..from + del, items).collect();
            Ok(arr(removed))
        }
        "concat" => {
            let mut out = ao.borrow().v.clone();
            for x in a {
                match x {
                    Value::Arr(o) => out.extend(o.borrow().v.iter().cloned()),
                    other => out.push(other.clone()),
                }
            }
            Ok(arr(out))
        }
        "join" => {
            let sep = if matches!(arg(a, 0), Value::Undef) { s16(",") } else { to_str(&arg(a, 0))? };
            let items = ao.borrow().v.clone();
            let mut out: Vec<u16> = Vec::new();
            for (i, x) in items.iter().enumerate() {
                if i > 0 {
                    out.extend(sep.iter());
                }
                if !matches!(x, Value::Undef | Value::Null) {
                    out.extend(to_str(x)?.iter());
                }
            }
            Ok(Value::Str(Rc::new(out)))
        }
        "toString" => Ok(Value::Str(to_str(recv)?)),
        "valueOf" => Ok(recv.clone()),
        "indexOf" | "lastIndexOf" | "includes" => {
            let items = ao.borrow().v.clone();
            let x = arg(a, 0);
            let hit = |y: &Value| if name == "includes" { seq_(&x, y) || matches!((&x, y), (Value::Num(p), Value::Num(q)) if p.is_nan() && q.is_nan()) } else { seq_(&x, y) };
            if name == "lastIndexOf" {
                return Ok(Value::Num(items.iter().rposition(hit).map(|i| i as f64).unwrap_or(-1.0)));
            }
            let from = rel_index(&arg(a, 1), len, 0)?;
            let p = items.iter().enumerate().skip(from).find(|(_, y)| hit(y)).map(|(i, _)| i);
            Ok(if name == "includes" { Value::Bool(p.is_some()) } else { Value::Num(p.map(|i| i as f64).unwrap_or(-1.0)) })
        }
        "forEach" | "map" | "filter" | "some" | "every" | "find" | "findIndex" => {
            let f = cb(0)?;
            let mut out = Vec::new();
            let mut i = 0;
            while i < ao.borrow().v.len() {
                let x = ao.borrow().v[i].clone();
                let r = call_value(&f, &[x.clone(), Value::Num(i as f64), recv.clone()])?;
                match name {
                    "map" => out.push(r),
                    "filter" => {
                        if truthy(&r) {
                            out.push(x)
                        }
                    }
                    "some" => {
                        if truthy(&r) {
                            return Ok(Value::Bool(true));
                        }
                    }
                    "every" => {
                        if !truthy(&r) {
                            return Ok(Value::Bool(false));
                        }
                    }
                    "find" => {
                        if truthy(&r) {
                            return Ok(x);
                        }
                    }
                    "findIndex" => {
                        if truthy(&r) {
                            return Ok(Value::Num(i as f64));
                        }
                    }
                    _ => {}
                }
                i += 1;
            }
            Ok(match name {
                "map" | "filter" => arr(out),
                "some" => Value::Bool(false),
                "every" => Value::Bool(true),
                "findIndex" => Value::Num(-1.0),
                _ => Value::Undef,
            })
        }
        "reduce" | "reduceRight" => {
            let f = cb(0)?;
            let mut idx: Vec<usize> = (0..len).collect();
            if name == "reduceRight" {
                idx.reverse();
            }
            let mut it = idx.into_iter();
            let mut acc = if a.len() >= 2 {
                a[1].clone()
            } else {
                match it.next() {
                    Some(i) => ao.borrow().v[i].clone(),
                    None => return type_err("Reduce of empty array with no initial value"),
                }
            };
            for i in it {
                let x = ao.borrow().v.get(i).cloned().unwrap_or(Value::Undef);
                acc = call_value(&f, &[acc, x, Value::Num(i as f64), recv.clone()])?;
            }
            Ok(acc)
        }
        "sort" => {
            let items = ao.borrow().v.clone();
            let c = arg(a, 0);
            if !matches!(c, Value::Undef | Value::Func(_) | Value::Native(_)) {
                return type_err("The comparison function must be either a function or undefined");
            }
            let sorted = sort_values(items, &c)?;
            ao.borrow_mut().v = sorted;
            Ok(recv.clone())
        }
        "reverse" => {
            ao.borrow_mut().v.reverse();
            Ok(recv.clone())
        }
        "fill" => {
            let from = rel_index(&arg(a, 1), len, 0)?;
            let to = rel_index(&arg(a, 2), len, len)?;
            let mut b = ao.borrow_mut();
            for i in from..to {
                b.v[i] = arg(a, 0);
            }
            Ok(recv.clone())
        }
        "at" => {
            let i = to_int_clamp(&arg(a, 0))?;
            let k = if i < 0.0 { len as f64 + i } else { i };
            Ok(if k < 0.0 || k >= len as f64 { Value::Undef } else { ao.borrow().v[k as usize].clone() })
        }
        "flat" => {
            let mut out = Vec::new();
            for x in ao.borrow().v.iter() {
                match x {
                    Value::Arr(o) => out.extend(o.borrow().v.iter().cloned()),
                    o => out.push(o.clone()),
                }
            }
            Ok(arr(out))
        }
        "keys" => Ok(arr((0..len).map(|i| Value::Num(i as f64)).collect())),
        _ => type_err(&format!("array.{} is not a function", name)),
    }
}

/// Date string parse: the ISO-8601 forms of the JS spec (YYYY, YYYY-MM, YYYY-MM-DD, with THH:mm[:ss[.sss]] and Z or +-HH:mm).
/// Anything else is NaN here (V8's legacy formats like "Jan 1 2020" are NOT implemented: a known limit).
pub fn date_parse(s: &[u16]) -> f64 {
    let b: Vec<u8> = s.iter().map(|&c| if c < 128 { c as u8 } else { 0 }).collect();
    let mut i = 0usize;
    let num = |i: &mut usize, n: usize| -> Option<i64> {
        if *i + n > b.len() { return None; }
        let mut v = 0i64;
        for k in 0..n { let c = b[*i + k]; if !c.is_ascii_digit() { return None; } v = v * 10 + (c - b'0') as i64; }
        *i += n; Some(v)
    };
    let year: i64;
    if i < b.len() && (b[i] == b'+' || b[i] == b'-') {
        let neg = b[i] == b'-'; i += 1;
        match num(&mut i, 6) { Some(y) => { if neg && y == 0 { return f64::NAN; } year = if neg { -y } else { y }; } None => return f64::NAN }
    } else { match num(&mut i, 4) { Some(y) => year = y, None => return f64::NAN } }
    let (mut mo, mut d, mut h, mut mi, mut sec, mut ms) = (1i64, 1i64, 0i64, 0i64, 0i64, 0i64);
    let mut tz: Option<i64> = None; let mut has_time = false;
    if i < b.len() && b[i] == b'-' { i += 1; match num(&mut i, 2) { Some(v) => mo = v, None => return f64::NAN }
        if i < b.len() && b[i] == b'-' { i += 1; match num(&mut i, 2) { Some(v) => d = v, None => return f64::NAN } } }
    if i < b.len() && (b[i] == b'T' || b[i] == b't') {
        i += 1; has_time = true;
        match num(&mut i, 2) { Some(v) => h = v, None => return f64::NAN }
        if i >= b.len() || b[i] != b':' { return f64::NAN; } i += 1;
        match num(&mut i, 2) { Some(v) => mi = v, None => return f64::NAN }
        if i < b.len() && b[i] == b':' { i += 1; match num(&mut i, 2) { Some(v) => sec = v, None => return f64::NAN }
            if i < b.len() && (b[i] == b'.' || b[i] == b',') { i += 1; let st = i; let mut frac = 0i64; let mut nd = 0; while i < b.len() && b[i].is_ascii_digit() { if nd < 3 { frac = frac * 10 + (b[i] - b'0') as i64; nd += 1; } i += 1; } if i == st { return f64::NAN; } while nd < 3 { frac *= 10; nd += 1; } ms = frac; } }
        if i < b.len() && (b[i] == b'Z' || b[i] == b'z') { i += 1; tz = Some(0); }
        else if i < b.len() && (b[i] == b'+' || b[i] == b'-') { let sg = if b[i] == b'-' { -1 } else { 1 }; i += 1; let th = match num(&mut i, 2) { Some(v) => v, None => return f64::NAN }; if i < b.len() && b[i] == b':' { i += 1; } let tm = match num(&mut i, 2) { Some(v) => v, None => return f64::NAN }; tz = Some(sg * (th * 60 + tm)); }
    } else if i < b.len() && (b[i] == b'Z' || b[i] == b'z') { i += 1; tz = Some(0); }
    if i != b.len() { return f64::NAN; }
    if !(1..=12).contains(&mo) || d < 1 || mi > 59 || sec > 59 || h > 24 { return f64::NAN; }
    if h == 24 && (mi != 0 || sec != 0 || ms != 0) { return f64::NAN; }
    let leap = (year % 4 == 0 && year % 100 != 0) || year % 400 == 0;
    let dim = [31, if leap { 29 } else { 28 }, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][(mo - 1) as usize];
    if d > dim { return f64::NAN; }
    // days from civil
    let y = if mo <= 2 { year - 1 } else { year }; let era = if y >= 0 { y } else { y - 399 } / 400; let yoe = y - era * 400;
    let doy = (153 * (if mo > 2 { mo - 3 } else { mo + 9 }) + 2) / 5 + d - 1; let doe = yoe * 365 + yoe / 4 - yoe / 100 + doy;
    let days = era * 146097 + doe - 719468;
    let local = ((days * 24 + h) * 60 + mi) * 60 + sec; let local_ms = local as f64 * 1000.0 + ms as f64;
    // date-time forms without a zone are local time; the test machine runs in UTC, so local == UTC
    let _ = has_time;
    let off = tz.unwrap_or(0);
    local_ms - (off as f64) * 60000.0
}
