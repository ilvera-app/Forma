# The owner's vision chat (saved word for word, 2026-11-22)

Pasted by the owner into Claude Code on 2026-11-22 (late evening) with the words:
"its late now so i cant really explain but yeah just take the chat from me: this is the chat, so save anything you need from this to the files so we dont forget it".
His own words just before the paste: "lets togheter define the full architecture because im kind of sad how little progress we made, i wish to have the full architecture going. Essentially i was thinking about how we could make diffision but with code. so essentially we would have alot of blurry layers, like zoom where we have the full project in working context always but its blurry, then we can zoom in on specific parts, this would make it so we are 100% consistent where llm's cant. we make it faster since diffiusion we can basicly do so much faster".

The toy-world tests mentioned below are the scripts in `toyworld/` (toy.ts = test 1, zoom.ts = test 2, blur.ts / blur2.ts = "is the blur needed", contract.ts = split the intent, gen.ts + learn.py = can a model learn buildable splits, engine.ts, intent.ts = later steps not covered in this chat).
The distilled version is VISION.md. This file is the raw source; it is not edited.

---

What i want us to figure out togheter if we can do this only for code. I dont know for one language or for multiple langauges.

maybe even a compiler in the llm itself.

But i want to do ncm for programming, for example image we could generate code this quickly, code is in a sense much easier than langauge ofcourse, so why are we ussing language to solve code? and even worse, by token! i feel like using something like that ncm to parallel parts of code into ideas and functional reasoning would be better no??

or am i wrong and is this much worse and will not work?

You’re right. A box with a text label is still text. Let’s drop the boxes.

Image AI doesn’t start from pixels either. It works in a “latent”, which is just a list of numbers that holds the gist of the picture. Blurry means few details are filled in. Sharp means all of them are. No one reads that list. The model just knows it.

So our starting point is the same: a list of numbers that holds what a program does. The first levels carry the gist (“this repo is a validation library”). Later levels add the details, down to the finest.

The next question is how those numbers learn to carry meaning and not text. My idea is to train them on behavior:

Take lots of programs in different languages.
Run them and see what they do.
Two programs that do the same thing must end up with the same numbers, even if the code looks totally different.

That way the numbers are shaped by what code does, never by how it’s written. Text is never inside them.

Then the AI works only on those numbers, blurry to sharp. Writing out a language is a fixed last step.

This is a guess too. The hard part is still exactness. Numbers are fuzzy by nature, and we need them to be exact.

Does “the numbers are shaped by what the code does” match what you mean?

So here is the properties i want this to have. AN efficient way to have all context of a project in it, our model will NEVER have to read something to check, or read something to edit, or never be able to break something, its really fast, diffisuion, and just can't produce bugs, essentially the perfect ai for development. The question is can we use numbers for this?

Partly. Numbers are good for some of what you want, and not for others.

Numbers can do this:

Hold the whole project’s context in one compact place, so the AI never reads files.
Be generated blurry to sharp, all at once. That’s the speed.
Carry intent, like “make this faster but keep the behavior”.

Numbers can’t do this alone:

No bugs. Numbers are fuzzy, and a fuzzy guess can be slightly wrong. Image AI can live with a slightly wrong pixel. Code can’t.
Never needing to check. If the numbers drift even a little from the real project, the AI is working from a wrong picture.

So I think the answer is a mix inside one thing:

Coarse levels are numbers. They hold intent and gist, where fuzzy is fine.
Fine levels are exact. The last choices are picked from a fixed list of allowed moves, like chess. The numbers decide which move, but they can only choose a legal one.

That is how NCM works too. It uses fixed codes, not loose numbers.

The risk is that the project’s state could drift away from reality as edits pile up. Keeping it exact is a real research problem.

Do you want to go deeper on the numbers or on the exact part?

and i like what you say, that two programs t hat do the same thing must end up with the same numbers. but our ai in some sense also need to be smart, if in a sense before a code edit something is poorly code and it has a bug, solving the bug while keeping the functional thing should not in a sense change how that peace of code is perceived, on the other side introducing a bug should be seen as a difference i guess, but our model should not be able to produce bugs in general...

You’ve found something important. My idea was too simple.

If numbers come only from what code does, then a bug is part of what it does. Fixing the bug would change the numbers, and you don’t want that.

So we need two things, not one:

Intent: what the code is meant to do.
Actual: what it really does.

The numbers should hold intent. Then:

Buggy code and fixed code have the same intent numbers. Fixing the bug doesn’t change how the piece is perceived.
A bug is simply a gap between intent and actual. The AI can see that gap directly.
Introducing a bug opens a gap. The AI can’t make a move that does that. Its only moves keep actual equal to intent, or close a gap.

That also gives the “can’t produce bugs” rule a clear meaning: no move may leave a gap.

