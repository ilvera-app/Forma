"""Pure, bounded operations at the language boundary. There is no dynamic dispatch.

The learned index may choose which operations belong together. Its symbolic
vocabulary is supplied. Every variant has explicit types and a printing rule.
"""
from __future__ import annotations

from dataclasses import dataclass
import operator

from .concepts import INT,REAL,TEXT,BOOL,ITEMS,KINDS,COLLECTION,Outside,value,kind,LIMIT


@dataclass(frozen=True)
class Primitive:
    fn: object
    inputs: tuple
    returns: str | None
    style: str
    syntax: str
    builtins: tuple

    def format(self,parts):
        if self.style=="call":return self.syntax+"("+", ".join(parts)+")"
        if self.style=="method":return f"({parts[0]}).{self.syntax}("+", ".join(parts[1:])+")"
        return self.syntax.format(*parts)


I,T,B,L,N=(INT,),(TEXT,),(BOOL,),(ITEMS,),(INT,REAL)
API={}


def add(label,fn,inputs,out,style,syntax,*used):
    API[label]=Primitive(fn,inputs,out,style,syntax,(syntax,)if style=="call"else used)


def span(*args):
    r=range(*args)
    if len(r)>512:raise Outside("Range budget")
    return list(r)


def repeat(a,b):
    if b.bit_length()>16 or len(a)*b>(LIMIT if type(a)is str else 512):
        raise Outside("Replication budget")
    return a*b


def changes(a,b,c):
    if len(a)+a.count(b)*(len(c)-len(b))>LIMIT:raise Outside("Replacement budget")
    return a.replace(b,c)


def character(i):
    if 0xd800<=i<0xe000:raise Outside("No surrogate characters")
    return chr(i)


def precision(a,b):
    if abs(b)>32:raise Outside("Precision budget")
    return round(a,b)


def to_integer(a,b):
    if len(a)>256:raise Outside("Radix budget")
    return int(a,b)


def left(a,b):
    if not 0<=b<=128:raise Outside("Shift budget")
    return a<<b


def right(a,b):
    if not 0<=b<=128:raise Outside("Shift budget")
    return a>>b


add("bool",bool,(KINDS,),BOOL,"call","bool")
add("float",float,((INT,REAL,TEXT,BOOL),),REAL,"call","float")
add("ord",ord,(T,),INT,"call","ord")
add("chr",character,(I,),TEXT,"call","chr")
add("bin",bin,(I,),TEXT,"call","bin")
add("hex",hex,(I,),TEXT,"call","hex")
add("oct",oct,(I,),TEXT,"call","oct")
add("digits",to_integer,(T,I),INT,"call","int")
add("round",round,(N,),INT,"call","round")
add("round_to",precision,(N,I),None,"call","round")
add("pieces",list,(COLLECTION,),ITEMS,"call","list")
for tag,fn in [("capitalize",str.capitalize),("swapcase",str.swapcase),("casefold",str.casefold),
               ("title",str.title),("lstrip",str.lstrip),("rstrip",str.rstrip)]:
    add(tag,fn,(T,),TEXT,"method",tag)
for tag,fn in [("isupper",str.isupper),("islower",str.islower),("isdigit",str.isdigit),
               ("isdecimal",str.isdecimal),("isspace",str.isspace),("isnumeric",str.isnumeric),
               ("isalpha",str.isalpha),("isalnum",str.isalnum),("isascii",str.isascii)]:
    add(tag,fn,(T,),BOOL,"method",tag)
add("strip_set",str.strip,(T,T),TEXT,"method","strip")
add("lstrip_set",str.lstrip,(T,T),TEXT,"method","lstrip")
add("rstrip_set",str.rstrip,(T,T),TEXT,"method","rstrip")
add("index",lambda a,b:a.index(b),(COLLECTION,KINDS),INT,"method","index")
add("find",str.find,(T,T),INT,"method","find")
add("rfind",str.rfind,(T,T),INT,"method","rfind")
add("split",str.split,(T,T),ITEMS,"method","split")
add("replace",changes,(T,T,T),TEXT,"method","replace")
add("bit_length",int.bit_length,(I,),INT,"method","bit_length")
add("bit_count",int.bit_count,(I,),INT,"method","bit_count")
add("shift_left",left,(I,I),INT,"expr","({0} << {1})")
add("shift_right",right,(I,I),INT,"expr","({0} >> {1})")
add("complement",operator.invert,(I,),INT,"expr","(~{0})")
add("span",span,(I,I),ITEMS,"expr","list(range({0}, {1}))","list","range")
add("by",span,(I,I,I),ITEMS,"expr","list(range({0}, {1}, {2}))","list","range")
add("repeat",repeat,(COLLECTION,I),None,"expr","({0} * {1})")
add("window",lambda a,b,c:a[b:c],(COLLECTION,I,I),None,"expr","({0})[{1}:{2}]")
add("stride",lambda a,b:a[::b],(COLLECTION,I),None,"expr","({0})[::{1}]")
add("single",lambda a:[a],((INT,REAL,BOOL,TEXT),),ITEMS,"expr","[{0}]")
add("duo",lambda a,b:[a,b],((INT,REAL,BOOL,TEXT),)*2,ITEMS,"expr","[{0}, {1}]")


def operation(label,count):
    if type(label)is not str or label not in API or len(API[label].inputs)!=count:
        raise Outside("Undefined interface")
    return API[label]


def run(label,args):
    v=operation(label,len(args))
    if any(kind(x)not in allowed for x,allowed in zip(args,v.inputs)):
        raise Outside("Unsupported signature")
    try:
        return value(v.fn(*args))
    except (ValueError,TypeError,ArithmeticError,IndexError)as exc:
        raise Outside(str(exc))from None
