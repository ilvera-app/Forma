//! jsrt: the JavaScript RUNTIME PRIMITIVES (values, operators, property access, strings, arrays, regex, Math, JSON) used by the printed Rust.
//! Every primitive follows the JavaScript meaning; they are the "black boxes" of the concept graph (checked against real JS by the harness).
#![allow(clippy::excessive_precision, clippy::approx_constant, clippy::collapsible_if, clippy::collapsible_else_if, clippy::collapsible_match, clippy::type_complexity, clippy::while_let_loop, clippy::identity_op, clippy::overly_complex_bool_expr, clippy::neg_cmp_op_on_partial_ord, clippy::manual_range_contains, clippy::cloned_ref_to_slice_refs)]
use std::cell::RefCell;
use std::rc::Rc;

pub mod builtins;
pub mod fdlibm;
pub mod harness;
pub mod regex;
pub use builtins::{gcall, mcall};

pub type S = Rc<Vec<u16>>;
pub type R = Result<Value, Value>;
/// how a printed try-block ended (normal, return, or break/continue to an outer label)
pub enum Flow {
    Next,
    Ret(Value),
    Brk(usize),
}

pub struct Obj {
    pub props: Vec<(S, Value)>,
    pub kind: Kind,
}
pub enum Kind {
    Plain,
    NullProto,
    Error(String, S),
    Date(f64),
    Symbol(S),
}
pub struct ArrObj {
    pub v: Vec<Value>,
    pub extra: Vec<(S, Value)>,
}
pub struct ReObj {
    pub src: S,
    pub flags: String,
    pub prog: Rc<regex::Prog>,
    pub last_index: f64,
    pub props: Vec<(S, Value)>,
}
pub struct Typed {
    pub kind: u8,
    pub data: Vec<f64>,
}

#[derive(Clone)]
pub enum Value {
    Undef,
    Null,
    Bool(bool),
    Num(f64),
    Str(S),
    Arr(Rc<RefCell<ArrObj>>),
    Obj(Rc<RefCell<Obj>>),
    Func(Rc<dyn Fn(&[Value]) -> R>),
    Native(&'static str),
    Re(Rc<RefCell<ReObj>>),
    Typed(Rc<RefCell<Typed>>),
}

// ---------- construction
pub fn s16(s: &str) -> S {
    Rc::new(s.encode_utf16().collect())
}
pub fn lit(s: &str) -> Value {
    Value::Str(s16(s))
}
pub fn lit16(u: &[u16]) -> Value {
    Value::Str(Rc::new(u.to_vec()))
}
pub fn num(x: f64) -> Value {
    Value::Num(x)
}
pub fn arr(v: Vec<Value>) -> Value {
    Value::Arr(Rc::new(RefCell::new(ArrObj { v, extra: Vec::new() })))
}
pub fn obj(props: Vec<(S, Value)>) -> Value {
    Value::Obj(Rc::new(RefCell::new(Obj { props, kind: Kind::Plain })))
}
pub fn func<F: Fn(&[Value]) -> R + 'static>(f: F) -> Value {
    Value::Func(Rc::new(f))
}
pub fn arg(a: &[Value], i: usize) -> Value {
    a.get(i).cloned().unwrap_or(Value::Undef)
}
pub fn new_error(name: &str, msg: &str) -> Value {
    Value::Obj(Rc::new(RefCell::new(Obj { props: Vec::new(), kind: Kind::Error(name.to_string(), s16(msg)) })))
}
pub fn type_err<T>(msg: &str) -> Result<T, Value> {
    Err(new_error("TypeError", msg))
}
pub fn range_err<T>(msg: &str) -> Result<T, Value> {
    Err(new_error("RangeError", msg))
}
thread_local! { static DEPTH: std::cell::Cell<usize> = const { std::cell::Cell::new(0) }; static JOINING: RefCell<Vec<usize>> = const { RefCell::new(Vec::new()) }; }
/// call depth guard: JavaScript throws RangeError at about 10000 nested calls
pub struct DepthGuard;
impl Drop for DepthGuard {
    fn drop(&mut self) {
        DEPTH.with(|d| d.set(d.get() - 1));
    }
}
pub fn enter() -> Result<DepthGuard, Value> {
    let d = DEPTH.with(|d| {
        d.set(d.get() + 1);
        d.get()
    });
    if d > 9000 {
        DEPTH.with(|d| d.set(d.get() - 1));
        return range_err("Maximum call stack size exceeded");
    }
    Ok(DepthGuard)
}
pub fn cget(c: &Rc<RefCell<Value>>) -> Value {
    c.borrow().clone()
}
pub fn cell(v: Value) -> Rc<RefCell<Value>> {
    Rc::new(RefCell::new(v))
}

