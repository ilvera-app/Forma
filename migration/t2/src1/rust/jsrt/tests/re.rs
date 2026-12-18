use jsrt::regex::Prog;
fn u(s: &str) -> Vec<u16> {
    s.encode_utf16().collect()
}
#[test]
fn semver_empty() {
    let src = r"^[v^~<>=]*?(\d+)(?:\.([x*]|\d+)(?:\.([x*]|\d+)(?:\.([x*]|\d+))?(?:-([\da-z\-]+(?:\.[\da-z\-]+)*))?(?:\+[\da-z\-]+(?:\.[\da-z\-]+)*)?)?)?$";
    let p = Prog::compile(&u(src), "i").unwrap();
    assert!(p.exec(&u(""), 0, false).is_none());
    assert!(p.exec(&u("1.2.3"), 0, false).is_some());
}
