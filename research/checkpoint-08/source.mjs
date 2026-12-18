import {parquetMetadataAsync,parquetReadObjects} from 'hyparquet'
import {createHash} from 'node:crypto'
import {execFile} from 'node:child_process'
import {promisify} from 'node:util'
import {once} from 'node:events'
const uri='https://huggingface.co/datasets/code-search-net/code_search_net/resolve/bd0cf261e357a3eb5c8fba490d23ec1a1cd59555/python/train-00000-of-00001.parquet'
const {stdout}=await promisify(execFile)('curl.exe',['--fail','--silent','--show-error','--location','--max-time','260',uri],{encoding:'buffer',maxBuffer:550000000})
const hash=createHash('sha256').update(stdout).digest('hex')
if(hash!=='ad9e3a4ab10c2c1d8926d2b26ca2bfcc3aadda1477ba29a933391f93806b9fed') throw Error('source hash mismatch')
const file=stdout.buffer.slice(stdout.byteOffset,stdout.byteOffset+stdout.length)
const metadata=await parquetMetadataAsync(file)
console.error(hash,Number(metadata.num_rows))
let rowStart=0
for(const rg of metadata.row_groups){
 const rowEnd=rowStart+Number(rg.num_rows)
 const rows=await parquetReadObjects({file,metadata,rowStart,rowEnd,columns:['repository_name','func_code_string','func_code_url']})
 for(const {repository_name,func_code_string,func_code_url} of rows){
   if(!process.stdout.write(JSON.stringify([repository_name,func_code_string,func_code_url])+'\n')) await once(process.stdout,'drain')
 }
 rowStart=rowEnd
}
console.error('read',rowStart)