// ---------- numbers to text
pub fn num_str(x: f64) -> String {
    if x.is_nan() {
        return "NaN".into();
    }
    if x == 0.0 {
        return "0".into();
    }
    if x.is_infinite() {
        return if x > 0.0 { "Infinity".into() } else { "-Infinity".into() };
    }
    let neg = x < 0.0;
    let e = format!("{:e}", x.abs());
    let (mant, exp) = e.split_once('e').unwrap();
    let exp: i32 = exp.parse().unwrap();
    let digits: String = mant.chars().filter(|c| *c != '.').collect();
    let k = digits.len() as i32;
    let n = exp + 1;
    let mut out = String::new();
    if neg {
        out.push('-');
    }
    if k <= n && n <= 21 {
        out.push_str(&digits);
        for _ in 0..(n - k) {
            out.push('0');
        }
    } else if 0 < n && n <= 21 {
        out.push_str(&digits[..n as usize]);
        out.push('.');
        out.push_str(&digits[n as usize..]);
    } else if -6 < n && n <= 0 {
        out.push_str("0.");
        for _ in 0..(-n) {
            out.push('0');
        }
        out.push_str(&digits);
    } else {
        let e2 = n - 1;
        out.push_str(&digits[..1]);
        if k > 1 {
            out.push('.');
            out.push_str(&digits[1..]);
        }
        out.push('e');
        out.push(if e2 < 0 { '-' } else { '+' });
        out.push_str(&e2.abs().to_string());
    }
    out
}
fn next_double(x: f64) -> f64 {
    if x.is_nan() || x == f64::INFINITY {
        return x;
    }
    if x == 0.0 {
        return f64::from_bits(1);
    }
    let b = x.to_bits();
    f64::from_bits(if x > 0.0 { b + 1 } else { b - 1 })
}
/// V8's DoubleToRadixCString
pub fn num_radix(value: f64, radix: u32) -> String {
    if value.is_nan() {
        return "NaN".into();
    }
    if value == 0.0 {
        return "0".into();
    }
    if value.is_infinite() {
        return if value > 0.0 { "Infinity".into() } else { "-Infinity".into() };
    }
    let chars: Vec<char> = "0123456789abcdefghijklmnopqrstuvwxyz".chars().collect();
    let neg = value < 0.0;
    let value = value.abs();
    let mut integer = value.floor();
    let mut fraction = value - integer;
    let mut delta = 0.5 * (next_double(value) - value);
    delta = delta.max(next_double(0.0));
    let mut frac_digits: Vec<char> = Vec::new();
    if fraction >= delta {
        loop {
            fraction *= radix as f64;
            delta *= radix as f64;
            let digit = fraction as u32;
            frac_digits.push(chars[digit as usize]);
            fraction -= digit as f64;
            if (fraction > 0.5 || (fraction == 0.5 && (digit & 1) == 1)) && fraction + delta > 1.0 {
                loop {
                    match frac_digits.pop() {
                        None => {
                            integer += 1.0;
                            break;
                        }
                        Some(c) => {
                            let d = if c > '9' { c as u32 - 'a' as u32 + 10 } else { c as u32 - '0' as u32 };
                            if d + 1 < radix {
                                frac_digits.push(chars[(d + 1) as usize]);
                                break;
                            }
                        }
                    }
                }
                break;
            }
            if fraction < delta {
                break;
            }
        }
    }
    let mut int_digits: Vec<char> = Vec::new();
    let exp_big = (integer.to_bits() >> 52) & 0x7ff;
    let mut zeros = 0;
    let mut integer2 = integer;
    if exp_big as i64 - 1075 > 0 {
        while ((integer2.to_bits() >> 52) & 0x7ff) as i64 - 1075 > 0 {
            integer2 /= radix as f64;
            zeros += 1;
        }
    }
    loop {
        let rem = integer2 % radix as f64;
        int_digits.push(chars[rem as usize]);
        integer2 = (integer2 - rem) / radix as f64;
        if integer2 <= 0.0 {
            break;
        }
    }
    int_digits.reverse();
    let mut out = String::new();
    if neg {
        out.push('-');
    }
    out.extend(int_digits);
    for _ in 0..zeros {
        out.push('0');
    }
    if !frac_digits.is_empty() {
        out.push('.');
        out.extend(frac_digits);
    }
    out
}

