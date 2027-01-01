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
// which finish sits where in the kitchen picture, kept inline so tapping works without a server
const KMAP='data:image/png;base64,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';
