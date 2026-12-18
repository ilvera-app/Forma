#[test]
fn pow_diffs() {
    let txt = std::fs::read_to_string("C:/Users/ilver/Desktop/AI/t2/tests/trig_cases.txt").unwrap();
    let f = |s: &str| f64::from_bits(u64::from_str_radix(s, 16).unwrap());
    let (mut bad, mut badfd) = (0, 0);
    for l in txt.lines() {
        let p: Vec<&str> = l.split(' ').collect(); let x = f(p[0]); let y = f(p[9]); let w = f(p[8]);
        let a = (x % 100.0).abs(); let e = y % 8.0; let g = a.powf(e);
        if g.to_bits() != w.to_bits() { bad += 1; if bad < 12 { println!("a={:e} e={:e} want={:e} std={:e} fd={:e}", a, e, w, g, jsrt::fdlibm::pow(a, e)); } }
        if jsrt::fdlibm::pow(a, e).to_bits() != w.to_bits() { badfd += 1; }
    }
    println!("std bad {} fdlibm bad {}", bad, badfd);
}
