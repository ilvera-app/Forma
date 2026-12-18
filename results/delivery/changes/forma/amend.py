"""A change in a program is an intervention on its internal expression and data-flow graph.

Keep names for reprinting. The numerical reader gets roles, not task names, files
or vocabulary. All proposals are single, reversible differences from a fixed base.
No program evaluated here. The runtime has a separate, restricted measurement path.
"""
from __future__ import annotations

import ast
from collections import Counter,defaultdict
from dataclasses import dataclass
from functools import cached_property
from itertools import combinations
import math
import re
import warnings
import numpy as np
from .paths import key,require,digest
from .project import parse_python
from .mind import features

OP={ast.Add:"+",ast.Sub:"-",ast.Mult:"*",ast.Div:"/",ast.FloorDiv:"//",ast.Mod:"%",ast.Pow:"**",
    ast.LShift:"<<",ast.RShift:">>",ast.BitAnd:"&",ast.BitOr:"|",ast.BitXor:"^",ast.And:"and",ast.Or:"or",
    ast.Eq:"==",ast.NotEq:"!=",ast.Lt:"<",ast.Gt:">",ast.GtE:">=",ast.LtE:"<=",ast.In:"in",ast.NotIn:"not in",
    ast.Is:"is",ast.IsNot:"is not"}
FAMILIES=(("+","-","*","/","//","%"),("==","!=","<",">","<=",">="),("in","not in"),("is","is not"),
          ("&","|","^"),("<<",">>"),("and","or"))
CLASS={s:g for g in FAMILIES for s in g}
DUAL={a:b for x,y in [("+","-"),("*","/"),("==","!="),("<",">"),("<=",">="),("in","not in"),
                     ("is","is not"),("&","|"),("<<",">>"),("and","or")]
                     for a,b in [(x,y),(y,x)]}
RULES=("operator","name","constant","swap","retain","unit","guard","result","logic","index","sibling",
       "skip","sequence","bound","negation")
TYPES=(ast.Name,ast.Constant,ast.BinOp,ast.Compare,ast.BoolOp,ast.Call,ast.Subscript,ast.UnaryOp,
       ast.Tuple,ast.List,ast.Dict,ast.IfExp,ast.Slice,ast.Attribute)
PARENTS=(ast.BinOp,ast.Compare,ast.Call,ast.Assign,ast.Return,ast.If,ast.For,ast.While,ast.Subscript,ast.BoolOp,
         ast.Slice,ast.AugAssign,ast.comprehension,ast.UnaryOp,ast.List,ast.Tuple,ast.IfExp,ast.Expr)
MARKERS=("+","-","*","/","//","%","==","!=","<",">","<=",">=","in","not in","&","|","^","and","or",
         "0","1","-1","2","True","False","None")
K_OP={s:i for i,s in enumerate(MARKERS)}
K_RULE={s:i for i,s in enumerate(RULES)}
ROLE=("test","left","right","comparators","args","value","slice","lower","upper","iter","elt","values",
      "body","orelse","target","func")
K_ROLE={s:i for i,s in enumerate(ROLE)}
K_TYPE={t:i for i,t in enumerate(TYPES)}
K_PARENT={t:i for i,t in enumerate(PARENTS)}


@dataclass
class Edit:
    start:int
    end:int
    line:int
    old:str
    new:str
    rule:str
    node:ast.AST
    cost:float

    @cached_property
    def identity(self):
        return key([self.start,self.end,self.old,self.new])

    def apply(self,source):
        b=source.encode()
        require(b[self.start:self.end]==self.old.encode(),"Wrong source for edit")
        return (b[:self.start]+self.new.encode()+b[self.end:]).decode()

    def reverse(self):
        return Edit(self.start,self.start+len(self.new.encode()),self.line,self.new,self.old,self.rule,
                    self.node,self.cost)

    def brief(self):
        return dict(id=self.identity,line=self.line,old=self.old,new=self.new,type=self.rule,
                    risk=self.cost,byte_range=[self.start,self.end])


