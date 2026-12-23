import pandas as pd, json
e=pd.read_csv("data/expenses_clean.csv"); b=dict(pd.read_csv("data/budget.csv").values.tolist())
rows=e[["txn_date","category","amount","payment_mode"]].values.tolist()
h='''<!doctype html><meta charset="utf-8"><title>Expense Dashboard</title>
<style>body{font-family:Arial;margin:16px;background:#fff;color:#222}.k{display:inline-block;border:1px solid #ccc;border-radius:8px;padding:10px 16px;margin:4px}.k b{display:block;font-size:20px}select{margin:4px;padding:4px}svg{max-width:100%}td,th{border:1px solid #ddd;padding:4px 8px;text-align:right}rect{cursor:pointer}</style>
<h2>Personal Expense and Budget Dashboard (2025, synthetic data)</h2><div id=s></div><div id=k></div>
<h3>Spend by category</h3><div id=p style="width:200px;height:200px;border-radius:50%"></div><div id=l></div>
<h3 id=t></h3><div id=c></div><h3>Budget breaches</h3><div id=x style="overflow-x:auto"></div>
<script>
const R=__R__,B=__B__,C=Object.keys(B),col=["#4e79a7","#f28e2b","#e15759","#76b7b2","#59a14f","#edc948","#b07aa1","#ff9da7","#9c755f"];
const M=[...new Set(R.map(r=>r[0].slice(0,7)))],P=[...new Set(R.map(r=>r[3]))];
const $=i=>document.getElementById(i),f=n=>"Rs "+Math.round(n).toLocaleString("en-IN");
[["m","months",M],["g","categories",C],["y","payment modes",P]].forEach(([i,n,a])=>{const e=document.createElement("select");e.id=i;e.innerHTML="<option value=''>All "+n+"</option>"+a.map(v=>"<option>"+v+"</option>").join("");e.onchange=draw;$("s").append(e)});
const sum=a=>a.reduce((s,r)=>s+r[2],0);
function draw(){
const m=$("m").value,g=$("g").value,y=$("y").value;
const d=R.filter(r=>(!m||r[0].startsWith(m))&&(!g||r[1]==g)&&(!y||r[3]==y));
const ms=m?[m]:M,cs=g?[g]:C;let br=[];
ms.forEach(mm=>cs.forEach(c=>{const v=sum(R.filter(r=>r[0].startsWith(mm)&&r[1]==c));if(v>B[c])br.push([mm,c,v,B[c],v-B[c]])}));
const net=sum(d),bud=ms.length*cs.reduce((s,c)=>s+B[c],0);
$("k").innerHTML=[["Net spend",f(net)],["Avg per month",f(net/ms.length)],["Refunds",f(-sum(d.filter(r=>r[2]<0)))],["Budget variance",y?"n/a":f(bud-net)],["Breaches",br.length]].map(a=>"<div class=k>"+a[0]+"<b>"+a[1]+"</b></div>").join("");
let at=0,parts=[],leg="";C.forEach((c,i)=>{const v=sum(d.filter(r=>r[1]==c));if(v<=0||!net)return;const q=v/net*100;parts.push(col[i]+" "+at+"% "+(at+=q)+"%");leg+="<div><span style='color:"+col[i]+"'>&#9632;</span> "+c+": "+f(v)+" ("+q.toFixed(1)+"%)</div>"});
$("p").style.background="conic-gradient("+(parts.join()||"#eee 0 100%")+")";$("l").innerHTML=leg;
const keys=m?[...new Set(d.map(r=>r[0]))].sort():M,v=keys.map(k=>sum(d.filter(r=>r[0].startsWith(k)))),hi=Math.max(1,...v),lo=Math.min(0,...v);
const X=i=>30+i*640/Math.max(1,keys.length-1),Y=n=>200-(n-lo)/(hi-lo)*180;
$("t").textContent=m?"Daily spend in "+m+" (choose All months to go back)":"Monthly trend (click a point to drill down)";
$("c").innerHTML="<svg viewBox='0 0 700 225'><polyline fill=none stroke='#4e79a7' stroke-width=2 points='"+v.map((n,i)=>X(i)+","+Y(n)).join(" ")+"'/>"+keys.map((k,i)=>"<rect x="+(X(i)-4)+" y="+(Y(v[i])-4)+" width=8 height=8 data-k='"+k+"'><title>"+k+": "+f(v[i])+"</title></rect><text x="+X(i)+" y=218 font-size=9 text-anchor=middle>"+k.slice(m?8:5)+"</text>").join("")+"<text x=2 y=12 font-size=10>"+f(hi)+"</text></svg>";
if(!m)document.querySelectorAll("rect").forEach(e=>e.onclick=()=>{$("m").value=e.dataset.k;draw()});
$("x").innerHTML=y?"Clear the payment mode filter to see breaches.":"<table><tr><th>Month<th>Category<th>Spent<th>Limit<th>Over by</tr>"+br.map(r=>"<tr><td>"+r.join("<td>")).join("")+"</table>"}
draw();
</script>'''
open("dashboard.html","w").write(h.replace("__R__",json.dumps(rows)).replace("__B__",json.dumps(b)))
