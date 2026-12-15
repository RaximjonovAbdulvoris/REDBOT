// Script properties: SHEETS_SECRET (same as BRAND_SHEETS_SECRET), SPREADSHEET_ID.
// Creates Brend/Spectre tabs in the supplied workbook; never uses another park.
function reply(value) {
  return ContentService.createTextOutput(JSON.stringify(value)).setMimeType(ContentService.MimeType.JSON);
}
function hex(bytes) { return bytes.map(x => ('0' + ((x + 256) % 256).toString(16)).slice(-2)).join(''); }
function safeText(value) { const text = String(value); return /^[=+\-@]/.test(text) ? "'" + text : text; }
function doPost(e) {
  try {
    const props = PropertiesService.getScriptProperties();
    const secret = props.getProperty('SHEETS_SECRET');
    const id = props.getProperty('SPREADSHEET_ID');
    if (!secret || secret.length < 32 || !id) return reply({ok:false, reason:'configuration'});
    if (!e || !e.postData || e.postData.contents.length > 16000) return reply({ok:false, reason:'request'});
    const request = JSON.parse(e.postData.contents);
    if (!/^\d{10,11}$/.test(String(request.timestamp)) || Math.abs(Date.now()/1000 - Number(request.timestamp)) > 300 ||
        typeof request.payload !== 'string' || !/^[a-f0-9]{64}$/.test(request.signature)) return reply({ok:false, reason:'signature_format'});
    const expected = hex(Utilities.computeHmacSha256Signature(String(request.timestamp) + '.' + request.payload, secret, Utilities.Charset.UTF_8));
    let mismatch = 0;
    for (let i = 0; i < expected.length; i++) mismatch |= expected.charCodeAt(i) ^ request.signature.charCodeAt(i);
    if (mismatch) return reply({ok:false, reason:'secret_mismatch'});
    const payload = JSON.parse(Utilities.newBlob(Utilities.base64Decode(request.payload)).getDataAsString('UTF-8'));
    const f = payload.fields;
    const keys = ['name','phone','model','year','color','plate'];
    if (!/^RD-\d{6,}$/.test(payload.code) || !['brand','spectre'].includes(payload.kind) || payload.region !== 'tashkent' ||
        !f || keys.some(k => typeof f[k] !== 'string' || !f[k].trim() || f[k].length > 300) ||
        typeof payload.created_at !== 'string' || payload.created_at.length > 40) return reply({ok:false, reason:'fields'});
    const plate = f.plate.replace(/\s+/g,'').toUpperCase();
    const headers = ['Ariza kodi','Yuborilgan vaqt','Ism-familiya','Telefon','Model','Yil','Rang','Davlat raqami'];
    const values = [payload.code,payload.created_at,f.name,f.phone,f.model,f.year,f.color,plate].map(safeText);
    const lock = LockService.getScriptLock();
    lock.waitLock(15000);
    try {
      const book = SpreadsheetApp.openById(id);
      const tab = payload.kind === 'brand' ? 'Brend' : 'Spectre';
      const sheet = book.getSheetByName(tab) || book.insertSheet(tab);
      if (sheet.getLastRow() === 0) sheet.getRange(1,1,1,8).setValues([headers]);
      if (sheet.getRange(1,1,1,8).getDisplayValues()[0].some((v,i) => v !== headers[i])) return reply({ok:false, reason:'headers'});
      // Read identifiers in the dedicated code column; retries cannot append twice.
      const last = sheet.getLastRow();
      const rows = last > 1 ? sheet.getRange(2,1,last-1,1).getDisplayValues() : [];
      const index = rows.findIndex(row => row[0] === payload.code);
      if (index >= 0) return reply({ok:true, code:payload.code, duplicate:true});
      sheet.getRange(last+1,1,1,8).setValues([values]);
      SpreadsheetApp.flush();
      return reply({ok:true, code:payload.code});
    } finally { lock.releaseLock(); }
  } catch (error) {
    return reply({ok:false, reason:'receiver_error'});
  }
}