// ---------- conversions
pub fn truthy(v: &Value) -> bool {
    match v {
        Value::Undef | Value::Null => false,
        Value::Bool(b) => *b,
        Value::Num(n) => !(n.is_nan() || *n == 0.0),
        Value::Str(s) => !s.is_empty(),
        _ => true,
    }
}
pub fn str_to_num(s: &[u16]) -> f64 {
    let t = String::from_utf16_lossy(s);
    let t = t.trim_matches(|c: char| c.is_whitespace() || c == '\u{feff}');
    if t.is_empty() {
        return 0.0;
    }
    let b = t.as_bytes();
    if b.len() > 2 && b[0] == b'0' && matches!(b[1], b'x' | b'X' | b'o' | b'O' | b'b' | b'B') {
        let radix = match b[1] { b'x' | b'X' => 16, b'o' | b'O' => 8, _ => 2 };
        let mut v = 0f64;
        for c in t[2..].chars() {
            match c.to_digit(radix) {
                Some(d) => v = v * radix as f64 + d as f64,
                None => return f64::NAN,
            }
        }
        return v;
    }
    let (sign, rest) = if let Some(r) = t.strip_prefix('-') { (-1.0, r) } else if let Some(r) = t.strip_prefix('+') { (1.0, r) } else { (1.0, t) };
    if rest == "Infinity" {
        return sign * f64::INFINITY;
    }
    if !valid_decimal(rest) {
        return f64::NAN;
    }
    sign * rest.parse::<f64>().unwrap_or(f64::NAN)
}
fn valid_decimal(s: &str) -> bool {
    let b = s.as_bytes();
    let mut i = 0;
    let mut nd = 0;
    while i < b.len() && b[i].is_ascii_digit() {
        i += 1;
        nd += 1;
    }
    if i < b.len() && b[i] == b'.' {
        i += 1;
        while i < b.len() && b[i].is_ascii_digit() {
            i += 1;
            nd += 1;
        }
    }
    if nd == 0 {
        return false;
    }
    if i < b.len() && (b[i] == b'e' || b[i] == b'E') {
        i += 1;
        if i < b.len() && (b[i] == b'+' || b[i] == b'-') {
            i += 1;
        }
        let st = i;
        while i < b.len() && b[i].is_ascii_digit() {
            i += 1;
        }
        if i == st {
            return false;
        }
    }
    i == b.len()
}
fn own_prop(v: &Value, name: &str) -> Option<Value> {
    if let Value::Obj(o) = v {
        let k = s16(name);
        return o.borrow().props.iter().find(|(n, _)| **n == *k).map(|(_, x)| x.clone());
    }
    None
}
/// ToPrimitive for a plain object with own toString / valueOf properties (string hint tries toString first, default and number hint valueOf first)
fn obj_prim(v: &Value, string_hint: bool) -> Option<R> {
    let order: [&str; 2] = if string_hint { ["toString", "valueOf"] } else { ["valueOf", "toString"] };
    let mut any = false;
    for name in order {
        if let Some(Value::Func(f)) = own_prop(v, name) {
            any = true;
            match f(&[]) {
                Err(e) => return Some(Err(e)),
                Ok(r) if !matches!(r, Value::Obj(_) | Value::Arr(_) | Value::Func(_) | Value::Re(_) | Value::Typed(_)) => return Some(Ok(r)),
                Ok(_) => {}
            }
        } else if own_prop(v, name).is_some() {
            any = true;
        }
    }
    if any {
        // an own member exists but nothing produced a primitive: the default toString (string hint or after valueOf) still applies when it was not shadowed
        let shadowed_ts = own_prop(v, "toString").is_some();
        if !shadowed_ts {
            return None;
        }
        return Some(type_err("Cannot convert object to primitive value"));
    }
    None
}
pub fn to_prim(v: &Value) -> R {
    match v {
        Value::Arr(_) | Value::Obj(_) | Value::Func(_) | Value::Native(_) | Value::Re(_) | Value::Typed(_) => {
            if let Value::Obj(o) = v {
                if let Kind::Date(ms) = o.borrow().kind {
                    return Ok(Value::Num(ms));
                }
                if let Some(r) = obj_prim(v, false) {
                    return r;
                }
            }
            Ok(Value::Str(to_str(v)?))
        }
        _ => Ok(v.clone()),
    }
}
pub fn to_num(v: &Value) -> Result<f64, Value> {
    Ok(match v {
        Value::Undef => f64::NAN,
        Value::Null => 0.0,
        Value::Bool(b) => *b as i32 as f64,
        Value::Num(n) => *n,
        Value::Str(s) => str_to_num(s),
        _ => {
            if let Value::Obj(o) = v {
                if let Kind::Date(ms) = o.borrow().kind {
                    return Ok(ms);
                }
            }
            let p = to_prim(v)?;
            to_num(&p)?
        }
    })
}
pub fn to_str(v: &Value) -> Result<S, Value> {
    Ok(match v {
        Value::Undef => s16("undefined"),
        Value::Null => s16("null"),
        Value::Bool(b) => s16(if *b { "true" } else { "false" }),
        Value::Num(n) => s16(&num_str(*n)),
        Value::Str(s) => s.clone(),
        Value::Arr(a) => {
            let id = Rc::as_ptr(a) as usize;
            if JOINING.with(|j| j.borrow().contains(&id)) {
                return Ok(Rc::new(Vec::new()));
            }
            JOINING.with(|j| j.borrow_mut().push(id));
            let r = join_items(a);
            JOINING.with(|j| j.borrow_mut().pop());
            return r;
        }
        Value::Obj(o) => {
            if matches!(o.borrow().kind, Kind::Plain) {
                if let Some(r) = obj_prim(v, true) {
                    return to_str(&r?);
                }
            }
            let ob = o.borrow();
            match &ob.kind {
                Kind::Error(n, m) => {
                    let mut out: Vec<u16> = n.encode_utf16().collect();
                    if !m.is_empty() {
                        out.extend(": ".encode_utf16());
                        out.extend(m.iter());
                    }
                    Rc::new(out)
                }
                Kind::Date(ms) => s16(&builtins::date_string(*ms)),
                Kind::Symbol(_) => return type_err("Cannot convert a Symbol value to a string"),
                Kind::NullProto => return type_err("Cannot convert object to primitive value"),
                Kind::Plain => s16("[object Object]"),
            }
        }
        Value::Func(_) | Value::Native(_) => s16("function () { [native code] }"),
        Value::Re(r) => {
            let r = r.borrow();
            let mut out: Vec<u16> = vec!['/' as u16];
            out.extend(r.src.iter());
            out.push('/' as u16);
            out.extend(r.flags.encode_utf16());
            Rc::new(out)
        }
        Value::Typed(t) => s16(&t.borrow().data.iter().map(|x| num_str(*x)).collect::<Vec<_>>().join(",")),
    })
}
pub fn to_int_clamp(v: &Value) -> Result<f64, Value> {
    let n = to_num(v)?;
    Ok(if n.is_nan() { 0.0 } else if n.is_infinite() { n } else { n.trunc() + 0.0 })
}
pub fn to_i32(v: &Value) -> Result<i32, Value> {
    Ok(f64_to_i32(to_num(v)?))
}
pub fn f64_to_i32(n: f64) -> i32 {
    if !n.is_finite() {
        return 0;
    }
    let t = n.trunc();
    let m = t.rem_euclid(4294967296.0);
    (m as u64 as u32) as i32
}
pub fn key_of(v: &Value) -> Result<S, Value> {
    to_str(v)
}
pub fn index_of_key(k: &[u16]) -> Option<usize> {
    if k.is_empty() || k.len() > 10 {
        return None;
    }
    if k.len() > 1 && k[0] == '0' as u16 {
        return None;
    }
    let mut n: u64 = 0;
    for &c in k {
        if !(0x30..=0x39).contains(&c) {
            return None;
        }
        n = n * 10 + (c - 0x30) as u64;
    }
    if n < 4294967295 {
        Some(n as usize)
    } else {
        None
    }
}

