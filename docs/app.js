'use strict';
const $=id=>document.getElementById(id);
let data,report,name,page=0,demo=false,changed=false,epoch=0;
const sample='country,year,cases\nUnited States,2022,121\nUnited States,2023,59\nUnited States,2024,285\n';
function add(el,tag,text){const child=document.createElement(tag);child.textContent=text;el.append(child);return child}
function error(e){$('error').hidden=false;$('error').textContent=e.message;$('error').scrollIntoView({block:'nearest'})}
function show(id){for(const key of ['home','setup','results','error'])$(key).hidden=key!==id;window.scrollTo(0,0)}
function table(el,header,rows){
 el.replaceChildren();const t=add(el,'table',''),head=add(t,'tr','');
 for(const h of header)add(head,'th',h);
 for(const row of rows){const tr=add(t,'tr','');for(const v of row)add(tr,'td',v);if(['Error','Warning'].includes(row[0]))tr.firstChild.className=row[0]}
}
function load(csv,file,isDemo=false){
 epoch++;data=parseCSV(csv);name=file;demo=isDemo;report=null;
 const {header,rows}=data;
 const find=(re,fallback)=>{const k=header.findIndex(h=>re.test(h.trim()));return k<0?fallback:k};
 const loc=find(/^(country|iso3|location|state|region|area|group)$/i,0),period=find(/^(period|date|year)$/i,1),month=find(/^month$/i,-1);
 $('filename').textContent=name+' · '+rows.length.toLocaleString()+' records';
 table($('preview'),header,rows.slice(0,3).map(r=>r.map(x=>x.length>100?x.slice(0,100)+'…':x)));
 for(const [key,value] of Object.entries({loc,period,month:month<0?2:month,extra:-1})){
  const s=$(key);s.replaceChildren();if(key==='extra')s.add(new Option('None','-1'));
  header.forEach((h,i)=>s.add(new Option(h,i)));s.value=value;
 }
 $('freq').value=month>=0&&/^year$/i.test(header[period])?'split':/^\d{4}$/.test(rows[0][period])?'year':'month';
 $('markers').value='';$('counts').replaceChildren();
 header.forEach((h,i)=>{const l=add($('counts'),'label','');const b=add(l,'input','');b.type='checkbox';b.value=i;b.checked=/cases|count|total|confirmed/i.test(h)||header.length===3&&i!==loc&&i!==period;l.append(' '+h)});
 update();show('setup');
}
function update(){
 const split=$('freq').value==='split';$('monthLabel').hidden=!split;$('periodName').textContent=split?'Year':'Period';
 const used=['loc','period','extra',...(split?['month']:[])].map(k=>$(k).value);
 for(const b of $('counts').querySelectorAll('input')){b.disabled=used.includes(b.value);if(b.disabled)b.checked=false}
}
function run(){
 try{
 const cfg={freq:$('freq').value,markers:$('markers').value.split(',').map(v=>v.trim()).filter(Boolean),counts:[...$('counts').querySelectorAll('input:checked')].map(b=>+b.value)};
 for(const k of ['loc','period','month','extra'])cfg[k]=+$(k).value;
 const r=check(data,cfg);
 report={tool:'SurveillanceQC browser checker 1',file:name,columns:data.header,config:cfg,...r};
 $('verdict').textContent=r.errors?'Review errors':r.warnings?'Review warnings':'No findings';
 $('detail').textContent=name+' · '+cfg.counts.map(i=>data.header[i]).join(', ')+' · '+(cfg.freq==='year'?'Annual':'Monthly')+' · Header is record 1.';
 $('stats').replaceChildren();
 for(const k of ['records','errors','warnings']){const d=add($('stats'),'div','');add(d,'b',r[k].toLocaleString());d.append(k[0].toUpperCase()+k.slice(1))}
 $('story').hidden=!demo;$('lesson').textContent=changed?'Simulated edit only. The 2023 count was cleared. Its record still exists, so this is a missing count, not a gap in the annual calendar.':'The CDC snapshot has 121, 59 and 285 cases in 2022–2024. All three years are present. Try clearing the middle count to see how the checker handles missing data.';
 $('simulate').textContent=changed?'Restore original sample':'Simulate missing 2023 count';
 $('severity').value='';page=0;paint();show('results');
 }catch(e){error(e)}
}
function paint(){
 const items=report.findings.filter(f=>!$('severity').value||f.level===$('severity').value);
 if(items.length)table($('rows'),['Level','Record','Column','Review'],items.slice(page*25,page*25+25).map(f=>Object.values(f)));
 else $('rows').textContent=report.findings.length?'No findings match that filter.':'The selected fields passed these checks. Verify source definitions before analysis.';
 $('paging').hidden=items.length<=25;$('prev').disabled=!page;$('next').disabled=(page+1)*25>=items.length;
 $('range').textContent=(page*25+1)+'–'+Math.min(items.length,(page+1)*25)+' of '+items.length;
}
function download(html){
 let body=JSON.stringify(report,null,2);
 if(html){
  const section=document.createElement('main');
  add(section,'h1','SurveillanceQC · CSV check');add(section,'h2',report.file);
  add(section,'p',report.records+' records · '+report.errors+' errors · '+report.warnings+' warnings');
  const c=report.config,h=report.columns;
  add(section,'p','Keys: '+[c.loc,c.period,...(c.freq==='split'?[c.month]:[]),c.extra].filter(i=>i>=0).map(i=>h[i]).join(', ')+' · Counts: '+c.counts.map(i=>h[i]).join(', '));
  add(section,'p','Format: '+c.freq+' · Missing: blanks'+(c.markers.length?', '+c.markers.join(', '):''));
  add(section,'p','Header is record 1. Missing values are never filled in. These checks cannot establish accuracy or completeness.');
  const out=add(section,'div','');table(out,['Level','Record','Column','Review'],report.findings.map(f=>Object.values(f)));
  body='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><meta http-equiv="Content-Security-Policy" content="default-src \'none\';style-src \'unsafe-inline\'"><title>SurveillanceQC report</title><style>body{font:16px/1.6 system-ui;color:#173b36;margin:4%;overflow-wrap:anywhere}main{max-width:1000px;margin:auto}h1{border-bottom:4px solid teal}table{border-collapse:collapse;width:100%}td,th{padding:10px;text-align:left;border-bottom:1px solid #ddd}th{background:#e9f7f2}.Error{color:#ad2315}.Warning{color:#784400}div{overflow:auto}</style>'+section.outerHTML+'</html>';
 }
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([body],{type:html?'text/html':'application/json'}));a.download='surveillanceqc.'+(html?'html':'json');a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000);
}
async function read(f){
 const current=++epoch;
 try{if(!f)return;if(f.size>1e7)throw Error('Use the CLI for files over 10 MB.');
 const bytes=await f.arrayBuffer();if(current!==epoch)return;
 load(new TextDecoder('utf-8',{fatal:true}).decode(bytes),f.name)
 }catch(e){error(e)}
}
$('help').onclick=()=>$('guide').showModal();
$('fileTab').onclick=$('pasteTab').onclick=e=>{const paste=e.currentTarget.id==='pasteTab';$('fileTab').setAttribute('aria-pressed',!paste);$('pasteTab').setAttribute('aria-pressed',paste);$('drop').hidden=paste;$('paster').hidden=!paste;$('error').hidden=true};
$('browse').onclick=()=>$('file').click();
$('file').onchange=()=>{read($('file').files[0]);$('file').value=''};
$('drop').ondragover=e=>{e.preventDefault();$('drop').classList.add('active')};
$('drop').ondragleave=()=>$('drop').classList.remove('active');
$('drop').ondrop=e=>{e.preventDefault();$('drop').classList.remove('active');read(e.dataTransfer.files[0])};
$('parse').onclick=()=>{try{load($('raw').value,'Pasted CSV')}catch(e){error(e)}};
$('demo').onclick=()=>{changed=false;load(sample,'CDC annual measles · 2022–2024',true);run()};
$('simulate').onclick=()=>{if(changed)$('demo').click();else{changed=true;load(sample.replace('2023,59','2023,'),'Simulated edit · 2023 blank',true);run()}};
for(const k of ['loc','period','month','extra','freq'])$(k).onchange=update;
$('run').onclick=run;$('change').onclick=()=>{demo=false;show('setup')};
$('severity').onchange=()=>{page=0;paint()};$('prev').onclick=()=>{page--;paint()};$('next').onclick=()=>{page++;paint()};
$('download').onclick=()=>download(true);$('json').onclick=()=>download(false);
for(const el of document.querySelectorAll('.restart'))el.onclick=()=>location.replace(location.pathname);