The open question is where the intent comes from.

Translating a repo: the intent is the old code’s behavior, so it’s exact.
Fixing a bug or building something new: the intent comes from your text, the thing you said the AI should understand well.

Does “intent, actual, and no gap” feel right to you?

okay so this is really simple way, intent and actual is in some way a small part of the foundation. its true that writing something in a different language, different order of rules, different way to write it or whatever, aslong as it doesnt change the functional aspect should be sondiered intent. But the thing is our ai should standard be able to have intillegence, and really smart intelligense, even if intent stay the same performance, scalability, bugs, architecture and more are so much more things. there is so much to it

Yes. Intent is only the floor. The same intent can be built well or badly: fast or slow, clean or messy, a good architecture or a tangled one.

So I’d split it into three parts:

Intent: what it must do. This is fixed, and the AI can’t change it.
Legal: the AI can only make moves that keep the intent and leave no gap.
Quality: speed, scalability, architecture, simplicity. This is where the intelligence lives.

Many different programs do the same thing. The AI’s smartness is choosing the best one of them. It’s like an image: the content is fixed (“a cat on a sofa”), but a great picture and a bad picture can show the same cat.

This fits your zoom idea well:

Zoomed out is the architecture. How the project is split into parts is the biggest quality choice, so it gets decided first.
Zoomed in is the local details, like how one loop is written.

So the model learns “taste” in a good order, big decisions first and small ones later.

The AI learns taste from examples of the same intent done well and done badly. Speed and memory can be measured by running the code. Architecture is harder to measure.

Should we go deeper on quality, or on how the AI learns it?

Yes so our AI

Writes the best practises
Writes scaleable
Writes without bugs
Writes architectural sound
Writes simple
Writes quality
Writes fast
Knows the intire context all the time.
And more.

Essentially flawless

That’s a good target. Your list falls into three groups, and they work differently.

1. Guaranteed by design. The AI can’t make a move that breaks these.

No bugs, no invalid code, no endless loops, no races.

2. Always there.

It knows the entire project all the time, because the project lives in the numbers.

3. Learned taste. This is the smart part.

Best practices, scalable, sound architecture, simple, fast, high quality.

Group 1 can be exact. Group 3 can’t be perfect in the same way, for two reasons:

Taste conflicts with itself. The fastest version is often not the simplest. The AI has to know which one you care about, so it needs your priorities as part of its input.
“No bugs” only means matching the intent. If the intent is wrong, the code is faithfully wrong.

So “flawless” is real for group 1 and “the best we can learn” for group 3. That is still far beyond today’s AI, which gets neither.

My suggestion is to build group 1 and 2 first. They are the foundation, and they’re what makes this a new kind of AI instead of a better LLM. Group 3 comes after.

Do you agree with that order?

There is one tradeoff i do not care about with this, since we have speed, quality, i do not care about how simple or small the code itself is, we care about the output. for all i care our model writes 20M lines lean proof lmfao. if its fast and qualityful and we know it works intent, that is so big. i dont want simple, but the code must be so that as little breaks with edits, best practises always, conssitenty, and allt hose other things i said.

Like llm's are too probalistic, and ui struggles to generate because of that, ai i ntroduces bugs because text can never understant everything etc

That removes a conflict, so the goal is cleaner now. Size and simplicity are free. What matters is that it runs fast, follows best practices, stays consistent, and breaks as little as possible when edited.

Size really is free here. The cost is the number of zoom levels, not the number of lines, so 20M lines is about as fast as 20k.

Your diagnosis of LLMs is the key idea. An LLM picks the next word by probability, so a wrong word is always possible. And text can’t hold the whole project, so it guesses about what it can’t see.

Ours flips that:

Probability only chooses among legal moves. Randomness can affect taste, but it can never affect correctness.
The whole project is always in the numbers, so nothing is guessed.

“Breaks as little as possible when edited” is a quality goal we can build in. Parts of the project should be kept separate, so an edit in one place can’t reach into another. The AI can see those connections directly, because it holds the whole project at once.

Now we need to figure out what a “legal move” is. We could take the smallest example, one tiny function, and work out what moves are allowed on it.

Do you want to try that?

ok give me the intire property list of our model

Here is everything you’ve said, in plain words.

What it is

It takes text as input, meaning your words about what you want.
It never outputs text. It only makes edits to the project.
It works blurry to sharp, like image AI. Zoom out first, then zoom in, in everything.
The project lives as a list of numbers that holds its intent, ideas and state.
It is not an LLM. The programming language is only a fixed last step.

What it knows
6. It always knows the entire project and never has to read files.
7. Code that does the same thing gets the same numbers, in any language or style.
8. The numbers hold the intent, so a bug is a visible gap between intent and what the code really does.

