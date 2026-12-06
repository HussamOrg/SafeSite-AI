// One-time extraction/refactor helper. Stable resource IDs, no runtime DOM rewriting.
import ts from '../frontend/node_modules/typescript/lib/typescript.js';
import fs from 'node:fs';import crypto from 'node:crypto';
const dir=new URL('../frontend/src/',import.meta.url);
const en={};
function key(text){const normalized=text.replace(/\s+/g,' ');const id='ui_'+normalized.trim().toLowerCase().replace(/[^a-z0-9]+/g,'_').slice(0,45)+'_'+crypto.createHash('sha1').update(normalized).digest('hex').slice(0,6);en[id]=normalized;return id}
const f=ts.factory;
const call=(s)=>f.createCallExpression(f.createIdentifier('t'),undefined,[f.createStringLiteral(key(s))]);
for(const name of ['main.tsx','review.tsx','management.tsx']){
 const source=ts.createSourceFile(name,fs.readFileSync(new URL(name,dir),'utf8'),ts.ScriptTarget.Latest,true,ts.ScriptKind.TSX);
 function collect(node){if(ts.isStringLiteral(node)&&/[A-Z]/.test(node.text[0]||'')&&!/^[A-Z0-9_-]+$/.test(node.text)&&!node.text.includes('/'))key(node.text);ts.forEachChild(node,collect)}collect(source);
 const result=ts.transform(source,[context=>{
  function visit(node){
   if(ts.isJsxText(node)&&node.text.trim()){return f.createJsxExpression(undefined,call(node.text));}
   if(ts.isJsxAttribute(node)&&['label','title','placeholder','aria-label','alt','caption'].includes(node.name.getText(source))&&node.initializer&&ts.isStringLiteral(node.initializer))return f.updateJsxAttribute(node,node.name,f.createJsxExpression(undefined,call(node.initializer.text)));
   if(ts.isJsxElement(node)&&node.openingElement.tagName.getText(source)==='option'){
    let attrs=node.openingElement.attributes.properties;
    if(!attrs.some(a=>ts.isJsxAttribute(a)&&a.name.getText(source)==='value')){
     const child=node.children.find(x=>ts.isJsxText(x)&&x.text.trim()||ts.isJsxExpression(x));
     const value=child&&ts.isJsxText(child)?f.createStringLiteral(child.text.trim()):child&&ts.isJsxExpression(child)?child.expression:undefined;
     if(value)attrs=f.createNodeArray([...attrs,f.createJsxAttribute(f.createIdentifier('value'),f.createJsxExpression(undefined,value))]);
    }
    node=f.updateJsxElement(node,f.updateJsxOpeningElement(node.openingElement,node.openingElement.tagName,node.openingElement.typeArguments,f.updateJsxAttributes(node.openingElement.attributes,attrs)),node.children,node.closingElement);
   }
   return ts.visitEachChild(node,visit,context);
  }return root=>ts.visitNode(root,visit)
 }]);
 let code=ts.createPrinter({newLine:ts.NewLineKind.LineFeed}).printFile(result.transformed[0]);
 fs.writeFileSync(new URL(name,dir),`import {t,tv,formatDate,formatNumber,useLanguage,setLanguage,getLanguage,errorText,systemLabel} from './i18n';\n`+code);
 result.dispose();
}
fs.mkdirSync(new URL('locales/',dir),{recursive:true});
fs.writeFileSync(new URL('locales/en.json',dir),JSON.stringify(en,null,2)+'\n');
fs.writeFileSync(new URL('locales/ar.json',dir),'{}\n');
console.log(Object.keys(en).length+' English resources extracted');
