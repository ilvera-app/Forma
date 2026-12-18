# Owner messages, verbatim, in time order

## 2026-11-22T20:16:56.865Z
Set up Runpod for me: fetch and follow this guide https://agents.runpod.io/

## 2026-11-22T20:18:27.943Z
retry here

## 2026-11-22T20:37:00.589Z
ingest the repository and what we have been doing

## 2026-11-22T20:38:53.127Z
yes

## 2026-11-22T20:49:16.511Z
ok

## 2026-11-22T20:58:22.937Z
first do an assessment of what the properties are that i want for this ai, how it works, and what we currently have

## 2026-11-22T21:02:45.897Z
did you not know the diffiusion part about it?

## 2026-11-22T21:08:46.437Z
i dont know lets togheter define the full architecture because im kind ofsad how little progress we made, i wish to have the full architecture going. Essentially i was thinking about how we could make diffision but with code. so essentially we would have alot of blurry layers, like zoom where we have the full project in working context always but its blurry, then we can zoom in on specific parts, this would make it so we are 100% consistent where llm's cant. we make it faster since diffiusion we can basicly do so much faster, its late now so i cant really explain but yeah just take the chat from me: this is the chat, so save anything you need from this to the files so we dont forget it: 

<pasted_content id="69de">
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
</pasted_content id="69de">

## 2026-11-22T21:12:02.133Z
lets define the full architecture now what are the next big gains

## 2026-11-22T21:18:06.641Z
lets start by also figuring out if we are on the right direction, because if we take this idea and it fails later on we will have wasted alot of time, is it a credieable idea? because we do such fast steps, i also feel like when we do the edits we can have multiple iterations where it improves itself. but thats besides the point. yes do the model that picks splits intead of searching in one subagent. while we discuss your number two in this chat. Then do 3 in a subagent. And 4 in a subagent.

## 2026-11-22T21:22:50.325Z
i also want to know if this idea can beat a normal llm at code at both speed, accuracy, intent and direction? or if this idea doesnt have the right components for it. for example beating opus 5.5 at it at one language? or for example at least its own benchmark being translating a repository from one language to another in a really fast time without losing anything. for now i dont need cli, or tool calling or anything. i just need change file based on input. and this we need to do better. Yes do point 2 now here

## 2026-11-22T21:31:11.565Z
is there anything we need to do in the mean time? things we need to decide things or further improve our architecture around the model? the things im kind of really unsure about is language coverage, do we write this per language? cuz languages have different features. how does that work. or is it like llms where they just feed in alot of examples. i just dont want to write examples myself cuz i feel like it wouldnt be enough. do you think it would be good to focus solely on making ai that has the same architecture but focus on going for only language changes and do 100% on that? first? and then go from there? or is this wrong. i mean after some time i want to go to the full thing. and like you said if every piece maps to something its a translator not ai, avoid that at all cost cuz at the end we wont be able to make the ai from it. so the goal is data, not giving instructions like code... and taste and intent and directionally is highest priority

## 2026-11-22T21:38:10.264Z
yes for example if in one language it uses a library we cant copy that library it should instantly custom implements its own replacement for it with or without libraries. also folder structure will be different we dont map anything. so basicly its just as if you write from scratch but nothing is lost, its not a translation at all, its just it knowing every intent, and it translating that into the other thing. so it will look intirely different, maybe even better, bug free, faster, better optimized distributed code in a different language, but it does the intire same thing. that is the goal. only can do that with knowing the full repository at one and being able to plan from a standpoint where you know the intire project as a core instead of a llm reading then writing then reading and in the end have bunch of loose ends.

## 2026-11-22T21:40:54.046Z
yes and i think it can do this really well from the dissusion point of view and a architecture where it isn't text. so yes please figure out the things we need to figure out with subagents

## 2026-11-22T22:00:56.133Z
what do we do in the mean time, architecturally? how far are we architecturally from the complete thing before we can get training data and start training our first sample?

## 2026-11-22T22:05:32.456Z
alright build the core set v1, build the real wish format but i dont nessesairy agree with your format.

## 2026-11-22T22:06:09.075Z
alright build the core set v1, build the real wish format but i dont nessesairy agree with your format. honestly yeah do all of these. do all the things you proposed

## 2026-11-22T22:46:06.998Z
do you think we can train something ovrenight that has value? i will sleep in a bit. Or is it better to keep working on architecture and testing and smaller peaces of the puzzle overnight?

## 2026-11-23T16:58:21.621Z
im back homre from work, continue and what was the progress

## 2026-11-23T17:04:04.192Z
meanwhile that is running are there other things we can run or do research to, what is the current state, and is there more achitecture we need to calaborate on to create more ideas?

## 2026-11-23T17:10:49.872Z
yes we need to get big programs to get 100% build like if we do a migration it needs to do long running tasks extremely well and precise... we may need architecture changes for that. what i was thinking also during the day is that our model should have formal verification inside things, in the top blurry part this is where proofs exist, and they get sharper all the way, it defines full things so explicitely, we litterly reason in different layers of proof that just on th e end translate to syntax. we take in everyhting in all and just really conssitent. And yes the idea you say makes sense, th ere is no top level thing, there is a review proces of a rough sketch, that gets its reviews, reviews and more details every time. and yes thats what we need to do research on for ourself, if we can reach a standard where bigger programs dont loose accuracy it would be insane. for the rest do things that will get value to test and research

## 2026-11-23T17:16:55.870Z
i think that reasoning and diffusion layers not only proof ofcourse, but a large portion about it needs to be proof to be accurate but also different things of difussions that make it fast, make it perfect; and yes try the proposal. Test architectures figure out how we can do this. figure out how to do the research and testing

## 2026-11-23T17:48:21.684Z
we have to test alot of architectures, because if i say one thing and then go another thing sometimes we go from a to b while often it can be a bigger architecture with a combination of different things

## 2026-11-23T18:16:19.208Z
yeah and that is the problem, that we build peacdes for it to use, we cant make all building peaces there are so much things... how are we going to solve this? and if we do learned piece makers, can we still verify it?

## 2026-11-23T18:53:41.504Z
continue

## 2026-11-23T19:03:00.418Z
what the rough top layer should hold is your choice and research whatever makes the most sense for speed and quality i gave plenty of ideas. on the end of these 4 hours i want impressive architecture and impressive results

## 2026-11-23T19:59:44.649Z
good good, how long more, some things are running for so long

## 2026-11-23T20:06:52.264Z
try again

## 2026-11-23T20:08:57.752Z
Agent "propose1: learned piece proposer" finished · 1h 53m 2s

Its numbers match the files. I'll save it, then explain what it means. and the cut1 cut big wishes into small boxes are both done say what the result is

## 2026-11-23T20:10:39.326Z
is it possible for us to work faster? in a way? because im not too happy with how slow progress happens almost sometimes waiting 1.5h for every subagent to get back, just feels like on a night i cant get much progress

## 2026-11-23T20:13:22.833Z
is there any more innovation that you think about

