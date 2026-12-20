'use strict';
function parseCSV(text){
 if(new TextEncoder().encode(text).length>10000000)throw Error("Use the CLI for files over 10 MB.");
 if(text.includes('\0'))throw Error('Expected a UTF-8 CSV file.');
 text=text.replace(/^\uFEFF/,'');
 const rows=[];let cell='',row=[],quoted=false,closed=false,started=false;
 function endCell(){
  row.push(cell);cell='';closed=false;
  if(row.length>100)throw Error('Use the CLI for more than 100 columns.');
 }
 for(let i=0;i<=text.length;i++){
  const c=text[i];
  if(quoted){
   if(c===undefined)throw Error('Unclosed quoted value.');
   if(c==='"'){if(text[i+1]==='"'){cell+='"';i++}else{quoted=false;closed=true}}
   else cell+=c;
  }else if(c==='\n'||c==='\r'||c===undefined){
   if(started||row.length){
    endCell();
    if(rows.length&&row.length!==rows[0].length)throw Error('Wrong number of fields in record '+(rows.length+1)+'.');
    rows.push(row);
    if(rows.length>100001)throw Error('Use the CLI for more than 100,000 records.');
    row=[];started=false;
   }
   if(c==='\r'&&text[i+1]==='\n')i++;
  }else if(c===','){endCell();started=true}
  else if(closed)throw Error('Unexpected text after a quoted field.');
  else if(c==='"'){if(started&&cell.length)throw Error('Unexpected quotation mark.');quoted=true;started=true}
  else{cell+=c;started=true}
 }
 if(rows.length<2)throw Error('Include a header and at least one record.');
 const header=rows.shift();
 if(new Set(header).size!==header.length||header.some(h=>!h.trim()||h.length>180))throw Error('Use unique, nonblank headers up to 180 characters.');
 if(header.length<3)throw Error('Include a location, time period and at least one count.');
 return {header,rows}
}
function check(data,cfg){
 const {header,rows}=data,{loc,period,month,extra,counts,markers,freq}=cfg;
 const keys=[loc,period,...(freq==='split'?[month]:[]),...(extra>=0?[extra]:[])];
 const cols=keys.concat(counts);
 if(!counts.length||new Set(cols).size!==cols.length||cols.some(i=>!Number.isInteger(i)||i<0||i>=header.length))throw Error('Choose distinct columns for every role and at least one count.');
 if(markers.some(s=>s!==''&&Number.isFinite(Number(s))))throw Error('Use nonnumeric missing markers. Zero is an observed count.');
 const findings=[],groups=new Map();
 function issue(level,record,field,message){
  if(findings.length>=50000)throw Error('More than 50,000 findings. Use the CLI for this dataset.');
  findings.push({level,record,field,message})
 }
 const yearly=freq==='year';
 const label=n=>yearly?String(n).padStart(4,'0'):String(Math.floor(n/12)).padStart(4,'0')+'-'+String(n%12+1).padStart(2,'0');
 rows.forEach((row,i)=>{
  const record=i+2;
  const id=[row[loc],...(extra>=0?[row[extra]]:[])];
  let value=row[period];
  if(freq==='split')value+=/^\d{1,2}$/.test(row[month])?'-'+row[month].padStart(2,'0'):'-?';
  const valid=(yearly?/^\d{4}$/:/^\d{4}-(0[1-9]|1[012])$/).test(value)&&Number(value.slice(0,4))>0;
  if(!valid)issue('Error',record,header[period],'Invalid or missing reporting period.');
  if(id.some(x=>!x.trim()))issue('Error',record,header[loc],'Missing location or group key.');
  else if(valid){
   const key=JSON.stringify(id),t=yearly?Number(value):Number(value.slice(0,4))*12+Number(value.slice(-2))-1;
   if(!groups.has(key))groups.set(key,new Map());
   const dates=groups.get(key);
   if(dates.has(t))issue('Error',record,header[period],'Duplicate key and period. First seen in record '+dates.get(t)+'.');
   else dates.set(t,record);
  }
  for(const k of counts){
   const v=row[k].trim();
   if(!v||markers.includes(v))issue('Warning',record,header[k],'Missing count. Verify whether a value was reported.');
   else if(!/^[+-]?\d+(\.0+)?$/.test(v))issue('Error',record,header[k],'Expected a whole count in decimal notation.');
   else if(v.startsWith('-')&&/[1-9]/.test(v))issue('Error',record,header[k],'Negative count. Check the source record.');
  }
 });
 for(const dates of groups.values()){
  let prev;
  for(const t of [...dates.keys()].sort((a,b)=>a-b)){
   if(t>prev+1)issue('Warning',dates.get(t),header[period],'Gap before this record: '+label(prev+1)+(t>prev+2?' to '+label(t-1):'')+'. Confirm reporting schedule.');
   prev=t;
  }
 }
 const errors=findings.filter(f=>f.level==='Error').length;
 return {records:rows.length,errors,warnings:findings.length-errors,findings}
}
if(typeof module!=='undefined')module.exports={parseCSV,check};