What it can’t do (built in, not checked from outside)
9. It can’t write invalid syntax.
10. It can’t write anything that fails at runtime, including endless loops.
11. It can’t write race conditions, and parallelism is never limited.
12. It can’t introduce a bug. Every move keeps the intent and leaves no gap.
13. Probability only chooses among legal moves, so it can affect taste but never correctness.

What it aims for (taste)
14. Best practices, always.
15. Consistency across the whole project.
16. Scalable and architecturally sound. Big structure decisions come first, at the zoomed-out levels.
17. Fast code, and high quality overall.
18. Edits break as little as possible, because parts are kept separate.
19. Code size and simplicity don’t matter, only the output.
20. Your priorities are part of its input.

Speed and proof
21. It generates all of a level at once, so the cost is the zoom levels, not the lines. The goal is 10,000x faster than an LLM.
22. The benchmark is to rewrite a whole repo into another language, with the same behavior and done the best way the AI knows.

Not solved yet

How the numbers stay exact and don’t drift.
What “same behavior” means precisely.
How the AI learns taste.
Whether 10,000x is real.

Is anything missing or wrong?

What is the next thing we have to do, we have properties, are there more properties we should have? other ideas behind the AI?

Yes, a few more properties follow from what you want. These are suggestions, so tell me which fit.

Possible extra properties

Deterministic. The same request gives the same result. You said this at the start.
It asks when the intent is unclear, instead of guessing. You said it should never guess.
Small edits are cheap. Changing one thing doesn’t redo the whole project.
It sees what an edit will touch before making it, because it holds the whole project.
Every edit can be undone.
It can’t write security holes. That is just another illegal move.
It can explain its edits to you in words. The AI doesn’t think in text, but you still need to understand what changed.
The outside world is part of the intent. Networks fail, files are missing, users type nonsense. “No bugs” has to include that.

The ideas holding it together

The numbers hold intent, not text.
Zoom levels, so architecture comes first.
Only legal moves, so nothing can break.
Probability only picks taste inside the legal set.

The next step
I think we pick the biggest risk and test only that. The biggest risk is whether the numbers can be exact. That means the same intent gives the same numbers, and every move stays legal.

The way research does this is a toy world. We make a tiny world with only a few actions, like add, multiply, “if” and “for each item”, and check whether the idea holds there. If it holds, we make the world bigger.

Do you want to start with a toy world?

Yes it should be deterministic so no chance, and when its unclear we need a way to resolve this. But asking may not be the best. but i need to ask is making this deterministic possible? Im thinking about it like this: if our language is not determinsitic, how can we ensure the output if functionality like we want? how can we ensure our input even if its bad input, knows what to task until it has the right functional output? without bugs? in some sense determinsitic is not true, but it should be determinsitic in a functional output, not in how it achieves that output

Every edit can be undone is part of a framework, but not of the ai itself. And yes security holes is another property.

And yes it can explain its edit to you in words and tell you its reasoning to you in words. But the reasoning and execution is not words. The taste of this should not be like normal llm's.

And yes the outside world is part of the intent and how something works. It includes all that.

basicly in a sense also a world model i guess

Yes, and your way of putting it is the right one: certain in what it does, free in how it gets there.

Think of chess. Many different moves can all be legal, and which one gets picked can vary. But no run ever makes an illegal move. Ours is the same. Two runs might write two different programs, but both do exactly what the intent says. So the function is deterministic and the path isn’t.

Bad or unclear input is where it gets interesting. Your words become intent first, and that step can be unclear. After that, turning intent into code is where the guarantee lives. For unclear input, asking isn’t the only way. The AI can:

Check whether every possible reading ends up with the same behavior. If so, there’s nothing to resolve.
Build something that works for all the readings.
Pick the most likely reading and make that choice visible to you.

Asking is only the last resort.

“Until it has the right output” is where the world model comes in, and I think you’re right to say it. The AI needs a model of how the code and the outside world behave, so it can test a change inside its own head. That is your “checking inside the AI”. No outside compiler is needed.

The world model has to be exact, or the AI is checking against a wrong picture. That is the drift risk again.

I’ll drop “undo” from the AI’s list, since that belongs to the framework, and add no security holes. Explaining in words stays, with the reasoning itself not being words.

Ready to start the toy world?

yes ready to start the toy world and test whether the numbers can be exact and the wolrd model and all

Here is the first piece, the toy world itself.

The world is tiny.

A program takes two whole numbers, each from 0 to 15.
It can add, multiply, compare, and do “if this, then that”.
No loops yet.

The numbers are what the program outputs for every input. With 16 × 16 inputs, that’s a list of 256 results.

Two programs that do the same thing give the exact same list, however differently they’re written.
It’s exact, with nothing fuzzy.

Zoom is how many inputs we look at.

