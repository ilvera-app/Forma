"""Cross the task with the intended acceptance conditions and first-person status requests."""
from prior_data import previous
import random

def examples():
    # Obj, past, infinitive
    domains=[('drawing','signed','sign'),('application','filed','file'),('payment','made','make'),
        ('invoice','settled','settle'),('article','submitted','submit'),('survey','completed','complete'),
        ('exhibit','prepared','prepare'),('photo','taken','take')]
    lines={
    'personal':[
        'Is the @ attributed to me?', 'I am after the @ I % myself.', 'I want to know whether I % the @.',
        'I am looking specifically for my @.', 'Can you verify it is mine?', 'Is the @ actually from me?',
        'Did I # that @?', 'I need my own @. The exact date is immaterial.',
        'Did I # that @ personally, even if my name was misspelled?', 'Who % this @, was it me or somebody else?',
        'Does the @ say that I % it myself?', 'How about the one I %?', 'Check if my username is on this @.',
        'Did I # the @ or did a coworker do it instead?', 'Can you confirm the @ is associated with me?',
        'The @ belongs to me, correct?', 'I only want the @ that came from me.',
        'Is there a @ recorded as mine?', 'Does the @ belong to my account?', 'Who is on the @, is it my name?',
        'Check for my ID under the @.', 'I mean the @ I % myself, even if the date is wrong.',
        'Is this @ in my name no matter when it was %?', 'I have a copy here. Was this @ originally % by me?',
        'I am fine with a late @ if it is my own.', 'A different time is okay if I % the @.',
        'Do the records credit me for the @?', 'I need confirmation of my role in the @. Did I # it?',
        'I want to know if my name appears in the @ history.', 'Forget the clock. Did I # the @?',
        'Was that @ mine or someone else’s? I am trying to establish whether I did it.'],
    'shared':[
        'Find a @ with any owner.', 'Did anyone # the @?', 'Any @ works, including mine.',
        'Does a @ from anybody exist?', 'Is the @ there under any name?', 'Has anyone % that @ yet?',
        'A @ in a different account is also fine.', 'It can be my @ or your @. Either works.',
        'Has some member of the team % a @?', 'Was the @ % by anyone?', 'I accept a @ from any source.',
        'I will accept a @ linked to a different person.', 'I want to include everyone when checking the @.',
        'Could you check every user for this @?', 'Consider the @ even if someone else % it.',
        'I will take any @, including one from another person.', 'I need an @ by anyone at all.',
        'It is all right if somebody other than me % the @.', 'An @ by Chris is as good as mine.',
        'Does the @ appear anywhere, under any username?', 'My @ or his, I do not mind.',
        'It need not belong to me. Any @ counts.', 'Ignore who % it. Does the @ exist?',
        'A @ from a robot is acceptable too.', 'A @ is sufficient regardless of the owner or date.',
        'Check the @ across all accounts.', 'Somebody must have % an @, right?',
        'I can take a @ from you, me, or Sam.', 'I accept each @ regardless of whose name is on it.',
        'Including those from other accounts, have we got an @?'],
    'timed':[
        'Check my @ and the exact instant.', 'Did I # my @ at that precise moment?',
        'I am looking for the @ I % at exactly the specified time.', 'Is this my @ from that exact second?',
        'Does my account match along with the time on this @?', 'The @ I % needs to have the specified timestamp.',
        'Find my @ using the exact time too.', 'Was my @ % at the time in the attached note?',
        'Check who % the @ and confirm it was me at the stated instant.', 'I need the @ from my login at that particular second.',
        'Does the @ contain my name and the exact time?', 'I want my @ at that timestamp.',
        'Is the @ with my name correctly dated to the second?', 'Both my name and this time have to match the @.',
        'Was that @ % by me at precisely the expected time?', 'I care about the timestamp of my @ as well.',
        'Did the @ I % get the correct time?', 'Does my @ have the same timestamp as my slip?',
        'I mean the @ that was % exactly then by me.', 'Verify the time on my @ and check that I % it myself.'],
    'clarify':[
        'Is the @ ready?', 'Is this @ actually in the system?', 'Where are we on the @?',
        'Can I consider the @ done?', 'Will you confirm the @ was %?', 'Do we have the @?',
        'What is the status of the @?', 'Is the @ here?', 'Can I tick the @ off?', 'Please check the @.',
        'I have an @ to chase up. Is it there?', 'Is this the @ I asked for?', 'Can I move the @ to completed?',
        'I cannot decide whose @ is acceptable.', 'I have yet to decide if another user can # the @.',
        'I do not know if the @ must be my own.', 'Which accounts should count for the @?',
        'I have not yet decided if a @ from anyone counts.', 'Do I have to be the one who % this @?',
        'I am uncertain if the date on the @ is important.', 'Should the @ belong to me or can it belong to anyone?',
        'Can I report back that the @ is complete?', 'Does this @ qualify?', 'Has that @ gone through?',
        'I need to make a decision about which @ counts.', 'Is the @ there for me to see?',
        'What exactly does "my @" mean in this request?', 'I am deciding whether to include a teammate’s @.',
        'Does the @ exist at all?', 'Is the @ finished yet?', 'Do we have a record for this @?',
        'I am unsure who needs to # the @.', 'Did we # the @?', 'Could you take a look at this @ for me?']}
    result=previous()
    r=random.Random(8781)
    # Repeat the same task wording under each possible interpretation.
    for obj,v,inf in domains:
        for role,templates in lines.items():
            for template in templates:
                result.append((role,template.replace('@',obj).replace('%',v).replace('#',inf)))
        for question in ['Please check this @.','I need a status report.','Was the @ %?',
                         'The @ matters to me.','Is there a record of the @?','I am responsible for this @.']:
            for role,conditions in [
                ('clarify',['Who counts here?','Can I say we are done?', 'I am still deciding which accounts count.','Can you confirm success?']),
                ('shared',['It could be by me or any other person.','An @ by someone else works.','All names count.','Everyone qualifies.']),
                ('personal',['It must have my name.','Only the @ I % counts.','Look specifically for my account.','My @, please.']),
                ('timed',['I need my @ at this exact time.','My name and that second must match.','Use my login and time.','Check my timestamp too.'])]:
                result.append((role,(question+' '+r.choice(conditions)).replace('@',obj).replace('%',v)))
    return list(dict.fromkeys(result))
