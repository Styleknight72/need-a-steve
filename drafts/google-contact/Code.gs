// Need a Steve — draft Apps Script endpoint. Review and test before publishing.
const DESTINATION = 'Styleknight72@gmail.com';
const TOPICS = ['Technology & connectivity','AI & digital confidence','Everyday assistance','Projects & problem-solving','Something else / not sure'];
function page(title, text) {
  const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  return HtmlService.createHtmlOutput('<!doctype html><html lang="en"><head><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+esc(title)+'</title></head><body style="font:18px/1.5 system-ui;margin:3rem auto;padding:0 1.5rem;max-width:38rem"><h1>'+esc(title)+'</h1><p>'+esc(text)+'</p><p><a href="https://needasteve.com/#request">Return to Need a Steve</a></p></body></html>');
}
function doPost(e) {
  const p = e && e.parameter || {};
  if (p.website) return page('Unable to send', 'Please email Steve directly at Styleknight72@gmail.com.');
  const clean = (v, n) => String(v || '').trim().slice(0,n);
  const name = clean(p.name,100), email = clean(p.email,254), phone = clean(p.phone,40);
  const category = clean(p.category,100), details = clean(p.details,1500);
  if (!name || !details || !TOPICS.includes(category) || (!email && !phone) || (email && (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) || /[\r\n]/.test(email)))) {
    return page('Request not sent', 'Please go back and provide your name, topic, message, and at least an email address or phone number. You can also email Steve directly at Styleknight72@gmail.com.');
  }
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(5000)) return page('Request not sent', 'Please try again later or email Steve directly at Styleknight72@gmail.com.');
  try {
    const cache = CacheService.getScriptCache();
    const count = Number(cache.get('requests_per_minute') || 0);
    if (count >= 5) return page('Request not sent', 'The form is busy. Please try again later or email Steve directly at Styleknight72@gmail.com.');
    cache.put('requests_per_minute', String(count + 1), 60);
    if (MailApp.getRemainingDailyQuota() < 1) return page('Request not sent', 'The form is temporarily unavailable. Please email Steve directly at Styleknight72@gmail.com.');
    const body = ['Name: '+name, 'Email: '+email, 'Phone: '+phone, 'Topic: '+category, '', 'Message:', details].join('\n');
    const mail = {to: DESTINATION, subject:'Need a Steve? — New request', body:body};
    if (email) mail.replyTo = email;
    MailApp.sendEmail(mail);
    return page('Request sent', 'Your request was sent to Steve. This does not book a service; Steve will contact you.');
  } catch (err) {
    return page('Request not sent', 'There was a problem sending your request. Please email Steve directly at Styleknight72@gmail.com.');
  } finally { lock.releaseLock(); }
}