Blurry is a few rough groups of inputs, like “both small” or “both big”.
Each zoom step splits the groups finer.
Sharp is all 256.

This is only a toy. Real programs have endless inputs and memory, so the list can’t work as the real answer. But the toy lets us test the main questions with no fuzziness getting in the way:

Does the same behavior give the same numbers?
Does blurry to sharp work?
Can the AI be stopped from making a move that breaks the behavior?

Does this feel like a good start?

yes this feels like a good start, i like how we go one small step at a time, something i did wrong with other projects, is how things are verified, i see an architecture and i say yes implement it. But nothing is verified towards it. So i like how youre approaching it now, continue

Test 1 passes. It’s checked, not just assumed.

Same behavior gives the same numbers. My hand-written programs that do the same thing all gave exactly the same 256 numbers. Programs that do different things gave different numbers.
A bug shows up as a gap. The “bigger of two numbers” version that forgets the case where both are equal differs in 15 of 256 cells, and all of them are cells where x equals y.
Many programs, few behaviors. I made 200,000 random programs and they came down to only 58,090 different behaviors. One example is a 70-part tangle that does exactly what (y * 3) + x does. The numbers don’t care how it’s written, which is what we wanted.
I checked it a second way. A separate method (turning each program into JavaScript and running it) agreed on all 200,000 programs, and regrouping a sample with it matched too.

This was the easy test. In the toy world the 256 numbers are the definition of behavior, so they’re exact by construction. It shows the toy world is sound, not that the real thing works. The hard tests come next.

The next small step is the zoom. We’d check whether a blurry version of the 256 numbers (a few rough groups of inputs) can be made sharper step by step, and whether each step keeps whatever was already decided.

Ready for the zoom test?

yes continue

My mistake: E is only a type, so it needs a type-only import.

Test 2 passes, checked on all 58,090 behaviors and by two separate ways of building the pictures.

The blurry picture is always true. No real output ever falls outside its group’s range.
Zooming only narrows. A sharper picture never contradicts the blurrier one before it.
The sharpest level is exact. It matches the full 256 numbers every time.
A bug shows up early. I guessed it would hide until the sharpest level, and I was wrong. The buggy “bigger of” version already differs at zoom level 1, because its lowest value in the upper-right quarter drops to 0.

There is one thing to flag. From level 1 on, the picture already tells almost every behavior apart. Random programs are strange, so I wouldn’t read much into that, but it does mean this kind of blur doesn’t give a “gist” of what a program is for. It only narrows down where the outputs fall.

The test also showed a problem for the next one. Only 58,090 of all the possible 256-number lists are behaviors a real program can have. If the AI zooms in step by step on numbers alone, it could land on a sharp picture that no program can produce, which would be an impossible behavior. We need to make sure it can only land on real ones.

That is the legal moves question. Do you want to test that next?

we need to figure out why the blur is nessesairy, if everything is already done in pass one, then im afraid it wont work. Both for understanding project and to write new code we need to take into account the speed aspect and correctness aspect. I want you to not have any worries about something is working so i need you to test more on this topic before we go to the legal moves

Good call. If one level already holds almost everything, the zoom is pointless. Before moving on, I’ll test it properly.

First I need to know what blur is for. I think it only earns its place if two things are true:

Each zoom level adds a fair share of new information, instead of everything arriving in level 1.
The new pieces within one level are nearly independent of each other given the blurrier levels, so they can be filled in at the same time without clashing.

I’ll test both on every small program, not a random sample. I’ll also compare three kinds of blur, because the range blur I used may simply be a bad one.

Your worry was right for zooming on the outputs, and the test also showed where the zoom does work.

Zooming on the outputs fails. I tried three different kinds of blur on every program up to 7, 8 and 9 parts (4,190 up to 53,992 behaviors), and the result was the same each time:

About 85–90% of the information arrives in the first two levels. The later levels add almost nothing.
Pieces inside one level depend heavily on each other. If you fill them in at the same time without looking at each other, you almost always get an impossible picture. In one case that cost 24 wasted bits against only 2 real bits of choice.

Why it fails. A program is tiny, but its table of outputs is 256 numbers, and they are very redundant. The information is in the program’s decisions, not in its outputs. Zooming on the outputs is like zooming on a photo of a very simple drawing.

Zooming on the decisions works. I cut the program’s structure at different depths. For programs of 16 parts the information splits roughly like this across levels: 6%, 14%, 39%, 33%, 5%, 2%. It’s spread over several levels, and depth stays small as programs grow. Pieces in the same level are also independent as syntax, since any way of filling them in is a valid program.

This is what you meant by architecture first. The big decisions come first and the details later.

What this means for the design

The AI generates decisions, blurry to sharp, and not outputs.
The behavior numbers are the target: what those decisions must add up to.

