"""Convert only the pinned local research heads to named tensors for small inference."""
from language import *
def export():
    pins=load(I/'conditional/paired-lock.json')
    for key,h in pins.items():assert sha(I/'conditional'/key)==h
    paths={'paired':I/'conditional/paired.pt','open':I/'assurance/doubt.pt','stable':I/'linked/cross-effects.pt'}
    data={}
    for key,file in paths.items():
        state=torch.load(file,map_location='cpu',weights_only=True)
        if key=='paired':state=state['paired']
        if key=='stable':state=[state]
        for j,net in enumerate(state):
            for name,v in net.items():data[f'{key}.{j}.{name}']=v
    file=CACHE/'anchors.safetensors'
    if file.exists():
        z=load_file(str(file))
        assert set(z)==set(data)and all(torch.equal(z[k],data[k])for k in data)
    else:save_file(data,str(file))
    put(ROOT/'anchor-lock.json',dict(inputs={k:sha(v) for k,v in paths.items()},heads=sha(file),source=sha(ROOT/'save_anchors.py')))
    print(len(data),file.stat().st_size)
if __name__=='__main__':
    assert __debug__
    export()
