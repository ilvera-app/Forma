use std::io::BufRead;
fn main(){ let s=std::io::stdin(); for l in s.lock().lines(){ let l=l.unwrap(); let p:Vec<&str>=l.split(' ').collect(); let x=f64::from_bits(u64::from_str_radix(p[0],16).unwrap()); let y=f64::from_bits(u64::from_str_radix(p[1],16).unwrap()); println!("{:016x}", x.powf(y).to_bits()); } }
