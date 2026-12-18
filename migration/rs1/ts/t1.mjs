import { restructure } from './rules.mjs';
const t = ["or",["bin","seq",["var","c"],["str"," "]],["or",["bin","seq",["var","c"],["str","\t"]],["bin","seq",["var","c"],["str","x"]]]];
console.log(JSON.stringify(restructure(t)));
const t2 = ["or",["or",["bin","seq",["var","c"],["str"," "]],["bin","seq",["var","c"],["str","\t"]]],["bin","seq",["var","c"],["str","x"]]];
console.log(JSON.stringify(restructure(t2)));
console.log(JSON.stringify(restructure(["un","not",["and",["bin","seq",["var","a"],["bool",false]],["bin","seq",["var","c"],["str",""]]]])));
console.log(JSON.stringify(restructure(["or",["bin","seq",["var","a"],["undef"]],["bin","seq",["var","a"],["null"]]])));
console.log(JSON.stringify(restructure(["if",["var","c"],["block",[["return",["var","a"]]]],["block",[["return",["bin","div",["num",1],["num",4]]]]]])));
