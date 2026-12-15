const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350}});
for(const d of fs.readdirSync('out').sort()){for(const f of fs.readdirSync('out/'+d).filter(x=>x.endsWith('.html'))){
const h='out/'+d+'/'+f;const j=h.replace('.html','.jpg');if(fs.existsSync(j)&&fs.statSync(j).mtimeMs>fs.statSync(h).mtimeMs)continue;
await p.goto('file://'+path.resolve(h));await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:j,type:'jpeg',quality:92});}}
await b.close();})();
