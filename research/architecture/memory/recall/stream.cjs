// Each reducer receives the current device history, signal and stream state.
const reducers = [
  function opening(h,v,s){return v},
  function closing(h,v,s){return h.length ? 0 : v},
  function ceiling(h,v,s){return v - (h.at(-1) ?? 0)},
  function floor(h,v,s){return Math.max(0,v-(h.length ? Math.max(...h) : 0))},
  function distinct(h,v,s){return h.length ? Math.min(0,v-Math.min(...h)) : v},
  function transition(h,v,s){return h.includes(v) ? 0 : v},
  function double(h,v,s){return s.previous === s.device ? 0 : v},
  function gross(h,v,s){return h.length < 2 ? v : 0},
  function tail(h,v,s){return v - (h.at(-2) ?? 0)},
  function globalValue(h,v,s){return s.seen.has(v) ? 0 : v},
  function burst(h,v,s){return s.n > 6 ? s.total - s.out : h.length ? 0 : v},
  function surge(h,v,s){return s.n > 6 ? s.total - s.out : v - (h.at(-1) ?? 0)}
]
function run(reduce,batch,[channel,power]){
  const devices=new Map(), s={n:0,total:0,out:0,seen:new Set()}
  for(const frame of batch){
    const key=frame[channel], value=frame[power], history=devices.get(key) ?? []
    s.device=key
    s.n++
    s.total+=value
    s.out+=reduce(history,value,s)
    history.push(value)
    devices.set(key,history)
    s.previous=key
    s.seen.add(value)
  }
  return s.out
}
const {batches,cases}=JSON.parse(require('fs').readFileSync(0,'utf8'))
console.log(JSON.stringify(cases.map(([id,order])=>({
  text:reducers[id].toString(), values:batches.map(b=>run(reducers[id],b,order))
}))))
