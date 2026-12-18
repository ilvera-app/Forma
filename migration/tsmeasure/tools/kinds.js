const ts=require('typescript'),fs=require('fs'),path=require('path');
function list(d,o=[]){for(const e of fs.readdirSync(d,{withFileTypes:true})){if(e.name.startsWith('.')||['node_modules','dist','build'].includes(e.name))continue;const p=path.join(d,e.name);if(e.isDirectory()){if(/^(__tests__|tests?|test-d|benchmarks?|examples?|e2e|fixtures?)$/i.test(e.name))continue;list(p,o)}else if(/\.(ts|tsx)$/.test(e.name)&&!/\.d\.ts$/.test(e.name)&&!/\.(test|spec|bench)\.tsx?$/.test(e.name))o.push(p)}return o}
const c={punct:0,keyword:0,ident:0,literal:0};let closers=0,total=0;
const K=ts.SyntaxKind;
for(const r of process.argv.slice(2))for(const f of list(r)){
 const t=fs.readFileSync(f,'utf8');const s=ts.createScanner(ts.ScriptTarget.Latest,true,f.endsWith('x')?ts.LanguageVariant.JSX:ts.LanguageVariant.Standard,t);
 for(let k=s.scan();k!==K.EndOfFileToken;k=s.scan()){total++;
  if(k===K.Identifier||k===K.PrivateIdentifier)c.ident++;
  else if(k===K.StringLiteral||k===K.NumericLiteral||k===K.NoSubstitutionTemplateLiteral||k===K.TemplateHead||k===K.TemplateMiddle||k===K.TemplateTail||k===K.RegularExpressionLiteral||k===K.BigIntLiteral)c.literal++;
  else if(k>=K.FirstKeyword&&k<=K.LastKeyword)c.keyword++;
  else c.punct++;
  if(k===K.CloseBraceToken||k===K.CloseParenToken||k===K.CloseBracketToken||k===K.SemicolonToken||k===K.CommaToken)closers++;
 }}
for(const k in c)console.log(k,(100*c[k]/total).toFixed(1)+'%');
console.log('closers/separators ( } ) ] ; , ):',(100*closers/total).toFixed(1)+'%','of',total,'tokens');
