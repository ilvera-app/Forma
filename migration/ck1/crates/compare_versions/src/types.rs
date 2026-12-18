//! Record and sum types of the project.
use jsrt::{Dec, Enc, Parser, Text};

/// One of: L<num> | L<str> | R{a:num,b:str} | absent | bool | null | num | str (a JavaScript value with a type test; `Null` and `Absent` are the two missing-value kinds).
#[derive(Clone, Debug, PartialEq)]
pub enum Any {
    NumList(Vec<f64>),
    StrList(Vec<Text>),
    RecAB(RecAB),
    Absent,
    Bool(bool),
    Null,
    Num(f64),
    Str(Text),
}

impl Dec for Any {
    fn dec(p: &mut Parser) -> Self {
        let k = p.peek();
        p.eat(k);
        match k {
            b'0' => Any::NumList(<Vec<f64> as Dec>::dec(p)),
            b'1' => Any::StrList(<Vec<Text> as Dec>::dec(p)),
            b'2' => Any::RecAB(<RecAB as Dec>::dec(p)),
            b'3' => Any::Absent,
            b'4' => Any::Bool(<bool as Dec>::dec(p)),
            b'5' => Any::Null,
            b'6' => Any::Num(<f64 as Dec>::dec(p)),
            b'7' => Any::Str(<Text as Dec>::dec(p)),
            _ => panic!("wire: bad tag"),
        }
    }
}

impl Enc for Any {
    fn enc(&self, o: &mut String) {
        match self {
            Any::NumList(x) => {
                o.push('0');
                x.enc(o);
            }
            Any::StrList(x) => {
                o.push('1');
                x.enc(o);
            }
            Any::RecAB(x) => {
                o.push('2');
                x.enc(o);
            }
            Any::Absent => o.push('3'),
            Any::Bool(x) => {
                o.push('4');
                x.enc(o);
            }
            Any::Null => o.push('5'),
            Any::Num(x) => {
                o.push('6');
                x.enc(o);
            }
            Any::Str(x) => {
                o.push('7');
                x.enc(o);
            }
        }
    }
}

#[derive(Clone, Debug, PartialEq)]
pub struct RecAB {
    pub a: f64,
    pub b: Text,
}

impl Dec for RecAB {
    fn dec(p: &mut Parser) -> Self {
        p.eat(b'{');
        let a = <f64 as Dec>::dec(p);
        p.eat(b',');
        let b = <Text as Dec>::dec(p);
        p.eat(b'}');
        RecAB { a, b }
    }
}

impl Enc for RecAB {
    fn enc(&self, o: &mut String) {
        o.push('{');
        self.a.enc(o);
        o.push(',');
        self.b.enc(o);
        o.push('}');
    }
}

