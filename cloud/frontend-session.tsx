import {useEffect,useState} from 'react';
import {t} from './i18n';
const originalFetch=window.fetch.bind(window);
let csrf='';
async function session(){const r=await originalFetch('/auth/session');if(!r.ok){location.assign('/login');throw new Error('Authentication required.')}const data=await r.json();csrf=data.csrf;return data}
window.fetch=async(input:RequestInfo|URL,options:RequestInit={})=>{
 const url=new URL(input instanceof Request?input.url:String(input),location.href);
 const method=(options.method||(input instanceof Request?input.method:'GET')).toUpperCase();
 if(url.origin===location.origin && !['GET','HEAD','OPTIONS'].includes(method)){
  if(!csrf)await session();
  const headers=new Headers(options.headers||(input instanceof Request?input.headers:undefined));headers.set('X-CSRF-Token',csrf);options={...options,headers};
 }
 const response=await originalFetch(input,options);
 if(response.status===401 && url.origin===location.origin)location.assign('/login');
 return response;
};
export function CloudAccount(){
 const [name,setName]=useState(''),[source,setSource]=useState('');
 useEffect(()=>{session().then(data=>{setName(data.username);setSource(data.source_url||'')}).catch(()=>{})},[]);
 return <div className="cloud-account"><bdi>{name}</bdi>{source&&<a href={source} target="_blank" rel="noopener noreferrer">{t('cloud_source')}</a>}<button className="button secondary" onClick={async()=>{const r=await fetch('/auth/logout',{method:'POST'});if(r.ok){sessionStorage.removeItem('safesite-supervisor');location.replace('/login')}}}>{t('cloud_logout')}</button></div>;
}

export function CloudHistoryReset() {
 const [owner,setOwner]=useState(false);
 const [open,setOpen]=useState(false);
 const [confirmation,setConfirmation]=useState('');
 const [busy,setBusy]=useState(false);
 const [message,setMessage]=useState('');
 useEffect(()=>{session().then(data=>setOwner(data.username==='owner')).catch(()=>{})},[]);
 if (!owner) return null;

 async function clear(event:React.FormEvent) {
  event.preventDefault();
  if (busy || confirmation!=='DELETE') return;
  setBusy(true);
  setMessage('');
  try {
   const response=await fetch('/api/owner/inspection-history', {method:'POST',body:confirmation});
   if (response.ok) {
    setOpen(false);
    setConfirmation('');
    setMessage('history_cleared');
   } else if (response.status===409) {
    setMessage('history_busy');
   } else {
    const data=await response.json().catch(()=>null);
    setMessage(data?.error==='photo_cleanup'?'history_photo_cleanup':'history_failed');
   }
  } catch {
   setMessage('history_connection');
  } finally {
   setBusy(false);
  }
 }

 return <section className="panel" aria-labelledby="history-reset-heading">
  <div className="panel-heading"><h2 id="history-reset-heading">{t('history_clear')}</h2></div>
  {open ? <form onSubmit={clear} className="form-stack">
   <p className="notice error" role="alert">{t('history_warning')}</p>
   <label>{t('history_confirm')}<input dir="ltr" autoComplete="off" maxLength={6} value={confirmation} disabled={busy} onChange={event=>setConfirmation(event.target.value)}/></label>
   <div>
    <button type="submit" className="button danger-outline" disabled={busy || confirmation!=='DELETE'}>{t(busy?'history_clearing':'history_execute')}</button>{' '}
    <button type="button" className="button secondary" disabled={busy} onClick={()=>{setOpen(false);setConfirmation('');setMessage('')}}>{t('history_cancel')}</button>
   </div>
  </form> : <button type="button" className="button danger-outline" onClick={()=>{setOpen(true);setMessage('')}}>{t('history_clear')}</button>}
  {message && <p role="status">{t(message)}</p>}
 </section>;
}
