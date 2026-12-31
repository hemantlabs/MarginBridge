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
