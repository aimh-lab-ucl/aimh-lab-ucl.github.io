"""The site's pictures, drawn as SVG in the brand colours.

draw(name, background) returns one picture. Names: choose heart glp talk diag phone trans cris
news hub pubs pubs2 mail people tools work. strip() is the pattern above the footer.
"""
import re
A, P, T = "#3C0261", "#6B2A93", "#0F766E"   # aubergine, plum, teal
L, M, G = "#F4EEF9", "#8FD6CC", "#C9B3DC"   # pale lilac, mint, lilac
E_='#E3D6EE'; DT='#0A544E'
def sv(w,h,b,al='xMidYMax meet',c='pa',alt=''): return f'<svg class="{c}" viewBox="0 0 {w} {h}" preserveAspectRatio="{al}" '+(f'role="img" aria-label="{alt}"' if alt else 'aria-hidden="true"')+f'>{b}</svg>'
C=lambda x,y,r,c:f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
R=lambda x,y,w,h,c,rx=0:f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"'+(f' rx="{rx}"' if rx else '')+'/>'
def an(k,b,d=0,st=''): return f'<g class="an" style="--k:{k};--d:{d:.2f}s;{st}">{b}</g>'
def grow_line(d,c,w,t0,t): return f'<path class="an" pathLength="1" style="--k:trace;--d:{t0:.2f}s;--t:{t}s;stroke-dasharray:1" d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"/>'
def pop(b,d): return f'<g class="an pop" style="--k:grow;--d:{d:.2f}s;--t:.45s">{b}</g>'
def head(tf,col,q,mid,wedge):
    return f'<g transform="{tf}"><path d="M80 960V360A360 360 0 0 1 800 360V430L860 560H800V640H770V690H800V740A70 70 0 0 1 730 810H560V960Z" fill="{col}"/><circle cx="420" cy="360" r="250" fill="{q[0]}"/><path d="M420 110A250 250 0 0 1 670 360H420Z" fill="{q[1]}"/><path d="M170 360A250 250 0 0 1 420 110V360Z" fill="{q[2]}"/><path d="M420 360H670A250 250 0 0 1 420 610Z" fill="{q[3]}"/><circle cx="420" cy="360" r="88" fill="{mid}"/><path d="M420 272A88 88 0 0 1 508 360H420Z" fill="{wedge}"/></g>'
