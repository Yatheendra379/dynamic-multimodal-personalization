'use strict';
const $=id=>document.getElementById(id);
let apiBase = location.port==='8000' ? location.origin : '';
let imageUrl;
const cleanList=value=>value.split(',').map(x=>x.trim().slice(0,200)).filter(Boolean).slice(0,10);
function updateMode(){ $('mode').textContent=apiBase ? 'API mode · Requests use the connected Python service. Status labels show generated or fallback output.' : 'Interactive fallback demo · Runs in your browser. Live AI models are not connected.'; }
updateMode();
$('connect').onclick=()=>{try{const url=new URL($('api').value||location.origin);if(!['http:','https:'].includes(url.protocol))throw Error();apiBase=url.origin;updateMode();$('error').textContent='';}catch{$('error').textContent='Enter a valid HTTP or HTTPS API URL.';}};
$('demo').onclick=()=>{apiBase='';updateMode();};
function escapeXML(text){return text.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&apos;'}[c]));}
function browserFallback(body){
 const title=escapeXML(body.product.slice(0,55));
 const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="768" height="512"><rect width="768" height="512" fill="#103f36"/><circle cx="650" cy="80" r="180" fill="#bddb9c"/><text x="45" y="100" fill="white" font-family="sans-serif" font-size="30">Evergreen</text><text x="45" y="290" fill="white" font-family="sans-serif" font-size="24">${title}</text><text x="45" y="440" fill="#bddb9c" font-family="sans-serif" font-size="16">Explore the collection.</text></svg>`;
 return {request_id:crypto.randomUUID(),content:{text:`Discover ${body.product} for your interest in ${body.profile.interests[0]||'everyday discoveries'}. Explore the collection.`,image:{mime_type:'image/svg+xml',base64:btoa(String.fromCharCode(...new TextEncoder().encode(svg))),kind:'brand_template'}},status:{text:'fallback',image:'fallback'},sources:[],cached:false,mode:'browser_demo',note:'Deterministic browser fallback; server RAG and AI models were not invoked.'};
}
function show(result){
 $('copy').textContent=result.content?.text||'No text returned.';
 $('status').textContent=Object.entries(result.status||{}).map(([k,v])=>`${k}: ${v}`).join(' · ');
 $('latency').textContent=`${result.latency_ms} ms`;
 $('sources').textContent=result.mode==='browser_demo' ? result.note : `Brand sources: ${(result.sources||[]).join(', ')} · Request: ${result.request_id}`;
 $('raw').textContent=JSON.stringify({...result,content:{...result.content,image:result.content?.image?{...result.content.image,base64:'[image payload omitted]'}:undefined}},null,2);
 if(imageUrl)URL.revokeObjectURL(imageUrl);
 $('visual').replaceChildren();
 const img=result.content?.image;
 if(img&&['image/png','image/svg+xml'].includes(img.mime_type)){
 const bytes=Uint8Array.from(atob(img.base64),c=>c.charCodeAt(0));
 imageUrl=URL.createObjectURL(new Blob([bytes],{type:img.mime_type}));
 const el=document.createElement('img');el.src=imageUrl;el.alt=img.kind==='generated'?'AI-generated campaign illustration':'Branded fallback campaign template';$('visual').append(el);
 }
}
$('brief').onsubmit=async event=>{
 event.preventDefault();$('generate').disabled=true;$('error').textContent='';
 const body={brand_id:'evergreen',product:$('product').value.trim(),channel:$('channel').value,modalities:['text','image'],profile:{interests:cleanList($('interests').value),recent_actions:cleanList($('actions').value),segment:$('segment').value}};
 const start=performance.now();
 try{
 let result;
 if(apiBase){
 const control=new AbortController();const timer=setTimeout(()=>control.abort(),5000);
 try {const response=await fetch(apiBase+'/v1/generate',{method:'POST',headers:{'Content-Type':'application/json',...($('key').value?{'X-API-Key':$('key').value}:{})},body:JSON.stringify(body),signal:control.signal});if(!response.ok)throw Error(`API returned ${response.status}. Check its URL and API key.`);result=await response.json();}finally{clearTimeout(timer);}
 }else{result=browserFallback(body);result.latency_ms=Math.round((performance.now()-start)*100)/100;}
 show(result);
 }catch(error){$('error').textContent=`${error.name==='AbortError'?'The API did not respond within five seconds.':error.message} No browser fallback was silently substituted.`;}
 finally{$('generate').disabled=false;}
};
