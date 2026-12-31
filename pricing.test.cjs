const test=require('node:test')
const assert=require('node:assert/strict')
const html=require('node:fs').readFileSync(__dirname+'/index.html','utf8')
const script=html.split('<script>')[1].split('</script>')[0]
new Function(script)
const {frontier,initial,bridge}=new Function(script.split("el('cut').oninput")[0]+';return {frontier,initial,bridge}')()
test('sample can lose 36 units at half discount recovery',()=>{
 const f=frontier(initial,50)
 assert.equal(f.min,1164)
 assert.equal(f.headroom,36)
 assert.equal(f.at,400200)
 assert.equal(f.below,399650)
})
test('boundary is exact across 101 settings, including zero and negative contribution',()=>{
 for(const cost of [0,900,1350,1450,1700])for(const fixed of [0,200000,900000])for(let p=0;p<=100;p++){
   const v=initial.slice();v[8]=cost;v[4]=fixed
   const f=frontier(v,p), goal=bridge(v).start
   const profit=q=>q*(1550-200+2*p-cost)-240000
   if(f.unit>0){
     assert.ok(profit(f.min)>=goal)
     if(f.min)assert.ok(profit(f.min-1)<goal)
   }else{
     assert.equal(f.possible,profit(0)>=goal)
     if(f.maximum!==null){
       assert.ok(profit(f.maximum)>=goal)
       assert.ok(profit(f.maximum+1)<goal)
     }
   }
 }
})

const pricingCSV=new Function(script.split("el('cut').oninput")[0]+';return pricingCSV')()
function matrix(v,selected=50){
 const [header,...rows]=pricingCSV(v,selected).trimEnd().split('\r\n')
 const names=header.split(',')
 return rows.map(line=>{
   const fields=line.split(',')
   assert.equal(fields.length,names.length)
   return Object.fromEntries(names.map((name,i)=>[name,fields[i]]))
 })
}
test('pricing export marks the slider, preserves inputs and reconciles every profit',()=>{
 const v=initial.slice(), rows=matrix(v)
 assert.equal(rows.length,101)
 assert.deepEqual(rows.filter(r=>r.selected==='yes').map(r=>r.recovery_pct),['50'])
 assert.equal(rows[50].min_units,'1164')
 assert.equal(rows[50].gap_to_plan_inr,'-20000')
 rows.forEach((r,i)=>{
   assert.equal(+r.recovery_pct,i)
   assert.equal(+r.profit_at_actual_units_inr,1200*(1550-200+2*i-900)-240000)
   assert.equal(+r.profit_at_actual_units_inr + Number(r.gap_to_plan_inr),400000)
 })
 assert.deepEqual(v,initial)
})
test('export distinguishes negative, flat, impossible and capped volumes',()=>{
 const v=initial.slice()
 v[8]=1450
 const blocked=matrix(v)
 assert.equal(blocked[50].feasibility,'unreachable')
 assert.equal(blocked[50].min_units,'')
 v[4]=900000
 const loss=matrix(v)
 assert.equal(loss[0].max_units,'600')
 assert.equal(loss[50].max_units,'1000000')
 v[4]=0;v[0]=1000000;v[8]=1349
 assert.equal(matrix(v)[0].feasibility,'above_input_limit')
 assert.equal(matrix(v)[0].max_units,'')
})
