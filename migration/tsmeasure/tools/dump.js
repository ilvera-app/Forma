const ts=require('typescript'),fs=require('fs'),path=require('path');
function list(d,o=[]){for(const e of fs.readdirSync(d,{withFileTypes:true})){if(e.name.startsWith('.')||['node_modules','dist','build'].includes(e.name))continue;const p=path.join(d,e.name);if(e.isDirectory()){if(/^(__tests__|tests?|test-d|benchmarks?|examples?|e2e|fixtures?)$/i.test(e.name))continue;list(p,o)}else if(/\.(ts|tsx)$/.test(e.name)&&!/\.d\.ts$/.test(e.name)&&!/\.(test|spec|bench)\.tsx?$/.test(e.name))o.push(p)}return o}
const K=ts.SyntaxKind,out=[];
for(const f of list(process.argv[2])){const t=fs.readFileSync(f,'utf8');
 const s=ts.createScanner(ts.ScriptTarget.Latest,true,f.endsWith('x')?ts.LanguageVariant.JSX:ts.LanguageVariant.Standard,t);const toks=[];
 for(let k=s.scan();k!==K.EndOfFileToken;k=s.scan()){let kind,txt;
  if(k===K.Identifier||k===K.PrivateIdentifier){kind='I';txt=s.getTokenText()}
  else if(k===K.StringLiteral||k===K.NoSubstitutionTemplateLiteral||k===K.TemplateHead||k===K.TemplateMiddle||k===K.TemplateTail||k===K.RegularExpressionLiteral){kind='L';txt='<STR>'}
  else if(k===K.NumericLiteral||k===K.BigIntLiteral){kind='L';txt='<NUM>'}
  else if(k>=K.FirstKeyword&&k<=K.LastKeyword){kind='K';txt=s.getTokenText()}
  else{kind='P';txt=s.getTokenText()}
  toks.push([kind,txt])}
 out.push(toks)}
fs.writeFileSync(process.argv[3],JSON.stringify(out));