What isn’t solved: the dependence moved, it didn’t vanish. Pieces are independent as syntax, but they are still tied together by meaning, because all of them together must do what the intent says. That tie is the real hard part. It’s where the world model and the legal moves come in.

This is only a toy with small programs, so it shows the direction but not that the real thing works.

Does this fit your picture, with decisions blurry to sharp and behavior as the target?

yeah that is code, almost eveyrthing depends on eachother in some way on some depth. So i think we need to find a different idea in how this algorithm should work. We need to solve this, and indeed its meaning, because togheter must do what intent says. We need to figure out this. It does fit my picture if in the end we create some sort of idea and way it works by fast standards and one cohesive generation with intend and quality upfront

That’s the right pressure to apply. Before I propose anything, I’ll check what’s already known about it, so we don’t reinvent something or build on a weak idea.

That search found something important. The idea I’m about to propose already exists in classical program synthesis, so I’ll build the toy test around what’s known.

Here’s a different idea, and the first test of it.

The idea: split the intent, not the code.

The whole intent, as numbers, is split into smaller intents, also numbers. The rule is that if each part does its own small intent, together they do the whole thing.
Pieces depend on each other, but that coupling is decided once, at the split, as one joint decision. After that, every part only needs to meet its own small intent. No part looks at its siblings, which is why building them in parallel is safe.
Each part splits again until it’s one basic action. Zoom is how finely the intent has been split: blurry at the top, sharp at the bottom.
Text never appears. What gets passed down is meaning.

Test results (all programs up to 8 and 9 parts, checked by two separate methods)

Exact. I built 3,000 intents this way and every one did exactly what the intent said, with no checking afterwards.
Without the contracts it fails. Pieces chosen independently with no contract hit the intent only 2 to 5 times in 900,000 tries.
Quality is a choice. The same intent can be split in different ways. Choosing the shallowest split cut the number of steps one after another from 3.6 to 2.9, and it used fewer parts.

This isn’t a new framework. The search found that classical program synthesis already does this:

Microsoft’s PROSE passes the wanted result down to the parts using what it calls witness functions.
Neural-Guided Deductive Search adds a neural model that guides the splits, while the logic keeps everything correct.
Synquid does the same with types.

Those systems search with backtracking, and ours should generate level by level in parallel. That is our bet, and I haven’t shown it works.

The hard part showed up in the third test. A split that composes correctly is not necessarily a split whose parts can be built. I took real behaviors and changed one of their 256 numbers, and 99.995% of the time nothing could build the result. Valid splits are everywhere, but buildable ones are a very thin set. In my test I picked from splits found by exhaustive search, which a real model can’t do. Learning which splits are buildable is the real job of the AI.

Do you want to test next whether something can learn to pick buildable splits?

yes syntax comes last, syntax in a sense is only a translation of intent that needs to solve it in a way the compiler satisfies without bugs.

I like how you split it. Im just careful with this, i want when you found something revealing that you are excited so i know its serious. but what im reading sounds good. but the quality im careful about, the quality of this architecture i mean not output, this part needs to be done perfect.

Yes do the next test, im spectulative though

[2026-11-23 evening] Owner's words (verbatim): "we need to get big programs to get 100% build like if we do a migration it needs to do long running tasks extremely well and precise... we may need architecture changes for that. what i was thinking also during the day is that our model should have formal verification inside things, in the top blurry part this is where proofs exist, and they get sharper all the way, it defines full things so explicitely, we litterly reason in different layers of proof that just on the end translate to syntax. we take in everyhting in all and just really conssitent. And yes the idea you say makes sense, there is no top level thing, there is a review proces of a rough sketch, that gets its reviews, reviews and more details every time. and yes thats what we need to do research on for ourself, if we can reach a standard where bigger programs dont loose accuracy it would be insane."

[2026-11-23 evening, 2] "i think that reasoning and diffusion layers not only proof ofcourse, but a large portion about it needs to be proof to be accurate but also different things of difussions that make it fast, make it perfect; and yes try the proposal. Test architectures figure out how we can do this. figure out how to do the research and testing"

[2026-11-23 late evening] Owner: "but the question is again are we making a language parser or an AI..."

[2026-11-23 late evening, owner, verbatim] "yeah the thing is we need the language to be able to understand proofs like this shouldnt be able to that, and it should do this but the way it works right now is so far drifted i feel like, i like the progress, but i feel like from this point i wont be able to make an ai model... i dont even recognise where we are right now. i feel this approach is also why its slow. and youre still saying about the languages own basic building blocks the whole point about this fucking ai is to not think in programming language, but in proof, concepts, and programming in general to be intelligent in there..."

[2026-11-24 ~00:00, owner, verbatim] "i will go sleep again, please make progress towards making a model that has such indepth knowledge and intelligense, not towards a text generator like we did before, using the zoom and refine we discussed. you got it"

