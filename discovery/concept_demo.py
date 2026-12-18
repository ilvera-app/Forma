"""Replay one complete six-episode sequence using the saved checkpoint."""
from .neural_mind import NeuralMind
from .concept_lifetime import episode,A
from forma.paths import read,HOME
import torch,numpy as np,sys

def main():
    torch.set_num_threads(2)
    number=int(sys.argv[1])if len(sys.argv)>1 else 0
    seed=read(HOME/"results/neural_core/lifetime/trial.json")["seeds"][number]
    brain=NeuralMind()
    print("Episode    Agreement    Reuse    Actions    Preserved    Goal reached")
    for j in range(6):
        (x,y,r,start),step,rate=episode(seed,j)
        info=brain.observe(x[None],y[None],r[None])
        a,b=brain.two_steps(start[None],A)[0]
        # Only the independent evaluator executes the plan.
        mid=step(np.r_[start,A[a]][None])
        end=step(np.r_[mid[0],A[b]][None])
        safe=rate(mid)[0,1]>0 and rate(end)[0,1]>0
        ok=safe and rate(end)[0,0]>0
        score="  -"if j==0 else f'{info["agreement"][0]:.1%}'
        print(f'{j+1:>5}      {score:>8}      {str(info["retained"][0]):5}    {a:2},{b:2}      {str(safe):5}        {str(ok):5}')
if __name__=="__main__":main()
