# Night1/b wild ideas: self-growth. ALL ARE PROPOSALS (not the owner's design).

## 1. Near-law hunger: the machine invents its own bug tasks
How: run the code on many inputs. Notice rules that are ALMOST always true ("upper case or lower case gives the
same answer, except 4 times"). Each exception is a task the machine gave itself. Solve it, check by running.
Why it might be impossible: an exception is often meant to be there. Nothing free says which side is right
(the judge judges a change against a wish, it does not make the wish true).
Exists? Mostly yes: "bugs as deviant behaviour" (Engler 2001), DIDUCE 2002, mining metamorphic relations.
Using it as self-play task maker on real JS bug pairs: I did not find it.

## 2. Wound language: write changes as behaviour, not as code
How: a change = "WHEN the input looks like this, THEN the answer becomes that (built from behaviour that already
exists)". The machine grows new words for WHEN and THEN from what it sees. Code is printed last.
Why impossible: real changes may not be tidy in input space; new behaviour may need new computation.
Exists? Parts: adding a guard/precondition (Nopol, SemFix, Angelix), runtime enforcement that rewrites outputs.

## 3. Program embryology: grow a repo again from nothing
How: delete all code that test 1 does not need, then add tests one by one. Each step ("make the next test pass
without breaking the old") is a free task with a known answer. Any repo becomes thousands of ordered lessons.
Why impossible: shrunk programs are weird, not how people write; the steps may be too big; tests are few.
Exists? Program reduction and test-driven synthesis exist; this combination as a curriculum: not found.

## 4. Concept stock market
How: tiny agents each own one small concept. They bid for a task; the judge pays only for passing; payment flows
back to whoever set the stage. Poor concepts die, rich ones breed variants.
Why impossible: credit spreads thin; random first agents never earn; history says it stalls on hard tasks.
Exists? Yes: Baum's Hayek machine (1999-2000); a recent LLM-agent version too.

## 5. Value echo: the right answer is already inside the wrong run
How: many bugs may be wiring errors. While the failing test runs, the wanted value is computed somewhere and not
used. The change language is "rewire": connect an existing value to the output.
Why impossible: many fixes need a value nobody computed.
Exists? Close: value replacement fault localisation, angelic debugging.

## 6. Quarrelling rebuilds
How: from recorded calls, the machine builds several different rebuilds of one function. Where they disagree on a
new input is a question; running the original answers it free. Rebuilds that lose breed less.
Why impossible: this only re-learns what the code already does; it cannot find that the code is wrong.
Exists? Yes mostly: differential testing, active learning of programs.

## 7. Pain map (world model of poking)
How: poke every point of a running program (flip, drop, swap) and learn what each poke does to every test. Plan a
fix as a set of pokes, then write code that makes the same effect.
Why impossible: pokes are far weaker than real new code; cost grows fast.
Exists? Largely: mutation-based fault localisation, predictive mutation testing, predicate switching.

## 8. Two-faced self-play (breaker and fixer on real repos)
Exists already, with LLMs: Self-Play SWE-RL (2025), Anchored Self-Play (2026; warns self-made bugs drift from real ones).
Not new. Listed so nobody calls it new.
