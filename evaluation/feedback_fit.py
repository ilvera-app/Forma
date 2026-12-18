from evaluation.intent_field_trial import *
from discovery.consequence_gate import Gate,Coupled,Forecast,training_batch
import io
def fit():
    torch.set_num_threads(3)
    torch.manual_seed(3117)
    gate=Gate()
    model=Forecast(weights("metric",3000,Metric),weights("coupled",2400,Coupled),gate)
    opt=torch.optim.AdamW(gate.parameters(),lr=.007)
    for j in range(500):
        with torch.no_grad():
            x,y,q,target=training_batch(20,[32,64][j%2],[8,10,12][j%3])
            feat=model.signals(x,y,q)
        v=gate(feat)
        loss=torch.nn.functional.softplus(-v*target).mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
    data=io.BytesIO()
    torch.save(gate.state_dict(),data)
    path=P/"gate/500.pt"
    atomic(path,data.getvalue())
    seal(D/"gate/500.json",dict(files=[sha(__file__),sha(HOME/"discovery/consequence_gate.py")],sha=sha(path)))
if __name__=="__main__":fit()
