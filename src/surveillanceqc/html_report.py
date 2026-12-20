"""Self-contained report with no requests or external dependencies."""

import json


def render_html(report):
    payload = json.dumps(report, ensure_ascii=True, allow_nan=False, separators=(",", ":")).replace(
        "<", "\\u003c"
    )
    return _PAGE.replace("__REPORT__", payload)


_PAGE = r"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>SurveillanceQC · Audit report</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f6f6;color:#172f38;font:15px/1.5 system-ui,sans-serif}
main,header div{width:min(1120px,92%);margin:auto}header{background:#10333d;color:white;padding:20px 0}
header div,.row,nav{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
header b{letter-spacing:-.5px;font-size:19px}header b span{color:#7be1ce}small,.muted{color:#536973}header small{color:#b8d7dc}
h1{letter-spacing:-1px;font-size:clamp(27px,4vw,39px);margin:26px 0 0}p{margin:5px 0 16px;overflow-wrap:anywhere}
section,details,.card{background:white;border:1px solid #d5e0e2;border-radius:12px;padding:18px;margin:14px 0}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}.card{margin:0}.card b{font-size:26px;display:block}
button,input,select{font:inherit;border:1px solid #bccfd3;border-radius:7px;background:white;color:inherit;padding:8px 12px;max-width:100%}
button,summary{cursor:pointer}button:hover{background:#edf8f6}button:disabled{opacity:.45;cursor:default}#save{background:#08665e;color:white;border:0}
h2{font-size:18px;margin:0 0 10px}.bar{display:grid;grid-template-columns:minmax(135px,32%) 1fr 65px;gap:12px;align-items:center;margin:7px 0;font-size:14px}
.bar i{background:#18857b;height:10px;border-radius:3px}.bar b{text-align:right}.bar span,td,pre{overflow-wrap:anywhere;white-space:pre-wrap}
table{border-collapse:collapse;width:100%;text-align:left;table-layout:fixed}td,th{padding:12px 7px;border-bottom:1px solid #e2eaeb;vertical-align:top}
th{color:#546a73}th button{padding:0;border:none;font-weight:600}tr td:first-child{font-weight:600;color:#08665e}
th:last-child{width:40%}nav{margin:16px 0 0}#state{padding:6px 12px;background:#fdefd4;color:#743b06;border-radius:5px}
#state.ok{background:#d7f3e9;color:#145849}footer{margin:20px 0 40px;color:#526872}#list{overflow:auto}
@media(max-width:700px){.grid{grid-template-columns:1fr 1fr}table{min-width:640px}section,.card{padding:12px}.row>*{max-width:100%}}
</style>
<header><div><b>Surveillance<span>QC</span></b><small id="version"></small></div></header>
<main><div class="row"><h1 id="title"></h1><strong id="state"></strong></div><p id="files" class="muted"></p>
<div class="grid" id="metrics"></div><p id="note"></p>
<section><h2>Most frequent findings and changes</h2><div id="bars"></div></section>
<section><div class="row"><h2>Review details</h2><button id="save">Download full JSON</button></div>
<div class="row"><input type="search" id="q" placeholder="Search all rows" aria-label="Search details"><select id="kind" aria-label="Filter category"><option value="">All categories</option></select><button id="clear">Reset</button></div>
<div id="list"><table><thead><tr id="heads"></tr></thead><tbody id="body"></tbody></table></div>
<nav><span id="total" aria-live="polite"></span><div><button id="prev">Previous</button> <button id="next">Next</button></div></nav></section>
<details><summary>Sources, checksums and configuration</summary><pre id="meta"></pre></details>
<footer>Counts describe the configured checks. Review source definitions before interpreting changes. Missing observations do not establish zero cases.</footer></main>
<script type="application/json" id="data">__REPORT__</script>
<script>
const $=id=>document.getElementById(id), r=JSON.parse($('data').textContent), inputs=r.inputs||[r], rows=[];
const add=(parent,tag,value)=>{let node=document.createElement(tag);node.textContent=value;parent.append(node);return node};
const label=s=>s.replaceAll('_',' ').toLowerCase(), fmt=n=>n.toLocaleString('en-US');
$('version').textContent='Offline report  /  v'+r.tool_version;
$('title').textContent=({compare:'Release comparison',annual_zeros:'Annual zero review'})[r.mode]||'Data quality audit';
$('files').textContent=inputs.map(i=>i.source.name).join(' → ');
$('state').textContent=r.blocked?'Alignment blocked':!r.analysis_complete?'Incomplete coverage':r.summary.error?'Errors found':r.summary.warning?'Review warnings':'Checks complete';
if(r.analysis_complete&&!r.summary.error)$('state').className='ok';
const metrics=inputs.map((i,k)=>[inputs.length===1?'Records':(k?'Second file rows':'First file rows'),i.rows_read]);
if(inputs.length===1)metrics.push(['Findings',r.findings.length]);
metrics.push(['Errors',r.summary.error],['Warnings',r.summary.warning]);
for(const [name,n] of metrics){let el=add($('metrics'),'div','');el.className='card';add(el,'small',name);add(el,'b',fmt(n))}
$('note').textContent=r.blocked?'Resolve input errors before comparing records.':Object.entries(r.coverage||r.subset_coverage||{}).map(([k,v])=>label(k)+' '+v).join('  ·  ');
for(const e of r.events||[]){
 const {kind,key,column,left_record,right_record,...rest}=e;
 if('months_present' in rest){
   const details=['Annual record '+right_record,rest.months_present+' monthly rows',rest.observed_months.length+' of 12 observed'];
   if(rest.observed_months.length)details.push(rest.observed_months.join(', '));
   if(rest.positive_records.length)details.push('Positive records '+rest.positive_records.join(', '));
   if(rest.invalid_records.length)details.push('Invalid records '+rest.invalid_records.join(', '));
   rows.push([label(kind),key.join(' / '),column,details.join(' · ')]);
   continue
 }
 const detail='old' in rest?(rest.old??'missing')+' → '+(rest.new??'missing'):'';
 rows.push([label(kind),key.join(' / '),column||'Whole record',detail+'  ['+(left_record??'—')+' → '+(right_record??'—')+']'])
}
inputs.forEach((a,i)=>{
 const source=(inputs.length>1?(i+1)+' · ':'')+a.source.name;
 for(const [col,n] of Object.entries(a.missing_by_count||{}))rows.push(['missing count summary',source,col,fmt(n)+' missing cells']);
 for(const f of a.findings)rows.push([label(f.code),source+(f.rows.length?' #'+f.rows.join(', '):''),f.columns.join(', '),f.severity+' · '+f.message+(Object.keys(f.context).length?' '+JSON.stringify(f.context):'')])
});
$('meta').textContent=JSON.stringify(inputs.map(({findings,...a})=>a),null,2);
const counts=new Map();
for(const row of rows)if(row[0]!=='missing count summary')counts.set(row[0],(counts.get(row[0])||0)+1);
for(const a of inputs)for(const n of Object.values(a.missing_by_count||{}))counts.set('missing count',(counts.get('missing count')||0)+n);
const sorted=[...counts].sort((a,b)=>b[1]-a[1]);
for(const [name,n] of sorted.slice(0,6)){let el=add($('bars'),'div','');el.className='bar';add(el,'span',name);add(el,'i','').style.width=(100*n/sorted[0][1])+'%';add(el,'b',fmt(n))}
if(!sorted.length)$('bars').textContent='No findings or changes recorded.';
for(const name of [...new Set(rows.map(x=>x[0]))].sort())add($('kind'),'option',name).value=name;
let page=0, filtered=rows, sort=-1, direction=1;
function show(){
 $('body').replaceChildren();
 for(const row of filtered.slice(page*25,page*25+25)){let tr=add($('body'),'tr','');for(const v of row)add(tr,'td',v)}
 $('total').textContent=(filtered.length?page*25+1:0)+'-'+Math.min(filtered.length,(page+1)*25)+' of '+fmt(filtered.length)+' detail rows';
 $('prev').disabled=!page;$('next').disabled=(page+1)*25>=filtered.length
}
function filter(){
 const q=$('q').value.toLowerCase();
 filtered=rows.filter(row=>(!$('kind').value||row[0]===$('kind').value)&&(!q||row.join(' ').toLowerCase().includes(q)));
 if(sort>=0)filtered.sort((a,b)=>direction*a[sort].localeCompare(b[sort]));
 page=0;show()
}
['Category','Source / key','Field','Evidence'].forEach((s,i)=>{let th=add($('heads'),'th','');add(th,'button',s+' ↕').onclick=()=>{direction=sort===i?-direction:1;sort=i;for(const h of $('heads').children)h.removeAttribute('aria-sort');th.setAttribute('aria-sort',direction===1?'ascending':'descending');filter()}});
$('q').oninput=filter;$('kind').onchange=filter;$('prev').onclick=()=>{page--;show()};$('next').onclick=()=>{page++;show()};
$('clear').onclick=()=>{$('q').value=$('kind').value='';sort=-1;for(const h of $('heads').children)h.removeAttribute('aria-sort');filter()};
$('save').onclick=()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(r,null,2)],{type:'application/json'}));a.download='surveillanceqc.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)};
show()
</script></html>"""
