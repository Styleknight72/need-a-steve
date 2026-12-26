'use strict';
const form=document.getElementById('request-form');
form.addEventListener('submit',event=>{
 event.preventDefault();
 if(!form.reportValidity())return;
 const values=new FormData(form);
 const output=['First name: '+values.get('name').trim(),'Topic: '+values.get('category'),'','Description:',values.get('details').trim()].join('\n');
 document.getElementById('summary-text').value=output;
 document.getElementById('summary').hidden=false;
 document.getElementById('done').textContent='Your email app should open. Please review and send your message; it has not been sent yet.';
 const subject='Need a Steve? — '+values.get('category');
 window.location.href='mailto:Styleknight72@gmail.com?subject='+encodeURIComponent(subject)+'&body='+encodeURIComponent(output);
});
document.getElementById('download').addEventListener('click',()=>{
 const text=document.getElementById('summary-text').value;
 const url=URL.createObjectURL(new Blob([text],{type:'text/plain;charset=utf-8'}));
 const link=document.createElement('a');link.href=url;link.download='NeedASteve_Request.txt';link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
});