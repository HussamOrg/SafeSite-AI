import { mkdirSync, copyFileSync, writeFileSync } from "node:fs";
const target = "dist/api-docs";
mkdirSync(target, { recursive: true });
for (const name of ["swagger-ui-bundle.js", "swagger-ui.css"])
  copyFileSync("node_modules/swagger-ui-dist/" + name, target + "/" + name);
writeFileSync(
  target + "/init.js",
  `window.addEventListener('load',()=>SwaggerUIBundle({url:'/openapi.json',dom_id:'#swagger-ui',deepLinking:true,presets:[SwaggerUIBundle.presets.apis],layout:'BaseLayout',validatorUrl:null}));`,
);
