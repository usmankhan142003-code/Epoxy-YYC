// Rooms, finishes and where the film stops. Frame numbers are film frames at 30 a second.
const STOPS=[
 {id:'k',f:313,name:'Kitchen',parts:['cab','stone','metal']},
 {id:'l',f:401,name:'Living room',parts:['fire','floor','win']},
 {id:'t',f:781,name:'Front bedroom',parts:['wall','win']},
 {id:'u',f:900,name:'Second bedroom',parts:['wall','drape']},
 {id:'m',f:989,name:'Primary bedroom',parts:['wall','floor','win']},
 {id:'b',f:1095,name:'Ensuite',parts:['tile','cab','metal','win']}];
const PARTS={
 cab:['Cabinets',['Pale oak','Matte black','Deep green','Warm white']],
 stone:['Stone',['Soft grey marble','Black marble','Gold-vein marble','Travertine']],
 metal:['Taps and handles',['Brushed nickel','Matte black','Aged brass','Brushed gold']],
 fire:['Fireplace',['White plaster','Black stone','Red brick','Travertine']],
 floor:['Floor',['Light oak','Smoked oak','Oak herringbone']],
 win:['Window frames',['Black','White','Bronze']],
 wall:['Feature wall',['Soft white','Midnight blue','Sage green','Oak slats']],
 drape:['Curtains',['Linen','Slate blue','Sage','Clay']],
 tile:['Wall tile',['Pale stone','Black stone','Green handmade','Travertine']]};
const ORDER=['floor','stone','tile','fire','cab','wall','drape','win','metal'];
const LOOKS=[
 ['Nordic',{cab:0,stone:0,metal:0,fire:0,floor:0,win:0,wall:0,drape:0,tile:0}],
 ['Midnight',{cab:1,stone:2,metal:2,fire:1,floor:1,win:0,wall:1,drape:1,tile:1}],
 ['Heritage',{cab:2,stone:0,metal:2,fire:2,floor:2,win:2,wall:2,drape:2,tile:2}],
 ['Riviera',{cab:3,stone:3,metal:3,fire:3,floor:0,win:1,wall:3,drape:3,tile:3}]];
// where each changeable surface sits in its room picture: x, y, width, height (of 1920 x 1080), number of finishes
const BOX={"k": {"stone": [0, 369, 1920, 711, 3], "cab": [0, 102, 1920, 870, 3], "metal": [195, 378, 1560, 486, 3]}, "l": {"floor": [438, 825, 999, 255, 2], "fire": [1407, 0, 513, 1080, 3], "win": [393, 249, 771, 597, 2]}, "t": {"wall": [0, 0, 1920, 1080, 3], "win": [642, 0, 948, 795, 2]}, "u": {"wall": [345, 0, 879, 732, 3], "drape": [1185, 0, 735, 1080, 3]}, "m": {"floor": [984, 858, 756, 222, 2], "wall": [0, 0, 609, 726, 3], "win": [843, 162, 726, 660, 2]}, "b": {"tile": [381, 0, 1095, 1080, 3], "cab": [1395, 738, 504, 342, 3], "win": [456, 0, 705, 609, 2], "metal": [1137, 522, 162, 513, 3]}};
