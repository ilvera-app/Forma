use jsrt::{builtins, fdlibm};
#[test]
fn trig_matches_v8() {
    let txt = std::fs::read_to_string("C:/Users/ilver/Desktop/AI/t2/tests/trig_cases.txt").unwrap();
    let f = |s: &str| f64::from_bits(u64::from_str_radix(s, 16).unwrap());
    let mut bad = [0usize; 8]; let mut first = vec![]; let mut n = 0;
    for l in txt.lines() {
        let p: Vec<&str> = l.split(' ').collect(); let x = f(p[0]); n += 1;
        let y = f(p[9]); let a = f(p[10]); let got = [fdlibm::sin(x), fdlibm::cos(x), fdlibm::tan(x), fdlibm::asin(a), fdlibm::acos(a), builtins::fd_atan(x), builtins::fd_atan2(y, x), builtins::js_pow((x % 100.0).abs(), y % 8.0)];
        for k in 0..8 { let w = f(p[1 + k]); if !(got[k].to_bits() == w.to_bits() || (got[k].is_nan() && w.is_nan())) { bad[k] += 1; if first.len() < 5 { first.push(format!("fn{} x={:e} want={:e} got={:e}", k, x, w, got[k])); } } }
    }
    println!("n={} bad sin/cos/tan = {:?}", n, bad); for s in &first { println!("{}", s); }
    assert_eq!(bad, [0; 8]);
}
