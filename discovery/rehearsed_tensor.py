"""Train continuously past failed admissions. Keep a working neural student and a protected teacher."""
from .tensor_process import TensorProcess,F,torch
from .interaction_stream import verified
from forma.paths import require,atomic
import io,copy

class Rehearsed:
    def __init__(self,anchors,seed=22033):
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(seed)
            self.teacher=TensorProcess()
        self.student=copy.deepcopy(self.teacher)
        self.opt=torch.optim.AdamW(self.student.parameters(),lr=.004)
        self.guard=[verified(v)for v in anchors]
        self.seen=0
        self.log=[]
        self.memory=[]
        self.rng=torch.Generator().manual_seed(seed)

    @torch.no_grad()
    def state_of(self,net):
        v=torch.cat([net(x,y,q)*z for x,y,q,z in self.guard])
        return (v>0).all(-1),float(F.softplus(-v).mean())

    def draw(self,n):
        return int(torch.randint(n,(1,),generator=self.rng))
    def step(self,loss):
        self.opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(self.student.parameters(),1.)
        self.opt.step()

    def update(self,batches):
        protected,old=self.state_of(self.teacher)
        count=self.seen
        masks=protected.split([len(t[0])for t in self.guard])
        def margin(i):
            x,y,q,z=self.guard[i]
            p=self.student(x,y,q)*z
            return (.5-p).relu().square().mul(masks[i][:,:,None]).mean()
        for i,batch in enumerate(batches):
            row=verified(batch)
            if not self.log:self.opt.param_groups[0]["lr"]=.006
            else:self.opt.param_groups[0]["lr"]=.0015/(1+.08*len(self.log))
            x,y,q,z=row
            loss=F.softplus(-self.student(x,y,q)*z).mean()
            if self.memory and i%2==1:
                a,b,c,d=self.memory[self.draw(len(self.memory))]
                loss=loss+.5*F.softplus(-self.student(a,b,c)*d).mean()
            loss=loss+4*margin(i%len(masks))
            self.step(loss)
            self.seen+=len(x)
            if len(self.memory)<32:self.memory.append(row)
            else:
                j=self.draw(max(32,self.seen//len(x)))
                if j<32:self.memory[j]=row
        require(self.seen>count,"empty proposal")
        # Restore positive margins with a fixed amount of rehearsal. The
        # never-seen evaluation stream is separate from all replay and guards.
        for j in range(16):
            loss=sum(margin(i)for i in range(len(masks)))
            if loss.item()>0:self.step(loss)
        post,new=self.state_of(self.student)
        lost=int((protected&~post).sum())
        admit=not lost and new<old
        if admit:self.teacher.load_state_dict(self.student.state_dict())
        entry=dict(seen=self.seen,accepted=admit,before=int(protected.sum()),proposed=int(post.sum()),
            lost=lost,old=old,new=new)
        self.log.append(entry)
        return entry
    def save(self,path):
        buf=io.BytesIO()
        torch.save(dict(teacher=self.teacher.state_dict(),student=self.student.state_dict(),
            opt=self.opt.state_dict(),guard=self.guard,seen=self.seen,log=self.log,
            replay=self.memory,rng=self.rng.get_state()),buf)
        atomic(path,buf.getvalue())
    @classmethod
    def load(cls,path):
        s=torch.load(path,map_location="cpu",weights_only=True)
        m=cls(s["guard"])
        m.teacher.load_state_dict(s["teacher"])
        m.student.load_state_dict(s["student"])
        m.opt.load_state_dict(s["opt"])
        m.memory=s["replay"]
        m.seen=s["seen"]
        m.log=s["log"]
        m.rng.set_state(s["rng"])
        return m
