// node build.js [elegance-2] : dist/<name> is a normal website folder, dist/<name>-link is the same site packed for the private link
const fs=require('fs'),D=__dirname,N=process.argv[2]||'elegance',P=D+'/../'+N,out=D+'/../dist/'+N,o2=out+'-link',I=D+'/img/';
for(const d of[out,o2]){fs.rmSync(d,{recursive:true,force:true});fs.mkdirSync(d,{recursive:true})}
const page=fs.readFileSync(P+'/index.html','utf8').replace('/*LAYERS*/{}',()=>fs.readFileSync(I+'layers.json','utf8')).replace('/*CAMS*/{}',()=>fs.readFileSync(I+'cams.json','utf8')).replace('/*WALK3D*/',()=>fs.readFileSync(D+'/walk3d.js','utf8'));
fs.writeFileSync(out+'/index.html',page);fs.cpSync(I,out+'/img',{recursive:true});for(const f of['layers.json','cams.json'])fs.rmSync(out+'/img/'+f);for(const f of fs.readdirSync(P)){if(f.endsWith('.woff2'))fs.copyFileSync(P+'/'+f,out+'/'+f);if(P!==D&&f.endsWith('.webp'))fs.copyFileSync(P+'/'+f,out+'/img/'+f)}
const uri=(f,t='image/webp')=>`data:${t};base64,`+fs.readFileSync(f).toString('base64'),parts=[{},{},{},{}];
// first pack: the opening scenes. the rest follows in the background
for(const f of fs.readdirSync(I))if(/^([klbmutqr]|s)_/.test(f))parts[/^(k|s)_/.test(f)?1:/^[lmbr]_/.test(f)?2:3][f.slice(0,-5)]=uri(I+f);
for(const f of fs.readdirSync(I+'w'))parts[/^(snow|F)/.test(f)?0:/^(N|K)/.test(f)?1:/^(L|M|E)/.test(f)?2:3]['w/'+f.slice(0,-5)]=uri(I+'w/'+f);
if(P!==D)for(const f of fs.readdirSync(P))if(f.startsWith('x_'))parts[1][f.slice(0,-5)]=uri(P+'/'+f);
let tags='<script>window.PACK={}</script>';parts.forEach((p,i)=>{fs.writeFileSync(`${o2}/rooms-${i}.js`,`Object.assign(window.PACK,${JSON.stringify(p)});window.onPack&&onPack()`);tags+=`<script src="rooms-${i}.js" async></script>`});
fs.writeFileSync(o2+'/lift.js','window.LIFT='+JSON.stringify(fs.readdirSync(I+'lift').sort().map(f=>uri(I+'lift/'+f))));
fs.writeFileSync(o2+'/index.html',page.replace('<!--PACK-->',()=>tags+'<script src="lift.js" defer></script>').replace(/url\((\w+\.woff2)\)/g,(_,f)=>`url(${uri(P+'/'+f,'font/woff2')})`).replace(/src="img\/(\w+\.webp)"/g,(_,f)=>`src="${uri((fs.existsSync(I+f)?I:P+'/')+f)}"`));
for(const d of[out,o2])console.log(d,(fs.readdirSync(d,{recursive:true}).reduce((a,f)=>{const s=fs.statSync(d+'/'+f);return a+(s.isFile()?s.size:0)},0)/1e6).toFixed(1)+' MB');