[2026-11-24 morning, owner, verbatim] (answering "may I download the 5 public repos read-only?") "yes now is the question from this, how do we get from this towards having the full learned model where it has intelligsense in layers first blurry overall, then very specific over very large tasks, understanding everything, in proofs, concepts whatever, and only syntax last. try to do as much model work during my day. i will be going away to work so i will come back in 8 hours plenty of work to do"

[2026-11-24 morning, owner] "yes you have permission to do all things that are not dangerous that helps to build it no need to wait on me"

[2026-11-24 evening] Owner asked if a single real output language (Rust or easier) is better than the "toy" concept language; answer: the concept layer stays (syntax last), its building blocks come from the real runtime (R7); ONE test output language = PYTHON for now (printer + checks exist, no installs); Rust later as a second printer. Owner: "ok".

[2026-11-24 evening, owner] "actually i dont want python, i dont like python it doesnt have types or enforceability, why would you use python? if u have reasons then its fine" -> my reasons were only convenience; switched the test output language to RUST (strict types, compiler-enforced).

[2026-11-24 evening, owner, verbatim] "but i still dont understand why we have a rust printer, later we wont have to write a printer for each language right? it still feels like its not an ai right? or is this something we have to have for enforceability? it just feels like this way we will always be limited with this, like a bottleneck instead of intelligense"

[2026-11-24 evening, owner, verbatim] "yeah syntax last but we cant make it a bottlemark, we have to know how to translate concepts into best practises, save, verified code. So that means no racing conditions, everyhting is safe and not written in a bad or non readable way, but its not file focused, its architecture focused, everything in the architecture works with eachother and file structure is a big part of it aswell, naming, and everything around it."

[2026-11-24 evening, owner, verbatim] "is there a way to do it fast by for example doing learned concepts, or do we strictly have to do it like this? Its just i think its kind of hilarious we are letting it learn slice and trim its so small and specific, i feel like in general those are things it should know. And the middle layers of the blur arent going to be the equivelent of this. You know only the layer before it i guess will be literal similary concept wise, but other layers are more like general reasoning, proof reasoning, usecases, rules, architecture, folder structure, whatever. just saying there is so much more to it i dont know how we are doing with this but nontheless im happy with the progress"

[2026-11-24 evening, owner, verbatim] "No, the layers in between should be dynamic not like for different parts of reasoning. im just saying this is on general what needs to happen from really big to really small, but have different level about all those topics i just said"

[2026-11-24 night, owner, verbatim] "our model should be top tier at math, at formal verification, and at coding ofcourse, but also specialists in architecture, networks, optimisations and all other fields we need. Just saying, we need to really get alot of knowledge from that"

[2026-11-24 night, owner, verbatim] "yes we basicly get the formal knowledge instead of the syntax first, we try to understand every single t hing in layers instead of just a fact. Not on text, but on layers."

[2026-11-24 night, owner, verbatim] "no not like that, i mean a fact. is reasoned at at differnet layers. its facts and proofs, and it doesnt state a field, thats dumb, we are not gonna devide our model! it needs like fuzzy information reasoning not like subdevide like a three, the reasoning isnt connected, its just what we can take of the information we provided at different levels"

[2026-11-24 night, owner, verbatim] "i want testing to move to something or an architecture we are sure when we get a gpu that we can actually scale fast and not have to test and actually have the first working version."

[2026-11-25 night, owner, verbatim] "the meta-style self-training, what if we first let it train a bit on all those differnet properties, and then self-train, make it so the architecture behind it is different and try again and figure if that works"

[2026-11-25 night, owner, verbatim] "alright i will leave it on tonight, please do little more changes. then lets do a full night training. We will gather data from more sources than just the math, work on the layers, the reasoning progress, and the final long training on a bigger model."

[2026-11-25 night, owner, verbatim] "every concept we decode at more than 3 blur levels, and we extract more information from them that are sometimes not litterly stated there. So we can get more data out of everything where other times it would just be random"

[2026-11-25 morning, owner, verbatim] "i donet want multiple smaller agents, it just cant forget things, we need to do research towards that, and how we can train it better. and yes solve more real code. and then the first full test."

[2026-11-25 morning, owner, verbatim] "we also should focus the 186-166 things it never knew in the first place, making the knowledge wide. we need to make sure it doesnt guess wrongly by using smart techniques and good data and all the layering should make we have clearer reasoning, and depth to things so we should be able to be wya more clear. Also watch for surprise and attention. surprise is important because it sees how surprise it is by the answer. so we can figure out by that its intelligense.. just saying tips"

[2026-11-25 morning, owner, verbatim] "and the forgetting is because answers lay to close to eachother meaning the algorithm is not good. in other models when answers lay togheter or even in the same neural its because they share a property but are largly different, we cant be confused about what is right, so we need to push the similar answers to very different paths."

