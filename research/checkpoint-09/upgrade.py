from pathlib import Path
src=Path('model_v1.py').read_text()
src=src[:src.index('def render')]+src[src.index('class Engine'):]
src=src.replace("if kind=='fixed':","""large=kind.startswith('big')
        if kind in ('fixed','bigfixed'):""").replace('stable\')[:2048]',"stable')[:(8192 if large else 2048)]").replace('[:32]\n            extra','[:(64 if large else 32)]\n            extra').replace('[:1024]]','[:(4096 if large else 1024)]]').replace('size=(count,depth)','size=(count*(4 if large else 1),depth)').replace("kind=='blind'","kind in ('blind','bigblind')")
src=src.replace("if kind=='guided':","if kind in ('guided','fuse'):")
src=src.replace('        H=np.vstack',"""        if kind=='fuse':
            # Learn a 4-bit truth table from evidence for each pair of retained units.
            # Ignore underdetermined completions by using majority and false for ties.
            # Only keep dependencies that actually use both inputs.
            parents=[];positions=[];costs=[]
            for depth,(h,cost,_) in enumerate(blocks[0:3]):
                keep,_,_=choose(h[:,idx],cost,y,32,True)
                parents.extend(h[keep]);costs.extend(cost[keep]);positions.extend((depth,k) for k in keep)
            P=np.array(parents);l,r=np.triu_indices(len(P),1)
            codes=P[l][:,idx]*2+P[r][:,idx].astype('i1')
            margins=np.stack([((codes==k)@(2*y.astype('i4')-1)) for k in range(4)],1)
            table=(margins>0)
            valid=((table[:,:2]!=table[:,2:]).any(1)&(table[:,::2]!=table[:,1::2]).any(1))
            table=table[valid];l=l[valid];r=r[valid]
            signed=table[np.arange(len(l))[:,None],P[l]*2+P[r].astype('i1')]
            weights=np.array(costs)
            penalty=weights[l]+weights[r]+2.6+(table.sum(1)==2)*1.5
            blocks.append((signed,penalty,('fuse',l,r,table,positions)))
        H=np.vstack""")
src=src.replace('            if kind in (\'guided\',\'fuse\'):',"""            if kind=='fuse' and k==4:
                _,l,r,table,pos=blocks[k][2]
                u,s=build(*pos[l[i]]);v,t=build(*pos[r[i]])
                return table[i][u*2+v.astype('i1')],'op'+''.join(str(int(b)) for b in table[i])+'('+s+','+t+')'
            if kind in ('guided','fuse'):""")
src=src.replace("return (H[keep]^flip[keep,None]).astype(float),weights,readout,len(H)-n","return (H[keep]^flip[keep,None]).astype(float),weights,readout,(len(H)-n if kind!='fuse' else len(H)-n-len(table)+len(P)*(len(P)-1)//2)")
src=src.replace("            ids=np.argsort(self.c","            ids=np.argsort(self.c")
Path('model.py').write_text(src)
Path('dev.py').write_text(Path('dev_v1.py').read_text().replace("['old','fixed','blind','guided']","['bigfixed','bigblind','guided','fuse']").replace('[:200]','[:120]'))