class Program:
    def __init__(self,body,target=None,cap=3000,*,whole=False):
        self.body=body
        self.raw=body.encode()
        tree=parse_python(body)
        require(tree is not None and len(self.raw)<512*1024,"Unsupported source")
        roots=[f for f in tree.body if isinstance(f,ast.FunctionDef)and (target is None or f.name==target)]
        if whole:
            require(target is None,"Choose a module or one definite function")
            self.target=tree
            tree.lineno=1
            tree.end_lineno=len(self.raw.splitlines()) or 1
        else:
            require(len(roots)==1,"Need one definite function")
            self.target=roots[0]
        self.nodes=list(ast.walk(self.target))
        require(len(self.nodes)<=cap,"Function graph outside budget")
        self.starts=[0]
        for x in self.raw.splitlines(keepends=True):self.starts.append(self.starts[-1]+len(x))
        self.parent={}
        self.field={}
        self.order={}
        self.depth={self.target:0}
        self.bindings={}
        self.params={}
        self.loops=set()
        self.parameter={}
        self.references=defaultdict(list)
        self.marks=Counter()
        self.small={0,1,-1,2}
        self.loads=Counter()
        self.definitions=defaultdict(list)
        self.shape=Counter()
        self.context={}
        for i,node in enumerate(self.nodes):
            self.shape[type(node)]+=1
            if type(node)in OP:
                self.marks[OP[type(node)]]+=1
            for role,children in ast.iter_fields(node):
                for index,n in enumerate(children if type(children)is list else [children]):
                    if isinstance(n,ast.AST):
                        self.parent[n]=node
                        self.field[n]=role
                        self.order[n]=index
                        self.depth[n]=self.depth[node]+1
            if isinstance(node,ast.arg):
                self.params[node.arg]=len(self.params)
                self.bindings.setdefault(node.arg,node.lineno)
                self.definitions[node.arg].append(node.lineno)
            if isinstance(node,ast.Name):
                if isinstance(node.ctx,ast.Store):
                    self.bindings[node.id]=min(self.bindings.get(node.id,1<<30),node.lineno)
                    self.definitions[node.id].append(node.lineno)
                    if isinstance(self.parent.get(node),(ast.For,ast.comprehension)):
                        self.loops.add(node.id)
                else:self.loads[node.id]+=1
                self.references[node.id].append(node.lineno)
            if isinstance(node,ast.Constant):
                if type(node.value)is int and abs(node.value)<=6:self.small.add(node.value)
                if type(node.value)in (bool,int)or node.value is None:self.marks[repr(node.value)]+=1
        self.actions=[]
        self.distinct=set()

    def start(self,node):
        return self.starts[node.lineno-1]+node.col_offset

    def stop(self,node):
        return self.starts[node.end_lineno-1]+node.end_col_offset

    def text(self,node):
        return self.raw[self.start(node):self.stop(node)].decode()

    def add(self,node,text,rule,cost,span=None):
        i,j=(self.start(node),self.stop(node))if span is None else span
        if not(0<=i<=j<=len(self.raw))or j-i>255 or len(text)>255:return
        old=self.raw[i:j].decode()
        if text==old or not text or "#"in old or "\n"in old or "\n"in text:return
        k=(i,j,text)
        if k not in self.distinct:
            self.distinct.add(k)
            self.actions.append(Edit(i,j,node.lineno,old,text,rule,node,cost))

    def adjacent(self,node,left,op,right,*,aug=False):
        code=OP.get(type(op))
        if code not in CLASS:return
        i,j=self.stop(left),self.start(right)
        inside=self.raw[i:j]
        token=(code+("="if aug else"")).encode()
        if b"#"in inside or inside.count(token)!=1:return
        a=i+inside.index(token)
        for replacement in CLASS[code]:
            if replacement==code:continue
            close=(code in (">","<",">=","<=") and replacement.strip("=")==code.strip("="))
            cost=.24 if close else .40 if replacement==DUAL.get(code)else .68
            value=replacement+("="if aug else"")
            self.add(node,value,"operator",cost,(a,a+len(token)))

    def swap(self,node,a,b,cost=.85):
        left,right=self.text(a),self.text(b)
        if left==right:return
        middle=self.raw[self.stop(a):self.start(b)].decode()
        if len(middle)>16:return
        self.add(node,right+middle+left,"swap",cost,(self.start(a),self.stop(b)))

    def neighborhood(self,node):
        line=node.lineno
        return sorted([n for n,i in self.bindings.items()if i<=line],
           key=lambda s:(min([abs(other-line)for other in self.references[s]]or[50]),
                         abs(self.bindings[s]-line),s not in self.params,self.bindings[s]))[:12]

    def enumerate(self,limit=2500):
        if self.actions:return self.actions
        for n in self.nodes:
            if len(self.actions)>=limit:break
            p=self.parent.get(n)
            label=self.field.get(n)
            if isinstance(n,ast.AugAssign):
                self.adjacent(n,n.target,n.op,n.value,aug=True)
                self.add(n,self.text(n.target)+" = "+self.text(n.value),"retain",1.20)
            elif isinstance(n,ast.BinOp):
                self.adjacent(n,n.left,n.op,n.right)
                self.swap(n,n.left,n.right,.76)
                for other in (n.left,n.right):
                    text=self.text(other)
                    self.add(n,"("+text+")"if isinstance(other,(ast.BinOp,ast.BoolOp))else text,
                             "retain",.88)
            elif isinstance(n,ast.BoolOp):
                for a,b in zip(n.values,n.values[1:]):
                    self.adjacent(n,a,n.op,b)
                for child in n.values:self.add(n,"("+self.text(child)+")","retain",1.)
            elif isinstance(n,ast.Compare):
                a=n.left
                for op,b in zip(n.ops,n.comparators):
                    self.adjacent(n,a,op,b)
                    a=b
            elif isinstance(n,ast.IfExp):
                self.swap(n,n.body,n.orelse,.78)
                for child in (n.body,n.orelse):
                    self.add(n,"("+self.text(child)+")","retain",1.)
            elif isinstance(n,ast.Call):
                for a,b in combinations(n.args[:5],2):
                    self.swap(n,a,b)
                if len(n.args)==1 and not n.keywords:
                    self.add(n,"("+self.text(n.args[0])+")","retain",1.32)
            elif isinstance(n,ast.UnaryOp):
                self.add(n,self.text(n.operand),"retain",.62)
            elif isinstance(n,ast.Name)and isinstance(n.ctx,ast.Load)and label!="func":
                if n.id in self.bindings:
                    for alt in self.neighborhood(n):
                        self.add(n,alt,"name",.7 if (alt in self.params)==(n.id in self.params)else .94)
            elif isinstance(n,ast.Constant):
                if type(n.value)is bool:
                    self.add(n,repr(not n.value),"constant",.26)
                elif type(n.value)is int and abs(n.value)<1000000:
                    for v in sorted(self.small|{n.value-1,n.value+1}):
                        self.add(n,str(v),"constant",.56 if abs(n.value-v)==1 else .92)
                elif n.value is None:
                    for text in ("0","False","True","[]","''"):self.add(n,text,"constant",1.2)
            elif isinstance(n,ast.Subscript)and isinstance(n.ctx,ast.Load):
                self.add(n,self.text(n.value),"retain",1.44)
                sub=n.slice
                if isinstance(sub,ast.Slice) and sub.step is None:
                    for side in ("lower","upper"):
                        bound=getattr(sub,side)
                        if bound is not None:
                            s=self.text(bound)
                            self.add(sub,(":" +s if side=="lower"else s+":"),
                                     "bound",.92)
                elif not isinstance(sub,(ast.Slice,ast.Tuple)):
                    self.add(sub,":"+self.text(sub),"bound",1.22)
                    self.add(sub,self.text(sub)+":","bound",1.22)
            if not isinstance(n,ast.expr) or getattr(n,"ctx",ast.Load()).__class__ is not ast.Load:continue
            if isinstance(n,(ast.Constant,ast.Lambda,ast.Slice,ast.JoinedStr))or label in ("func","targets","target"):continue
            if label=="test"or isinstance(p,(ast.BoolOp,ast.comprehension))and label=="ifs":
                self.add(n,"not ("+self.text(n)+")","guard",.74)
            if isinstance(n,(ast.Name,ast.BinOp,ast.Call,ast.Subscript,ast.UnaryOp)):
                if isinstance(p,(ast.Subscript,ast.Slice,ast.Compare,ast.Call,ast.Return,ast.BinOp,ast.Assign,ast.AugAssign)):
                    if isinstance(n,ast.Name)and n.id not in self.bindings:continue
                    text=self.text(n)
                    a="("+text+")"if isinstance(n,ast.BinOp)else text
                    for op in ("+","-"):
                        self.add(n,"("+a+" "+op+" 1)","unit",.89 if isinstance(p,(ast.Subscript,ast.Slice))else 1.17)
            if isinstance(p,(ast.Return,ast.Assign,ast.AugAssign))and not isinstance(n,ast.Name):
                for var in self.neighborhood(n):
                    self.add(n,var,"result",1.18)
            if isinstance(p,ast.Return):
                for text in ("0","1","False","True","[]","None"):self.add(n,text,"result",1.74)
            # Replace a whole argument with a sibling only in an expression context.
            if isinstance(p,ast.Call)and label=="args"and len(p.args)<=4 and not isinstance(n,ast.Name):
                for sibling in p.args:
                    if sibling is not n:self.add(n,self.text(sibling),"sibling",1.25)
        self.actions=self.actions[:limit]
        return self.actions


    def coordinates(self,node):
        if node in self.context:return self.context[node]
        ancestors=[]
        x=node
        while x in self.parent:
            x=self.parent[x]
            ancestors.append(x)
            if isinstance(x,ast.FunctionDef):break
        statement=next((x for x in ancestors if isinstance(x,ast.stmt)),self.target)
        def uses(n):
            return Counter(s.id for s in ast.walk(n)if isinstance(s,ast.Name))
        owner=self.parent.get(node)
        siblings=uses(owner)if owner else Counter()
        local=uses(statement)
        names=uses(node)
        left=Counter()
        if isinstance(statement,ast.Assign):
            for t in statement.targets:left.update(uses(t))
        if isinstance(statement,ast.AugAssign):
            left=uses(statement.target)
        self.context[node]=names,siblings,local,left,ancestors
        return self.context[node]

    def vector(self,a):
        n=a.node
        line=a.line
        parent=self.parent.get(n)
        touched,siblings,local,left,ancestors=self.coordinates(n)
        old,new=a.old,a.new
        before=old.rstrip("=")if isinstance(n,ast.AugAssign)and a.rule=="operator"else old
        after=new.rstrip("=")if isinstance(n,ast.AugAssign)and a.rule=="operator"else new
        def variable(t):
            locs=self.references.get(t,[])
            prior=[line-p for p in locs if p<line]
            later=[p-line for p in locs if p>line]
            refs=self.definitions.get(t,[])
            return [t in self.bindings,t in self.params,t in self.loops,self.params.get(t,-1)+1,
                  self.loads[t],len(refs),len(prior),len(later),1/(min(prior)+1) if prior else 0,
                  1/(min(later)+1)if later else 0,
                  1/(1+abs(self.bindings[t]-line))if t in self.bindings else 0,
                  siblings[t]-touched[t],local[t]-touched[t],left[t],self.marks[t]]
        other=[a.cost,line-self.target.lineno,self.target.end_lineno-line,
            (line-self.target.lineno)/max(1,self.target.end_lineno-self.target.lineno),
            self.depth.get(n,0),self.order.get(n,0),len(self.bindings),len(self.params),
            len(self.nodes),len(touched),sum(siblings.values()),sum(local.values()),
            self.shape[type(n)],self.shape[type(parent)],
            int(bool(set(siblings)-set(touched))),int(bool(set(touched)&set(left))),
            isinstance(n,(ast.Name,ast.Constant)),new==DUAL.get(old),
            old.strip("=")==new.strip("="),new.startswith("-"),old.startswith("-"),
            *[any(isinstance(t,k)for t in ancestors)for k in (ast.If,ast.For,ast.While,ast.comprehension,
                     ast.Return,ast.Compare,ast.Assign,ast.Subscript,ast.Call,ast.AugAssign)]]
        a0=variable(before)
        a1=variable(after)
        return [*a0,*a1,*other]

    def matrix(self,options):
        """Anonymized features. Plain strings and names do not leave the source adapter."""
        x=np.zeros((len(options),176),dtype="f")
        for i,a in enumerate(options):
            n=a.node
            j=0
            for vocab,label in ((K_RULE,a.rule),(K_TYPE,type(n)),(K_PARENT,type(self.parent.get(n))),
                     (K_ROLE,self.field.get(n)),(K_OP,a.old),(K_OP,a.new)):
                if label in vocab:x[i,j+vocab[label]]=1.
                j+=len(vocab)
            facts=self.vector(a)
            require(j+len(facts)<=176,"Widen the local perception frame")
            x[i,j:j+len(facts)]=facts
        x[:,j:]=np.sign(x[:,j:])*np.log1p(abs(x[:,j:]))
        return features(x)


def functional_equal(left,right):
    a,b=parse_python(left),parse_python(right)
    return bool(a and b and ast.dump(a)==ast.dump(b))


def validate(body,action):
    changed=action.apply(body)
    require(action.reverse().apply(changed)==body,"Not reversible")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:compile(changed,"preview","exec",dont_inherit=True)
        except (ValueError,SyntaxError,RecursionError,OverflowError)as err:
            raise ValueError("Invalid source")from err
    return changed