// ---------- operators
pub fn typeof_(v: &Value) -> Value {
    lit(match v {
        Value::Undef => "undefined",
        Value::Null => "object",
        Value::Bool(_) => "boolean",
        Value::Num(_) => "number",
        Value::Str(_) => "string",
        Value::Func(_) => "function",
        Value::Native(n) => {
            if matches!(*n, "Math" | "JSON" | "Reflect") {
                "object"
            } else {
                "function"
            }
        }
        Value::Obj(o) if matches!(o.borrow().kind, Kind::Symbol(_)) => "symbol",
        _ => "object",
    })
}
pub fn add(a: &Value, b: &Value) -> R {
    if let (Value::Num(x), Value::Num(y)) = (a, b) {
        return Ok(Value::Num(x + y));
    }
    // `+` uses the default hint: a Date turns into text there
    let dp = |v: &Value| -> R {
        if let Value::Obj(o) = v {
            if let Kind::Date(ms) = o.borrow().kind {
                return Ok(lit(&builtins::date_string(ms)));
            }
        }
        to_prim(v)
    };
    let pa = dp(a)?;
    let pb = dp(b)?;
    if matches!(pa, Value::Str(_)) || matches!(pb, Value::Str(_)) {
        let mut out: Vec<u16> = (*to_str(&pa)?).clone();
        out.extend(to_str(&pb)?.iter());
        return Ok(Value::Str(Rc::new(out)));
    }
    Ok(Value::Num(to_num(&pa)? + to_num(&pb)?))
}
pub fn sub(a: &Value, b: &Value) -> R {
    Ok(Value::Num(to_num(a)? - to_num(b)?))
}
pub fn mul(a: &Value, b: &Value) -> R {
    Ok(Value::Num(to_num(a)? * to_num(b)?))
}
pub fn div(a: &Value, b: &Value) -> R {
    Ok(Value::Num(to_num(a)? / to_num(b)?))
}
pub fn rem(a: &Value, b: &Value) -> R {
    Ok(Value::Num(to_num(a)? % to_num(b)?))
}
pub fn pow(a: &Value, b: &Value) -> R {
    Ok(Value::Num(builtins::js_pow(to_num(a)?, to_num(b)?)))
}
pub fn neg(a: &Value) -> R {
    Ok(Value::Num(-to_num(a)?))
}
pub fn plus(a: &Value) -> R {
    Ok(Value::Num(to_num(a)?))
}
pub fn bitnot(a: &Value) -> R {
    Ok(Value::Num(!to_i32(a)? as f64))
}
pub fn not(a: &Value) -> Value {
    Value::Bool(!truthy(a))
}
pub fn bitand(a: &Value, b: &Value) -> R {
    Ok(Value::Num((to_i32(a)? & to_i32(b)?) as f64))
}
pub fn bitor(a: &Value, b: &Value) -> R {
    Ok(Value::Num((to_i32(a)? | to_i32(b)?) as f64))
}
pub fn bitxor(a: &Value, b: &Value) -> R {
    Ok(Value::Num((to_i32(a)? ^ to_i32(b)?) as f64))
}
pub fn shl(a: &Value, b: &Value) -> R {
    Ok(Value::Num(to_i32(a)?.wrapping_shl(to_i32(b)? as u32 & 31) as f64))
}
pub fn shr(a: &Value, b: &Value) -> R {
    Ok(Value::Num((to_i32(a)? >> (to_i32(b)? as u32 & 31)) as f64))
}
pub fn ushr(a: &Value, b: &Value) -> R {
    Ok(Value::Num(((to_i32(a)? as u32) >> (to_i32(b)? as u32 & 31)) as f64))
}
/// -1 false/undefined(NaN), else 0/1 : a < b
fn lt_raw(a: &Value, b: &Value) -> Result<Option<bool>, Value> {
    let pa = to_prim(a)?;
    let pb = to_prim(b)?;
    if let (Value::Str(x), Value::Str(y)) = (&pa, &pb) {
        return Ok(Some(x.as_slice() < y.as_slice()));
    }
    let x = to_num(&pa)?;
    let y = to_num(&pb)?;
    if x.is_nan() || y.is_nan() {
        return Ok(None);
    }
    Ok(Some(x < y))
}
pub fn lt(a: &Value, b: &Value) -> R {
    Ok(Value::Bool(lt_raw(a, b)? == Some(true)))
}
pub fn gt(a: &Value, b: &Value) -> R {
    Ok(Value::Bool(lt_raw(b, a)? == Some(true)))
}
pub fn le(a: &Value, b: &Value) -> R {
    Ok(Value::Bool(lt_raw(b, a)? == Some(false)))
}
pub fn ge(a: &Value, b: &Value) -> R {
    Ok(Value::Bool(lt_raw(a, b)? == Some(false)))
}
pub fn same_ref(a: &Value, b: &Value) -> bool {
    match (a, b) {
        (Value::Arr(x), Value::Arr(y)) => Rc::ptr_eq(x, y),
        (Value::Obj(x), Value::Obj(y)) => Rc::ptr_eq(x, y),
        (Value::Func(x), Value::Func(y)) => Rc::ptr_eq(x, y),
        (Value::Re(x), Value::Re(y)) => Rc::ptr_eq(x, y),
        (Value::Typed(x), Value::Typed(y)) => Rc::ptr_eq(x, y),
        (Value::Native(x), Value::Native(y)) => x == y,
        _ => false,
    }
}
pub fn seq_(a: &Value, b: &Value) -> bool {
    match (a, b) {
        (Value::Undef, Value::Undef) | (Value::Null, Value::Null) => true,
        (Value::Bool(x), Value::Bool(y)) => x == y,
        (Value::Num(x), Value::Num(y)) => x == y,
        (Value::Str(x), Value::Str(y)) => x == y,
        _ => same_ref(a, b),
    }
}
pub fn seq(a: &Value, b: &Value) -> Value {
    Value::Bool(seq_(a, b))
}
pub fn sne(a: &Value, b: &Value) -> Value {
    Value::Bool(!seq_(a, b))
}
pub fn leq_(a: &Value, b: &Value) -> Result<bool, Value> {
    Ok(match (a, b) {
        (Value::Undef | Value::Null, Value::Undef | Value::Null) => true,
        (Value::Undef | Value::Null, _) | (_, Value::Undef | Value::Null) => false,
        (Value::Num(_), Value::Str(_)) | (Value::Str(_), Value::Num(_)) => to_num(a)? == to_num(b)?,
        (Value::Bool(_), _) => return leq_(&Value::Num(to_num(a)?), b),
        (_, Value::Bool(_)) => return leq_(a, &Value::Num(to_num(b)?)),
        (Value::Num(_) | Value::Str(_), Value::Arr(_) | Value::Obj(_) | Value::Func(_) | Value::Re(_)) => return leq_(a, &to_prim(b)?),
        (Value::Arr(_) | Value::Obj(_) | Value::Func(_) | Value::Re(_), Value::Num(_) | Value::Str(_)) => return leq_(&to_prim(a)?, b),
        _ => seq_(a, b),
    })
}
pub fn leq(a: &Value, b: &Value) -> R {
    Ok(Value::Bool(leq_(a, b)?))
}
pub fn lne(a: &Value, b: &Value) -> R {
    Ok(Value::Bool(!leq_(a, b)?))
}
pub fn in_(k: &Value, o: &Value) -> R {
    let ks = key_of(k)?;
    match o {
        Value::Obj(_) | Value::Arr(_) | Value::Typed(_) | Value::Func(_) | Value::Native(_) | Value::Re(_) => Ok(Value::Bool(has_prop(o, &ks))),
        _ => type_err(&format!("Cannot use 'in' operator to search for '{}' in {}", String::from_utf16_lossy(&ks), String::from_utf16_lossy(&to_str(o)?))),
    }
}
pub fn instanceof(a: &Value, c: &Value) -> R {
    let name = match c {
        Value::Native(n) => *n,
        _ => return type_err("Right-hand side of 'instanceof' is not callable"),
    };
    Ok(Value::Bool(match (a, name) {
        (Value::Arr(_), "Array") | (Value::Arr(_), "Object") | (Value::Re(_), "RegExp") | (Value::Re(_), "Object") | (Value::Func(_), "Function") | (Value::Func(_), "Object") => true,
        (Value::Obj(o), n) => match &o.borrow().kind {
            Kind::Plain => n == "Object",
            Kind::NullProto => false,
            Kind::Error(en, _) => n == "Error" || n == "Object" || n == en,
            Kind::Date(_) => n == "Date" || n == "Object",
            Kind::Symbol(_) => false,
        },
        (Value::Typed(t), n) => (t.borrow().kind == 0 && n == "Uint8Array") || (t.borrow().kind == 1 && n == "Int32Array"),
        _ => false,
    }))
}

