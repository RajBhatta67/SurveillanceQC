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
body{background:#f1f5f8;color:#172d42;font-variant-numeric:tabular-nums}
header{background:#102b40;padding:16px 0;border-bottom:3px solid #41cbb7}header b:before{content:"";display:inline-block;width:24px;height:20px;background:linear-gradient(90deg,#66dace 22%,transparent 22% 39%,#66dace 39% 61%,transparent 61% 78%,#66dace 78%);clip-path:polygon(0 62%,32% 62%,32% 32%,69% 32%,69% 0,100% 0,100% 100%,0 100%);margin-right:10px}
h1{margin:0}.heading{margin-top:24px}#state.error{background:#ffe1df;color:#972e28}
.card,section,details{box-shadow:0 2px 3px #122b4110}.card{padding:14px 18px}.card b{font-size:30px}.card small{font-weight:600}.card.errors b{color:#ae342f}.card.warnings b{color:#945609}
.overview{display:grid;grid-template-columns:1.5fr 1fr;gap:14px;margin:16px 0}.overview section{margin:0}
#guide{background:#14374b;color:white;border:0;display:flex;flex-direction:column;justify-content:center;padding:24px}
#guide small{color:#86e5d8;text-transform:uppercase;letter-spacing:1.4px;font-weight:700}
#guide h2{margin:8px 0;font-size:22px;line-height:1.25}#guide p{color:#d6e6ec;margin:0}
.bar{width:100%;padding:5px 6px;border:1px solid transparent;grid-template-columns:minmax(145px,44%) 1fr 60px;margin:0;text-align:left}
.bar[aria-pressed=true]{border-color:#198478;background:#e5f6f1}.track{background:#eef2f6;border-radius:4px}.bar i{display:block;min-width:2px}
.bar.danger i{background:#c84741}.bar.caution i{background:#c18123}tr.danger td:first-child{color:#aa352f}tr.caution td:first-child{color:#89550e}
#q{flex:1;min-width:160px}#list{margin-top:15px}thead,th button{background:#f2f6f9}tbody tr:hover{background:#f2fbfa}#empty{text-align:center;padding:20px;color:#526872}
:focus-visible{outline:3px solid #1d77c3;outline-offset:2px}
@media(max-width:760px){.grid{grid-template-columns:1fr 1fr}.overview{grid-template-columns:1fr}.overview section,.card,section{padding:12px}.row>*{max-width:100%}.bar{grid-template-columns:47% 1fr 52px;gap:7px}
table,thead,tbody,tr,td{display:block}thead tr{display:flex;flex-wrap:wrap}th,th:last-child{width:auto;padding:7px;font-size:13px}
td{padding:3px 0;border:0}tr{padding:10px 0;border-bottom:1px solid #d5e0e2}td:before{content:attr(data-label);display:inline-block;min-width:92px;color:#536973;font-size:13px;font-weight:400}header div{gap:4px}#kind{flex:1}#q{flex-basis:100%}}
</style>
<header><div><b>Surveillance<span>QC</span></b><small id="version"></small></div></header>
<main><div class="row heading"><h1 id="title"></h1><strong id="state"></strong></div><p id="files" class="muted"></p>
<div class="grid" id="metrics"></div>
<div class="overview"><section><h2>Top categories</h2><small>Choose a bar to filter the details</small><div id="bars"></div></section>
<section id="guide"><small>Review priority</small><h2 id="lead"></h2><p id="note"></p></section></div>
<section><div class="row"><h2>Review details</h2><button id="save">Download full JSON</button></div>
<div class="row"><input type="search" id="q" placeholder="Search all rows" aria-label="Search details"><select id="kind" aria-label="Filter category"><option value="">All categories</option></select><button id="clear">Reset</button></div>
<div id="list"><table><thead><tr id="heads"></tr></thead><tbody id="body"></tbody></table></div><div id="empty" hidden></div>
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
if(r.summary.error)$('state').className='error';
else if(r.analysis_complete&&!r.summary.warning)$('state').className='ok';
const names=r.mode==='annual_zeros'?['Monthly rows','Annual rows']:['Earlier rows','Later rows'];
const metrics=inputs.map((i,k)=>[inputs.length===1?'Records':names[k],i.rows_read]);
if(inputs.length===1)metrics.push(['Findings',r.findings.length]);
metrics.push(['Errors',r.summary.error],['Warnings',r.summary.warning]);
for(const [name,n] of metrics){let el=add($('metrics'),'div','');el.className='card'+(n&&['Errors','Warnings'].includes(name)?' '+name.toLowerCase():'');add(el,'small',name);add(el,'b',fmt(n))}
const c=r.coverage||r.subset_coverage||{};
const changes=(r.events||[]).filter(e=>'old' in e).length;
$('lead').textContent=r.blocked?'Resolve input errors first':r.mode==='annual_zeros'?
 fmt(c.fully_supported_zeros)+' of '+fmt(c.annual_zeros)+' annual zeros supported by 12 months':r.mode==='compare'?
 fmt(changes)+' changed '+(changes===1?'value':'values')+' across '+fmt(c.shared_keys)+(c.shared_keys===1?' shared key':' shared keys'):
 r.summary.error?'Check the flagged records':r.summary.warning?'Review the warnings':'No findings recorded';
$('note').textContent=r.blocked?'Alignment was skipped. Check columns, periods and duplicate keys before comparing.':
 r.mode==='annual_zeros'?(c.annual_zeros?'Review positive months and gaps separately. Missing observations cannot confirm a zero.':'No eligible annual zeros were found.'):
 r.mode==='compare'?fmt(c.compared_cells)+' cells compared · '+fmt(c.skipped_cells)+' skipped · '+fmt(r.event_counts.added||0)+' records added · '+fmt(r.event_counts.removed||0)+' removed.':
 r.subset_coverage?fmt(c.rows_compared)+' subset checks completed · '+fmt(c.rows_not_compared)+' skipped.':'Check that the configured fields and reporting calendar match the source.';
const errors=new Set(['positive month against zero','invalid operand','invalid monthly evidence']);
for(const a of inputs)for(const f of a.findings)if(f.severity==='error')errors.add(label(f.code));
const tone=s=>errors.has(s)?'danger':/missing count|without observations|partial coverage|period gap/.test(s)?'caution':'';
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
 rows.push([label(kind),key.join(' / '),column||'Whole record',detail+'  [records '+(left_record??'—')+' → '+(right_record??'—')+']'])
}
inputs.forEach((a,i)=>{
 const source=(inputs.length>1?(i+1)+' · ':'')+a.source.name;
 for(const [col,n] of Object.entries(a.missing_by_count||{}))rows.push(['missing count summary',source,col,fmt(n)+(n===1?' missing cell':' missing cells')]);
 for(const f of a.findings)rows.push([label(f.code),source+(f.rows.length?' #'+f.rows.join(', '):''),f.columns.join(', '),f.severity+' · '+f.message+(Object.keys(f.context).length?' '+JSON.stringify(f.context):'')])
});
$('meta').textContent=JSON.stringify(inputs.map(({findings,...a})=>a),null,2);
const counts=new Map();
for(const row of rows)if(row[0]!=='missing count summary')counts.set(row[0],(counts.get(row[0])||0)+1);
for(const a of inputs)for(const n of Object.values(a.missing_by_count||{}))counts.set('missing count',(counts.get('missing count')||0)+n);
const sorted=[...counts].sort((a,b)=>b[1]-a[1]);
for(const [name,n] of sorted.slice(0,6)){
 const el=add($('bars'),'button','');el.className='bar '+tone(name);el.setAttribute('aria-pressed','false');
 el.dataset.category=name==='missing count'&&r.inputs?'missing count summary':name;
 add(el,'span',name);const track=add(el,'span','');track.className='track';
 add(track,'i','').style.width=(100*n/sorted[0][1])+'%';add(el,'b',fmt(n));
 el.onclick=()=>{$('q').value='';$('kind').value=$('kind').value===el.dataset.category?'':el.dataset.category;filter()}
}
if(!sorted.length)$('bars').textContent='No findings or changes recorded.';
for(const name of [...new Set(rows.map(x=>x[0]))].sort())add($('kind'),'option',name).value=name;
let page=0, filtered=rows, sort=-1, direction=1;
function show(){
 $('body').replaceChildren();
 $('empty').hidden=filtered.length>0;
 $('empty').textContent=rows.length?'No matching rows. Reset the filters to see all details.':'No detail rows to review.';
 for(const row of filtered.slice(page*25,page*25+25)){
  let tr=add($('body'),'tr','');tr.className=tone(row[0]);
  row.forEach((v,i)=>add(tr,'td',v).dataset.label=['Category','Source / key','Field','Evidence'][i])
 }
 $('total').textContent=(filtered.length?page*25+1:0)+'-'+Math.min(filtered.length,(page+1)*25)+' of '+fmt(filtered.length)+' detail rows';
 $('prev').disabled=!page;$('next').disabled=(page+1)*25>=filtered.length
}
function filter(){
 for(const el of $('bars').children)el.setAttribute('aria-pressed',String(el.dataset.category===$('kind').value));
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
