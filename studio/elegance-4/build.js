// node build.js : dist/elegance-4 is a normal website folder, dist/elegance-4-link is the same site packed for the private link.  needs: npm i esbuild
const fs=require('fs'),path=require('path'),D=__dirname,A=D+'/../elegance/img/',E3=D+'/../elegance-3/',out=D+'/../dist/elegance-4',o2=out+'-link',es=require('esbuild');
for(const d of[out,o2]){fs.rmSync(d,{recursive:true,force:true});fs.mkdirSync(d,{recursive:true})}
const js=es.buildSync({entryPoints:[D+'/main.js'],bundle:true,minify:true,format:'iife',write:false,target:'es2022',legalComments:'none'}).outputFiles[0].text.replace(/<\/script/g,'<\\/script');
const LG=JSON.parse(fs.readFileSync(E3+'logo.json')),box=LG.box||'150 330 4950 2450',svg=t=>`<svg viewBox="${box}" aria-hidden="true"><g fill-rule="evenodd"><path fill="${t?'#ad8337':'currentColor'}" d="${LG.gold}"/><path fill="${t?'#ad8337':'currentColor'}" d="${LG.roof}"/></g></svg>`;
const page=fs.readFileSync(D+'/index.html','utf8').replace('/*MAIN*/',()=>js).replace('<!--LOGO-->',()=>svg(0)).replace('<!--MARK-->',()=>svg(1)),F={};
for(const f of fs.readdirSync(A))if(/^[klbmutq]_.*webp$/.test(f)&&!/_mix/.test(f))F[f.slice(0,-5)]=A+f;
for(const k of['house','depth','sw'])for(const f of fs.readdirSync(E3+k))F[k+'/'+f.slice(0,-5)]=E3+k+'/'+f;
for(const k of['d','p'])for(const f of fs.readdirSync(`${D}/film/${k}`))F[`film/${k}/`+f.slice(0,-5)]=`${D}/film/${k}/${f}`;
fs.writeFileSync(out+'/index.html',page);for(const n in F){const t=`${out}/img/${n}.webp`;fs.mkdirSync(path.dirname(t),{recursive:true});fs.copyFileSync(F[n],t)}fs.copyFileSync(D+'/hanken.woff2',out+'/hanken.woff2');
const uri=(f,t='image/webp')=>`data:${t};base64,`+fs.readFileSync(f).toString('base64'),P={};
const which=n=>/^film/.test(n)?(m=>`${m[1]}-${m[2]}${m[2]==='x'?+(+m[3]>=30):''}`)(n.match(/film\/(.)\/(.)(\d+)/)):/^sw|^depth|^k_/.test(n)?'r1':/^[lm]_/.test(n)?'r2':/^house/.test(n)?'h':'r3';
for(const n in F)(P[which(n)]??={})[n]=uri(F[n]);
for(const k in P)fs.writeFileSync(`${o2}/${k}.js`,`Object.assign(window.PACK,${JSON.stringify(P[k])});window.onPack&&onPack()`);
const tags=`<script>window.PACK={};{const v=Math.min(screen.width,screen.height)<700?'p':'d';for(const n of[v+'-x0','r1',v+'-x1',v+'-f','r2',v+'-l',v+'-m','r3','h']){const s=document.createElement('script');s.src=n+'.js';s.async=false;document.head.append(s)}}</script>`;
fs.writeFileSync(o2+'/index.html',page.replace('<!--PACK-->',()=>tags).replace(/url\((\w+\.woff2)\)/g,(_,f)=>`url(${uri(D+'/'+f,'font/woff2')})`));
for(const d of[out,o2])console.log(path.basename(d),(fs.readdirSync(d,{recursive:true}).reduce((a,f)=>{const s=fs.statSync(d+'/'+f);return a+(s.isFile()?s.size:0)},0)/1e6).toFixed(1)+' MB');
