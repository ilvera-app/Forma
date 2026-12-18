//! JavaScript regular expressions over UTF-16 code units (backtracking VM). Flags: g i m s y (u is not supported).
use std::collections::HashMap;

#[derive(Clone, Debug)]
enum Item {
    Ch(u16),
    Range(u16, u16),
    Digit(bool),
    Word(bool),
    Space(bool),
}

#[derive(Clone, Debug)]
enum Inst {
    Char(u16),
    Any,
    Class(bool, Vec<Item>),
    Start,
    End,
    WordB(bool),
    Save(usize),
    Split(usize, usize),
    Jmp(usize),
    Back(usize),
    Look(bool, bool, Vec<Inst>),
    EmptyStart(usize),
    EmptyEnd(usize),
    SetReg(usize, usize),
    Inc(usize),
    RepCheck(usize, usize, Option<usize>, bool, usize),
    Match,
}

#[derive(Debug)]
pub struct Prog {
    insts: Vec<Inst>,
    pub ncap: usize,
    nreg: usize,
    pub icase: bool,
    pub multiline: bool,
    pub dotall: bool,
    pub names: HashMap<String, usize>,
}

enum Node {
    Empty,
    Ch(u16),
    Any,
    Class(bool, Vec<Item>),
    Start,
    End,
    WordB(bool),
    Group(Box<Node>, Option<usize>),
    Alt(Vec<Node>),
    Seq(Vec<Node>),
    Rep(Box<Node>, usize, Option<usize>, bool),
    Back(usize),
    Look(bool, bool, Box<Node>),
}

struct Parser<'a> {
    s: &'a [u16],
    i: usize,
    ncap: usize,
    total: usize,
    names: HashMap<String, usize>,
}

fn count_groups(s: &[u16]) -> usize {
    let mut n = 0;
    let mut i = 0;
    let mut in_class = false;
    while i < s.len() {
        let c = s[i];
        if c == '\\' as u16 {
            i += 2;
            continue;
        }
        if in_class {
            if c == ']' as u16 {
                in_class = false;
            }
        } else if c == '[' as u16 {
            in_class = true;
        } else if c == '(' as u16 {
            if s.get(i + 1) != Some(&('?' as u16)) {
                n += 1;
            } else if s.get(i + 2) == Some(&('<' as u16)) && !matches!(s.get(i + 3), Some(&x) if x == '=' as u16 || x == '!' as u16) {
                n += 1;
            }
        }
        i += 1;
    }
    n
}
fn is_digit(c: u16) -> bool {
    (0x30..=0x39).contains(&c)
}
fn is_word(c: u16) -> bool {
    is_digit(c) || (0x41..=0x5a).contains(&c) || (0x61..=0x7a).contains(&c) || c == 0x5f
}
fn is_space(c: u16) -> bool {
    matches!(c, 9 | 10 | 11 | 12 | 13 | 32 | 0xa0 | 0x1680 | 0x2028 | 0x2029 | 0x202f | 0x205f | 0x3000 | 0xfeff) || (0x2000..=0x200a).contains(&c)
}
fn is_lt(c: u16) -> bool {
    matches!(c, 10 | 13 | 0x2028 | 0x2029)
}