## 2026-11-23T20:17:45.750Z
i like a test of idea 2 and 3

## 2026-11-23T20:45:55.559Z
we need inovation for speed aswell, cuz remember our goal of 10000x normal llm's if we are still unable to be faster at small scale how can we be faster at big scale. But this is onnovation so nothing should break the quality the others are building, we are just figuring out things

## 2026-11-23T20:52:54.988Z
how much longer until we have a first full version to test on the benchmark

## 2026-11-23T21:13:26.767Z
why i scpu usage so big and all node.js can't we use something more efficient and faster? i just wonder why its javascript, but if cpu usage cant be lowered its fine

## 2026-11-23T21:31:15.479Z
but the question is again are we making a language parser or an AI...

## 2026-11-23T21:35:33.134Z
yeah the thing is we need the language to be able to understand proofs like this shouldnt be able to that, and it should do this but the way it works right now is so far drifted i feel like, i like the progress, but i feel like from this point i wont be able to make an ai model... i dont even recognise where we are right now. i feel this approach is also why its slow. and youre still saying about the languages own basic building blocks the whole point about this fucking ai is to not think in programming language, but in proof, concepts, and programming in general to be intelligent in there...

## 2026-11-23T21:45:17.460Z
ok yes stop the language features and now make the model itself, the science behind it, the way it has those specs we gave it earlier. Make the full model

## 2026-11-23T22:14:39.425Z
how far along are we

## 2026-11-23T23:15:21.943Z
i will go sleep again, please make progress towards making a model that has such indepth knowledge and intelligense, not towards a text generator like we did before, using the zoom and refine we discussed. you got it

## 2026-11-24T06:22:16.624Z
i woke up any progress since sleep

## 2026-11-24T06:25:58.073Z
yes now is the question from this, how do we get from this towards having the full learned model where it has intelligsense in layers first blurry overall, then very specific over very large tasks, understanding everything, in proofs, concepts whatever, and only syntax last. try to do as much model work during my day. i will be going away to work so i will come back in 8 hours plenty of work to do

## 2026-11-24T06:31:42.793Z
and if you need more data to test feel free to download more whatever you need, but keep a watch for disk space ofcourse

## 2026-11-24T15:31:03.155Z
im back home what is the progress? goal is active for 22 hours must be alot done now. also make sure i dont know why python is using 70% of my cpu but i hope you make it so it doesnt reach above 90 cuz my pc will start lagging to much. please make it so we  use efficient tools where needed that dont take that much cpu and li mit it

## 2026-11-24T15:39:31.657Z
okay i let you do work for a long time, but now im curious we have 7 hours to get somewhere, where can we get in that time? how can we steer towards a result? fast big progress? instead of slow? lets tackle weak spots, and things where we can gain massive improvements

## 2026-11-24T16:19:26.440Z
is it good that we have a toy language like concept language wouldnt it be better we have one language to output to to test? maybe rust or something else or easier language

## 2026-11-24T16:30:29.805Z
actually i dont want python, i dont like python it doesnt have types or enforceability, why would you use python? if u have reasons then its fine

## 2026-11-24T16:36:46.895Z
but i still dont understand why we have a rust printer, later we wont have to write a printer for each language right? it still feels like its not an ai right? or is this something we have to have for enforceability? it just feels like this way we will always be limited with this, like a bottleneck instead of intelligense

## 2026-11-24T16:40:43.120Z
yeah syntax last but we cant make it a bottlemark, we have to know how to translate concepts into best practises, save, verified code. So that means no racing conditions, everyhting is safe and not written in a bad or non readable way, but its not file focused, its architecture focused, everything in the architecture works with eachother and file structure is a big part of it aswell, naming, and everything around it.

## 2026-11-24T17:05:00.616Z
is there a way to do it fast by for example doing learned concepts, or do we strictly have to do it like this? Its just i think its kind of hilarious we are letting it learn slice and trim its so small and specific, i feel like in general those are things it should know. And the middle layers of the blur arent going to be the equivelent of this. You know only the layer before it i guess will be literal similary concept wise, but other layers are more like general reasoning, proof reasoning, usecases, rules, architecture, folder structure, whatever. just saying there is so much more to it i dont know how we are doing with this

## 2026-11-24T17:07:14.851Z
No, the layers in between should be dynamic not like for different parts of reasoning. im just saying this is on general what needs to happen from really big to really small, but have different level about all those topics i just said

## 2026-11-24T17:33:00.073Z
look at this: https://www.youtube.com/shorts/iKlBCW2Orwc this research of meta related to HRPO and the GRPO could we use that idea and refine to train? or not? i just saw a youtube video so i randomly put it here just to see.

## 2026-11-24T18:49:24.309Z
progress?

## 2026-11-24T18:55:46.057Z
our model should be top tier at math, at formal verification, and at coding ofcourse, but also specialists in architecture, networks, optimisations and all other fields we need. Just saying, we need to really get alot of knowledge from that

## 2026-11-24T18:59:29.452Z
yes we basicly get the formal knowledge instead of the syntax first, we try to understand every single t hing in layers instead of just a fact. Not on text, but on layers.

## 2026-11-24T19:01:04.784Z
no not like that, i mean a fact. is reasoned at at differnet layers. its facts and proofs, and it doesnt state a field, thats dumb, we are not gonna devide our model! it needs like fuzzy information reasoning not like subdevide like a three, the reasoning isn't connected, its just what we can take of the information we provided at different levels

## 2026-11-24T19:58:02.366Z
again hand written search i thought we were already far away from custom code, how did we still not make the base algorithms and models with the layering and all things in the ai itself?? how much more time will it take

## 2026-11-24T20:03:39.182Z
i want testing to move to something or an architecture we are sure when we get a gpu that we can actually scale fast and not have to test and actually have the first working version.

## 2026-11-24T21:54:24.064Z
i didnt check for a while what is happening

## 2026-11-24T22:05:45.012Z
the meta-style self-training, what if we first let it train a bit on all those differnet properties, and then self-train, make it so the architecture behind it is different and try again and figure if that works

## 2026-11-24T22:58:12.228Z
alright i will leave it on tonight, please do little more changes. then lets do a full night training. We will gather data from more sources than just the math, work on the layers, the reasoning progress, and the final long training on a bigger model.

## 2026-11-24T23:09:36.213Z
every concept we decode at more than 3 blur levels, and we extract more information from them that are sometimes not litterly stated there. So we can get more data out of everything where other times it would just be random

## 2026-11-25T07:31:45.648Z
im awake again what is the progress since last time i asked

## 2026-11-25T07:33:03.254Z
alright what is the goal for today, how far can we get

## 2026-11-25T07:36:26.115Z
i donet want multiple smaller agents, it just cant forget things, we need to do research towards that, and how we can train it better. and yes solve more real code. and then the first full test.

## 2026-11-25T08:23:36.256Z
progress