def bub(cx,cy,r,c): return f'<path d="M{cx-r} {cy+r*1.12:.0f}V{cy}A{r} {r} 0 1 1 {cx} {cy+r}H{cx-r*.42:.0f}Z" fill="{c}"/>'
def bubr(cx,cy,r,c): return f'<path d="M{cx+r} {cy+r*1.12:.0f}V{cy}A{r} {r} 0 1 0 {cx} {cy+r}H{cx+r*.42:.0f}Z" fill="{c}"/>'
def sheet(x,y,w,h,c,bars): return R(x,y,w,h,c)+''.join(R(x+a,y+b,ww,hh,cc) for a,b,ww,hh,cc in bars)
def draw(k,bg):
    dk=bg in(A,P,T)
    if k=='choose':
        s=A if bg!=A else P
        b=''.join(f'<path d="M100 170C230 170 210 {y} 350 {y}H1400" fill="none" stroke="{c}" stroke-width="{w}"'+(' class="an" pathLength="1" style="--k:drawin;--d:0s;--t:1.2s;stroke-dasharray:1;animation-timing-function:ease-in-out"' if c==M else '')+'/>' for y,c,w in((22,s,44),(232,s,44),(312,s,44),(118,M,80)))
        return sv(620,340,b+C(112,170,88,L)+C(112,170,38,A),'xMinYMid meet')
    if k=='heart':
        b=f'<g class="an" style="--k:beat;--t:.7s;transform-box:fill-box;transform-origin:50% 60%"><g transform="translate(310 196) scale(.5) rotate(45)"><rect x="-190" y="-190" width="380" height="380" fill="{L}"/><circle cx="-190" cy="0" r="190" fill="{L}"/><circle cx="0" cy="-190" r="190" fill="{L}"/></g></g><path d="M-700 172H226" stroke="{A}" stroke-width="27"/><path class="an" pathLength="1" style="--k:drawin;--t:.8s;stroke-dasharray:1" d="M224 172H228L262 92 312 262 348 172H1400" fill="none" stroke="{A}" stroke-width="27"/>'
        return sv(620,350,b,'xMidYMid meet')
    if k=='glp':
        b=f'<g transform="translate(300 166) rotate(-13)">'+an('fromleft',f'<path d="M0 -104H-150A104 104 0 0 0 -150 104H0Z" fill="{A}"/><path d="M-150 -58H-26" stroke="{L}" stroke-width="18"/>')+an('fromright',f'<path d="M0 -104H150A104 104 0 0 1 150 104H0Z" fill="{T}"/>')+'</g>'
        return sv(600,330,b+''.join(C(x,y,17,c) for x,y,c in((12,122,P),(14,68,P),(46,26,P),(588,216,T),(580,268,T),(542,302,T))),'xMidYMid meet')
    if k=='phone':
        b=''.join(f'<circle cx="310" cy="340" r="{r}" fill="none" stroke="{c}" stroke-width="30" class="an" style="--k:spread;--d:{i*.11:.2f}s;transform-origin:310px 340px"/>' for i,(r,c) in enumerate(((150,M),(204,L),(258,M),(312,L))))
        return sv(620,340,b+R(222,96,176,300,A,26)+R(244,132,132,264,L)+f'<path class="an" pathLength="1" style="--k:drawin;--d:.15s;--t:.8s;stroke-dasharray:1" d="M244 268L286 214 322 246 376 170" fill="none" stroke="{T}" stroke-width="20"/>')
    if k=='talk':
        b=bub(196,136,122,P)+R(128,96,136,20,L)+R(128,142,84,20,L)+bubr(420,188,146,A)+f'<path class="an" pathLength="1" style="--k:drawin;--d:.1s;--t:.9s;stroke-dasharray:1" d="M334 166L394 208 440 176 502 244" fill="none" stroke="{M}" stroke-width="24"/>'
        return sv(620,356,b,'xMidYMid meet')
    if k=='diag':
        b=''
        for r in range(-1,6):
            for c in range(-8,20):
                x,y=30+c*70,22+r*70; q=(x-275)**2+(y-162)**2<118**2
                b+=f'<circle cx="{x}" cy="{y}" r="24" fill="{M if (r+c)%3 else L}" class="an" style="--k:grow;--d:{((x-160)+(y-60))/900:.2f}s;transform-origin:{x}px {y}px"/>' if q else C(x,y,10,P)
        return sv(620,340,b+f'<circle cx="275" cy="162" r="138" fill="none" stroke="{L}" stroke-width="26"/><path d="M372 260L520 408" stroke="{L}" stroke-width="48"/>','xMidYMid slice')
    if k=='trans':
        q=((310,112),(244,226),(376,226)); r=106
        ci=lambda a,x='':f'<circle cx="{a[0]}" cy="{a[1]}" r="{r}" {x}/>'
        f=lambda a,c:ci(a,f'fill="{c}"')
        b=f'<defs><clipPath id="v1">{ci(q[0])}</clipPath><clipPath id="v2">{ci(q[1])}</clipPath></defs>'
        b+=f(q[0],M)+f(q[1],G)+f(q[2],P)
        b+=f'<g clip-path="url(#v1)">{f(q[1],T)}{f(q[2],T)}</g><g clip-path="url(#v2)">{f(q[2],"#9A6CBB")}</g>'
        b+=an('grow',f'<g clip-path="url(#v1)"><g clip-path="url(#v2)">{f(q[2],A)}</g></g>',.05,'--t:.7s;transform-origin:310px 188px')
        return sv(620,340,b,'xMidYMid meet')
    if k=='cris':
        ln=''.join(R(238,160+i*44,w,20,c) for i,(w,c) in enumerate(((150,A),(276,T),(200,A),(276,T))))
        b=''.join(an('rise',R(70+i*44,14+i*36,350,560,c)+(ln if i==3 else ''),i*.07) for i,c in enumerate((P,DT,M,L)))
        return sv(620,340,b,'xMidYMin slice')
    if k=='news':
        b=R(74,84,420,600,L)+R(106,116,356,34,A)+R(106,174,160,190,P)+f'<path d="M106 334A160 160 0 0 1 266 174V400H106Z" fill="{M}"/>'+''.join(R(290,y,w,18,c) for y,w,c in((174,172,T),(212,172,A),(250,120,A),(288,172,A),(326,172,A)))
        b=an('rise',R(110,16,400,600,DT))+an('rise',R(150,50,400,600,M),.07)+an('rise',b,.14)
        return sv(620,340,b,'xMidYMin slice')
    if k=='hub':
        s=155; q=[]
        def sq(i,j,bgc,sh): x,y=i*s,j*s; q.append(R(x,y,s+.5,s+.5,bgc)+f'<svg x="{x}" y="{y}" width="{s+.5}" height="{s+.5}" overflow="hidden"><g class="an" style="--k:turn;--d:{(i+j)*.05:.2f}s;transform-origin:77.5px 77.5px">{sh}</g></svg>')
        qc=lambda c,o:f'<path d="{ {"tl":"M0 0H155A155 155 0 0 1 0 155Z","tr":"M155 0V155A155 155 0 0 1 0 0Z","bl":"M0 155V0A155 155 0 0 1 155 155Z","br":"M155 155H0A155 155 0 0 1 155 0Z"}[o]}" fill="{c}"/>'
        sq(0,0,P,qc(M,'bl')); sq(1,0,L,C(77.5,77.5,50,T)); sq(2,0,T,qc(L,'br')); sq(3,0,G,qc(A,'tl'))
        sq(0,1,G,f'<path d="M0 0L155 155H0Z" fill="{A}"/>'); sq(1,1,T,qc(M,'tr')); sq(2,1,M,C(77.5,77.5,50,A)); sq(3,1,P,qc(L,'br'))
        sq(0,2,L,C(77.5,77.5,50,P)); sq(1,2,P,qc(G,'tl')); sq(2,2,T,qc(L,'tr')); sq(3,2,M,f'<path d="M0 0H155V155Z" fill="{T}"/>')
        return sv(620,465,''.join(q),'xMidYMid slice')
    if k in('pubs','pubs2'):
        x,y=208,230
        fr=R(x+44,y+48,300,34,A)+R(x+44,y+98,190,34,A)+C(x+154,y+286,110,G)+f'<path d="M{x+154} {y+286}V{y+176}A110 110 0 0 1 {x+154} {y+396}Z" fill="{T}"/><path d="M{x+154} {y+286}H{x+44}A110 110 0 0 1 {x+154} {y+176}Z" fill="{P}"/>'+''.join(R(x+44,y+436+i*44,w,18,c) for i,(w,c) in enumerate(((340,A),(340,T),(240,A))))
        b=''.join(an('rise',R(40+i*56,20+i*70,440,1000,c)+(fr if i==3 else ''),i*.07) for i,c in enumerate((A,T,M,L)))
        fr=R(238,156,150,24,A)+C(300,262,60,G)+f'<path d="M300 262V202A60 60 0 0 1 300 322Z" fill="{T}"/><path d="M300 262H240A60 60 0 0 1 300 202Z" fill="{P}"/>'+''.join(R(384,y,w,18,c) for y,w,c in((210,136,A),(248,136,T),(286,96,A)))
        sm=''.join(an('rise',R(70+i*44,14+i*36,350,560,c)+(fr if i==3 else ''),i*.07) for i,c in enumerate((A,T,M,L)))
        if k=='pubs2': return sv(620,340,sm)
        return sv(620,800,b,'xMidYMin slice')+sv(620,340,sm,'xMidYMax meet').replace('class="pa"','class="pa sm"')
    if k=='mail':
        return sv(400,250,R(20,24,380,240,P)+f'<path d="M20 264L210 118 400 264Z" fill="{A}"/><path d="M20 24H400L210 178Z" fill="{M}"/>','xMaxYMax meet')
    if k=='people':
        face='M238 900C250 806 232 728 176 656C118 580 82 486 86 392C96 192 250 60 440 60C612 60 728 172 736 322C738 362 730 388 739 415C748 442 777 486 800 523C809 538 804 551 790 556C776 561 763 563 762 573C761 583 773 592 773 604C773 614 763 618 756 623C765 629 771 639 767 651C763 662 752 666 754 679C757 692 765 703 763 720C759 752 729 768 692 768C650 768 612 770 588 796C566 821 558 860 565 900Z'
        b=''
        for i,(h,lc,mc,nc) in enumerate(((A,G,M,L),(L,G,T,P),(M,P,T,A))):   # each head comes up, then its network grows
            t0=.1+i*.22; t1=t0+.5
            t=''.join(grow_line(d,lc,28,t1,.7) for d in ('M400 900V610L226 436V400','M400 900V540L300 440V276','M400 900V570L560 410V262','M400 900V650L640 410V392'))+grow_line('M400 900V206',mc,40,t1,.6)
            t+=''.join(pop(C(x,y,46,nc),t1+.45+j*.07) for j,(x,y) in enumerate(((640,392),(560,262),(300,276),(226,400))))+pop(C(400,206,62,mc)+C(400,206,25,h),t1+.75)
            b+=an('up',f'<g transform="translate({298+i*212} 24) scale(-.34 .34)"><path d="{face}" fill="{h}"/>{t}</g>',t0,'--t:.7s')
        return sv(740,330,b,'xMaxYMax meet')
    if k=='tools':
        b=R(150,20,400,400,T)+R(80,70,420,400,L)+R(80,70,420,46,A)+''.join(C(108+i*30,93,9,c) for i,c in enumerate((M,G,L)))
        b+=''.join(an('bars',R(116+i*58,340-h,40,h+60,c),i*.05) for i,(h,c) in enumerate(((90,P),(150,T),(60,G),(180,A),(120,P),(168,T))))
        return sv(620,340,b)
    if k=='work':
        per=lambda x,y,s,c:f'<circle cx="{x}" cy="{y}" r="{62*s:.0f}" fill="{c}"/><path d="M{x-118*s:.0f} 340V{y+196*s:.0f}A{118*s:.0f} {118*s:.0f} 0 0 1 {x+118*s:.0f} {y+196*s:.0f}V340Z" fill="{c}"/>'
        # one person is there, a second comes to join them, then the plus sign appears
        b=an('up',per(196,96,1,A),.1,'--t:.6s')+an('join',per(388,122,.92,T),.65,'--t:.9s')
        b+=pop(C(512,86,58,L)+an('quarter',f'<path d="M512 54V118M480 86H544" stroke="{P}" stroke-width="18"/>',1.5,'--t:.6s;transform-origin:512px 86px'),1.4)
        return sv(620,340,b)
