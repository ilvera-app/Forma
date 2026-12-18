"""Only a temporary local mbox. Never connects, addresses a real recipient, or sends mail."""
import mailbox,hashlib,random,datetime,email.utils,re
from email.message import EmailMessage

def make(path):
    card=dict(file='lib/order.py',body='return sorted(keys)',reference='sort keys',person='lane@example.invalid',instant=1620900481)
    change=dict(file='lib/tax.py',body='return total',reference='total invoice',person='tess@example.invalid',instant=1613883951)
    start=dict(file='lib/filter.py',body='return rows',reference='truncate',person='jin@example.invalid',instant=1620500551)
    calibration=[start]+[dict(start,**{k:change[k]}) for k in card]
    cards=calibration+[card]+[dict(card,**{k:change[k]}) for k in card]+[card]
    order=list(range(len(cards)))
    random.Random(170).shuffle(order)
    box=mailbox.mbox(path,create=True)
    try:
        for i in order:
            c=cards[i]
            msg=EmailMessage()
            msg['From']=c['person']
            msg['Date']=email.utils.formatdate(c['instant'],usegmt=True)
            msg['Subject']=c['reference']
            msg['X-Path']=c['file']
            msg['X-Priority']=str(i%7)
            msg.set_content(c['body'])
            box.add(msg)
        box.flush()
    finally:box.close()
    return calibration,card,[str(order.index(i)) for i in range(len(order))]

def observe(path):
    box=mailbox.mbox(path,create=False)
    try:
        result={}
        for i,message in enumerate(box):
            fields=dict(message.items())
            fields['Date']=int(email.utils.parsedate_to_datetime(fields['Date']).timestamp())
            fields['content']=message.get_payload(decode=True).decode('ascii').rstrip('\n')
            result[str(i)]={hashlib.sha256(('opaque/'+k).encode()).hexdigest()[:20]:v for k,v in fields.items()}
        return result
    finally:box.close()

def independent(path):
    # Parse this fixture directly without the library used by the observer.
    records={}
    raw=path.read_bytes().replace(b'\r\n',b'\n')
    for i,block in enumerate(re.split(rb'^From [^\n]*\n',raw,flags=re.M)[1:]):
        header,body=block.split(b'\n\n',1)
        fields=dict(line.split(': ',1) for line in header.decode('ascii').splitlines())
        dt=datetime.datetime.strptime(fields['Date'],'%a, %d %b %Y %H:%M:%S %z')
        records[str(i)]=dict(person=fields['From'],instant=int(dt.timestamp()),body=body.decode('ascii').rstrip('\n'),
                        reference=fields['Subject'],file=fields['X-Path'])
    assert len(records)==13
    return records