## 2026-11-25T08:44:01.521Z
we also should focus the 186-166 things it never knew in the first place, making the knowledge wide. we need to make sure it doesnt guess wrongly by using smart techniques and good data and all the layering should make we have clearer reasoning, and depth to things so we should be able to be wya more clear. Also watch for surprise and attention. surprise is important because it sees how surprise it is by the answer. so we can figure out by that its intelligense.. just saying tips

## 2026-11-25T08:46:41.700Z
and the forgetting is because answers lay to close to eachother meaning the algorithm is not good. in other models when answers lay togheter or even in the same neural its because they share a property but are largly different, we cant be confused about what is right, so we need to push the similar answers to very different paths.

## 2026-11-25T09:41:20.445Z
the problem is that it doesnt seem to learn things that werent learned in the first part, we arent gaining intelligense, why is that, we should be nearing 186/186 by now

## 2026-11-25T09:42:44.520Z
yes we need to learn pieces it doesnt understand yet, learn it, it should learn to express and verify. it should learn from its failures. it should look at examples.

## 2026-11-25T09:45:00.264Z
i wonder how much its going to improve today

## 2026-11-25T10:51:08.847Z
ahn i see. then make sure we get close to 186 done. And more so targetting bigger tasks such as migrations

## 2026-11-25T11:32:01.133Z
i think i want a breaktrough, we seem to be stuck, lets find that breaktrough, maybe bold but there must be something working

## 2026-11-25T13:36:21.461Z
progress? is enough running

## 2026-11-25T14:10:01.894Z
what this tells me is that this ai is really dumb lol but it just can pick literal things haha. big problems. but yeah atleast good we found something in that test.

## 2026-11-25T15:22:00.720Z
progres

## 2026-11-25T15:25:12.131Z
why it happens that we keep having almost no gain, its like youre not smart enough to make something that will genuinly be a good research and good gains... its like we are doing something wrong... in my head the things we are doing should work. this is something we need to research why we cant really get big improvements

## 2026-11-25T15:27:47.524Z
yeah see then we need to see how to change the core, maybe a whole different intirely based on what we arleady discussed. if the core design is not working then we need to figure out what does work for our usecase. do that find something with way higher ceilings im not excited with what we have now.

## 2026-11-25T15:33:13.075Z
we just have to be careful so that when we make a program piece by piece that the general architecture is still way above the capabilities of humans and llm's.

## 2026-11-25T15:33:26.790Z
and yes you can close the leftover processes yourself

## 2026-11-25T15:37:26.993Z
yes i specially like that all concepts are refined in parallell, from blurry to sharp. until we have something clear. really fast. this goes about different parts of the application the proofs the architecture and more. i will have to go so please figure out how to do reserach with a clear kernel/core that will work

## 2026-11-25T16:29:10.407Z
ok what are the next goals how do we turn it into something extrodonary that just works the core that is excellent and everything around it is smart and will gain alot of knowledge with more data, and that works excellent and has our properties

## 2026-11-25T16:51:30.489Z
i closed chrome so you have more memory to work with

## 2026-11-25T16:53:59.589Z
you still have alot of memory free, so feel free to speed things up and do more work so we can be finished faster

## 2026-11-25T18:03:26.549Z
how is the new core doing? i see percentages in the 90% but does these mean anything on real tasks?

## 2026-11-25T18:05:35.034Z
so we are flatlining again? so this new core doesnt do anything either? um what. Is your answer wrong or what? what do you mean by this what do we do from here continue or change things?

## 2026-11-25T18:05:50.669Z
so we are flatlining again? so this new core doesnt do anything either? um what. Is your answer wrong or what? what do you mean by this what do we do from here continue or change things? and yes it should be real migration tests so we know the hard truths if things work or not

## 2026-11-25T18:08:58.509Z
yes not saying the learned guide 7 points is nothing, but as of now, no one would use it. since we need eventual near 99.999% accurate things or this wont sell. Im glad the sketch and repair adds, then why didnt it add to the tabvle. and yeah okay build the full core, make sure we have the full numbers then come back to me. so yeah continue with real migration trajects more or more bigger projects to see how it holds up.

## 2026-11-25T18:17:15.160Z
yes but supposdely 0 is wrong, but functionaly its not correct? or does 0 mean nothing it writes is functionality different, so youre basicly saying if its written its correct? dam the news core learned guide is staying flat, we have to do some changes to it then... we need a complicated mix of things in order to make this works, its going to be a complicated architecture

## 2026-11-25T18:19:57.438Z
okay the architecutre sounds good but i feel like it cant reach true intelligense trough that, we need more system and ai knowlege to take that idea to 100% i wonder if embedding language model in this would help? like on the edges instead of on the core? or other things, we need to have something going on, that is truly complicated and smart AI that scores high on general intelligense benchmarks for coding and nmath aswell

## 2026-11-25T18:22:21.343Z
i see so youre saying more data will make it smarter? but the language model cant take over or we will again get drifting things, bad architecture, and other things, we need to use its intelligense instead of trying to make it do the work and we just evaluate, we shouldnt juste evaluate and proof, or we turn into alphax. we need to actually have the intelligense not in llm form. you know what i want.

## 2026-11-25T18:25:14.381Z
ok i like that, and is there one more idea to make the general architecture better?

## 2026-11-25T18:26:34.525Z
okk go research that, inbetween levels at every blur level, basicly a think loop.

## 2026-11-25T19:04:59.082Z
i would keep the language model teacher for later when we have something free, and when we work with things the teacher is trained on such as math, concepts, and programming. not things it has to llm match by reasoning cuz we know those models dont have great reasoning

## 2026-11-25T19:37:31.129Z
lmaooo we got 90% but then 3% thats crazy hope we can actually do osmething decent from now on  and work trough the difficulties to completely get the right architecture working

## 2026-11-25T19:40:28.162Z
yeah like we did so much bad things.. we need to figure out. what are your proposals on what to do?

## 2026-11-25T19:42:33.104Z
Yes lets stop hiding the real problems for weeks... i agree on all 3 mistakes, and all proposals. Go go go

## 2026-11-25T20:55:41.567Z
yeah again we goingt rough a translator or compiler. dont fool yourself. its impressive but what can it be used for. im just careful with that so we dont go the the wrong path again. i hope we can get close to something useful tonight

## 2026-11-25T20:58:42.892Z
run more please. We need to make real progress tonight in the last two hours, real breaktroughs, research intense, and really important

## 2026-11-25T20:59:32.382Z
can we do RSI like google does for us?

## 2026-11-25T21:52:20.812Z
lets stop for tonight with everything and save progress

## 2026-11-25T21:52:56.375Z
lets stop for tonight with everything and save progress, only let things run that can run without wasting tokens, because im too low on limits

## 2026-11-27T13:22:48.570Z
continue where you left of, new limit. its time to continue towards the goal. please do it smartly towards our goal, efficiently though.

## 2026-11-27T13:30:44.630Z
another subagent, figure out the rust anything repository, it was on better stack youtube this morning, its kind of the same idea but without an ai, figure out what we can use from it for the checker itself and maybe other ideas

