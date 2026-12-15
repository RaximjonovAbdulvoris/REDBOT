// Offline receiver test; no Google requests or real applicant data.
const vm = require('node:vm');
const fs = require('node:fs');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const tabs = new Map();
function sheet() {
  const data=[];
  return {data,getLastRow:()=>data.length,getRange:(r,c,n,w)=>({
    setValues(rows){for(let i=0;i<rows.length;i++) data[r-1+i]=rows[i].slice();},
    getDisplayValues(){return data.slice(r-1,r-1+n).map(row=>row.slice(c-1,c-1+w));}
  })};
}
const secret='offline-test-secret-'.repeat(3);
const context={
  ContentService:{MimeType:{JSON:'json'},createTextOutput:text=>({text,setMimeType(){return this;}})},
  PropertiesService:{getScriptProperties:()=>({getProperty:k=>k==='SHEETS_SECRET'?secret:'offline-book'})},
  Utilities:{Charset:{UTF_8:'utf8'},computeHmacSha256Signature:(s,k)=>[...crypto.createHmac('sha256',k).update(s).digest()],base64Decode:s=>Buffer.from(s,'base64'),newBlob:b=>({getDataAsString:()=>b.toString('utf8')})},
  LockService:{getScriptLock:()=>({waitLock(){},releaseLock(){}})},
  SpreadsheetApp:{openById:()=>({getSheetByName:n=>tabs.get(n),insertSheet:n=>{const s=sheet();tabs.set(n,s);return s;}}),flush(){}},
};
vm.createContext(context);
vm.runInContext(fs.readFileSync('integrations/brand_sheets.gs','utf8'),context);
function send(kind,code,bad=false){
 const payload=Buffer.from(JSON.stringify({kind,code,region:'tashkent',created_at:'2026-12-15T12:00:00+05:00',fields:{name:'Fictional test',phone:'+998901234567',model:'Cobalt',year:'2022',color:'Oq',plate:'01 a 123 bc'}})).toString('base64');
 const timestamp=String(Math.floor(Date.now()/1000));
 const signature=crypto.createHmac('sha256',bad?'wrong':secret).update(timestamp+'.'+payload).digest('hex');
 return JSON.parse(context.doPost({postData:{contents:JSON.stringify({timestamp,payload,signature})}}).text);
}
assert.equal(send('brand','RD-000001',true).ok,false);
assert.equal(tabs.size,0);
assert.equal(send('brand','RD-000001').ok,true);
assert.equal(send('brand','RD-000001').duplicate,true);
assert.equal(tabs.get('Brend').data.length,2);
assert.equal(tabs.get('Brend').data[1][7],'01A123BC');
assert.equal(send('spectre','RD-000002').ok,true);
assert.equal(tabs.get('Spectre').data.length,2);
console.log('Receiver: signature, two routes, normalization and deduplication passed');
