D='/tmp/claude-0/s/923475749370/scratchpad/cp/'
s=open(D+'m7.py').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
r("mat('wall',(.82,.82,.81))","mat('wall',(.80,.77,.72))"); r("mat('floor',(.60,.56,.50))","mat('floor',(.56,.39,.25))"); r("mat('cab',(.62,.56,.47))","mat('cab',(.54,.33,.17))"); r("mat('top',(.9,.9,.9),.4)","mat('top',(.87,.86,.84),.4)"); r("mat('dark',(.12,.12,.13))","mat('dark',(.035,.035,.04))"); r("mat('soft',(.74,.73,.70))","mat('soft',(.70,.65,.57))"); r("mat('leaf',(.32,.40,.30))","mat('leaf',(.17,.23,.13))")
r("mat('siding',(.13,.14,.15))","mat('siding',(.05,.053,.06))"); r("mat('roof',(.10,.10,.11))","mat('roof',(.05,.05,.055))"); r("mat('brick',(.40,.17,.11))","mat('brick',(.23,.10,.07))"); r("mat('tree',(.13,.2,.16))","mat('tree',(.06,.10,.07))"); r("mat('hwy',(.42,.43,.45))","mat('hwy',(.20,.20,.21))"); r("mat('ground2',(.80,.80,.79))","mat('ground2',(.42,.32,.19))"); r("-25,-24.8,mat('hwy'","-25,-24.4,mat('hwy'")
# things the detail pass replaces
r("box(22.8,26.8,19.1,21.4,0,3.05,K)","box(22.8,26.8,19.1,21.4,0,3.05,SO)")
r(" box(23,25.2,14.3,15.4,3.05,3.06,K)",""); r("    box(x-.7,x+.7,11.2,12.5,2.1,2.25,F,.05); box(x-.7,x+.7,11.15,11.25,2.2,3.1,F,.05)\n","")
i=s.index("box(4,13,3.4,12,0,.05,SO)"); j=s.index("# light\n"); s=s[:i]+s[j:]
r("fu(-2.4,8.2,4.5,13,0,.05,SO); ",""); r("; fu(1.5,7.1,3.4,7.55,1.6,2.12,SO,.15)","; fu(1.5,7.1,3.4,7.55,1.6,2.12,W,.15)")
r("for x in(1.9,4.5): fu(x,x+2.2,1,2.3,2,2.6,W,.2)\n",""); i=s.index(" fu(-2.2,.2,12,14.6"); j=s.index("\n",i); s=s[:i]+s[j:]
r("fu(.2,2.7,16.1,21.2,.05,1.9,T,.35); fu(.5,2.4,16.5,20.8,1.88,1.92,SO); ",""); i=s.index(" fu(2.7,10.3,23.22"); j=s.index("\n",i); s=s[:i]+s[j:]
r("fu(39.5,44.6,21.2,21.55,0,3.7,SO); ",""); r("fu(39.5,44.6,14.6,17.6,1.6,2.12,SO,.15)","fu(39.5,44.6,14.6,17.6,1.6,2.12,W,.15)"); r("for x in(39.8,42.1): fu(x,x+2.2,19.7,21,2,2.6,W,.2)\n",""); r("; fu(38.4,45.8,13.2,19,0,.05,SO)","")
r("; fu(19.4,22.95,13.4,18.6,1.6,2.12,SO,.15); fu(16.7,18,13.8,15.8,2,2.6,W,.2); fu(16.7,18,16.2,18.2,2,2.6,W,.2)","; fu(19.4,22.95,13.4,18.6,1.6,2.12,W,.15)"); r("; fu(18,25,12.4,20.4,0,.05,SO)","")
r("b(42.2,47.5,0,11,-2.3,-.05,CO)","b(42.2,47.42,0,11,-2.3,-.05,CO)")
i=s.index("for x,y,r,h in((40,-12,5,22)"); j=s.index("\n",i); s=s[:i]+s[j+1:]
r("for x in(21.4,26.3): box(x,x+.04,14,14.04,6.6,H,K); box(x-.35,x+.4,13.65,14.4,6.2,6.6,K,.15)","")
r("hd=box(.1,.2,-3.1,-3,2,6,SO)","hd=box(.12,.2,-3.1,-3.02,2,6,mat('pull',(.55,.54,.52)))")
s=s.replace("S.render.engine='BLENDER_WORKBENCH'","""cam.clip_end=1600
exec(open('cp/detail.py').read())
for x in(21.4,26.3): tube([(x,14,6.6),(x,14,H)],.02,K,6); lathe(x,14,[(.3,6.2),(.42,6.26),(.45,6.4),(.42,6.55),(.28,6.62),(.05,6.64)],K,n=32); mesh([(x+.27*math.cos(-a*math.pi/12),14+.27*math.sin(-a*math.pi/12),6.195) for a in range(24)],[tuple(range(24))],LT); lathe(x,14,[(.2,H-.06),(.2,H)],K,n=20)
S.render.engine='BLENDER_WORKBENCH'""",1)
r("    for p in me.polygons:\n        n=(R3@p.normal).normalized()","    T_=TINT.get(me.name)\n    for p in me.polygons:\n        n=(R3@p.normal).normalized()")
r("for v in c[:3]]","for v in c[:3]] if not T_ else [min(1,(v**.86)*1.05*k*T_[p.index]) for v in c[:3]]")
r("PANE.hide_render=i>500\n","PANE.hide_render=i>500\n")
# rounded shapes need real light and shade
r("k=.70+.28*max(n.z,0)","k=.68+.30*max(n.z,0)")
r("art('y',10.75,20.4,23,14.3,18,-.08); ","")
open(D+'m8.py','w').write(s)
