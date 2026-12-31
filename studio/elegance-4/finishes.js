// the finishes. option 0 is what the photo already shows. fx = where to look on a tall phone
const R={k:{n:'Kitchen',e:{cab:[86,17],stone:[41,68],floor:[9,76],metal:[46.5,51]}},l:{n:'Living room',e:{fire:[79,24],floor:[61.5,80]}},m:{n:'Primary bedroom',e:{wall:[17,30],ceil:[33,5],win:[56.2,40]}},b:{n:'Primary ensuite',e:{tile:[36,18],cab:[72,79],metal:[77,57]}},u:{n:'Second bedroom',e:{wall:[30,30],ceil:[60,5],win:[80.3,49]}},t:{n:'Front bedroom',e:{wall:[23,32],ceil:[33,7],win:[55.4,54]}},q:{n:'Lower suite',e:{cab:[82,40],stone:[45,62],floor:[20,74.5]}}};
const E={cab:['Cabinets',['Pale oak','Matte black','Deep green','Warm white'],['','black','green','cream'],['#c9a77c','#2a2b2e','#1f4433','#ece5d6']],
stone:['Stone',['Soft grey marble','Black marble','Gold-vein marble','Sand quartzite'],['','black','gold','sand']],
floor:['Floors',['Light oak','Smoked oak','Oak herringbone'],['','dark','herr']],
fire:['Fireplace',['White plaster','Black steel','Red brick','Cream travertine'],['','steel','brick','trav']],
tile:['Tile',['Pale stone','Charcoal slate','Green handmade tile','Travertine'],['','char','green','trav']],
wall:['Feature wall',['Soft white','Midnight blue','Sage green','Oak slats'],['','navy','sage','slat'],['#e9e7e2','#39465a','#a3ab92','repeating-linear-gradient(90deg,#c19a70 0 7px,#221c16 7px 10px)']],
ceil:['Ceiling',['Painted white','Smoked oak boards','Pale oak boards'],['','smoke','oak'],['#f1f0ec','repeating-linear-gradient(8deg,#75543c 0 9px,#563b29 9px 10px)','repeating-linear-gradient(8deg,#c9a77c 0 9px,#a8875f 9px 10px)']],
win:['Windows',['Black frames','White frames','Bronze frames'],['','white','bronze'],['#1c1d1f','#f3f2ee','#6b5038']],
metal:['Faucets',['Brushed nickel','Matte black','Aged brass','Brushed gold'],['','black','brass','gold'],['linear-gradient(120deg,#8d8f90,#dcdddd 45%,#8b8d8e)','linear-gradient(120deg,#111,#4a4a4c 45%,#141414)','linear-gradient(120deg,#6d4d20,#c29a55 45%,#6f5023)','linear-gradient(120deg,#a37c3c,#efd394 45%,#a8813f)']]};
const EQ={stone:['Stone',['White marble','Black granite','Sand stone'],['','black','sand'],['#f0ece6','#2a2c30','#d3bfa2']],floor:['Floors',['Light oak','Smoked oak','Grey oak'],['','dark','grey'],['#c9a77c','#6d4f39','#a59b8c']]};
const O=(r,e)=>r==='q'&&EQ[e]||E[e],bed=r=>'mut'.includes(r);
const LK=['Nordic','Midnight','Heritage','Riviera'],lv=(r,e,i)=>r==='q'?(e==='cab'?i:e==='stone'?[0,1,0,2][i]:[0,1,1,0][i]):e==='floor'?[0,1,2,0][i]:e==='ceil'?[0,1,2,2][i]:e==='win'?[0,0,2,1][i]:i;
for(const[r,x]of Object.entries({k:.05,l:.42,m:.1,b:-.1,u:.35,t:.05,q:.2}))R[r].fx=x;
// which thing wins when two overlap under your finger
const TAP=['metal','win','stone','tile','fire','cab','ceil','wall','floor'];
export{R,O,LK,lv,TAP};