// ---------- properties
fn has_own(o: &Value, k: &[u16]) -> bool {
    match o {
        Value::Obj(ob) => {
            let b = ob.borrow();
            b.props.iter().any(|(n, _)| n.as_slice() == k) || matches!(&b.kind, Kind::Error(..) if k == s16("message").as_slice())
        }
        Value::Arr(a) => {
            let b = a.borrow();
            if let Some(i) = index_of_key(k) {
                return i < b.v.len();
            }
            k == s16("length").as_slice() || b.extra.iter().any(|(n, _)| n.as_slice() == k)
        }
        Value::Str(s) => index_of_key(k).is_some_and(|i| i < s.len()) || k == s16("length").as_slice(),
        Value::Typed(t) => index_of_key(k).is_some_and(|i| i < t.borrow().data.len()),
        _ => false,
    }
}
pub fn has_prop(o: &Value, k: &[u16]) -> bool {
    if has_own(o, k) {
        return true;
    }
    match o {
        Value::Obj(ob) => !matches!(ob.borrow().kind, Kind::NullProto) && builtins::OBJ_METHODS.iter().any(|m| s16(m).as_slice() == k),
        Value::Arr(_) => builtins::ARR_METHODS.iter().any(|m| s16(m).as_slice() == k),
        _ => false,
    }
}
pub fn bound(recv: &Value, name: &str) -> Value {
    let r = recv.clone();
    let n = name.to_string();
    func(move |a| builtins::mcall(&r, &n, a))
}
fn throw_read(o: &Value, k: &Value) -> Value {
    let ks = key_of(k).map(|s| String::from_utf16_lossy(&s)).unwrap_or_default();
    new_error("TypeError", &format!("Cannot read properties of {} (reading '{}')", if matches!(o, Value::Null) { "null" } else { "undefined" }, ks))
}
pub fn get(o: &Value, k: &Value) -> R {
    match o {
        Value::Undef | Value::Null => Err(throw_read(o, k)),
        Value::Arr(a) => {
            if let Value::Num(n) = k {
                let b = a.borrow();
                if *n >= 0.0 && n.fract() == 0.0 {
                    return Ok(b.v.get(*n as usize).cloned().unwrap_or(Value::Undef));
                }
            }
            let ks = key_of(k)?;
            let b = a.borrow();
            if let Some(i) = index_of_key(&ks) {
                return Ok(b.v.get(i).cloned().unwrap_or(Value::Undef));
            }
            if ks.as_slice() == s16("length").as_slice() {
                return Ok(Value::Num(b.v.len() as f64));
            }
            if let Some((_, v)) = b.extra.iter().find(|(n, _)| **n == *ks) {
                return Ok(v.clone());
            }
            drop(b);
            let name = String::from_utf16_lossy(&ks);
            if builtins::ARR_METHODS.contains(&name.as_str()) {
                return Ok(bound(o, &name));
            }
            if name == "constructor" {
                return Ok(Value::Native("Array"));
            }
            Ok(Value::Undef)
        }
        Value::Str(s) => {
            if let Value::Num(n) = k {
                if *n >= 0.0 && n.fract() == 0.0 {
                    return Ok(match s.get(*n as usize) {
                        Some(c) => lit16(&[*c]),
                        None => Value::Undef,
                    });
                }
            }
            let ks = key_of(k)?;
            if let Some(i) = index_of_key(&ks) {
                return Ok(match s.get(i) {
                    Some(c) => lit16(&[*c]),
                    None => Value::Undef,
                });
            }
            let name = String::from_utf16_lossy(&ks);
            if name == "length" {
                return Ok(Value::Num(s.len() as f64));
            }
            if builtins::STR_METHODS.contains(&name.as_str()) {
                return Ok(bound(o, &name));
            }
            if name == "constructor" {
                return Ok(Value::Native("String"));
            }
            Ok(Value::Undef)
        }
        Value::Obj(ob) => {
            let ks = key_of(k)?;
            let b = ob.borrow();
            if let Some((_, v)) = b.props.iter().find(|(n, _)| **n == *ks) {
                return Ok(v.clone());
            }
            let name = String::from_utf16_lossy(&ks);
            match &b.kind {
                Kind::Error(en, msg) => {
                    if name == "name" {
                        return Ok(lit(en));
                    }
                    if name == "message" {
                        return Ok(Value::Str(msg.clone()));
                    }
                    if name == "toString" {
                        drop(b);
                        return Ok(bound(o, "toString"));
                    }
                    Ok(Value::Undef)
                }
                Kind::Date(_) => {
                    drop(b);
                    if builtins::DATE_METHODS.contains(&name.as_str()) {
                        return Ok(bound(o, &name));
                    }
                    Ok(Value::Undef)
                }
                Kind::NullProto | Kind::Symbol(_) => Ok(Value::Undef),
                Kind::Plain => {
                    drop(b);
                    if builtins::OBJ_METHODS.contains(&name.as_str()) {
                        // taken from a plain object the method is Object.prototype's own (not bound to this object)
                        return Ok(Value::Native(Box::leak(format!("Object.prototype.{}", name).into_boxed_str())));
                    }
                    if name == "constructor" {
                        return Ok(Value::Native("Object"));
                    }
                    Ok(Value::Undef)
                }
            }
        }
        Value::Num(_) | Value::Bool(_) => {
            let name = String::from_utf16_lossy(&key_of(k)?);
            if matches!(name.as_str(), "toString" | "toFixed" | "valueOf" | "toPrecision" | "toLocaleString") {
                return Ok(bound(o, &name));
            }
            if name == "constructor" {
                return Ok(Value::Native(if matches!(o, Value::Num(_)) { "Number" } else { "Boolean" }));
            }
            Ok(Value::Undef)
        }
        Value::Func(_) => {
            let name = String::from_utf16_lossy(&key_of(k)?);
            if matches!(name.as_str(), "call" | "apply" | "bind") {
                return Ok(bound(o, &name));
            }
            if name == "length" {
                return Ok(Value::Num(0.0));
            }
            Ok(Value::Undef)
        }
        Value::Native(n) if *n == "process.env" => {
            let ks = String::from_utf16_lossy(&key_of(k)?);
            Ok(std::env::var(&ks).map(|v| lit(&v)).unwrap_or(Value::Undef))
        }
        Value::Native(n) => builtins::native_get(n, o, k),
        Value::Re(r) => {
            let name = String::from_utf16_lossy(&key_of(k)?);
            let rb = r.borrow();
            if let Some((_, v)) = rb.props.iter().find(|(n, _)| String::from_utf16_lossy(n) == name) {
                return Ok(v.clone());
            }
            Ok(match name.as_str() {
                "lastIndex" => Value::Num(rb.last_index),
                "source" => Value::Str(rb.src.clone()),
                "global" => Value::Bool(rb.flags.contains('g')),
                "ignoreCase" => Value::Bool(rb.flags.contains('i')),
                "multiline" => Value::Bool(rb.flags.contains('m')),
                "flags" => lit(&rb.flags),
                "test" | "exec" | "toString" | "valueOf" => {
                    drop(rb);
                    bound(o, &name)
                }
                _ => Value::Undef,
            })
        }
        Value::Typed(t) => {
            let tb = t.borrow();
            if let Value::Num(n) = k {
                if *n >= 0.0 && n.fract() == 0.0 {
                    return Ok(tb.data.get(*n as usize).map(|x| Value::Num(*x)).unwrap_or(Value::Undef));
                }
            }
            let ks = key_of(k)?;
            if let Some(i) = index_of_key(&ks) {
                return Ok(tb.data.get(i).map(|x| Value::Num(*x)).unwrap_or(Value::Undef));
            }
            if ks.as_slice() == s16("length").as_slice() {
                return Ok(Value::Num(tb.data.len() as f64));
            }
            Ok(Value::Undef)
        }
    }
}
pub fn get_s(o: &Value, k: &str) -> R {
    get(o, &lit(k))
}
pub fn set(o: &Value, k: &Value, v: Value, strict: bool) -> Result<(), Value> {
    match o {
        Value::Undef | Value::Null => {
            let ks = key_of(k).map(|s| String::from_utf16_lossy(&s)).unwrap_or_default();
            type_err(&format!("Cannot set properties of {} (setting '{}')", if matches!(o, Value::Null) { "null" } else { "undefined" }, ks))
        }
        Value::Arr(a) => {
            let ks = key_of(k)?;
            let mut b = a.borrow_mut();
            if let Some(i) = index_of_key(&ks) {
                if i >= b.v.len() {
                    if i > 50_000_000 {
                        return range_err("Invalid array length");
                    }
                    b.v.resize(i + 1, Value::Undef);
                }
                b.v[i] = v;
                return Ok(());
            }
            if ks.as_slice() == s16("length").as_slice() {
                let n = to_num(&v)?;
                if n < 0.0 || n.fract() != 0.0 || n > 4294967295.0 {
                    return range_err("Invalid array length");
                }
                b.v.resize(n as usize, Value::Undef);
                return Ok(());
            }
            if let Some(e) = b.extra.iter_mut().find(|(n, _)| **n == *ks) {
                e.1 = v;
            } else {
                b.extra.push((ks, v));
            }
            Ok(())
        }
        Value::Obj(ob) => {
            let ks = key_of(k)?;
            let mut b = ob.borrow_mut();
            if let Some(e) = b.props.iter_mut().find(|(n, _)| **n == *ks) {
                e.1 = v;
            } else {
                b.props.push((ks, v));
            }
            Ok(())
        }
        Value::Typed(t) => {
            let ks = key_of(k)?;
            if let Some(i) = index_of_key(&ks) {
                let mut tb = t.borrow_mut();
                if i < tb.data.len() {
                    let n = to_num(&v)?;
                    tb.data[i] = if tb.kind == 0 { (f64_to_i32(n) as u8) as f64 } else { f64_to_i32(n) as f64 };
                }
            }
            Ok(())
        }
        Value::Re(r) => {
            let ks = key_of(k)?;
            if String::from_utf16_lossy(&ks) == "lastIndex" {
                r.borrow_mut().last_index = to_num(&v)?;
                return Ok(());
            }
            let mut b = r.borrow_mut();
            if let Some(e) = b.props.iter_mut().find(|(n, _)| **n == *ks) {
                e.1 = v;
            } else {
                b.props.push((ks, v));
            }
            Ok(())
        }
        Value::Num(_) | Value::Bool(_) | Value::Str(_) | Value::Func(_) | Value::Native(_) => {
            if strict && !matches!(o, Value::Func(_) | Value::Native(_)) {
                let ks = String::from_utf16_lossy(&key_of(k)?);
                let tn = match o { Value::Num(_) => "number", Value::Bool(_) => "boolean", _ => "string" };
                return type_err(&format!("Cannot create property '{}' on {} '{}'", ks, tn, String::from_utf16_lossy(&to_str(o)?)));
            }
            Ok(())
        }
    }
}
pub fn del(o: &Value, k: &Value) -> R {
    let ks = key_of(k)?;
    match o {
        Value::Obj(ob) => {
            ob.borrow_mut().props.retain(|(n, _)| **n != *ks);
        }
        Value::Arr(a) => {
            let mut b = a.borrow_mut();
            if let Some(i) = index_of_key(&ks) {
                if i < b.v.len() {
                    b.v[i] = Value::Undef;
                }
            } else {
                b.extra.retain(|(n, _)| **n != *ks);
            }
        }
        Value::Undef | Value::Null => return type_err("Cannot convert undefined or null to object"),
        _ => {}
    }
    Ok(Value::Bool(true))
}
pub fn own_keys(o: &Value) -> Vec<S> {
    match o {
        Value::Obj(ob) => {
            let b = ob.borrow();
            let mut idx: Vec<(usize, S)> = Vec::new();
            let mut rest: Vec<S> = Vec::new();
            for (n, _) in &b.props {
                if let Some(i) = index_of_key(n) {
                    idx.push((i, n.clone()));
                } else {
                    rest.push(n.clone());
                }
            }
            idx.sort_by_key(|x| x.0);
            idx.into_iter().map(|x| x.1).chain(rest).collect()
        }
        Value::Arr(a) => {
            let b = a.borrow();
            (0..b.v.len()).map(|i| s16(&i.to_string())).chain(b.extra.iter().map(|(n, _)| n.clone())).collect()
        }
        Value::Str(s) => (0..s.len()).map(|i| s16(&i.to_string())).collect(),
        Value::Typed(t) => (0..t.borrow().data.len()).map(|i| s16(&i.to_string())).collect(),
        _ => Vec::new(),
    }
}
/// values of for-of
pub fn iter_vec(v: &Value) -> Result<Vec<Value>, Value> {
    match v {
        Value::Arr(a) => Ok(a.borrow().v.clone()),
        Value::Str(s) => {
            let mut out = Vec::new();
            let mut i = 0;
            while i < s.len() {
                let c = s[i];
                if (0xd800..0xdc00).contains(&c) && i + 1 < s.len() && (0xdc00..0xe000).contains(&s[i + 1]) {
                    out.push(lit16(&[c, s[i + 1]]));
                    i += 2;
                } else {
                    out.push(lit16(&[c]));
                    i += 1;
                }
            }
            Ok(out)
        }
        Value::Typed(t) => Ok(t.borrow().data.iter().map(|x| Value::Num(*x)).collect()),
        Value::Undef | Value::Null => type_err(&format!("{} is not iterable", if matches!(v, Value::Null) { "null" } else { "undefined" })),
        _ => type_err("object is not iterable"),
    }
}
pub fn for_in_keys(v: &Value) -> Vec<Value> {
    own_keys(v).into_iter().map(Value::Str).collect()
}
pub fn call_value(f: &Value, args: &[Value]) -> R {
    match f {
        Value::Func(g) => g(args),
        Value::Native(n) => builtins::gcall(n, args),
        _ => type_err("value is not a function"),
    }
}
pub fn spread_into(out: &mut Vec<Value>, v: &Value) -> Result<(), Value> {
    out.extend(iter_vec(v)?);
    Ok(())
}
pub fn new_obj(name: &str, args: &[Value]) -> R {
    builtins::construct(name, args)
}
pub fn nullproto_obj() -> Value {
    Value::Obj(Rc::new(RefCell::new(Obj { props: Vec::new(), kind: Kind::NullProto })))
}
pub fn regex_lit(src: &[u16], flags: &str) -> Value {
    match regex::Prog::compile(src, flags) {
        Ok(p) => Value::Re(Rc::new(RefCell::new(ReObj { src: Rc::new(src.to_vec()), flags: flags.to_string(), prog: Rc::new(p), last_index: 0.0, props: Vec::new() }))),
        Err(e) => panic!("bad regex literal: {}", e),
    }
}
pub fn spread_args(parts: Vec<Result<Value, Vec<Value>>>) -> Vec<Value> {
    let mut out = Vec::new();
    for p in parts {
        match p {
            Ok(v) => out.push(v),
            Err(vs) => out.extend(vs),
        }
    }
    out
}
// deterministic Math.random (same generator as the JS checker)
thread_local! { static RS: std::cell::Cell<i32> = const { std::cell::Cell::new(12345) }; }
pub fn reset_random() {
    RS.with(|r| r.set(12345));
}
pub fn random() -> f64 {
    RS.with(|r| {
        let s = r.get().wrapping_add(0x6D2B79F5u32 as i32);
        r.set(s);
        let mut t = s;
        t = (t ^ (((t as u32) >> 15) as i32)).wrapping_mul(t | 1);
        t ^= t.wrapping_add((t ^ (((t as u32) >> 7) as i32)).wrapping_mul(t | 61));
        (((t ^ (((t as u32) >> 14) as i32)) as u32) as f64) / 4294967296.0
    })
}

