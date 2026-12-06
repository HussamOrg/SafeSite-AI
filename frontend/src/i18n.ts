import {useSyncExternalStore} from 'react';
import en from './locales/en.json';
import ar from './locales/ar.json';
const english=en as Record<string,string>,arabic=ar as Record<string,string>;
let language:'en'|'ar'=localStorage.getItem('safesite-language')==='ar'?'ar':'en';
const listeners=new Set<()=>void>();
const reverse=new Map(Object.entries(english).map(([key,value])=>[value.trim(),key]));
export const locale=()=>language==='ar'?'ar-SA-u-ca-gregory':'en-GB-u-ca-gregory';
export function t(key:string,params:Record<string,unknown>={}){let value=(language==='ar'?arabic[key]:english[key])??english[key]??key;return value.replace(/\{(\w+)\}/g,(_,k)=>typeof params[k]==='number'?formatNumber(params[k] as number):String(params[k]??''))}
export function tv(value:unknown):string{if(value==null)return '';const text=String(value),key=reverse.get(text.trim());return key?t(key):text}
export const formatNumber=(value:number)=>new Intl.NumberFormat(locale(),{maximumFractionDigits:2}).format(value);
export const formatDate=(value:string)=>new Date(value).toLocaleString(locale(),{dateStyle:'medium',timeStyle:'short'});
export function formatPeriod(value:string){
 if(/^\d{4}-\d{2}-\d{2}$/.test(value))return new Date(value+'T12:00:00Z').toLocaleDateString(locale(),{year:'numeric',month:'short',day:'numeric',timeZone:'UTC'});
 if(/^\d{4}-\d{2}$/.test(value))return new Date(value+'-01T12:00:00Z').toLocaleDateString(locale(),{year:'numeric',month:'short',timeZone:'UTC'});
 const week=value.match(/^(\d{4})-W(\d{2})$/);if(week)return new Intl.NumberFormat(locale(),{useGrouping:false}).format(Number(week[1]))+' · '+tv('Week')+' '+formatNumber(Number(week[2]));
 return value;
}
export const getLanguage=()=>language;
export function present<T>(value:T){return typeof value==='string'?tv(value):typeof value==='number'?formatNumber(value):value}
function apply(){document.documentElement.lang=language==='ar'?'ar-SA':'en';document.documentElement.dir=language==='ar'?'rtl':'ltr'}
apply();
export function setLanguage(value:string){language=value==='ar'?'ar':'en';localStorage.setItem('safesite-language',language);apply();listeners.forEach(fn=>fn())}
export function useLanguage(){return useSyncExternalStore(fn=>{listeners.add(fn);return()=>{listeners.delete(fn)}},()=>language)}
export function systemLabel(value:string){
 const exact=tv(value);if(exact!==value)return exact;
 const prefixes=['Full photograph: ','Manual ','Confirmed ','Rejected '];
 for(const prefix of prefixes){if(value.startsWith(prefix))return tv(prefix.trim())+' '+tv(value.slice(prefix.length).replace(' violation',''))}
 const split=value.match(/^(VIO-\d+): (.*)$/);if(split)return split[1]+': '+tv(split[2]);
 return value;
}
export function errorText(value:string){
 const exact=tv(value.replace(/^Value error, /,''));
 if(exact!==value.replace(/^Value error, /,''))return exact;
 if(language==='en')return value;
 if(value.includes('Failed to fetch')||value.includes('NetworkError'))return tv('Unable to connect to the local server. Start SafeSite and try again.');
 return tv('Please check the entered values and try again.');
}
export function systemNotes(decision:string,notes:string){
 if(decision.startsWith('Rejected ')||decision.startsWith('Full photograph: ')){
  const reasons=['Incorrect AI detection','Required PPE is present','Object incorrectly classified','Duplicate detection','Insufficient visual evidence','Other','No person visible','Poor image quality','PPE obscured or not visible'];
  for(const reason of reasons){
   if(notes===reason)return tv(reason);
   if(notes.startsWith(reason+' — '))return tv(reason)+notes.slice(reason.length);
  }
 }
 return notes;
}