impl<'a> Parser<'a> {
    fn peek(&self) -> Option<u16> {
        self.s.get(self.i).copied()
    }
    fn eat(&mut self, c: char) -> bool {
        if self.peek() == Some(c as u16) {
            self.i += 1;
            true
        } else {
            false
        }
    }
    fn alt(&mut self) -> Result<Node, String> {
        let mut alts = vec![self.seq()?];
        while self.eat('|') {
            alts.push(self.seq()?);
        }
        Ok(if alts.len() == 1 { alts.pop().unwrap() } else { Node::Alt(alts) })
    }
    fn seq(&mut self) -> Result<Node, String> {
        let mut items = Vec::new();
        while let Some(c) = self.peek() {
            if c == '|' as u16 || c == ')' as u16 {
                break;
            }
            let atom = self.atom()?;
            items.push(self.quant(atom)?);
        }
        Ok(if items.is_empty() { Node::Empty } else if items.len() == 1 { items.pop().unwrap() } else { Node::Seq(items) })
    }
    fn num(&mut self) -> Option<usize> {
        let st = self.i;
        let mut n = 0usize;
        while let Some(c) = self.peek() {
            if is_digit(c) {
                n = n.saturating_mul(10).saturating_add((c - 0x30) as usize);
                self.i += 1;
            } else {
                break;
            }
        }
        if self.i == st {
            None
        } else {
            Some(n)
        }
    }
    fn quant(&mut self, atom: Node) -> Result<Node, String> {
        let (min, max) = match self.peek() {
            Some(c) if c == '*' as u16 => {
                self.i += 1;
                (0, None)
            }
            Some(c) if c == '+' as u16 => {
                self.i += 1;
                (1, None)
            }
            Some(c) if c == '?' as u16 => {
                self.i += 1;
                (0, Some(1))
            }
            Some(c) if c == '{' as u16 => {
                let save = self.i;
                self.i += 1;
                if let Some(a) = self.num() {
                    let r = if self.eat(',') {
                        if self.peek() == Some('}' as u16) {
                            Some((a, None))
                        } else {
                            self.num().map(|b| (a, Some(b)))
                        }
                    } else {
                        Some((a, Some(a)))
                    };
                    if let (Some((mn, mx)), true) = (r, self.eat('}')) {
                        (mn, mx)
                    } else {
                        self.i = save;
                        return Ok(atom);
                    }
                } else {
                    self.i = save;
                    return Ok(atom);
                }
            }
            _ => return Ok(atom),
        };
        let greedy = !self.eat('?');
        if let Node::Start | Node::End | Node::WordB(_) = atom {
            return Err("nothing to repeat".into());
        }
        Ok(Node::Rep(Box::new(atom), min, max, greedy))
    }
    fn atom(&mut self) -> Result<Node, String> {
        let c = self.peek().ok_or("unexpected end")?;
        self.i += 1;
        match char::from_u32(c as u32).unwrap_or('\u{fffd}') {
            '^' => Ok(Node::Start),
            '$' => Ok(Node::End),
            '.' => Ok(Node::Any),
            '(' => {
                if self.eat('?') {
                    if self.eat(':') {
                        let n = self.alt()?;
                        if !self.eat(')') {
                            return Err("missing )".into());
                        }
                        return Ok(Node::Group(Box::new(n), None));
                    }
                    if self.eat('=') || self.eat('!') {
                        let neg = self.s[self.i - 1] == '!' as u16;
                        let n = self.alt()?;
                        if !self.eat(')') {
                            return Err("missing )".into());
                        }
                        return Ok(Node::Look(true, neg, Box::new(n)));
                    }
                    if self.eat('<') {
                        if self.peek() == Some('=' as u16) || self.peek() == Some('!' as u16) {
                            return Err("lookbehind unsupported".into());
                        }
                        let st = self.i;
                        while self.peek().is_some() && self.peek() != Some('>' as u16) {
                            self.i += 1;
                        }
                        let name = String::from_utf16_lossy(&self.s[st..self.i]);
                        let valid = !name.is_empty() && name.chars().enumerate().all(|(k, c)| c == '$' || c == '_' || c.is_alphabetic() || (k > 0 && c.is_numeric()));
                        if !valid || self.peek() != Some('>' as u16) {
                            return Err("Invalid capture group name".into());
                        }
                        self.i += 1;
                        self.ncap += 1;
                        let idx = self.ncap;
                        self.names.insert(name, idx);
                        let n = self.alt()?;
                        if !self.eat(')') {
                            return Err("missing )".into());
                        }
                        return Ok(Node::Group(Box::new(n), Some(idx)));
                    }
                    return Err("bad group".into());
                }
                self.ncap += 1;
                let idx = self.ncap;
                let n = self.alt()?;
                if !self.eat(')') {
                    return Err("missing )".into());
                }
                Ok(Node::Group(Box::new(n), Some(idx)))
            }
            '[' => self.class(),
            '\\' => self.escape(false).map(|e| match e {
                Esc::Ch(c) => Node::Ch(c),
                Esc::Item(it) => Node::Class(false, vec![it]),
                Esc::WordB(b) => Node::WordB(b),
                Esc::Back(n) => Node::Back(n),
            }),
            '*' | '+' | '?' => Err("nothing to repeat".into()),
            _ => Ok(Node::Ch(c)),
        }
    }
    fn hex(&mut self, n: usize) -> Option<u16> {
        if self.i + n > self.s.len() {
            return None;
        }
        let mut v = 0u32;
        for k in 0..n {
            let d = (self.s[self.i + k] as u8 as char).to_digit(16)?;
            if self.s[self.i + k] > 127 {
                return None;
            }
            v = v * 16 + d;
        }
        self.i += n;
        Some(v as u16)
    }
    fn escape(&mut self, in_class: bool) -> Result<Esc, String> {
        let c = self.peek().ok_or("\\ at end of pattern")?;
        self.i += 1;
        let ch = char::from_u32(c as u32).unwrap_or('\u{fffd}');
        Ok(match ch {
            'd' => Esc::Item(Item::Digit(true)),
            'D' => Esc::Item(Item::Digit(false)),
            'w' => Esc::Item(Item::Word(true)),
            'W' => Esc::Item(Item::Word(false)),
            's' => Esc::Item(Item::Space(true)),
            'S' => Esc::Item(Item::Space(false)),
            'b' => {
                if in_class {
                    Esc::Ch(8)
                } else {
                    Esc::WordB(true)
                }
            }
            'B' => Esc::WordB(false),
            'n' => Esc::Ch(10),
            'r' => Esc::Ch(13),
            't' => Esc::Ch(9),
            'f' => Esc::Ch(12),
            'v' => Esc::Ch(11),
            '0' if !self.peek().map(is_digit).unwrap_or(false) => Esc::Ch(0),
            'x' => {
                let st = self.i;
                match self.hex(2) {
                    Some(v) => Esc::Ch(v),
                    None => {
                        self.i = st;
                        Esc::Ch('x' as u16)
                    }
                }
            }
            'u' => {
                let st = self.i;
                match self.hex(4) {
                    Some(v) => Esc::Ch(v),
                    None => {
                        self.i = st;
                        Esc::Ch('u' as u16)
                    }
                }
            }
            'c' => {
                if let Some(l) = self.peek() {
                    if (l as u8 as char).is_ascii_alphabetic() && l < 128 {
                        self.i += 1;
                        return Ok(Esc::Ch(l % 32));
                    }
                }
                Esc::Ch('\\' as u16)
            }
            '1'..='9' if !in_class => {
                self.i -= 1;
                let save = self.i;
                let n = self.num().unwrap_or(0);
                if n <= self.total {
                    Esc::Back(n)
                } else {
                    // legacy octal escape ( with fewer than 5 groups)
                    self.i = save;
                    let mut v = 0u16;
                    let mut k = 0;
                    while k < 3 && self.peek().is_some_and(|c| (0x30..=0x37).contains(&c)) && v * 8 + (self.peek().unwrap() - 0x30) <= 255 {
                        v = v * 8 + (self.peek().unwrap() - 0x30);
                        self.i += 1;
                        k += 1;
                    }
                    if k == 0 {
                        self.i += 1;
                        Esc::Ch(c)
                    } else {
                        Esc::Ch(v)
                    }
                }
            }
            '1'..='7' if in_class => {
                self.i -= 1;
                let mut v = 0u16;
                let mut k = 0;
                while k < 3 && self.peek().is_some_and(|c| (0x30..=0x37).contains(&c)) && v * 8 + (self.peek().unwrap() - 0x30) <= 255 {
                    v = v * 8 + (self.peek().unwrap() - 0x30);
                    self.i += 1;
                    k += 1;
                }
                Esc::Ch(v)
            }
            _ => Esc::Ch(c),
        })
    }
    fn class(&mut self) -> Result<Node, String> {
        let neg = self.eat('^');
        let mut items = Vec::new();
        loop {
            let c = self.peek().ok_or("unterminated character class")?;
            self.i += 1;
            if c == ']' as u16 {
                break;
            }
            let lo = if c == '\\' as u16 {
                match self.escape(true)? {
                    Esc::Ch(c) => c,
                    Esc::Item(it) => {
                        items.push(it);
                        continue;
                    }
                    _ => return Err("bad class escape".into()),
                }
            } else {
                c
            };
            if self.peek() == Some('-' as u16) && self.s.get(self.i + 1).is_some_and(|&n| n != ']' as u16) {
                self.i += 1;
                let c2 = self.peek().unwrap();
                self.i += 1;
                let hi = if c2 == '\\' as u16 {
                    match self.escape(true)? {
                        Esc::Ch(c) => c,
                        Esc::Item(it) => {
                            items.push(Item::Ch(lo));
                            items.push(Item::Ch('-' as u16));
                            items.push(it);
                            continue;
                        }
                        _ => return Err("bad class escape".into()),
                    }
                } else {
                    c2
                };
                if hi < lo {
                    return Err("Range out of order in character class".into());
                }
                items.push(Item::Range(lo, hi));
            } else {
                items.push(Item::Ch(lo));
            }
        }
        Ok(Node::Class(neg, items))
    }
}

