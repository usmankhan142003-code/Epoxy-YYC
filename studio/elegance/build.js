// Fills layer positions into the page and writes studio/dist/elegance/
const fs=require('fs'),p=require('path'),out=p.join(__dirname,'../dist/elegance');
fs.rmSync(out,{recursive:true,force:true});fs.mkdirSync(out,{recursive:true});
fs.writeFileSync(out+'/index.html',fs.readFileSync(__dirname+'/index.html','utf8').replace('/*LAYERS*/{}',()=>fs.readFileSync(__dirname+'/img/layers.json','utf8')));
fs.cpSync(__dirname+'/img',out+'/img',{recursive:true});fs.rmSync(out+'/img/layers.json');fs.copyFileSync(__dirname+'/hanken.woff2',out+'/hanken.woff2');
// Three-file version for sharing as a private link: page, rooms, floor-lift frames
const o2=p.join(__dirname,'../dist/elegance-link');fs.rmSync(o2,{recursive:true,force:true});fs.mkdirSync(o2);
const uri=(f,t='image/webp')=>`data:${t};base64,`+fs.readFileSync(f).toString('base64'),I=out+'/img/',P={};
for(const f of fs.readdirSync(I))if(/^([klb]|s)_/.test(f))P[f.slice(0,-5)]=uri(I+f);
fs.writeFileSync(o2+'/rooms.js','window.PACK='+JSON.stringify(P));fs.writeFileSync(o2+'/lift.js','window.LIFT='+JSON.stringify(fs.readdirSync(I+'lift').sort().map(f=>uri(I+'lift/'+f))));
fs.writeFileSync(o2+'/index.html',fs.readFileSync(out+'/index.html','utf8').replace('<!--PACK-->','<script src="rooms.js"></script><script src="lift.js" defer></script>').replace('hanken.woff2',()=>uri(out+'/hanken.woff2','font/woff2')).replace(/src="img\/(\w+\.webp)"/g,(_,f)=>`src="${uri(I+f)}"`));
