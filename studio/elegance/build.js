// Fills in layer positions and film lengths, then writes studio/dist/elegance/ (a normal website folder)
// and studio/dist/elegance-link/ (the same page packed into a few files for the private preview link)
const fs=require('fs'),p=require('path'),D=__dirname,out=p.join(D,'../dist/elegance'),o2=p.join(D,'../dist/elegance-link');
const N=['x','f','l','m','e','u','t','s'],film=fs.readdirSync(D+'/img/film').sort(),fr=Object.fromEntries(N.map(n=>[n,film.filter(f=>f[0]===n)]));
for(const n of N)if(!fr[n].length)console.log('missing scene',n);
for(const d of[out,o2]){fs.rmSync(d,{recursive:true,force:true});fs.mkdirSync(d,{recursive:true})}
const page=fs.readFileSync(D+'/index.html','utf8').replace('/*LAYERS*/{}',()=>fs.readFileSync(D+'/img/layers.json','utf8')).replace('/*FRAMES*/{}',JSON.stringify(Object.fromEntries(N.map(n=>[n,fr[n].length]))));
fs.writeFileSync(out+'/index.html',page);fs.cpSync(D+'/img',out+'/img',{recursive:true});fs.rmSync(out+'/img/layers.json');fs.copyFileSync(D+'/hanken.woff2',out+'/hanken.woff2');
const uri=(f,t='image/webp')=>`data:${t};base64,`+fs.readFileSync(f).toString('base64'),I=D+'/img/',P={};
for(const f of fs.readdirSync(I))if(/^([klbr]|s)_/.test(f))P[f.slice(0,-5)]=uri(I+f);
fs.writeFileSync(o2+'/rooms.js','window.PACK='+JSON.stringify(P));fs.writeFileSync(o2+'/lift.js','window.LIFT='+JSON.stringify(fs.readdirSync(I+'lift').sort().map(f=>uri(I+'lift/'+f))));
let tags='<script>window.FILM={}</script>';for(const n of N){fs.writeFileSync(`${o2}/film-${n}.js`,`window.FILM.${n}=${JSON.stringify(fr[n].map(f=>uri(I+'film/'+f)))};window.onFilm&&onFilm()`);tags+=`<script src="film-${n}.js" async></script>`}
fs.writeFileSync(o2+'/index.html',page.replace('<!--PACK-->',()=>tags+'<script src="rooms.js"></script><script src="lift.js" defer></script>').replace('hanken.woff2',()=>uri(D+'/hanken.woff2','font/woff2')).replace(/src="img\/(\w+\.webp)"/g,(_,f)=>`src="${uri(I+f)}"`));
for(const d of[out,o2])console.log(d,(fs.readdirSync(d,{recursive:true}).reduce((a,f)=>{const s=fs.statSync(d+'/'+f);return a+(s.isFile()?s.size:0)},0)/1e6).toFixed(1)+' MB');
