"""Offline view of a verified nested derivation. No server, imports or hand-entered tables."""
from .growth_owner import OUT
from .growth_audit import proof
from forma.paths import read,key,canonical,require,atomic

def build():
    library=read(OUT/"language.json")
    tables={key(t):t for t in library["tables"]}
    examples=[]
    for i in read(OUT/"audit.json")["nested"]:
        case=read(OUT/f"predictions/{i:02}.json")["rows"]["recursive"]
        p=case["proof"]
        t,depth=proof(p,tables)
        require(depth==2 and t==case["code"]["delta"],"Not a verified composition")
        examples.append(dict(index=i,code=case["code"],a=p["projections"],b=p["right"]["projections"],
            sizes=[len(tables[k["id"]]) for k in (p["left"],p["right"]["left"],p["right"]["right"])]))
    html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Inside a learned operation · Forma</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;max-width:930px;padding:5vw 20px;color:#192f34;background:#f4f3ee;font:17px/1.5 system-ui}
header,.row,.keys{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
small,label{font:600 13px ui-monospace,monospace;text-transform:uppercase;letter-spacing:1px}
h1{font:500 clamp(36px,6vw,62px)/1.1 Georgia;margin:30px 0 12px}p{max-width:72ch}button,select{font:inherit;border:1px solid #456463;border-radius:8px;padding:9px 16px;background:white;color:inherit;cursor:pointer}
.keys{justify-content:flex-start}.keys button:nth-child(-n+4){background:#174548;color:white}button:hover{box-shadow:0 0 0 3px #79c4b8}
section{margin:22px 0;padding:24px;background:white;border-radius:16px;border:1px solid #d5dad3}.box{background:#e3efeb;flex:1;padding:13px;border-radius:9px;min-width:120px}.box b{display:block;font:500 32px Georgia}.mid{margin:14px 0 14px 33%;background:#c9e6df}
.last{background:#164548;color:white}output{color:#f7d184;font-size:26px}#trace{font:16px monospace;overflow-wrap:anywhere;min-height:28px;margin:18px 0}a{color:#13645a}footer{font-size:15px}
</style><header><small>Forma / Mathematics / 01</small><label>Proof <select id="pick"></select></label></header>
<h1>Inside a learned operation</h1>
<p>Choose a symbol to move three learned components at once. The second and third form a new operation. Combining it with the first gives the final state and a yes or no answer.</p>
<div class="keys"><button>A</button><button>B</button><button>C</button><button>D</button><button>Undo</button><button>Reset</button></div>
<div id="trace"></div><section aria-live="polite"><div id="parts" class="row"></div><div class="box mid" id="mid"></div><div class="box last row"><span id="last"></span><output id="out"></output></div></section>
<p>Try the same symbols in another order. These particular operations commute. The state numbers are local identifiers. They carry no ranking.</p>
<footer>These 22 examples come from a frozen 96-task study. Every displayed prediction agrees with its reference on all finite inputs. The recursive library alone solved 46 tasks and withheld 50. <a href="README.md">Study notes</a> · <a href="audit.json">Audit</a></footer>
<script>
const data=DATA,el=id=>document.getElementById(id),pick=el("pick");
let seq=[0,3,1,1,2];
data.forEach((v,i)=>pick.add(new Option('Case '+v.index,i)));
function show(){
 const d=data[Number(pick.value)],q=seq.reduce((s,j)=>d.code.delta[s][j],0),m=d.a[1][q];
 const states=[d.a[0][q],d.b[0][m],d.b[1][m]];
 const box=(label,state,size)=>'<small>'+label+' · '+size+' states</small><b>q'+state+'</b>';
 el("parts").innerHTML=states.map((s,i)=>'<div class="box">'+box("Factor "+(i+1),s,d.sizes[i])+'</div>').join("");
 el("mid").innerHTML=box("2 + 3 combined",m,new Set(d.a[1]).size);
 el("last").innerHTML=box("All three",q,d.code.delta.length);
 el("out").textContent=d.code.output[q]?"Yes":"No";
 el("trace").textContent=seq.map(j=>"ABCD"[j]).join(" ")||"Empty input";
}
document.querySelectorAll("button").forEach((b,j)=>b.onclick=()=>{if(j<4)seq.push(j);else if(j===4)seq.pop();else seq=[];show()});
pick.onchange=show;show();
</script></html>"""
    atomic(OUT/"inspect.html",html.replace("DATA",canonical(examples).decode()).encode("utf-8"))

if __name__=="__main__":build()