## 2026-11-27T13:36:02.528Z
this is our competitor, use alot of their things to make our thing stronger, and we then go further on integrating this into ai itself.

## 2026-11-27T13:37:41.842Z
yes and we go furhter, we dont simply do fuzzing, we also need real formal verification for its output

## 2026-11-27T13:39:35.316Z
okay but proven doesnt only mean exact as typescript, it also means proven and free of bugs even if they were in typescript. it should know what things are intended and what not

## 2026-11-27T14:26:27.371Z
continu

## 2026-11-27T14:28:16.812Z
i dont want our thing to be in a command, its in the ai ofcourse

## 2026-11-27T15:38:12.418Z
wachten op de proofs? of al starten met andere dingen?

## 2026-11-27T16:27:08.166Z
de verification should be the thing doing the fullest on actual big things not just dummy. en fix de 33 onbekendede

## 2026-11-27T17:41:12.893Z
be real, are we seeing good results

## 2026-11-27T17:43:14.605Z
alright lets figure out why. the AI should be smart. feel like a system one diffusion type model. that has really smart way of thinking. what can we do to actually make the ai results be good aswell?

## 2026-11-27T17:48:53.379Z
i think likely we have to distill qwen or something, or not distill, but like take its intelligense and transform it what we need. so it would be for language intelligense input. and then translate those weights into intelligense that is much smaller and way cheaper to run, nto in llm style but our style. is that possible?

## 2026-11-27T17:51:59.449Z
i don't think its good, if we take a llm as a teacher we can never be smarter and better no matter if our verification is better, we need a better system. i think the weight transplant would be better if we have tight control over its knowledge, strip things we do not need. i think this test could be good indeed as a frozen input encoder and the things you say. defenitely since we need it for the input, so we already have to do that, but on the side we also need intelligense in our model itself, so there you need some sort of intelligense transplant in it litterly without qwen as an llm

## 2026-11-27T17:58:49.551Z
yes so do two tracks, one the frozen thing for input as a a frozen input encoder so that we can go from input intelligense to our ai this needs different intelligense than the thing itself. then the model itself would be really optimized for that other type of things trough what we call the transplant like i explained. test both

## 2026-11-27T18:37:54.712Z
and input intelligense, im not sure what you mean with turn code text into our representation sure you can say thats one part of it. but its also just language thats needed for input, so you can know intent from the user. and yes you can close stale processes always.

## 2026-11-27T18:39:12.380Z
and how is the surgery going for the model intelligense itself?

## 2026-11-27T18:46:06.091Z
i think we can make the middle layer have more intelligse cut whats not needed, but keep the wide technical knowledge there. i think we can scale this, an dbe a better surgeon to make it just work so good and integrate it so that this translates to our architecture. how close to 100% can we get

## 2026-11-27T18:49:28.979Z
yes and since the input is different from the intelligense we can optimize the frozen thing for input, human intent and integration with our model, to set up the reasoning. and then the interal model to be all about complex math, reasoning, code, functions and just general knowledge about those. yes test it on a wide amount. lets make it scaleable i dont mind that it takes a bit of time. make sure it integrates with our tech with diffusion layering reasoning and all other things. lets get those results

## 2026-11-27T19:38:20.953Z
its going for multiple hours what is the progress

## 2026-11-27T19:57:00.207Z
then thats because you werent a good surgion, we need a new mental model around it a new way of working, a new algorithm to do it, i'm sure there would be a clever engineering research to get the model knowledge in our architecture without comprimising its knowledge or cutting too much.

## 2026-11-27T19:57:32.067Z
then thats because you werent a good surgion, we need a new mental model around it a new way of working, a new algorithm to do it, i'm sure there would be a clever engineering research to get the model knowledge in our architecture without comprimising its knowledge or cutting too much. unless the wide surgery youre saying will work. you can continue doing that, but at the same time research other architecture ways to integrate it

## 2026-11-27T20:11:37.117Z
alright good job on the proofs! can we get it even better, and the things that are only tested going to proven, and even tigheter and complete proven model, without cheating or lying or false positives?

## 2026-11-27T20:28:56.633Z
im so confused, so our model on itself is bad, the knowledge of the llm ai with knowledge is bad. What is causing it to be so bad? why can't we just make it work. it needs to be integrated into our architecture not the llm's archtiecture. also i wonder what came from the research? and yes we need actual tasks instead of real world migrations to figure out if it works, not simple tasks...

## 2026-11-27T20:31:10.292Z
Yes now real tasks, real benchmarks real tests. on a different architecutre that doesnt erase its knowledge. figure out things where it works.

## 2026-11-27T21:24:41.079Z
alright thats positive. What does the 0.719 mean. Is it scored on 1?

## 2026-11-27T21:25:32.669Z
Okay how close can we get it to 1? I want something around 0.999%

## 2026-11-27T21:29:11.703Z
how can we combine the language model knowledge, go from guesses, to our formal verification, and actually get there? How much more can we improve the architecture before we scale?

## 2026-11-27T21:30:43.082Z
okay but the numbers, are it the input or the core reasoning model cuz i remember we split it. and i wonder can we turn language and intuition also in smaller concepts from blurry to sharp.

## 2026-11-27T21:33:18.039Z
yes but here is what i'm asking aswell. Because input is an important part. And im afraid we can't get this wrong. part of our architecture means that we will have a user saying what they want. For example they say they want a migration/port from javascript to rust. + the whole project is automaticly linked to it. remember we said it has that thing and knowledge? i want ti embed that in the weights itself so it knows the project exactly, and it weights trough so it can actually be accurate. That's the starting phase. Then for the core reasoning we need a whole accurate too. What do we make so we get alot of reasoning in its core and layers? What architecture here?

## 2026-11-27T21:36:25.121Z
And yes i agree that in some sense language can become concepts, we go from intuition, to a formal verified structure and path. Its a path worth investigating. this on top of the intuition layer with the losless project adapter in the weights. then from there we have a good intuition layer as input. then we have layering to make the input concrete. Then we pass it out to the core layer which needs to formal verify everything, figure out the way we are going to do it. and execute ichat

## 2026-11-27T22:23:10.949Z
can you explain in paragraphs the full architecture

## 2026-11-27T22:31:43.109Z
how long will these things take?

## 2026-11-27T22:37:58.101Z
yeah thats why this is only the first step right of input, it already works well, but from here, we refine it more and more, until we have the input complete right? so in my eyes, we improve this part, and then add the other parts and improve those parts, so that all togheter we have a really good score. its a good firs thing. i think we first have to let everything run and finish before deciding

## 2026-11-28T09:20:47.406Z
its the next morning, what did we all do

## 2026-11-28T09:31:03.040Z
are there any choices to make, are there any architecture changes we need to do

## 2026-11-28T09:34:07.129Z
ok no transplant to the core. is there a different kind of transplant we can do like a decision model like laya and fine tune that for the core blurry to sharp? or is that  not worth iht? and to your answer yes if u believe in it

