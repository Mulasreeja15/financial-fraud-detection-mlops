(async()=>{
 const load=async file=>{const res=await fetch(file);if(!res.ok)throw Error(file);return res.json()}
 const capacity=await load('/capacity.json')
 const refresh=()=>{
  const r=capacity.rows[Number(el('#budget').value)],t=r.test
  el('#limit').textContent=(r.budget*100).toFixed(3)+'%'
  el('#impact').textContent=(t.true_positives+t.false_positives)+' alerts · '+t.true_positives+' frauds found · '+t.false_positives+' false alerts · '+t.false_negatives+' missed'
 }
 el('#budget').oninput=refresh;refresh()
 const model=await load('/browser.json')
 const run=()=>{
  const v=Number(el('#stress').value),features=Object.fromEntries(model.columns.map(k=>[k,0]))
  Object.assign(features,{V14:-v,V12:-v,V17:-v,V10:-v,V4:v,Amount:125})
  const risk=score(model,features)
  el('#level').textContent=v.toFixed(1)
  el('#prediction').textContent='Model score '+risk.toFixed(5)+' · '+(risk>=model.threshold?'Flag for review':'Below review threshold')
 }
 el('#stress').oninput=run;run()
})().catch(()=>el('#prediction').textContent='Browser model unavailable. Export the trained model locally before scoring.')
