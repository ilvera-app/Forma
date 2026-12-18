# PR3 findings (facts found while working; each with its evidence file)

1. Math.pow in node 24 (V8 13.6) on this PC differs from Rust powf in rare last-bit cases, and from the fdlibm pow in
   pv4/ref/ieee754_136.cc (g++ build) often. pr3/tools/pow: cmp.mjs 300,625 inputs: node vs fdlibm 21,971 differ, node vs Rust powf 252;
   cr.py 40,000 random: 0 differ; near.txt (4,000 inputs around the color-diff case): node vs Rust 3 differ.
   Example (color-diff rgbToXyz, G=41): x=0x3fca2e330d70ede6, y=2.4: node 0x3f96b4c0380d2def, Rust powf 0x...dee. mpmath (300 bits):
   Rust's value is the closer one, so node is NOT correctly rounded here either. Likely cause: node.exe has its own statically linked
   C runtime pow (different version from the system ucrtbase.dll that Rust calls) - proposal, not proven.
   Effect: rgbToXyz is REFUTED on a real input (last bit), and rgbaToLab / ciede2000 depend on it. No pure-Rust fix is known that
   reproduces node's pow bit for bit; these 3 cannot reach PROVEN honestly unless node's exact pow is reproduced.