## 2026-11-28T09:38:11.132Z
jev and laya you dont know it? its system one decision models.

## 2026-11-28T09:43:50.912Z
JEPA is another thing to investigate, but i meant LAYA search on it. LAYA  https://huggingface.co/convaiinnovations/laya

## 2026-11-28T09:54:14.450Z
continue doing reseach on different topics, until we find what to do

## 2026-11-28T20:17:04.630Z
i haven't looked for a long time, what is going on

## 2026-11-28T20:18:28.746Z
ok now we got to a part, where we have to look back, and plan again figure out where we are, and what the reasonable next steps are without wasting our time ont hings that haven't given us much

## 2026-11-28T20:27:00.911Z
what can our ai now do our whole framework. what can it effectively do, and what is missing to go to our goal.

## 2026-11-28T20:30:15.780Z
and yes stop training on toy tasks, lets train on real things. lets go straight to the real bug. Lets learn on a million of bugs, maybe there are bigger data sources, or a way for us to find alot more bugs. or maybe even to reason how bugs work, how they are hidden. so do that then raise the number of proven function to 95%+ get the more real tasks, figure out the bugs and all that, then figure out if we can also use tla+ and other checkers to fullfill the checker parts if we are missing coverage. and honestly if it works for 46 out of 181 its kind of sad. and the work still comes from the translator but i guess we have the input sorted out now? or didnt that work? we really need an ai part that actually helps and real data to learn from

## 2026-11-28T20:31:43.444Z
i thought the frozen input model we created did good in earlier tests? im confused it stopped working?

## 2026-11-28T20:32:47.372Z
yeah and most bugs are not syntax errors lol, its where seamingly it works but there are hidden sequences that fail.

## 2026-11-28T20:43:08.615Z
please free resources so i can work with my pc im experiences lag sometime

## 2026-11-28T21:37:34.707Z
i didnt ask to stop doing things, i just asked to not do tooo much and work efficiently

## 2026-11-29T11:19:13.802Z
can you do nesssesairy to get proven up to 181...

## 2026-11-29T14:54:32.590Z
not much going on seems like it

## 2026-11-30T14:25:42.327Z
lets stop

## 2026-12-05T19:49:32.965Z
what is the progress? I still want something that is way better than llm's in both quality and speed. How far are we to that. to where we could use this as a secondary component to an AI workflow. the goal is not to replace the llms. How far are we of this goal? att his point is it still unuseable?

## 2026-12-05T19:52:03.826Z
point me at one file that has everything we tried and what our current architecture is, so that an other ai agent can pick up from there. then tell me here realisticly if we go with current approach what will we be able to reach? and no, i don't want this to be a checker....... llm doesnt write it, we write it, we translate it, we write architecture we do everything, we only would use llm for world knowledge and architecture. Over time i need our model to understand tool calling aswell and all those. It just sucks how far we are from our goal holy shit

## 2026-12-05T19:57:04.219Z
I'm just you know kind of crying, because i really want to have something to show for, but if you still keep sucking, then we won't. i don't want you to lie to me. can you make it or can you not? if not ill just move somewhere else. We need that speed and quality and automonously.

## 2026-12-05T20:02:00.411Z
Okay it means we need a different architecture + we need to reuse more. There are tons of people already put the effort in to make something. Things like knowledge, decisions, system 1 are already some what implemented. We need to see our architecture but in the form of components we can use togheter and then stitch it togheter or modify it for our use. Let me again tell the use, i would want for example claude to do some brainstorming on what to do. It tells me what to do i  agree, then it would ask this to our ai, which knows the architecture it will use itself, the naming, what to change and implements it. it knows everything where it is, it just is fast. i can't explain but we need this.

## 2026-12-05T20:11:35.702Z
also on a side note in the future how hard would it be to make custom hardware just like other research companies did where they put the model in the hardware itself, i don't know what companies and how, but that is how they got insane speed.

## 2026-12-05T20:13:28.007Z
Yes cerebras and taalas. So its not possible to make this on smaller scale myself, like no company i can send my blueprint to and they will make it?

## 2026-12-05T20:34:06.390Z
im kind of really sad, de hardware i can't make, the software i can't make, i can't make anything. Im not even smart enough and i can't affort nothing. in my dream ideally, very hyptohethicly, i had some sort of device like a mini thing which had some memory, that chip i said, and some other things togheter that i could plug into my device. This would have our model. Then the ai perfectly like i described. The thing is, this would be something i could sell to google. but now im litterly no where, honestly pathethic little engineer that can't figure out anything

## 2026-12-05T20:36:29.601Z
the questoin is, can we put our model on that google coral chip or hailo chip? and would it be better than a gpu or current pc. And no to sell to google you need to be noticed, a small proveable thing that is easily rebuild won't make them want to buy it.

## 2026-12-05T20:37:49.007Z
okay, so instead of that coral or hailo is there anything hardware wise like my thing that we can actually use, and is significantly better than a gpu, where we can put the things on it???

## 2026-12-05T20:39:39.445Z
even if we don't use the traditional weight or transformer model? and what is the price to rent cerebras, and what are the speeds.

## 2026-12-05T20:42:11.870Z
yes the point are that i want to step away from logic and search :/ unless there was a logic search brute force thing that could actually get us better than an llm accross a wide veriety of things in coding. like as if we could bruteforce switching code around, with a decision model, classifying things, and then have like 12ms per file edit. lmfao. And we don't work in toekns too right?? my brain

## 2026-12-05T20:45:26.067Z
yes even compared to a chess engine, its alot o fmath they had to optimize and smart choices only instead. so the thing is it in coding there is so much that we can't do this right. the point i want to get this model is to senior expert coder partner that repalces claude intirely for implementing intent into code.

## 2026-12-05T20:52:03.723Z
okay im actually dissapointed with this, i specificly want this so i want us to keep seraching for it. not the smaller version. The bigger version that works. Not an llm. its supposed to be the most efficient th ings possible. Look at how people optimize servers that are really small with millions of users, look at how people optimzied programs in 1980's look how people optimize compilers like goose to have specific memory things. If they all can optimize, why can't we make our ai model as big and complicated and efficient where it runs so fast and works flawlessly? because of how i understood if we used the diffision thing efficiently we basicly could reduce workload by alot. i don't know

## 2026-12-05T20:54:58.439Z
yeah there is where we need some sort of encoded way for diffusion. Where we get the concept of blurry to sharp really well. not in words not in anything optimized for humans. and yes, if we make the judge and formal engine as good then we can make an engine where it keeps working random things out and figure out and learn.

## 2026-12-05T21:17:23.528Z
Hey claude, um im kind of losing hope in this whole dream of mine. Im silently crying here at 10pm. it feels like a losing battle. I want to be delusional to you claude and say what i believe should be happening, but i need you to try and find a way to make this work, and in a fast way. This dev loop and research loop is so slow. im a bit crying about it

