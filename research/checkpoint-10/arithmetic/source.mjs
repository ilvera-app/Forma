import {parquetMetadataAsync,parquetReadObjects} from '../../checkpoint-08/node_modules/hyparquet/src/index.js'
import {createHash} from 'node:crypto'
import {execFile} from 'node:child_process'
import {promisify} from 'node:util'
import {once} from 'node:events'
for(const [split,expected] of [
 ['validation','22eaacb46ed7e74d582409b85692ef63f5a43e99f9395c2eb736b5c8451422bb'],
 ['test','3167e79ee7f081d825bf97b96d3a6b2d96428b00f6a98125be943384d8afae5f']]){
 const uri='https://huggingface.co/datasets/code-search-net/code_search_net/resolve/bd0cf261e357a3eb5c8fba490d23ec1a1cd59555/python/'+split+'-00000-of-00001.parquet'
 const {stdout}=await promisify(execFile)('curl.exe',['--fail','--silent','--show-error','--location','--max-time','180',uri],{encoding:'buffer',maxBuffer:35000000})
 const hash=createHash('sha256').update(stdout).digest('hex')
 if(hash!==expected)throw Error('hash mismatch')
 const file=stdout.buffer.slice(stdout.byteOffset,stdout.byteOffset+stdout.length)
 const metadata=await parquetMetadataAsync(file)
 console.error(split,hash,Number(metadata.num_rows))
 let rowStart=0
 for(const rg of metadata.row_groups){
  const rowEnd=rowStart+Number(rg.num_rows)
  const rows=await parquetReadObjects({file,metadata,rowStart,rowEnd,columns:['repository_name','func_code_string','func_code_url']})
  for(const {repository_name,func_code_string,func_code_url} of rows){
   if(!process.stdout.write(JSON.stringify([split,repository_name,func_code_string,func_code_url])+'\n')) await once(process.stdout,'drain')
  }
  rowStart=rowEnd
 }
}