[2026-11-25, owner, verbatim] "the problem is that it doesnt seem to learn things that werent learned in the first part, we arent gaining intelligense, why is that, we should be nearing 186/186 by now"

[2026-11-25, owner, verbatim] "yes we need to learn pieces it doesnt understand yet, learn it, it should learn to express and verify. it should learn from its failures. it should look at examples."

[2026-11-25, owner, verbatim] "ahn i see. then make sure we get close to 186 done. And more so targetting bigger tasks such as migrations"

[2026-11-25, owner, verbatim] "i think i want a breaktrough, we seem to be stuck, lets find that breaktrough, maybe bold but there must be something working"

[2026-11-25, owner, verbatim] "what this tells me is that this ai is really dumb lol but it just can pick literal things haha. big problems. but yeah atleast good we found something in that test." / asked "first work out facts, then build?" -> "yes"

[2026-11-25, owner, verbatim] "why it happens that we keep having almost no gain, its like youre not smart enough to make something that will genuinly be a good research and good gains... its like we are doing something wrong... in my head the things we are doing should work. this is something we need to research why we cant really get big improvements"

[2026-11-25, owner, verbatim] "yeah see then we need to see how to change the core, maybe a whole different intirely based on what we arleady discussed. if the core design is not working then we need to figure out what does work for our usecase. do that find something with way higher ceilings im not excited with what we have now."

[2026-11-25, owner, verbatim] "we just have to be careful so that when we make a program piece by piece that the general architecture is still way above the capabilities of humans and llm's."

[2026-11-25, owner, verbatim] "yes i specially like that all concepts are refined in parallell, from blurry to sharp. until we have something clear. really fast. this goes about different parts of the application the proofs the architecture and more. i will have to go so please figure out how to do reserach with a clear kernel/core that will work"

[2026-11-25, owner] "you still have alot of memory free, so feel free to speed things up and do more work so we can be finished faster"

[2026-11-25, owner, verbatim] "so we are flatlining again? so this new core doesnt do anything either? um what. Is your answer wrong or what? what do you mean by this what do we do from here continue or change things? and yes it should be real migration tests so we know the hard truths if things work or not"

[2026-11-25, owner, verbatim] "yes not saying the learned guide 7 points is nothing, but as of now, no one would use it. since we need eventual near 99.999% accurate things or this wont sell. Im glad the sketch and repair adds, then why didnt it add to the tabvle. and yeah okay build the full core, make sure we have the full numbers then come back to me. so yeah continue with real migration trajects more or more bigger projects to see how it holds up."

[2026-11-25, owner, verbatim] "okay the architecutre sounds good but i feel like it cant reach true intelligense trough that, we need more system and ai knowlege to take that idea to 100% i wonder if embedding language model in this would help? like on the edges instead of on the core? or other things, we need to have something going on, that is truly complicated and smart AI that scores high on general intelligense benchmarks for coding and nmath aswell"

[2026-11-25, owner, verbatim] "i see so youre saying more data will make it smarter? but the language model cant take over or we will again get drifting things, bad architecture, and other things, we need to use its intelligense instead of trying to make it do the work and we just evaluate, we shouldnt juste evaluate and proof, or we turn into alphax. we need to actually have the intelligense not in llm form. you know what i want."

[2026-11-25, owner, verbatim] "okk go research that, inbetween levels at every blur level, basicly a think loop."

[2026-11-25, owner, verbatim] "i would keep the language model teacher for later when we have something free, and when we work with things the teacher is trained on such as math, concepts, and programming. not things it has to llm match by reasoning cuz we know those models dont have great reasoning"

[2026-11-25, owner, verbatim] "Yes lets stop hiding the real problems for weeks... i agree on all 3 mistakes, and all proposals. Go go go"

[2026-11-25, owner, verbatim] "yeah again we goingt rough a translator or compiler. dont fool yourself. its impressive but what can it be used for. im just careful with that so we dont go the the wrong path again. i hope we can get close to something useful tonight"

[2026-11-25, owner] "run more please. We need to make real progress tonight in the last two hours, real breaktroughs, research intense, and really important"

[2026-11-27, owner, verbatim] "this is our competitor, use alot of their things to make our thing stronger, and we then go further on integrating this into ai itself."

[2026-11-27, owner, verbatim] "yes and we go furhter, we dont simply do fuzzing, we also need real formal verification for its output"

[2026-11-27, owner, verbatim] "okay but proven doesnt only mean exact as typescript, it also means proven and free of bugs even if they were in typescript. it should know what things are intended and what not"

[2026-11-27, owner, verbatim] "i dont want our thing to be in a command, its in the ai ofcourse"

