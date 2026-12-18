use jsrt::*;
use std::io::{BufRead, Write};

fn run(id: &str, args: &[&str]) -> String {
    let _ = args;
    match id {
        "isObject" => { let a0 = { let mut p = Parser::new(args[0]); <gen8::types::Any as Dec>::dec(&mut p) }; let r = gen8::jsesc::is_object(a0); let mut o = String::new(); r.enc(&mut o); o }
        "isString" => { let a0 = { let mut p = Parser::new(args[0]); <gen8::types::Any as Dec>::dec(&mut p) }; let r = gen8::jsesc::is_string(a0); let mut o = String::new(); r.enc(&mut o); o }
        "isNumber" => { let a0 = { let mut p = Parser::new(args[0]); <gen8::types::Any as Dec>::dec(&mut p) }; let r = gen8::jsesc::is_number(a0); let mut o = String::new(); r.enc(&mut o); o }
        "isFunction" => { let a0 = { let mut p = Parser::new(args[0]); <gen8::types::Any as Dec>::dec(&mut p) }; let r = gen8::jsesc::is_function(a0); let mut o = String::new(); r.enc(&mut o); o }
        "isMap" => { let a0 = { let mut p = Parser::new(args[0]); <gen8::types::Any as Dec>::dec(&mut p) }; let r = gen8::jsesc::is_map(a0); let mut o = String::new(); r.enc(&mut o); o }
        "isSet" => { let a0 = { let mut p = Parser::new(args[0]); <gen8::types::Any as Dec>::dec(&mut p) }; let r = gen8::jsesc::is_set(a0); let mut o = String::new(); r.enc(&mut o); o }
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