pub fn tpl(parts: &[Value], es: &[Value]) -> R {
    let mut out: Vec<u16> = Vec::new();
    for (i, p) in parts.iter().enumerate() {
        out.extend(to_str(p)?.iter());
        if let Some(e) = es.get(i) {
            out.extend(to_str(e)?.iter());
        }
    }
    Ok(Value::Str(Rc::new(out)))
}
pub fn mcall_v(o: &Value, k: &Value, a: &[Value]) -> R {
    let name = String::from_utf16_lossy(&key_of(k)?);
    builtins::mcall(o, &name, a)
}
pub fn assign_from(t: &Value, src: &Value) -> Result<(), Value> {
    for k in own_keys(src) {
        let v = get(src, &Value::Str(k.clone()))?;
        set(t, &Value::Str(k), v, true)?;
    }
    Ok(())
}

fn join_items(a: &Rc<RefCell<ArrObj>>) -> Result<S, Value> {
    let items = a.borrow().v.clone();
    let mut out: Vec<u16> = Vec::new();
    for (i, x) in items.iter().enumerate() {
        if i > 0 {
            out.push(',' as u16);
        }
        if !matches!(x, Value::Undef | Value::Null) {
            out.extend(to_str(x)?.iter());
        }
    }
    Ok(Rc::new(out))
}
