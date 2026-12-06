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