enum Esc {
    Ch(u16),
    Item(Item),
    WordB(bool),
    Back(usize),
}

struct Gen {
    out: Vec<Inst>,
    nreg: usize,
}

fn nullable(n: &Node) -> bool {
    match n {
        Node::Empty | Node::Start | Node::End | Node::WordB(_) | Node::Look(..) | Node::Back(_) => true,
        Node::Ch(_) | Node::Any | Node::Class(..) => false,
        Node::Group(n, _) => nullable(n),
        Node::Alt(v) => v.iter().any(nullable),
        Node::Seq(v) => v.iter().all(nullable),
        Node::Rep(n, min, _, _) => *min == 0 || nullable(n),
    }
}

impl Gen {
    fn emit(&mut self, i: Inst) -> usize {
        self.out.push(i);
        self.out.len() - 1
    }
    fn gen(&mut self, n: &Node) {
        match n {
            Node::Empty => {}
            Node::Ch(c) => {
                self.emit(Inst::Char(*c));
            }
            Node::Any => {
                self.emit(Inst::Any);
            }
            Node::Class(neg, it) => {
                self.emit(Inst::Class(*neg, it.clone()));
            }
            Node::Start => {
                self.emit(Inst::Start);
            }
            Node::End => {
                self.emit(Inst::End);
            }
            Node::WordB(b) => {
                self.emit(Inst::WordB(*b));
            }
            Node::Back(k) => {
                self.emit(Inst::Back(*k));
            }
            Node::Group(n, cap) => {
                if let Some(k) = cap {
                    self.emit(Inst::Save(2 * k));
                    self.gen(n);
                    self.emit(Inst::Save(2 * k + 1));
                } else {
                    self.gen(n);
                }
            }
            Node::Alt(alts) => {
                let mut jmps = Vec::new();
                for (k, a) in alts.iter().enumerate() {
                    if k + 1 < alts.len() {
                        let sp = self.emit(Inst::Split(0, 0));
                        self.gen(a);
                        jmps.push(self.emit(Inst::Jmp(0)));
                        let next = self.out.len();
                        self.out[sp] = Inst::Split(sp + 1, next);
                    } else {
                        self.gen(a);
                    }
                }
                let end = self.out.len();
                for j in jmps {
                    self.out[j] = Inst::Jmp(end);
                }
            }
            Node::Seq(v) => {
                for x in v {
                    self.gen(x);
                }
            }
            Node::Look(ahead, neg, n) => {
                let mut g = Gen { out: Vec::new(), nreg: self.nreg };
                g.gen(n);
                g.emit(Inst::Match);
                self.nreg = g.nreg;
                self.emit(Inst::Look(*ahead, *neg, g.out));
            }
            Node::Rep(n, min, max, greedy) if *min > 10 || max.is_some_and(|m| m > 10) => {
                let reg = self.nreg;
                self.nreg += 1;
                self.emit(Inst::SetReg(reg, 0));
                let chk = self.emit(Inst::RepCheck(reg, *min, *max, *greedy, 0));
                let ereg = self.nreg;
                if nullable(n) {
                    self.nreg += 1;
                    self.emit(Inst::EmptyStart(ereg));
                }
                self.gen(n);
                if nullable(n) {
                    self.emit(Inst::EmptyEnd(ereg));
                }
                self.emit(Inst::Inc(reg));
                self.emit(Inst::Jmp(chk));
                let end = self.out.len();
                self.out[chk] = Inst::RepCheck(reg, *min, *max, *greedy, end);
            }
            Node::Rep(n, min, max, greedy) => {
                for _ in 0..*min {
                    self.gen(n);
                }
                match max {
                    None => {
                        let chk = nullable(n);
                        let reg = self.nreg;
                        if chk {
                            self.nreg += 1;
                        }
                        let sp = self.emit(Inst::Split(0, 0));
                        if chk {
                            self.emit(Inst::EmptyStart(reg));
                        }
                        self.gen(n);
                        if chk {
                            self.emit(Inst::EmptyEnd(reg));
                        }
                        self.emit(Inst::Jmp(sp));
                        let end = self.out.len();
                        self.out[sp] = if *greedy { Inst::Split(sp + 1, end) } else { Inst::Split(end, sp + 1) };
                    }
                    Some(mx) => {
                        let mut splits = Vec::new();
                        for _ in *min..*mx {
                            splits.push(self.emit(Inst::Split(0, 0)));
                            self.gen(n);
                        }
                        let end = self.out.len();
                        for sp in splits {
                            self.out[sp] = if *greedy { Inst::Split(sp + 1, end) } else { Inst::Split(end, sp + 1) };
                        }
                    }
                }
            }
        }
    }
}

