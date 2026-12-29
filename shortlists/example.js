/* Designed example for testing the decision, not a random sample. */
(function(root){
const api=typeof module==='object'?require('./bounds.js'):root.Shortlists;
const cadA=[630,460,220,790,9700,915,390,1215,560,1005,440,1340,680,2970,580];
const cadB=[390,610,720,480,1090,350,450,805,560,530,815,445,730,275,990];
const hitsA=[5,12,14],hitsB=[1,2,3,4,6,7,8,10,13,14];
function code(n){return "P"+String(n).padStart(3,'0')}
const lines=[api.intake];
let labels={};
for(let i=1;i<=500;i++){
  let c=((i*117)%1491+101)*100+(i*7)%100;
  let rank=i;
  if(i>35&&i<=50){c=cadA[i-36]*100;rank=i+15;labels[code(i)]=+hitsA.includes(i-35)}
  if(i>50&&i<=65){c=cadB[i-51]*100;rank=i-15;labels[code(i)]=+hitsB.includes(i-50)}
  lines.push([code(i),'CAD',c,i,rank].join(','));
}
const frozen=lines.join('\n')+'\n';
const displayOrder=[36,53,37,51,55,52,38,39,58,41,40,54,42,61,63,43,57,60,44,45,56,46,47,64,48,49,59,62,50,65];
function batch(t,delay=false){
  const a=api.parse(frozen,50);
  a.illustration=true;
  a.cases=displayOrder.map((id,i)=>{
    const row=a.cases.find(r=>r.id===code(id));
    return {...row,label:i<t&&!(delay&&id===40)?labels[row.id]:null};
  });
  return a;
}
const demo={batch,frozen,labels};
if(typeof module==='object')module.exports=demo;else root.Example=demo;
})(globalThis);
