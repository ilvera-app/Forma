"""Within-task evidence for alternative choices. No model confidence or task identifier."""
import numpy as np
from . import focus_confidence as c

def inputs(terms,rows,policy):
    x,n=c.describe(terms,rows,policy)
    # Restrict small-sample learning to shared features rather than operator IDs.
    d=len(rows[0][0])
    extra=np.array([[len(t.roles)==d,not t.args,len(t.args)>1,t.size==2,t.size>=4,
                     t.text.count("x")-len(t.roles),t.text.count("bool("),t.text.count("int("),
                     t.text.count("["),t.text.count(".")]for t in terms],dtype="f")
    return np.column_stack((x[:,[0,1,2,3,4,5,6,11,12,13,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30]],extra)),n

def predict(x,model):
    return (np.clip((x-model["mean"])*model["scale"],-3.,3.)@model["weights"]).reshape(-1)
