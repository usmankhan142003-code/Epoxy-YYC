// node build.js : dist/elegance-3 is a normal website folder, dist/elegance-3-link is the same site packed for the private link.  needs: npm i three esbuild
const fs=require('fs'),D=__dirname,A=D+'/../elegance/img/',out=D+'/../dist/elegance-3',o2=out+'-link',es=require('esbuild');
for(const d of[out,o2]){fs.rmSync(d,{recursive:true,force:true});fs.mkdirSync(d+'/',{recursive:true})}
const js=es.buildSync({entryPoints:[D+'/main.js'],bundle:true,minify:true,format:'iife',write:false,target:'es2020',legalComments:'none',nodePaths:(process.env.NODE_PATH||'').split(':').filter(Boolean)}).outputFiles[0].text.replace(/<\/script/g,'<\\/script');
const page=fs.readFileSync(D+'/index.html','utf8').replace('/*MAIN*/',()=>js),F={};
for(const f of fs.readdirSync(A))if(/^[klbmutq]_.*webp$/.test(f)&&!/_mix/.test(f))F[f.slice(0,-5)]=A+f;
for(const k of['house','depth','sw'])for(const f of fs.readdirSync(D+'/'+k))F[k+'/'+f.slice(0,-5)]=D+`/${k}/`+f;
fs.writeFileSync(out+'/index.html',page);for(const n in F){const t=`${out}/img/${n}.webp`;fs.mkdirSync(require('path').dirname(t),{recursive:true});fs.copyFileSync(F[n],t)}for(const f of['marcellus.woff2','hanken.woff2'])fs.copyFileSync(D+'/'+f,out+'/'+f);
const uri=(f,t='image/webp')=>`data:${t};base64,`+fs.readFileSync(f).toString('base64'),P=[{},{},{},{},{}];
for(const n in F)P[n==='house/h'?0:/^house/.test(n)?1:/^(k|l|sw|depth)/.test(n)?2:/^(b|m)_/.test(n)?3:4][n]=uri(F[n]);
let tags='<script>window.PACK={}</script>';P.forEach((p,i)=>{fs.writeFileSync(`${o2}/p${i}.js`,`Object.assign(window.PACK,${JSON.stringify(p)});window.onPack&&onPack()`);tags+=`<script src="p${i}.js" async></script>`});
fs.writeFileSync(o2+'/index.html',page.replace('<!--PACK-->',()=>tags).replace(/url\((\w+\.woff2)\)/g,(_,f)=>`url(${uri(D+'/'+f,'font/woff2')})`));
for(const d of[out,o2])console.log(d,(fs.readdirSync(d,{recursive:true}).reduce((a,f)=>{const s=fs.statSync(d+'/'+f);return a+(s.isFile()?s.size:0)},0)/1e6).toFixed(1)+' MB');
