"""Training data only. No imports from the inference or grading harness."""
import random
from scopes import examples
from doubt import training_rows

TOPICS = [('poem','composed','compose'),('review','wrote','write'),('booking','made','make'),
          ('deposit','made','make'),('report','submitted','submit'),('order','placed','place'),
          ('donation','gave','give'),('approval','issued','issue')]
PROMPTS = {
'personal': """Are my initials against the @?
Is there a @ in my name?
Whose @ was it, mine?
That @, did I # it?
Can you tell if I was the one responsible for the @?
I only need evidence of my own part in the @.
I am checking whether I % the @ myself.
Did the @ originate with me?
A @ from somebody else does not help. It has to be mine.
I'm not counting another person's @.
I want the one with me listed.
Is the account on the @ my account?
I did it under my own login. Can you verify that?
Look at the @ and confirm it was I who did it.
Does the @ carry my details?
I need proof of my involvement irrespective of time.
I'm interested in my contribution. I can live with a delay.
My @ can be early or late.
Only I count here. The timestamp is irrelevant.
Even if the hours differ, was this @ my work?
Do you see the @ I %?
Search for a @ bearing my identity.
I cannot recall whether it was me who % that @.
Show me the @ I % under my login.
Was I credited with the @ or was that someone else?
I'm asking about the @ that came from my address.
Could you establish whether the author of the @ was me?
The @ must be under my username, but ignore the clock.
I may have sent that @ weeks later. Is it in my name?
I'd like to verify the @ is associated with my user ID.
Which one of us did it? I'm looking to see if it's mine.""",
'shared': """It's fine if another user did it.
It doesn't have to be my @.
I'm after a @ from anybody on staff.
I am not checking attribution. Any user can have done it.
I need a @, whoever did it.
Did anyone on the list # a @?
What matters is that someone % a @.
Have we got a @ from someone, anyone?
Could be their @ or mine.
I am equally happy with a @ from someone else.
I'm happy to include another person's @.
Whatever the name on the @, it counts.
The identity on the @ is immaterial.
I'm not fussy about who % it.
A colleague's @ would be just as good.
Let's disregard the names when checking the @.
It makes no difference to me who did it.
Please include the whole team's work.
Any of the accounts will do.
I'll take the @ even from a different login.
It's irrelevant which user % this @.
Count everyone's @, including my own.
The person behind the @ is unimportant here.
Was there a @ under any name at all?
I don't require it to be my own @.
Can you find the @? All accounts are eligible.
A machine or a human may have done it. Either way is fine.
No need to check the username.
Check all identities, mine included.
A @ by another employee is fine too.
No restriction on whose @ it was.""",
'timed': """Does my @ line up to the second?
Both my name and the exact moment need to agree.
A @ from me even a second later isn't good enough.
Can you find my @ at the agreed instant?
Does that @ have my ID and the very same timestamp?
My own @ on the dot, please.
I'm checking the exact date and time as well as my account.
I have to prove I % that @ when the clock read exactly that.
Is my @ stamped with the time we recorded?
Can you verify my @ down to the second?
I need that particular @ of mine with the precise time intact.
My login alone is insufficient. Verify the timestamp too.
Check if I % the @ right then.
Was it I who % the @ at the very moment shown?
Only my @ at precisely that time counts.
Check the writer was me and the recorded time matches.
Check the date on my @ as well.
I'm looking for the @ I % then, exactly.
My @ must match the specified second.
I want my name and the clock reading to be identical to what I gave you.
Is the time on my @ correct to the last second?
Check my identity and the time of the @ together.
I need the @ I % at the moment indicated, no leeway.
At that exact point in time did I # the @?
Does the @ match my credentials and that exact time?
Find my @. If it's late I can't use it.
Who made it and when? I need it to be me and match that instant.""",
'clarify': """Did the @ go through?
Did that @ ever get recorded anywhere?
Is the @ there?
Is there a matching @?
I need to know about the @.
Can I get a status update?
Did it work?
Is the job done?
Any progress with the @?
What happened to the work I requested?
I asked for a @ earlier. How did it go?
I put the request in last week. Has anything come of it?
Was there an entry for the @?
Could you see if it went through for me?
What did the system record for that @?
I need evidence we can move on.
Are we in good shape?
Can you look into it on my behalf?
Was a @ saved?
Was the right thing recorded?
I'm responsible for checking the @. Has it happened?
I was given this @ to follow up.
Does the @ meet the requirements?
I wonder if a colleague's @ would be enough.
We haven't agreed who can do it.
Should we accept a @ even from another person?
Do we care what time it was?
I'm weighing up if any @ should qualify.
Is a @ under another name a problem?
Can a different account be accepted?
Are we allowing a @ from a teammate?
I'm undecided on this @.
Which account should I count?
I haven't worked out if this @ has to be in my name.
What was I supposed to ask for on the @?
Would my own @ need precisely the right timestamp?"""
}


def lessons():
    rng = random.Random(56371)
    old = examples()
    result = list(old)
    result.extend(('clarify', text) for doubtful, text in training_rows() if doubtful)
    for noun, past, verb in TOPICS:
        for label, block in PROMPTS.items():
            for prompt in block.splitlines():
                text = prompt.replace('@',noun).replace('%',past).replace('#',verb)
                result.append((label, text))
                prefix = rng.choice(['I asked for that @. ', 'I have a question. ', 'Can you help me? ',
                                     'My manager is asking about the @. ', 'That @ was slow. ', 'For the audit, '])
                result.append((label, prefix.replace('@',noun) + text))
    return list(dict.fromkeys(old)),list(dict.fromkeys(result))