def logo(svg):
    """The logo file's own shapes, timed: the profile is drawn, the network grows, then both green rings open."""
    trace=lambda d,t: ('an','trace',d,t); node=lambda d: ('an pop','grow',d,.45)
    tree=.55; mark=[trace(tree,.8)]*4+[trace(tree,.8)]+[node(tree+.62+i*.08) for i in (3,2,1,0)]+[node(1.75)]+[trace(.15,1.3),node(0),node(1.35)]
    parts=re.findall(r'<(?:path|circle)\b[^>]*?/>',svg); ring=[p for p in parts if p.startswith('<circle')][-1]
    times=dict(zip(parts[:len(mark)],mark)); assert len(times)==len(mark) and ring not in times; times[ring]=node(1.95)
    def shape(m):
        if m[0] not in times: return m[0]
        cls,k,d,t=times[m[0]]; line=' pathLength="1"' if k=='trace' else ''
        return m[0].replace(' ',f' class="{cls}"{line} style="--k:{k};--d:{d:.2f}s;--t:{t}s{";stroke-dasharray:1" if line else ""}" ',1)
    return re.sub(r'<(?:path|circle)\b[^>]*?/>',shape,svg).replace('<svg ','<svg class="logo" ',1)
def strip():
    """The projects pattern as a band across the foot of every page."""
    s=72; q=lambda c,o:f'<path d="{ {"tl":"M0 0H72A72 72 0 0 1 0 72Z","tr":"M72 0V72A72 72 0 0 1 0 0Z","bl":"M0 72V0A72 72 0 0 1 72 72Z","br":"M72 72H0A72 72 0 0 1 72 0Z"}[o]}" fill="{c}"/>'
    dot=lambda c:f'<circle cx="36" cy="36" r="23" fill="{c}"/>'; tri=lambda c:f'<path d="M0 0L72 72H0Z" fill="{c}"/>'
    t=((P,q(M,'bl')),(L,dot(T)),(T,q(L,'br')),(G,q(A,'tl')),(G,tri(A)),(T,q(M,'tr')),(M,dot(A)),(P,q(L,'br')),(L,dot(P)),(P,q(G,'tl')),(T,q(L,'tr')),(M,tri(T)))
    b=''.join(f'<g transform="translate({i*s} 0)"><rect width="72.5" height="72" fill="{c}"/>{x}</g>' for i,(c,x) in enumerate(t))
    return f'<svg class="strip" width="100%" height="72" aria-hidden="true"><defs><pattern id="ftp" width="{len(t)*s}" height="72" patternUnits="userSpaceOnUse">{b}</pattern></defs><rect width="100%" height="72" fill="url(#ftp)"/></svg>'