pub type Caps = Vec<Option<usize>>;

impl Prog {
    pub fn compile(src: &[u16], flags: &str) -> Result<Prog, String> {
        for f in flags.chars() {
            if !"gimsyu".contains(f) || flags.matches(f).count() > 1 {
                return Err(format!("Invalid flags supplied to RegExp constructor '{}'", flags));
            }
        }
        if flags.contains('u') {
            return Err("unicode flag unsupported".into());
        }
        let mut p = Parser { s: src, i: 0, ncap: 0, total: count_groups(src), names: HashMap::new() };
        let n = p.alt()?;
        if p.i < src.len() {
            return Err("Unmatched ')'".into());
        }
        let mut g = Gen { out: Vec::new(), nreg: 0 };
        g.gen(&n);
        g.emit(Inst::Match);
        Ok(Prog { insts: g.out, ncap: p.ncap, nreg: g.nreg, icase: flags.contains('i'), multiline: flags.contains('m'), dotall: flags.contains('s'), names: p.names })
    }
    fn canon(&self, c: u16) -> u16 {
        if !self.icase {
            return c;
        }
        match char::from_u32(c as u32) {
            Some(ch) => {
                let mut u = ch.to_uppercase();
                match (u.next(), u.next()) {
                    (Some(x), None) if (x as u32) < 0x10000 && !(c >= 128 && (x as u32) < 128) => x as u16,
                    _ => c,
                }
            }
            None => c,
        }
    }
    fn item_match(&self, it: &Item, c: u16) -> bool {
        match it {
            Item::Ch(x) => *x == c || (self.icase && self.canon(*x) == self.canon(c)),
            Item::Range(a, b) => {
                (*a..=*b).contains(&c) || (self.icase && {
                    let up = self.canon(c);
                    let lo = char::from_u32(c as u32).map(|ch| { let mut l = ch.to_lowercase(); match (l.next(), l.next()) { (Some(x), None) if (x as u32) < 0x10000 => x as u16, _ => c } }).unwrap_or(c);
                    (*a..=*b).contains(&up) || (*a..=*b).contains(&lo)
                })
            }
            Item::Digit(p) => is_digit(c) == *p,
            Item::Word(p) => is_word(c) == *p,
            Item::Space(p) => is_space(c) == *p,
        }
    }
    fn run(&self, insts: &[Inst], s: &[u16], start: usize, caps: &mut Caps, regs: &mut [usize]) -> Option<usize> {
        enum Bt {
            Branch(usize, usize),
            Cap(usize, Option<usize>),
            Reg(usize, usize),
        }
        let mut stack: Vec<Bt> = vec![Bt::Branch(0, start)];
        let mut steps = 0u64;
        'outer: while let Some(top) = stack.pop() {
            let (mut pc, mut pos) = match top {
                Bt::Cap(i, v) => {
                    caps[i] = v;
                    continue;
                }
                Bt::Reg(i, v) => {
                    regs[i] = v;
                    continue;
                }
                Bt::Branch(pc, pos) => (pc, pos),
            };
            loop {
                steps += 1;
                if steps > 20_000_000 {
                    return None;
                }
                match &insts[pc] {
                    Inst::Match => return Some(pos),
                    Inst::Char(c) => {
                        if pos < s.len() && (s[pos] == *c || (self.icase && self.canon(s[pos]) == self.canon(*c))) {
                            pos += 1;
                            pc += 1;
                        } else {
                            continue 'outer;
                        }
                    }
                    Inst::Any => {
                        if pos < s.len() && (self.dotall || !is_lt(s[pos])) {
                            pos += 1;
                            pc += 1;
                        } else {
                            continue 'outer;
                        }
                    }
                    Inst::Class(neg, items) => {
                        if pos < s.len() && (items.iter().any(|it| self.item_match(it, s[pos])) != *neg) {
                            pos += 1;
                            pc += 1;
                        } else {
                            continue 'outer;
                        }
                    }
                    Inst::Start => {
                        if pos == 0 || (self.multiline && is_lt(s[pos - 1])) {
                            pc += 1;
                        } else {
                            continue 'outer;
                        }
                    }
                    Inst::End => {
                        if pos == s.len() || (self.multiline && is_lt(s[pos])) {
                            pc += 1;
                        } else {
                            continue 'outer;
                        }
                    }
                    Inst::WordB(want) => {
                        let a = pos > 0 && is_word(s[pos - 1]);
                        let b = pos < s.len() && is_word(s[pos]);
                        if (a != b) == *want {
                            pc += 1;
                        } else {
                            continue 'outer;
                        }
                    }
                    Inst::Save(i) => {
                        stack.push(Bt::Cap(*i, caps[*i]));
                        caps[*i] = Some(pos);
                        pc += 1;
                    }
                    Inst::Split(a, b) => {
                        stack.push(Bt::Branch(*b, pos));
                        pc = *a;
                    }
                    Inst::Jmp(a) => pc = *a,
                    Inst::Back(k) => {
                        let (a, b) = (caps.get(2 * k).copied().flatten(), caps.get(2 * k + 1).copied().flatten());
                        match (a, b) {
                            (Some(a), Some(b)) if b >= a => {
                                let len = b - a;
                                if pos + len <= s.len() && (0..len).all(|j| s[a + j] == s[pos + j] || (self.icase && self.canon(s[a + j]) == self.canon(s[pos + j]))) {
                                    pos += len;
                                    pc += 1;
                                } else {
                                    continue 'outer;
                                }
                            }
                            _ => pc += 1,
                        }
                    }
                    Inst::Look(_ahead, neg, sub) => {
                        let mut c2 = caps.clone();
                        let mut r2 = regs.to_vec();
                        let m = self.run(sub, s, pos, &mut c2, &mut r2);
                        if m.is_some() != *neg {
                            if m.is_some() {
                                for (i, v) in c2.iter().enumerate() {
                                    if caps[i] != *v {
                                        stack.push(Bt::Cap(i, caps[i]));
                                        caps[i] = *v;
                                    }
                                }
                            }
                            pc += 1;
                        } else {
                            continue 'outer;
                        }
                    }
                    Inst::SetReg(r, v) => {
                        stack.push(Bt::Reg(*r, regs[*r]));
                        regs[*r] = *v;
                        pc += 1;
                    }
                    Inst::Inc(r) => {
                        stack.push(Bt::Reg(*r, regs[*r]));
                        regs[*r] += 1;
                        pc += 1;
                    }
                    Inst::RepCheck(r, min, max, greedy, exit) => {
                        let cnt = regs[*r];
                        if cnt < *min {
                            pc += 1;
                        } else if max.is_some_and(|m| cnt >= m) {
                            pc = *exit;
                        } else if *greedy {
                            stack.push(Bt::Branch(*exit, pos));
                            pc += 1;
                        } else {
                            stack.push(Bt::Branch(pc + 1, pos));
                            pc = *exit;
                        }
                    }
                    Inst::EmptyStart(r) => {
                        stack.push(Bt::Reg(*r, regs[*r]));
                        regs[*r] = pos;
                        pc += 1;
                    }
                    Inst::EmptyEnd(r) => {
                        if regs[*r] == pos {
                            continue 'outer;
                        }
                        pc += 1;
                    }
                }
            }
        }
        None
    }
    /// find the first match starting at index >= from (or exactly at from when sticky). Returns capture positions (2 per group, group 0 first).
    pub fn exec(&self, s: &[u16], from: usize, sticky: bool) -> Option<Caps> {
        let mut st = from;
        while st <= s.len() {
            let mut caps: Caps = vec![None; 2 * (self.ncap + 1)];
            let mut regs = vec![0usize; self.nreg];
            if let Some(end) = self.run(&self.insts, s, st, &mut caps, &mut regs) {
                caps[0] = Some(st);
                caps[1] = Some(end);
                return Some(caps);
            }
            if sticky {
                return None;
            }
            st += 1;
        }
        None
    }
}
