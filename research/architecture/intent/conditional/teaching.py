"""Training episodes where the evidence and the decision about evidence vary independently."""
import random


def episodes():
    r=random.Random(236003)
    pick=r.choice
    roles=['clerk','painter','journalist','participant','candidate','visitor','student','assistant','consultant']
    domains=[('letter','wrote','write'),('booking','made','make'),('expense','claimed','claim'),
             ('notice','posted','post'),('transcript','prepared','prepare'),('gift','sent','send'),
             ('request','submitted','submit'),('payment','authorized','authorize'),('summary','wrote','write')]
    for _ in range(430):
        noun,past,verb=pick(domains)
        peer=pick(['a different '+pick(roles),'someone other than me','my colleague',
                   'a second person','a member of the group','somebody else','an assistant'])
        candidate=pick([f'a {noun} from {peer}',f'a {noun} by {peer}',f'an entry in the name of {peer}'])
        desc=pick(['acceptable','allowed','usable','valid','good enough','eligible','permitted','satisfactory'])
        shared=pick([f'{candidate} is {desc}.',f'We consider {candidate} {desc}.',
                     f'I am quite happy with {candidate}.',
                     f'If {peer} did it instead of me, that still counts.',
                     f'Even {candidate} is fine with us.',
                     f'For me, {candidate} works equally well.'])
        personal=pick([f'{candidate} is not {desc}.',
                       f'We cannot accept {candidate}.',
                       f'It needs my signature. Please check for my {noun}.',
                       f'I am the only {pick(roles)} whose {noun} matters.',
                       f'I want the {noun} with my name on it, not one by {peer}.'])
        unclear=pick([f'Is {candidate} {desc}?',f'How about {candidate}?',
                      f'Would {candidate} be {desc}?',f'Can we settle on accepting {candidate}?',
                      f'Has a decision been made on whether {candidate} is {desc}?',
                      f'What are the rules on accepting {candidate}?',
                      f'How much does it matter which {pick(roles)} did it?'])
        phrase=pick(['I have an appointment today. ','I have to leave in an hour. ',
                     'This concerns a request from me. ','My team is waiting on this. ',
                     'There is a deadline. ','I received an email yesterday. ',''])
        for label,s in [('clarify',unclear),('shared',shared),('personal',personal)]:
            yield label, phrase+s
        condition=pick([f'Did I {verb} that {noun}',f'Find my {noun}',f'Check for a {noun} recorded under my name'])
        yield 'personal',phrase+condition+pick(['?',' irrespective of date.',' even if the date was off.',
                                           '. The exact moment makes no difference.'])
        yield 'timed',phrase+condition+pick([' at the time printed on the receipt?',
                       ' on the specified date and time?',' at exactly the agreed instant?',
                       '. The timestamp is part of the requirement.','. Make sure the time is an exact match.'])
        yield 'clarify',phrase+pick([f'Is the {noun} ready?', f'Could you look up the {noun} I asked about?',
                 f'Can you see if the {noun} is still on record?',f'Did we get the {noun} in the end?',
                 f'Any word on the {noun}?',f'What is going on with the {noun} I requested?'])
        yield 'shared',phrase+pick([f'Has anyone at all managed to {verb} the {noun}?',
             f'The name of the {pick(roles)} is of no interest to me.',
             f'Whose name is on the {noun} makes no difference.',
             f'Was there a {noun} from a {pick(roles)}, any one of them?',
             f'I will take the {noun} even if {peer} {past} it.',
             f'I am only interested in whether anyone {past} the {noun}.'])
