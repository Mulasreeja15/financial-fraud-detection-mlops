(async()=>{
 const load=async file=>{const res=await fetch(file);if(!res.ok)throw Error(file);return res.json()}
 const capacity=await load('/capacity.json')
 const refresh=()=>{
  const r=capacity.rows[Number(el('#budget').value)],t=r.test
  const [a,b]=['#cost','#loss'].map(id=>el(id).valueAsNumber)
  el('#estimate').textContent=[a,b].every(x=>Number.isFinite(x)&&x>=0&&x<=1e6)
   ? ((t.true_positives+t.false_positives)*a+t.false_negatives*b).toLocaleString('en-US',{style:'currency',currency:'USD'})+' estimated cost'
   : 'Use costs from 0 to 1,000,000.'
  el('#limit').textContent=(r.budget*100).toFixed(3)+'%'
  el('#impact').textContent=(t.true_positives+t.false_positives)+' alerts · '+t.true_positives+' frauds found · '+t.false_positives+' false alerts · '+t.false_negatives+' missed'
 }
 el('#cost').oninput=el('#loss').oninput=el('#budget').oninput=refresh;refresh()
 const model=await load('/browser.json')
 const effects=await load('/contributions.json').catch(()=>null)
 const run=()=>{
  const v=Number(el('#stress').value),features=Object.fromEntries(model.columns.map(k=>[k,0]))
  Object.assign(features,{V14:-v,V12:-v,V17:-v,V10:-v,V4:v,Amount:125})
  const risk=score(model,features)
  if(effects){
   const top=Object.entries(effects[Math.round(v*10)]).filter(([k])=>k!=='base').sort((a,b)=>Math.abs(b[1])-Math.abs(a[1])).slice(0,4)
   el('#effects').replaceChildren(...top.map(([name,x])=>{
    const line=document.createElement('div')
    line.style.cssText='display:flex;align-items:center;gap:10px;font:14px monospace;margin:6px 0;white-space:pre'
    line.textContent=name.padEnd(6)+' '+(x>=0?'+':'')+x.toFixed(3)
    const bar=document.createElement('span')
    bar.style.cssText='height:7px;border-radius:3px;background:'+(x>=0?'#ffae76':'#82e9d3')+';width:'+50*Math.abs(x/top[0][1])+'%'
    line.append(bar)
    return line
   }))
  }
  el('#level').textContent=v.toFixed(1)
  el('#prediction').textContent='Model score '+risk.toFixed(5)+' · '+(risk>=model.threshold?'Flag for review':'Below review threshold')
 }
 el('#stress').oninput=run;run()
})().catch(()=>el('#prediction').textContent='Browser model unavailable. Export the trained model locally before scoring.')