[2026-11-27, owner, verbatim] "de verification should be the thing doing the fullest on actual big things not just dummy. en fix de 33 onbekendede"

[2026-11-27, owner, verbatim] "i don't think its good, if we take a llm as a teacher we can never be smarter and better no matter if our verification is better, we need a better system. i think the weight transplant would be better if we have tight control over its knowledge, strip things we do not need. i think this test could be good indeed as a frozen input encoder and the things you say. defenitely since we need it for the input, so we already have to do that, but on the side we also need intelligense in our model itself, so there you need some sort of intelligense transplant in it litterly without qwen as an llm"

[2026-11-27, owner, verbatim] "yes so do two tracks, one the frozen thing for input as a a frozen input encoder so that we can go from input intelligense to our ai this needs different intelligense than the thing itself. then the model itself would be really optimized for that other type of things trough what we call the transplant like i explained. test both"

[2026-11-27, owner, verbatim] "and input intelligense, im not sure what you mean with turn code text into our representation sure you can say thats one part of it. but its also just language thats needed for input, so you can know intent from the user. and yes you can close stale processes always."

[2026-11-27, owner, verbatim] "yes and since the input is different from the intelligense we can optimize the frozen thing for input, human intent and integration with our model, to set up the reasoning. and then the interal model to be all about complex math, reasoning, code, functions and just general knowledge about those. yes test it on a wide amount. lets make it scaleable i dont mind that it takes a bit of time. make sure it integrates with our tech with diffusion layering reasoning and all other things. lets get those results"

[2026-11-27, owner, verbatim] "then thats because you werent a good surgion, we need a new mental model around it a new way of working, a new algorithm to do it, i'm sure there would be a clever engineering research to get the model knowledge in our architecture without comprimising its knowledge or cutting too much. unless the wide surgery youre saying will work. you can continue doing that, but at the same time research other architecture ways to integrate it"

[2026-11-27, owner, verbatim] "alright good job on the proofs! can we get it even better, and the things that are only tested going to proven, and even tigheter and complete proven model, without cheating or lying or false positives?"

[2026-11-27, owner, verbatim] "im so confused, so our model on itself is bad, the knowledge of the llm ai with knowledge is bad. What is causing it to be so bad? why can't we just make it work. it needs to be integrated into our architecture not the llm's archtiecture. also i wonder what came from the research? and yes we need actual tasks instead of real world migrations to figure out if it works, not simple tasks..."

[2026-11-27, owner, verbatim] "Yes now real tasks, real benchmarks real tests. on a different architecutre that doesnt erase its knowledge. figure out things where it works."

[2026-11-27, owner, verbatim] "yes but here is what i'm asking aswell. Because input is an important part. And im afraid we can't get this wrong. part of our architecture means that we will have a user saying what they want. For example they say they want a migration/port from javascript to rust. + the whole project is automaticly linked to it. remember we said it has that thing and knowledge? i want ti embed that in the weights itself so it knows the project exactly, and it weights trough so it can actually be accurate. That's the starting phase. Then for the core reasoning we need a whole accurate too. What do we make so we get alot of reasoning in its core and layers? What architecture here?"

[2026-11-27, owner, verbatim] "And yes i agree that in some sense language can become concepts, we go from intuition, to a formal verified structure and path. Its a path worth investigating. this on top of the intuition layer with the losless project adapter in the weights. then from there we have a good intuition layer as input. then we have layering to make the input concrete. Then we pass it out to the core layer which needs to formal verify everything, figure out the way we are going to do it. and execute ichat"

[2026-11-27, owner, verbatim] "yeah thats why this is only the first step right of input, it already works well, but from here, we refine it more and more, until we have the input complete right? so in my eyes, we improve this part, and then add the other parts and improve those parts, so that all togheter we have a really good score. its a good firs thing. i think we first have to let everything run and finish before deciding"

## 2026-11-28 morning
Owner: "ok no transplant to the core. is there a different kind of transplant we can do like a decision model like laya and fine tune that for the core blurry to sharp? or is that  not worth iht? and to your answer yes if u believe in it"
Decision: YES, the donor's next-word part stays as a sense, used only to score guesses, every guess checked. No transplant into the core.

## 2026-11-28 owner direction (after look-back)
"stop training on toy tasks, lets train on real things. lets go straight to the real bug. Lets learn on a million of bugs, maybe there are bigger data sources, or a way for us to find alot more bugs. or maybe even to reason how bugs work, how they are hidden. ... then raise the number of proven function to 95%+ get the more real tasks ... then figure out if we can also use tla+ and other checkers ... if it works for 46 out of 181 its kind of sad ... we really need an ai part that actually helps and real data to learn from"
Order set: 1 real bugs at scale, 2 PROVEN 95%+, 3 more real tasks, 4 TLA+/other checkers.
