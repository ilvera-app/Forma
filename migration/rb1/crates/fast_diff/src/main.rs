use jsrt::*;
use std::io::{BufRead, Write};

fn run(id: &str, args: &[&str]) -> String {
    let _ = args;
    match id {
        "is_surrogate_pair_end" => { let a0 = { let mut p = Parser::new(args[0]); <f64 as Dec>::dec(&mut p) }; let r = gen8::diff::is_surrogate_pair_end(a0); let mut o = String::new(); r.enc(&mut o); o }
        "starts_with_pair_end" => { let a0 = { let mut p = Parser::new(args[0]); <Text as Dec>::dec(&mut p) }; let r = gen8::diff::starts_with_pair_end(a0); let mut o = String::new(); r.enc(&mut o); o }
        _ => panic!("unknown function"),
    }
}

fn main() {
    std::panic::set_hook(Box::new(|_| {}));
    let stdin = std::io::stdin();
    let out = std::io::stdout();
    let mut w = std::io::BufWriter::new(out.lock());
    for line in stdin.lock().lines() {
        let line = line.unwrap();
        if line.is_empty() { continue; }
        let mut it = line.split(' ');
        let id = it.next().unwrap().to_string();
        let args: Vec<&str> = it.collect();
        let r = std::panic::catch_unwind(|| run(&id, &args));
        match r { Ok(s) => writeln!(w, "{}", s).unwrap(), Err(_) => writeln!(w, "PANIC").unwrap() }
    }
}