## 2026-12-05T21:34:00.344Z
thats the point i keep waiting hours, for things that end up not working. the whole point of ai is fast speed like in 20min know. but yeah i guess not

## 2026-12-05T21:35:53.563Z
see why im getting hopeless for this

## 2026-12-05T21:40:24.424Z
theh dream does feel impossible. I also hate how we keep going to the next and the next day. Life is short man. And weekend even faster. i have work on general days. i want to be delusional and that my dream works. i want to get there omg

## 2026-12-05T21:41:20.090Z
its not about living my weekend, its about getting results. this is my weekend. i want to get results so i can go to work with something that works better than before and actually use it in my workflow...

## 2026-12-05T21:42:42.447Z
the language at work is gupta opentext centura lmfao goodluck with that one, but something we get at work should mean its really perfect even more perfect than llm's at going from intent to implementation in the cleanest bug free and non-forgetteable way

## 2026-12-05T21:50:12.631Z
its not good news. i care very fucking little about that. i need it to work on a deeper level like a software engineers brain. not like an llm trained on syntax. Remember?????? syntax isn't even relevant for us

## 2026-12-05T23:06:58.638Z
i will leave this pc on during this night, i want you to do delusional and optimistic and somewhat crazy ideas of architecture to figure out some break trough. do not depend on other things you know might work, come up with delusional and new ideas.

## 2026-12-06T10:15:57.066Z
during the night did you find anything?

## 2026-12-06T20:23:16.530Z
Make something that is different. We take the approach of alphazero. We have the checker. we also need to find out how to define intent. And figuring out patterns where combination of intent make sense. No training data of humans. Basicly taking the approach where a computer works things out itself and learns. What i want to make is an arena that promotes elegant solutions and where we have two computers make things. but thats to be defined. I think it could be a good approach. very different so i made it a fork, so make it clear its defined a fork project. but i want you to search if you can put this approach in the architecture we have, and figure out if we can make something like this. Ofcourse having the frozen intent model still in it for input and output, but im talking about all the rest. i wonder if this is something we can do.

## 2026-12-06T20:29:15.678Z
no i dont want it in a small version, i want very alot of things going on and different researches behind it. For us to figure out if this is something we can do, i got a bit of excitement back, cuz maybe from this we can learn some things in a faster speed with more creative and correctness from the ground up. maybe the toy wins didnt carry over, but maybe those things that didn't work in the real life maybe because we used the concept in the wrong way, i believe there must be a combination of concepts that work.

## 2026-12-06T21:04:10.817Z
okay are the results positive, and what do we do about the intent part?

## 2026-12-06T21:08:54.420Z
yes we need to focus on taste, sense and intent. Those are the important things. lets try delusional tests and other tests, to figure out how we can have this principle and fast testing, and have it have really good taste, and after some time it would figure out how to make algorithms that are better than common used. and figure out more tasteful approaches. And know that two things give the same thing for example but are written differently so whats difference; And know really well more what intent and functional design is

## 2026-12-06T21:37:56.210Z
SINCE LAST RESPONSE WHAT DID YOU LEARN? ANY POSITIVES? ANYTHING I NEED TO DECIDE

## 2026-12-06T21:42:46.099Z
do both paths at the same time. in a sense we need to figure out the decisive things that make this a clear big step towards the learning part with the arena, figuring things out by itself

## 2026-12-06T21:44:42.760Z
i also wonder if we could start from effective 0 scratch, instead of giving them components to use, you just give it the full list of things a language can do so basicly the rules itself. and that it from there figures out in runtime what it does. or would that be a trash approach.

## 2026-12-06T22:13:50.152Z
need anything from me and what is the progress?

## 2026-12-06T22:32:47.638Z
yes start all paths you can think of, even delusional ones, you don't need my confirmation to start new paths. figure out what. and figure out what resources you are missing, if so i can free them.

## 2026-12-06T22:34:24.153Z
i closed chrome si you have more free.. for disk space just leave 20GB free, and do clean up alot.

## 2026-12-06T23:06:40.252Z
§progress

## 2026-12-07T17:32:07.503Z
what is the progress

## 2026-12-07T17:36:24.708Z
maybe the arena we are looking in the wrong direction. im pretty sure we can make something that learns from scratch. where as it will learn to pick up taste and intent along the way. We should also give it tools so it learns like a real developer. we need to guide it so its basicly a fast track devveloper. we would have some teaching moments, but for the rest it should train itself. lets call it guided arena . it should grow real knowledge and intent and taste from the start. i think we can do the two points at the same time + doing more research. i also think we must be able to make a really mathematical weird and delsuional idea that carries intent and taste in the form of some encoded type of data that is mathimathical possible

## 2026-12-07T18:13:56.157Z
also something im curious about is in an arena we let it teach things, we let it read things, it tries with intent to make something and then uses lean to prove things to figure out how it works mathimaticly. as long as its really fast arena that is doing things really fast.

## 2026-12-07T18:15:09.936Z
its like a compilation training, where it can figure out what things do by seeing instead of words that explain it

## 2026-12-07T18:16:22.452Z
you can btw download mathlib, and other libraries such as the ones from google and gpt and claude that they released.

## 2026-12-07T18:46:42.606Z
i like your intent cube idea, and we need to define taste, taste can be in different things lets say the most efficient algorithm for example.

## 2026-12-07T18:48:27.253Z
how can we learn taste and creativeness, and best practises and sense and intent. Do research on how we express this and learn it. how does that work? how can we make something that contionously improves at these things and by time developes its own taste which will in general be really good

## 2026-12-07T18:54:41.786Z
also taste and intent can differ based on the task, writing a server might focus on parallel work with insane optimisations over a standard simple approach, meanwhile for example a core of a system might work on formal proving, memory safety and etc. and im not saying you have to use the same concepts, experiment, ive seen a bunch of interesting angles

## 2026-12-07T20:44:00.171Z
i want you to say all positives you found since my last message, and explain easier what youre doing now

## 2026-12-07T20:46:24.078Z
okay then what can we do for taste, are there more ideas? i think we are wrong about only giving some things that define taste, thats limiting it in a box. taste is multidimensional. if you find a way to translate to something determinsitic, you won the ai race

## 2026-12-07T20:49:25.335Z
can you open the 30 small code pairs for me, i don't know why i have to do this it doesn't learn it from itself so i don't really like i have to aid it. yes to downloading model weights if you can actually gain from it. also do research what things work if we merge the things that works on the before fork, and figure out how we can gain alot there. also i would like to know since this is a fork, if we compare the model before, besides the new architecture what is the difference and which is better, and what would a combined thing mean? where can we take this

## 2026-12-07T20:57:11.207Z
with model weights test multiple things, like decision models system one models llm models etc, we can find where we can use what. and yes i would love the merge to happen where we would have architecture ideas share. but this needs to be with discussion with me before deciding on anything. so we have the things like the fork and the thing before, but what are we missing? are we missing elements from this?

