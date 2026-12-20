function score(model,features){
 const values=model.columns.map(k=>features[k])
 if(values.some(x=>!Number.isFinite(x)||Math.abs(x)>1e12)||features.Amount<0||Object.keys(features).length!==values.length)throw Error('Supply 29 numeric features and a nonnegative amount.')
 let margin=Math.fround(Math.log(model.base/(1-model.base)))
 for(const tree of model.trees){
  let i=0
  while(tree[i][0]!==-1){
   const [left,right,col,cut]=tree[i]
   i=Math.fround(values[col])<Math.fround(cut)?left:right
  }
  margin=Math.fround(margin+Math.fround(tree[i][3]))
 }
 return Math.fround(1/(1+Math.exp(-margin)))
}
if(typeof module!=='undefined')module.exports=score
