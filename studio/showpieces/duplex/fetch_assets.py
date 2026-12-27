import json,os,urllib.request as u,concurrent.futures as f
B='ph/'
def j(a):return json.load(u.urlopen(u.Request('https://api.polyhaven.com/files/'+a,headers={'User-Agent':'asset-fetch/1.0'}),timeout=60))
def dl(url,p):
    p=os.path.normpath(p); assert p.startswith('ph/') 
    if os.path.exists(p):return
    os.makedirs(os.path.dirname(p),exist_ok=True)
    d=u.urlopen(u.Request(url,headers={'User-Agent':'asset-fetch/1.0'}),timeout=300).read();open(p,'wb').write(d)
models='sofa_03 sofa_02 modern_arm_chair_01 mid_century_lounge_chair modern_coffee_table_01 modern_coffee_table_02 potted_plant_02 pachira_aquatica_01 potted_plant_01 bar_chair_round_01 throw_pillows_01 modern_wooden_cabinet outdoor_table_chair_set_01 jacaranda_tree fir_sapling_medium island_tree_02 grass_bermuda_01 grass_medium_01 shrub_04 shrub_02 round_wooden_table_02 dining_chair_02 decorative_book_set_01 ceramic_vase_02 ceramic_vase_04 brass_vase_04 hanging_picture_frame_01 side_table_01 wooden_bowl_01 planter_box_02 modern_ceiling_lamp_01'.split()
tex='oak_veneer_01 white_oak_veneer walnut_veneer american_walnut_veneer laminate_floor_02 laminate_floor_03 wood_floor_deck exterior_wall_cladding exterior_wall_cladding_02 exterior_wall_cladding_03 white_plaster_02 concrete_wall_006 leafy_grass marble_01 dirty_carpet fabric_pattern_07 rectangular_facade_tiles_02 grey_plaster_02 plank_flooring_04 interior_tiles roof_09 rubber_tiles'.split()
hdr='rosendal_park_sunset_puresky qwantani_dusk_1_puresky kloppenheim_06_puresky lonely_road_afternoon_puresky evening_road_01_puresky'.split()
def m(a):
    x=j(a);b=x['blend']['1k']['blend'];d=f'{B}{a}/'
    dl(b['url'],d+a+'.blend')
    for k,v in b.get('include',{}).items(): dl(v['url'],d+k)
    return a
def t(a):
    x=j(a)
    for k,n in(('Diffuse','d'),('Rough','r'),('Displacement','h')):
        if k in x: dl(x[k]['2k']['jpg']['url'],f'{B}tex/{a}_{n}.jpg')
    return a
def h(a): dl(j(a)['hdri']['4k']['hdr']['url'],f'{B}hdr/{a}.hdr');return a
with f.ThreadPoolExecutor(8) as e:
    fs={**{e.submit(m,a):a for a in models},**{e.submit(t,a):a for a in tex},**{e.submit(h,a):a for a in hdr}}
    for r in f.as_completed(fs):
        if r.exception():print('FAIL',fs[r],r.exception())
print('ok')