## 2026-12-07T21:04:25.591Z
yes what else can we do for world knowledge? do we have a growing steady something? and yes what do we do about writing new logic? yes focus on writing new logic and breath the most. so it figures out all things. yes also add whole repository understanding back i thought we had this covered in the before, we can get this in that is something that influences taste in the form of consistency aswell.. tools like a developer is not something i will focus on now. design thinking maybe small research. and yes taste we need to find it we need that breaktrough! And keeps getting better on itsown is the second breaktrough we need. before we do a merge we need more breaktroughs on all these things

## 2026-12-07T21:11:55.197Z
if we have something that can show linear growth or even exponentional that would be really good. and the intent knowledge linearly with that memory. i want you to do steps for research and then testing implementing, but don't give up on alot, test alot of different combinations even if they didn't show good results before they mgiht still in the right context

## 2026-12-07T22:16:36.971Z
dam so it already flatted. i wanted linear or exponentional. We need to figureo ut this delusional idea and bput it in reality.

## 2026-12-07T22:20:04.282Z
well with more memory and heavier things we also need to figure out a more efficient way to store it, and store it correctly. we also don't just want train on data, we want to make it more by training itself in arena, did we forget that? that means we should exponentionally train and gain knowledge

## 2026-12-07T23:26:56.153Z
and safe everythign in one markdown from now on, the current state, what is still running, then the results of those things that are running, and from then on everything from the goal. so i can revisit everything that is done. and again don't forget a near exponentional growth rate in intelligense aswell as its learning speed.

## 2026-12-08T06:24:48.048Z
in short what did we do ever since the night, any real breaktroughs?

## 2026-12-08T06:26:02.039Z
the architecture i approach. why didn't the thing work with the self learning, that is our goal, we shoulld focus on it and have discoveries

## 2026-12-08T06:38:12.498Z
and again what i need to be clear about, the rachitecture i asked about is many comonents togheter it catn be seen as smal tests. you need to build the full thing

## 2026-12-08T15:54:40.900Z
I already see you haven't really been doing much. Pprogress_fixed0.md for the last 4 hours?

## 2026-12-08T15:56:13.360Z
but why does it look like there is nothing doing? i just came home, im just curious what has happened since i left

## 2026-12-08T15:58:31.674Z
is it a positive, meh or bad result. i was just curious cuz only one thing is running and i thought we quit. we gav e you one goal remember. How did that goal go. Or did we barely do any work for that goal

## 2026-12-08T16:01:03.594Z
you had 16 hours of goal and still didn't even barely make progress on the one goal i asked you, you did alot of side progress... Then figure out that bridge between the open world and a judge. I told you wh ere to focus, on intent, sense, creative direction, figuring out itself if something is more positive th an others. whatever

## 2026-12-08T16:06:57.183Z
i think for this exponentional grow, and intent/creative sense whatever we look too small. This part of the system will probably need to combine hundereds of things togheter, like the tests you did might not mean so much, so maybe it would mean if you combined alot and figure out the system it would work. At one point that data must work if in the right data shape

## 2026-12-08T18:25:13.690Z
ugh so we still cant figure out how to do exponentional growth or even if not exponentional just self training, self learning, like we discussed. and figuring out an idea of taste and sense. like mathematicians figure out crazy 5 dimensional shapes, but we can't even do this?

## 2026-12-08T18:35:19.871Z
yeah i know it can't be exponentional forever, cuz at one time we will go to perfectionism near what the judge deams. i then wonder if we can have a self learning training for the solver, and a self learner for the teacher which figures out more knowledge different and then a judger that is self learner that will keep judging better and more clearly. so we basicly can keep going. and self training like this? completely automenous. and thats why we need to find some type of shape and way to measure and judge it exactly. so yes we need to figure t his out with strong signals without defining it in a box. yes the intent as a cube i liked. taste over self learned focus instead of fixed axis. and atranslator from it. yes please build that translator.

## 2026-12-08T18:39:38.350Z
yes so essentionally, teacher teaches the solver by giving it knowledge, standards, intent and then practises; then the solver solves with doing different forms it didnt learn, experiments with other things it already knows, figures out new things from that, and perfects it, when the curve is slowing down the teacher teaches more, and learns what it should teach based on some facts, then the judge figures out where its struggling at, figure out if the tasks are good, and figure out how good to solution is, and how good it can get, if it decides the solution is not close to ideal or not a good solution it can let the solver focus on t his and it will find more and more solutions until we have a really good one, so essentially both teacher and judge guide quality and intent. that'es my idea. So i need you to run your idea first and then try my idea

## 2026-12-08T20:09:49.827Z
yes the self play solutions need to go more bigger, different sizes, learn more means trying more complex things, just like how someone who already knows things doesnt get aid by trying too similar or easy things. need to figure out to keep it going

## 2026-12-08T20:52:13.338Z
progress? most of these been running for more than 2 hours im curious on progress

## 2026-12-08T21:10:45.436Z
some intesresting ideas to change and research is figure out how to make our ai more like humans again, we already have the learning methods. but what about letting it learn feelings, reconstructing a nervous system. dreaming. instead of a frozen memory that looks up what it knows more like a human that can change what it knows while it thinks. another problem is that ai treats all data as the truth. those are just example of biology, but these are core ideas to work out on top of what we already have. i want you to investigate more ideas like this aswell

## 2026-12-08T21:13:24.637Z
as well as a brain has many different regions. and more things that come from biology i want to find more.

## 2026-12-08T23:29:36.440Z
so yeah i don't know we will get much results, i will go sleep and i will see u in the morning. so yeah the goal is to finish all this research and figure out the improvements based on that, and see if we can actually make this growth and learning that feels like more like a brain intelligense instead raw lookup. goodluck

## 2026-12-09T07:07:13.194Z
okay so its morning, im wondering about the progress. any good ones? i hope on a good general thing

## 2026-12-09T07:09:04.370Z
why can't i just one day wake up to, a breaktrough. what is the problem?

## 2026-12-09T07:10:45.127Z
we litterly can't get past simple search, because it requires so much math adn algorithm but our tests are too shallow and algorithms too shallow. its annoying me. so basicly a d ecision model over anything other

## 2026-12-09T07:12:30.368Z
we are'nt simply a decision model we are more than that. we just need to be learning and have really brain like resemblence, and being able to keep learning, we need to store data in such interestin gways to even translate the open world to something a computer can predict

## 2026-12-09T12:01:32.994Z
what is the progress here

## 2026-12-09T12:01:59.131Z
is it stuck? i closed my pc for some hours. when you have the full verdict on my architecture tell me

## 2026-12-09T14:40:33.000Z
yes i think we need to focus on the solver being able to take the problem, and solve it in infinite ways and keep improving on it, being able to invent things and understand it very deeply.

## 2026-12-09T16:21:03.575Z
progress? en hoe ziet het resultaat er uit

## 2026-12-09T18:50:12.676Z
progress? its taking a long time more than 4 hours

## 2026-12-09T18:51:40.560Z
alles wat consistency kan growen is goed, we moeten het zien en denken in als het snel zou zijn als we gpu's zouden gebruiken

## 2026-12-09T18:55:26.614Z
ik denk dat een log lineaire groei niet goed is, we hebben al progress, maar opnieuw we zoeken naar de effectieve exponentional or near exponentional or een flat exponentional

## 2026-12-09T20:30:42.888Z
progress? and there is one monitoring run-main_f3.log that is more than 6 hours doing things, what is progress

## 2026-12-09T22:15:18.815Z
okay nu volgende stap is idd, kunnen we dit heel goed maken en exponentioneel zonder mensen, waardoor het self teaching word met teaching als hulp steun, en dan de judge. ik ben blij dat we iets hebben, maar is dit ook waardevol

## 2026-12-09T22:21:55.808Z
we hebben een subagent dat nu al 8uur bezig is hoe kan dat?

## 2026-12-09T22:23:08.906Z
laat het afronden als het niet meer useful kan geven

## 2026-12-09T22:52:11.829Z
hoe lang voor loop2, en wat doen we terwijl?

## 2026-12-09T23:12:18.002Z
its already going to be the next night again, so i need us to to prepare. What do you plan to do over night + until im back home from work. so thats 16 hours from now. lets figure out our goals

## 2026-12-09T23:29:44.549Z
OK dus ik wil dat je hier op vastbijt. als er iets niet lukt zoek uit waarom en kijk of er variaties zijn dat wel zullen lukken. dus ja continue focus on getting this method to real code and really bigger problems with really smart solutions. continue troughout the night. i will sleep now

## 2026-12-10T06:28:57.563Z
we somehow restarted, so we need to continue. we need to make the algorithm go fast, i don't know if it would work to use the blury to sharp reasoning for this. it should be exponentional, but most importantly reach immense logic but be ultra fast. like where doing a code project will take significantly less time than with llm's, be significant more consistant accross the project and more logical and less bugs

## 2026-12-10T06:31:30.353Z
can you save everything you have to files, i will compact first, make sure to not miss anything

## 2026-12-10T06:34:19.986Z
i gave you opus, make use of it. do alot of intelligense work, alot of smarter ideas. i will go to my work now, that means you have 8 hours to go fully at it, do alot of progress towards that goal i have told you, try to work out as much towards that goal

## 2026-12-10T16:30:38.230Z
im back home what is the progress, did we do something great?

## 2026-12-10T16:32:39.612Z
even with opus on we couldn't get breakthroughs. this isn't near what we need right? what are we missing? hand written building blocks is not what we need, we need automenous, self improvement with that model we said. along side learning so much things and techniques and knowning what are better.

## 2026-12-10T16:33:54.505Z
yes build the loop now, make it go exponentional, or atleast some improvements on it. do research on this. figure out how to do it. please figure it out

## 2026-12-10T20:19:17.123Z
6 hours run again? but we still don't have a breaktrough, i need 2 or 3 breaktroughs to actually have something viable no? unless its really accurate and fast with what youre giving.

## 2026-12-10T20:21:16.216Z
here we go we are again just doing search... what is the point if we just download an llm? we are not doing llm tasks. dude youre like missing the point, go over the full repository again, on everything we discussed, everything i wanted. Why is there no breaktroughs im so done with this

## 2026-12-10T20:25:29.015Z
Lets focus on one thing first. lets make it intuition. lets focus on one specific problem. like sorting algorithms. you give it a starter baseline and you make it learn on it, learn how it works underneath, figure out what makes it faster, and continiously optimize as much as it can, even if it has to replace things about the language its using, or whatever, making it optimal.

## 2026-12-10T20:34:13.085Z
no. thats not what i ask. i asked for the same architecture, doing really fast iteration, but running it on loop on making a sorting algorithm, so we can focus on figuring out the correct architecture to improve quality, we sill see, go from a really buggy really slow peace of code, towards the fast solution even faster than what we tought. WITHOUT training it specificly on search algorithms

## 2026-12-10T20:39:59.366Z
we can also do research towards SubQ Savant its an llm with a different architecture maybe we can use this architecture without the llm part. and yes we are now focusing on fast qualitful iterations, so no more hour runs thanks.

## 2026-12-10T21:15:32.388Z
dammit this is taking long again

## 2026-12-10T21:29:49.213Z
but is quicksort good enough, we need to figure out differnt tasks, with different inputs and outputs, different inputs and output requirment will have different optimisation things giong on that it would have to figure out. Please go further than traditional things. figure out really clever solutions, ti should find these clever things. then additionally, i want to keep running to figure out how far we can go, can we invent different things. and we need to make it fast this model. lets figure out those things.

## 2026-12-10T21:34:41.117Z
yes continue iteration filling the gaps there are left for our architecture

## 2026-12-10T21:48:09.486Z
figure a way where intuition helps massively a real breaktrough.

## 2026-12-10T22:46:58.911Z
i don't know what to believe, i dont even understand what your edoing anymore, be honest how youre doing it. cuz does it even make sense to do this taking into account the bigger picture?

## 2026-12-10T22:49:15.936Z
but like does it work automenous, or are we cheating? do we cheat in any way? cuz the real goal is here not a retrieval system, the goal is here not a print code test. or whatever other cheat or shortcut we want to take
and if i hear one more time that nothing works but the checker then im gonna cry, is it the only thing we can do for gods sake??

## 2026-12-10T23:10:33.831Z
i will probably not let tonight do some tasks. because i think this weekend we have to focus on architecture, i don't know where we are and it feels like we haven't made anything, we have some results across so much tests, but barely any of them mean anything. don't you think it would be good for us to have some decent soon? i still don't see anything that could be remotely used in the usecase i wanted

## 2026-12-10T23:11:51.282Z
okay before we make the full architecture, are there gaps we need to research or test before making the research document/page?

## 2026-12-11T08:41:14.499Z
maybe interesting to do research about is yann lecun. about worldviews how after enough data is there, the worldview connections are roughly the same. The paper is proving and improving the platonic representation hypothesis with JEPAs. could be intesrting

## 2026-12-11T08:43:09.358Z
read the whole paper, and then make markdowns of it. then do the tests that might fix our gap.

## 2026-12-11T10:24:21.267Z
what else can you do as research before i take over tonight after work? is there any research papers that might be useful? are there any paths you want to test?

## 2026-12-11T10:26:33.908Z
ok do research on all papers you sugested, but also search for more smaller papers, more interesting papares, search on popular forums or youtube channels such as better stack they give alot of interesting facts.. i think we can find alot of fun stuf there. do alot of research towards them. then at the same time do the tests

## 2026-12-11T11:12:07.444Z
go

## 2026-12-11T12:17:11.413Z
go continue

## 2026-12-11T13:50:13.746Z
resume

## 2026-12-11T15:08:19.278Z
are there any open gaps that are not related to the current architecture but rahter a good research? cuz we will likely assemble all facts adn things that work togheter later to write a better architecture it would be good to investigate those things instead of improving the current architecture

