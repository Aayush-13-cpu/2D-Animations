"""Production lore sets, composed from the shared drawing kit."""
import random
from kit import *
from kit import far as air

def kitchen():  # a Budapest safe house: old tiles, a sink, cupboards, one long curtain
    wallc,tile,wood,red,teal="#c9b48a","#8fb0a6","#7a5638","#b5483a","#4f7f7a"
    far=wall(wallc,"paper",31)+R(0,520,2400,262,tile,N)+"".join(S(f"M{x} 520V782",dk(tile,.18),2.5) for x in range(0,2400,64))+"".join(S(f"M0 {y}H2400",dk(tile,.18),2.5) for y in range(520,782,64))+window(1560,130,380,330,"#b9d3e2","#8a6a4a",(2,2))
    cup=lambda x,w: block(x,180,w,210,wood)+R(x+10,192,w/2-16,186,lt(wood,.14),'rx="4"')+R(x+w/2+6,192,w/2-16,186,lt(wood,.14),'rx="4"')+C(x+w/2-12,290,5,"#e6c368")+C(x+w/2+12,290,5,"#e6c368")
    counter=block(420,600,1120,180,"#6a4a34")+R(410,586,1140,20,"#d9d2c2")+"".join(R(x,622,170,146,lt("#6a4a34",.12),'rx="4"')+C(x+150,694,6,"#e6c368") for x in range(436,1500,186))
    sink=R(880,586,220,14,"#9aa4ac")+P("M900 600H1080L1066 650H914Z","#b9c2c8")+S("M990 586V520Q990 496 1016 496T1042 520","#8a949c",11)+R(960,560,60,10,"#8a949c")
    stove=block(1260,560,200,220,"#e3ded0")+R(1280,640,160,112,"#3a3f46",'rx="6"')+"".join(C(x,588,9,"#3a3f46") for x in(1292,1330,1388,1426))+P("M1300 560V528H1400V560Z",red)+S("M1290 530H1410M1400 536h34","#7a2f28",8)
    plates="".join(C(470+i*52,470,24,"#f2ede0")+C(470+i*52,470,14,c) for i,c in enumerate((red,teal,"#e0b23a",red,teal)))
    mid=cup(440,330)+cup(1140,330)+G(R(440,494,290,10,wood)+plates)+G(counter+stove+sink)+curtain(1960,2230,red,790,5)+G(R(60,330,250,450,"#dfe6e2",'rx="10"')+S("M60 500H310","#8a949c",4)+R(84,380,10,80,"#8a949c")+R(84,540,10,130,"#8a949c"))+hang(1000,120,"pendant","#e0b23a")
    near=floor("#b08a68","tiles",31,"#8f6a4c")+table(1830,260,90,wood,None,FRONT)
    return far,mid,near
def bathroom():  # white tiles, one basin, the mirror over it
    tile,aqua,steel="#e6eeee","#8fc0c4","#8a949c"
    far=R(0,0,2400,790,tile,N)+"".join(S(f"M{x} 0V782",dk(tile,.1),2.5) for x in range(0,2400,80))+"".join(S(f"M0 {y}H2400",dk(tile,.1),2.5) for y in range(0,782,80))+R(0,470,2400,36,aqua)+window(380,120,230,200,"#b9d3e2",steel,(2,1))
    mid=G(R(1040,150,320,300,steel,'rx="14"')+R(1056,166,288,268,"#bfe0e6",'rx="8"')+P("M1080 420L1230 180H1280L1130 420Z","#e6f6f8",N)+R(1120,128,160,16,"#fff3c9",'rx="8"'))+G(P("M1020 560H1380L1340 640H1060Z","#ffffff")+R(1170,640,60,140,"#f2f4f3")+S("M1200 560V520Q1200 500 1222 500",steel,11)+S("M1150 560v-16M1250 560v-16",steel,9))+G(R(1700,150,300,629,aqua,'opacity="0.5"')+S("M1700 150H2010",steel,10)+curtain(1710,1990,"#e8a6a0",779,6))+G(R(560,520,110,16,steel)+P("M574 532H656V650H574Z","#e0b23a"))+hang(1200,40,"bulb","#ffe39a")
    near=floor("#c9d6d6","tiles",32,"#9fb4b6")+E(1200,920,300,34,"#7fb0b6",N)
    return far,mid,near
def palace(x,y,w,h,c,seed=1):
    o=shadow(x,y,w*.6)+block(x-w/2,y-h,w,h,c)+P(f"M{x-w/2-30} {y-h} L{x} {y-h-110} L{x+w/2+30} {y-h}Z",dk(c,.3))
    for yy in range(int(y-h+52),int(y-30),62):
        for xx in range(int(x-w/2+42),int(x+w/2-20),58): o+=window(xx,yy,31,42,"#ffe5a3",dk(c,.4),panes=(1,2),sill=False)
    return G(o)

def parliament():
    c="#c89e78"; o=shadow(1200,FOOT,500)+block(820,470,760,309,c)+P("M1030 470V350Q1200 110 1370 350V470Z",lt(c,.1))+P("M1080 350Q1200 180 1320 350Z","#73808b")
    for x in (870,940,1010,1390,1460,1530): o+=P(f"M{x-24} 470V330L{x} 240L{x+24} 330V470Z",lt(c,.05))
    for y in (525,600,675):
        for x in range(870,1540,58): o+=window(x,y,30,38,"#ffe39a","#6b5147",panes=(1,2),sill=False)
    return G(o+steps(1200,780,4,"#d6c3a0",FOOT))

def bridge():
    c="#b8aa8e";o=R(0,742,2400,28,c)+R(0,770,2400,12,dk(c,.3))
    for x in (380,2020): o+=block(x-58,470,116,300,c)+P(f"M{x-78} 470L{x} 390L{x+78} 470Z",lt(c,.15))+arch(x,74,150,dk(c,.08),700,thick=20)
    for a,b in ((0,380),(380,1200),(1200,2020),(2020,2400)):
        o+=S(f"M{a} 590Q{(a+b)/2:.0f} 390 {b} 590",dk(c,.42),10)
        for x in range(a+45,b,55):o+=S(f"M{x} 590V742",dk(c,.4),4)
    return G(o)

def hangar():
    c="#637882";o=shadow(1160,FOOT,500)+P("M680 779V470Q760 250 1160 250Q1560 250 1640 470V779Z",c)+P("M755 779V485Q820 350 1160 350Q1500 350 1565 485V779Z","#293e47")
    for x in range(820,1510,100):o+=S(f"M{x} 740V455",lt(c,.25),7)
    o+=S("M800 430Q1160 300 1520 430M800 470Q1160 340 1520 470",lt(c,.3),6)+"".join(S(f"M{x} {430-120*(1-((x-1160)/360)**2):.0f}L{x+60} {470-120*(1-((x+60-1160)/360)**2):.0f}",lt(c,.3),4)for x in range(820,1480,60))
    o+="".join(S(f"M{x} {360+abs(x-1160)*.2:.0f}V560","#1c2a30",3)+P(f"M{x-26} 560h52l-10-22h-32z","#c9d2d4")+P(f"M{x-24} 562L{x-90} 760H{x+90}L{x+24} 562Z","#fff1c0",f'{N} opacity=".12"')for x in(930,1160,1390))
    o+="".join(R(x,560,150,8,"#8a9aa0")+R(x,640,150,8,"#8a9aa0")+S(f"M{x+4} 520V779M{x+146} 520V779","#8a9aa0",6)+"".join(R(x+10+40*k,600-20*(k%2),32,40-20*(k%2)*-1,("#b58a52","#5d7280","#c84e35")[k%3])for k in range(3))for x in(780,1390))
    return G(o+table(940,190,70,"#76503a",y=FOOT)+crates(800,3,y=FOOT)+jars(1320,3,"#b9683d",4,y=FOOT))

def cliff():
    c="#50445e";o=P("M0 800H1180L1110 850L960 875L760 855L0 870Z",c)+P("M0 870H1110L1070 1080H0Z",dk(c,.2))+P("M1110 850L1180 800L1140 1080H1070Z",lt(c,.08))
    for y in range(895,1080,34):o+=S(f"M0 {y}Q420 {y-22} 1080 {y+8}",lt(c,.12),6)
    for x in (170,440,730,940):o+=S(f"M{x} 870q-25 90 20 190",dk(c,.45),5)
    return G(o)

def suburb():
    far=clouds(160,"#ffffff",3,5)+hills(700,60,"#a2c28d",4,trees=20)+"".join(house(x,"suburb",190,140,"#d9c8ad", "#765148",FOOT,seed=x)for x in(90,1120,2150))
    mid=tree(280,"maple",510,"#709d50",seed=3)+house(760,"suburb",400,285,"#dbc49d","#744b3e",seed=4)+house(1540,"suburb",410,300,"#a8c6ca","#536370",seed=5)+tree(2200,"round",350,"#6f9955",seed=7)+post(500,380,"lamp")+post(1900,370,"power")+wires(1900,2320,410)+fence(0,560)+fence(1950,2400)
    near=floor("#79a95e","grass",3)+R(0,800,2400,32,"#eee8d7")+P("M1060 814H1370L1580 1080H810Z","#b9b7ae")+vehicle(1690,"wagon","#8a5a3c")+bush(950,180,flowers="#f4c542")+sign(610,755,"MAIL",95,40,"#526a71")+C(1280,940,23,"#d95946")+flowers(860,1150,18,seed=2)
    return far,mid,near

def redroom():
    far=wall("#3b1427","panel",2,dado="#281b2b")+light(800,700,650,1050,0,780,"#ffd9a4",.1)+picture(260,220,150,210,"portrait","#dfb166",2)+picture(2140,220,150,210,"portrait","#dfb166",3)+picture(520,370,110,150,"portrait","#dfb166",4)+picture(1860,370,110,150,"portrait","#dfb166",5)
    mirror=G(R(680,150,1040,410,"#dfb166")+R(710,180,980,350,"#b47c7d")+S("M740 490L1060 220M1160 510L1510 210","#fff0df",5,'opacity=".5"')+heads(920,1470,345,5,"#49313e",27,130)+"".join(S(f"M{x} 180V530","#dfb166",8)for x in(905,1100,1295,1490))+S("M710 530H1690",dk("#dfb166",.5),14))
    mirror+=S("M640 470H1760","#d9b36a",12)+"".join(S(f"M{x} 470v60",dk("#d9b36a",.3),8)for x in(700,1020,1380,1700))+"".join(R(x,600,170,150,"none",f'stroke="{lt("#3b1427",.18)}" stroke-width="6"')for x in range(40,2400,210))
    mid=mirror+curtain(0,270,"#842c3d")+curtain(2130,2400,"#842c3d")+hang(520,120,"chandelier","#e0b25e")+hang(1200,75,"chandelier","#e0b25e")+hang(1880,120,"chandelier","#e0b25e")+bench(340,240,"#74472f",FOOT,True)+bench(2060,240,"#74472f",FOOT,True)
    near=floor("#402333","boards",4)+rug(1200,930,350,"#9d3942","#e1b565")+armchair(400,"#75363a")+armchair(2000,"#75363a")+lamp(680,220)+lamp(1730,220)
    return far,mid,near

def drum(x,y=FRONT+10,c="#a8493c"): return G(shadow(x,y,34)+R(x-28,y-84,56,84,c)+E(x,y-84,28,8,lt(c,.2))+S(f"M{x-28} {y-56}h56M{x-28} {y-28}h56",dk(c,.3),4)+R(x-22,y-82,9,80,lt(c,.25),N))
def stonehead(x,w,h,k=0):
    c=("#a5aca6","#8f9790","#b3b5aa")[k%3]; t=P(f"M{x-w/2} {FOOT}V{FOOT-h+w/2}Q{x-w/2} {FOOT-h} {x} {FOOT-h}Q{x+w/2} {FOOT-h} {x+w/2} {FOOT-h+w/2}V{FOOT}Z",c)
    return G(shadow(x,FOOT,w*.7)+t+P(f"M{x+w*.22} {FOOT}V{FOOT-h+8}Q{x+w/2} {FOOT-h+8} {x+w/2} {FOOT-h+w/2}V{FOOT}Z",dk(c,.2),N)+S(f"M{x-w*.22} {FOOT-h*.6}h{w*.36}M{x-w*.22} {FOOT-h*.44}h{w*.3}",dk(c,.4),4)+(S(f"M{x} {FOOT-h-4}v-38m-14 12h28",c,9) if k%3==1 else ""))
def shade_silo(): return G(block(2180,360,130,420,air("#c2b59d","#b9d8e5",.3))+P("M2180 360Q2245 270 2310 360Z",air("#9a8c78","#b9d8e5",.3)))
def pig(x,y,f=1,c="#e2a59b"): return at(x,y,E(0,-34,46,28,c)+C(44,-44,20,c)+E(60,-42,8,10,dk(c,.15))+P("M34-62l6-14 10 12z",dk(c,.1))+C(48,-50,2.6,"#3a2a2a",N)+R(-30,-14,10,14,dk(c,.2))+R(18,-14,10,14,dk(c,.2))+S("M-46-40q-12-8-6 6",dk(c,.2),4),flip=f<0)
def airstrip():
    far=clouds(170,"#e8f4f0",5,4)+hills(690,100,"#50686a",3,kind="peaks")+fence(0,2400,"wire","#53636b",FOOT,90)+"".join(tree(x,"round",140,"#819c54",y=FOOT,seed=x)for x in range(90,2400,180))
    mid=hangar()+palace(270,FOOT,210,280,"#85989a",2)+vehicle(1900,"truck","#c3af60")+post(420,460,"lamp")+post(2070,460,"lamp")+light(390,45,180,350,340,780,"#f0bd58",.13)+light(2040,45,2200,350,340,780,"#f0bd58",.13)+crates(690,3,y=FOOT)
    near=floor("#424c52","road",3,"#27323a")+"".join(C(x,1010-(x%5)*25,8,"#f0be58",N)for x in range(80,2400,110))+vehicle(380,"car","#536a72",y=FRONT+20,s=.75)+"".join(drum(x)for x in(2090,2160,2230))
    return far,mid,near

def budapest():
    far=clouds(120,"#ffffff",4,4)+skyline(0,2400,690,5,"#8292a0",lo=130,hi=330)+water(690,800,"#538fa2",2)+facade_row(0,2400,(("europe",290,390,"#d2b07c","#72515a"),("europe",330,440,"#c79372","#4f5363")),4,FOOT,gap=8)
    mid=parliament()+bridge()+palace(220,FOOT,220,410,"#a97963",3)+palace(2180,FOOT,220,400,"#a97963",4)
    near=floor("#8d7978","tiles",5,"#b9a495")+R(0,785,2400,35,"#c8af8d")+block(240,650,340,125,"#876e69")+window(410,615,120,105,"#b8d5df","#52505a",panes=(2,2))+fence(1580,2140,"rail","#4b4650",FRONT,80)+plant(2200,130,"#58724e")
    return far,mid,near

def command():
    far=wall("#152630","metal",3,dado="#1c3039")+light(130,260,210,700,0,780,"#9ef0ef",.08)+screen(300,230,360,190,"graph","#1f4b6a","#6de0e3",2)+screen(840,200,420,240,"map","#1f4b6a","#6de0e3",3)+screen(1430,230,350,190,"face","#1f4b6a","#6de0e3",4)+screen(1980,200,380,240,"radar","#1f4b6a","#6de0e3",5)+"".join(block(x,640,230,139,"#2a3d48")+R(x+20,655,110,60,"#173a52",f'stroke="#6de0e3" stroke-width="3"')+S(f"M{x+30} 700l20-18 20 10 20-24 20 14","#6de0e3",3)+"".join(C(x+155+18*(k%3),668+22*(k//3),6,("#6de0e3","#f0be58","#e0604a")[(x//260+k)%3],N)for k in range(6))+S(f"M{x+20} 735H{x+210}",lt("#2a3d48",.2),4)for x in range(40,2400,260))
    mid=screen(1200,480,500,170,"map","#1f4b6a","#6de0e3",8)+desk(380,340,105,"#526873",FOOT)+desk(2020,340,105,"#526873",FOOT)+chair(620,"#414c53",True,FOOT)+chair(1780,"#414c53",False,FOOT)+heads(470,650,670,2,"#414c53",20,70)+heads(1750,1930,670,4,"#414c53",20,70)
    near=floor("#162731","tiles",6,"#294653")+P("M1200 795l170 120-170 120-170-120Z","#6de0e3",f'{N} opacity=".25"')+S("M1200 805V1010M1100 910H1300","#6de0e3",7)+crates(100,2,"#53666b")+jars(2200,3,"#526b73",4)
    return far,mid,near

def skyfort():
    far=wall("#25313c","panel",5,dado="#20303b")+R(70,70,1470,540,"#abd8e0")+"".join(P(f"M{x-w} 500L{x} {500-h}L{x+w} 500Z","#8fa7b8",N)+P(f"M{x} {500-h}L{x-w*.3:.0f} {500-h*.62:.0f}L{x+w*.25:.0f} {500-h*.66:.0f}Z","#f4f6f0",N)for x,w,h in((300,150,170),(760,110,120),(1250,170,200)))+cloudsea(70,1540,430,180,"#f4f3df",3)+cloudsea(70,1540,520,90,"#e6e6da",5)+S("M70 610H1540M430 70V610M800 70V610M1170 70V610","#e8f4ed",18)+screen(1950,340,370,245,"map","#174057","#78e4e6",12)
    mid=desk(1240,600,150,"#704931",FOOT)+armchair(1070,"#70443a",FOOT)+armchair(1450,"#70443a",FOOT)+shelf(170,FOOT,250,470,5,"books","#704931",4)+shelf(2160,FOOT,210,420,4,"books","#704931",5)+rug(1200,925,330,"#9c2e38","#e5bd63",True)
    near=floor("#5e2b33","boards",8)+sofa(420,330,"#6b534c")+table(420,190,75,"#704931",y=FRONT)+lamp(700,220)+plant(2190,145,"#527b62")
    return far,mid,near

def signs(c="#d8bcf5"):  # glowing signs cut in the arch's stones (its ring: centre 1200 577, mid radius 270) and down its legs
    # invented: an eclipse, a crescent, a star, waves, a seed. Never letters or runes, which carry meanings of their own
    glyphs=("M-12 0a12 12 0 1 0 24 0a12 12 0 1 0-24 0M-3 0h6","M6-14a14 14 0 1 0 0 28a11 14 0 0 1 0-28","M0-16q3 13 14 16-11 3-14 16-3-13-14-16 11-3 14-16","M-14-7q7-8 14 0t14 0M-14 7q7-8 14 0t14 0","M0-15q16 15 0 30q-16-15 0-30M0-4v8")
    spots=[(1200+270*math.cos(math.radians(t)),577+270*math.sin(math.radians(t)),t+90)for t in range(195,346,15)]+[(1200+s*270,y,0)for s in(-1,1)for y in(625,680,735)]
    return "".join(f'<g transform="translate({x:.0f} {y:.0f}) rotate({r})">'+S(glyphs[k%5],c,12,'opacity=".22"')+S(glyphs[k%5],c,5)+"</g>"for k,(x,y,r)in enumerate(spots))

def vormir():  # the summit: an arch onto the stars and the needle peaks, columns, the stair, a dead eclipse
    far=R(0,0,2400,785,"#382750",N)+sparks(60,7,560)+stormbands(((-60,170,620,90),(640,120,560,70),(1760,190,700,100)),"#7d689f")+stormbands(((260,330,480,60),(880,420,420,55),(1180,340,380,50),(1980,390,460,60)),"#62508a")+C(1550,220,130,"#191727",N)+C(1550,220,157,"none",'stroke="#e6b7a4" stroke-width="18"')+"".join(spire(x,780,w,h,"#7d639a")for x,w,h in((260,140,380),(700,110,300),(1060,150,420),(1330,120,330),(1900,170,460),(2200,120,320)))+hills(700,110,"#9b84a0",5,kind="peaks")+rocks(300,330,"#655568",FOOT,2)+rocks(2050,330,"#655568",FOOT,3)
    mid=column(440,650,125,"#655568",FOOT)+column(1900,570,110,"#655568",FOOT)+arch(1200,470,440,"#655568",FOOT,thick=70)+signs()+steps(1200,680,5,"#7c6b7d",FOOT)+rocks(850,220,"#655568",FOOT,6)+rocks(1500,250,"#655568",FOOT,8)
    near=floor("#5b4960","snow",6)+rug(1210,910,330,"#5a435d","#b69ab3",True)+rocks(200,230,"#70647a",FRONT,3)+rocks(2200,210,"#70647a",FRONT,4)
    return far,mid,near

def chapel(c="#a8a39a",roof="#4f5866"):  # a stone chapel about its foot (0,0): the nave, a bell tower and spire, lit arched windows
    o=shadow(0,0,260)+block(-210,-230,420,230,c)+P("M-236-230L0-370L236-230Z",roof)+block(-62,-470,124,470,lt(c,.08))+P("M-80-470L0-680L80-470Z",roof)+S("M0-680v-60M-22-716h44",dk(c,.5),7)
    return G(o+window(0,-440,54,90,"#3a3448",dk(c,.4),panes=(1,1),arch=True,sill=False)+"".join(window(x,-190,50,110,"#ffe5a3",dk(c,.4),panes=(2,2),arch=True,sill=False)for x in(-140,140))+door(0,"#5a3a2a",70,140,0,arch=True))

def crows(spots,c="#2c2a33"):  # birds wheeling: a wing-stroke each
    return "".join(sway(x,y,S(f"M{x-22*k:.0f} {y}q{11*k:.0f}-{10*k:.0f} {22*k:.0f} 0q{11*k:.0f}-{10*k:.0f} {22*k:.0f} 0",c,4),"bob")for x,y,k in spots)

def graveyard():
    far=clouds(150,"#eef5eb",7,4)+hills(680,80,"#829a79",8,trees=18)+R(0,775,2400,130,"#74906c",N)+"".join(tree(x,"cypress",h,"#4d6b4f",y=FOOT,seed=x)for x,h in((830,330),(930,400),(1470,400),(1570,330)))+at(1200,FOOT,chapel(),.72)+palace(2100,FOOT,270,350,"#68706d",2)+crows(((1080,170,1),(1180,120,.8),(1330,190,1.1),(1460,140,.7),(560,230,.8)))
    mid=tree(350,"maple",520,"#56764d",seed=3)+"".join(stonehead(x,w,h,k)for k,(x,w,h)in enumerate(((120,90,120),(250,74,150),(480,84,110),(600,64,140),(1750,96,150),(1870,70,110),(1990,84,160))))+"".join(stonehead(x,52,70+(k*23)%40,k)for k,x in enumerate(range(700,1720,92)))+fence(620,1780,"rail","#394950",FOOT,105)+post(690,300,"lamp","#394950",FOOT)+post(1710,300,"lamp","#394950",FOOT,True)+P("M800 779Q1200 660 1600 779Z","#b4a588")
    near=floor("#67865f","grass",4)+P("M900 814Q1200 770 1500 814L1600 1080H800Z","#b8a886")+flowers(80,700,20,seed=4)+flowers(1760,2340,18,seed=5)+rocks(360,180,"#9da5a0",FRONT,5)+rocks(2070,200,"#9da5a0",FRONT,6)
    return far,mid,near

def rink():
    far=R(0,0,2400,785,"#142947",N)+facade_row(0,2400,(("europe",290,390,"#3f5873","#293e56"),("europe",330,430,"#4c6380","#31435b")),4,FOOT,gap=8)+"".join(window(x,410,50,110,"#ffe39a","#213c5e",panes=(2,3))for x in range(100,2400,115))
    lights="".join(C(1200+(-1)**i*(i*37%int(30+i*9)),300+i*21,9,("#ffd76a","#ff7a6b","#7fd0ff","#fff4c8")[i%4],N)for i in range(1,20))
    mid=tree(1200,"pine",640,"#3f744f",seed=4)+lights+P("M1200 120l13 30 33 3-25 21 8 32-29-17-29 17 8-32-25-21 33-3Z","#ffd76a")+post(350,370,"lamp","#e6bc48")+post(2050,370,"lamp","#e6bc48")+heads(100,820,690,6,"#344354",24,52,2)+heads(1600,2310,690,7,"#344354",24,52,2)+block(0,690,900,89,"#c9dfe6")+block(1500,690,900,89,"#c9dfe6")+"".join(R(x,712,120,44,c,N)for x,c in((90,"#b5483a"),(330,"#33548a"),(570,"#d8a04a"),(1590,"#33548a"),(1830,"#b5483a"),(2070,"#d8a04a")))+stall(1380,220,"#b5483a","bread",FOOT,2)
    for x0 in (0,800,1600): mid+=S(f"M{x0} 120Q{x0+400} 230 {x0+800} 120","#26364a",4)+"".join(C(x0+k*100,120+4*55*(k/8)*(1-k/8)+6,9,("#ffd76a","#ff9b6b","#fff4c8")[k%3],N)for k in range(1,8))
    near=floor("#b7e3eb","ice",8)+S("M300 925q180-130 420 0M1690 920q180-135 420 0","#6caec2",7)+rocks(120,200,"#eaf6f4",FRONT,3)+rocks(2260,180,"#eaf6f4",FRONT,4)
    return far,mid,near

def shadowcity():
    far=R(0,0,2400,785,"#141723",N)+skyline(0,2400,760,9,"#30343e","#d69a62",lo=250,hi=610)+light(400,80,250,500,300,785,"#c97558",.06)+light(2010,80,2180,510,300,785,"#c97558",.06)
    mid=palace(330,FOOT,230,430,"#30343e",2)+palace(2020,FOOT,260,480,"#30343e",3)+vehicle(700,"car","#3d4149")+vehicle(1650,"wagon","#49434b")+post(460,420,"lamp","#3c4247")+post(1940,350,"lamp","#3c4247")+P("M1080 779q10-150 70-190q65 50 65 190Z","#2b2c34")+P("M1320 779q10-120 64-165q62 45 68 165Z","#2b2c34")
    near=floor("#292b33","tiles",8,"#3d3f48")+"".join(P(f"M{x} 1070q15-105 62-135q58 30 65 135Z","#171923",N)for x in(120,540,1870,2200))+crates(120,2,"#554b45")+jars(2200,2,"#5d5150",4)
    return far,mid,near

def snowprison():
    far=clouds(180,"#f5fbf8",3,5)+hills(670,135,"#7ba1aa",6,kind="peaks")+"".join(tree(x,"pine",300,"#4f7470",y=FOOT,seed=x)for x in range(80,2400,180))
    mid=palace(260,FOOT,190,410,"#5c737d",2)+palace(2140,FOOT,190,410,"#5c737d",3)+block(650,430,1100,350,"#5c737d")+R(680,430,1040,25,"#e8f4f1")+door(1200,"#263b45",180,240,FOOT,False,"#8fa8ad")+"".join(window(x,y,58,70,"#263b45","#8fa8ad",panes=(3,2),bars=True)for y in(525,635)for x in range(780,1650,125))+fence(0,2400,"wire","#263b45",FOOT,140)+light(260,35,550,550,360,780,"#fff2a8",.13)+light(2140,35,1840,550,360,780,"#fff2a8",.13)
    near=floor("#e8f4f1","snow",5)+fence(560,1840,"wire","#263b45",FRONT,80)+rocks(210,190,"#e8f4f1",FRONT,2)+rocks(2190,190,"#e8f4f1",FRONT,3)
    return far,mid,near

def farm():
    far=clouds(150,"#ffffff",5,5)+hills(690,70,"#99b86c",4,trees=24)+shade_silo()
    mid=tree(140,"maple",430,"#6f9955",seed=9)+house(960,"cabin",460,300,"#d6b980","#754b35",FOOT,seed=3)+house(1600,"barn",420,360,"#b94336","#703a32",FOOT,seed=4)+vehicle(470,"tractor","#c84e35",FOOT+4)+fence(1840,2400,"rail","#754b35",FOOT)+"".join(pig(x,FOOT-2,f)for x,f in((1950,1),(2110,-1),(2260,1)))+S("M1210 560V700M1330 560V700M1180 560H1360","#6b4a34",9)+P("M1200 560h44v74h-44zM1270 560h60v60h-60z","#e9e2cf")
    near=floor("#82a653","grass",7)+P("M1080 780H1320L1520 1080H880Z","#c5a878",N)+flowers(1450,1700,20,seed=6)+flowers(250,700,18,seed=8)+table(1930,300,84,"#8a5a34","#e6ddc8",FRONT,things=jars(0,2,"#b76b39",3,0))+bench(1930,260,"#754b35",FRONT+26)+crates(330,3)
    return far,mid,near

def tower():
    far=R(0,0,2400,785,"#bde8ee",N)+clouds(190,"#eef9fa",3,5)+skyline(0,2400,740,4,"#6f8b9c","#ffe7a3",lo=200,hi=520)+"".join(R(x-9,0,18,785,"#edf8f4")for x in (220,690,1160,1630,2100))+R(0,88,2400,16,"#edf8f4")+R(0,0,2400,40,"#3c4c58")
    mid=shelf(1760,FOOT,300,400,5,"trophies","#5b4a40",5)+plant(100,220,"#54856b",y=FOOT)+sofa(420,400,"#507087",FOOT)+lamp(680,260,y=FOOT)+screen(1290,330,420,230,"map","#1f5366","#4aaeb7",3)+desk(1290,360,100,"#8a6a4c",FOOT)+armchair(2240,"#8a4a3c",FOOT)+plant(2060,190,"#54856b",y=FOOT)
    near=floor("#d7e2e1","tiles",7,"#bdcbd0")+table(230,220,60,"#a77b51",y=FRONT)
    return far,mid,near

def spire(x,y,w,h,c,rim="#e9bea8"):  # a needle of rock: a lit face with a rim of light, a shaded face, ledges of strata
    o=S(f"M{x-w/2:.0f} {y}L{x-w*.2:.0f} {y-h*.55:.0f}L{x-w*.04:.0f} {y-h}",rim,7)+P(f"M{x-w/2:.0f} {y}L{x-w*.2:.0f} {y-h*.55:.0f}L{x-w*.04:.0f} {y-h}L{x+w*.14:.0f} {y-h*.6:.0f}L{x+w/2:.0f} {y}Z",c)+P(f"M{x-w*.04:.0f} {y-h}L{x+w*.14:.0f} {y-h*.6:.0f}L{x+w/2:.0f} {y}H{x+w*.06:.0f}Z",dk(c,.28),N)
    return G(o+"".join(S(f"M{x-w*(.42-.3*t):.0f} {y-h*t:.0f}h{w*(.5-.3*t):.0f}",dk(c,.36),4)for t in(.12,.3,.48,.66)))

def sparks(n,seed,y1=700,c="#f6e7ff"):  # stars: four-point glints and dots
    rng=random.Random(seed)
    return "".join(P(f"M{x} {y-r}L{x+r*.25:.0f} {y}L{x} {y+r}L{x-r*.25:.0f} {y}ZM{x-r} {y}L{x} {y+r*.25:.0f}L{x+r} {y}L{x} {y-r*.25:.0f}Z",c,N) if r>9 else C(x,y,r*.35,c,N)for x,y,r in((rng.randint(0,2400),rng.randint(0,y1),rng.choice((5,6,7,12,16)))for _ in range(n)))

def vormiredge():  # a shelf of rock that ends at stage x 1180 (1420 here): past it there is only sky, and the far peaks a long way down
    far=R(0,0,2400,1080,"#35234e",N)+sparks(70,11,620)+stormbands(((-40,180,640,95),(700,130,600,75),(1240,220,420,60),(2060,170,420,70)),"#86698f")+stormbands(((240,360,460,60),(900,400,480,60),(1330,340,360,45),(2080,420,380,55)),"#694f7c")+hills(560,90,"#4a3263",13,kind="peaks")+hills(650,110,"#553d72",14,kind="peaks")+C(1850,260,170,"#161424",N)+C(1850,260,200,"none",'stroke="#e9bea8" stroke-width="20"')+C(1850,260,300,"#e9bea8",N+' opacity=".10"')
    far+="".join(spire(x,900,w,h,"#7d639a")for x,w,h in((760,150,420),(1010,110,330),(1290,170,500),(1560,120,360),(2050,190,560),(2290,130,380)))+R(0,800,2400,70,"#c9a9d6",f'{N} opacity=".35"')+hills(880,150,"#6b4f80",6,kind="peaks")+"".join(spire(x,1000,w,h,"#5f4a7c")for x,w,h in((880,120,330),(1180,90,250),(1700,150,420),(1950,100,280)))+hills(1000,110,"#503a66",9,kind="peaks")+inkclouds(960,"#8a6f9c",5,6,1.0,40)
    mid=column(250,620,120,"#57495e",FOOT)+column(560,460,120,"#57495e",FOOT)+R(170,150,470,44,"#65566d")+column(1050,300,100,"#57495e",FOOT)+P("M995 485l40-28 30 18 22-20 18 26z","#57495e")+rocks(860,300,"#57495e",FOOT,3)+rocks(1180,200,"#57495e",FOOT,5)
    c="#5d4f6b"
    near=P("M0 776H1360L1420 800L1390 880L1408 960L1360 1080H0Z",c)+P("M0 776H1360L1420 800L1360 826H0Z",lt(c,.22))+P("M1360 826L1420 800L1390 880L1408 960L1360 1080H1250L1300 950Z",dk(c,.34),N)+"".join(S(f"M{x} 840q-18 70 12 150",dk(c,.3),5)for x in(140,360,600,820,980,1180))+"".join(S(f"M{x} {y}l{w*.3:.0f} 9 {w*.25:.0f}-7 {w*.45:.0f} 6",dk(c,.28),5)for x,y,w in((20,880,300),(380,905,260),(700,870,240),(960,900,280),(90,965,260),(430,990,300),(800,970,320),(1120,1010,180)))+"".join(E(x,y,w,7,lt(c,.34),N)for x,y,w in((200,806,90),(520,812,120),(850,804,80),(1230,812,70)))+rocks(210,230,"#73657b",FRONT,2)+P("M1500 1010l60-34 70 20 40 60-90 24h-80z",dk(c,.2))+P("M1760 1060l40-30 60 12 20 38h-110z",dk(c,.2))
    return far,mid,near

def windpump(x,y=FOOT,h=330,c="#7d848a"):  # a farm's wind pump: a lattice tower, the tail vane, a wheel of blades
    o=S(f"M{x-40} {y}L{x-8} {y-h}M{x+40} {y}L{x+8} {y-h}",c,7)+"".join(S(f"M{x-40+32*t:.0f} {y-h*t:.0f}L{x+8+32*(.8-t):.0f} {y-h*(t+.2):.0f}M{x+40-32*t:.0f} {y-h*t:.0f}L{x-8-32*(.8-t):.0f} {y-h*(t+.2):.0f}",c,3)for t in(0,.2,.4,.6))
    o+=P(f"M{x} {y-h-6}h120l20-24v60l-20-24h-120z",lt(c,.2))+C(x,y-h,72,"none",f'stroke="{c}" stroke-width="6"')+"".join(S(f"M{x} {y-h}l{72*math.cos(k*math.pi/9):.0f} {72*math.sin(k*math.pi/9):.0f}",c,5)for k in range(18))
    return G(o+C(x,y-h,11,dk(c,.3)))

def silo(x,y,w,h,c="#c9ccc4"):  # a grain silo: banded drum, a domed cap
    return G(shadow(x,y,w*.7)+block(x-w/2,y-h,w,h,c,.3)+P(f"M{x-w/2} {y-h}Q{x} {y-h-w*.7:.0f} {x+w/2} {y-h}Z",lt(c,.15))+"".join(S(f"M{x-w/2} {yy}h{w}",dk(c,.25),3)for yy in range(int(y-h+40),int(y),46)))

def field_lore():  # a Midwest farm at harvest: a tree line, the barn, silo and farmhouse, a wind pump, poles, wheat rows to the yard
    far=clouds(160,"#ffffff",12,4)+hills(690,60,"#a9c48e",13,trees=26)+"".join(tree(x,"round",h,"#6f9955",y=FOOT-40,seed=x)for x,h in((90,220),(260,260),(2130,240),(2300,200)))
    far+=house(820,"cabin",300,210,"#e8e1cf","#5a4a44",FOOT-40,seed=21,storeys=2)+house(1240,"barn",330,300,"#b94336","#5b3a32",FOOT-40,seed=22)+silo(1470,FOOT-40,110,360)+silo(1590,FOOT-40,90,300,"#b9bdb5")+windpump(1880,FOOT-40,300)
    poles=((60,FOOT,400),(330,FOOT-8,300),(540,FOOT-16,220),(700,FOOT-22,160))  # a power line receding toward the farm
    mid="".join(post(x,h,"power",y=y)for x,y,h in poles)+"".join(wires(x0,x1,y0-h0+20,3,"#3a3440",18)for(x0,y0,h0),(x1,_,_)in zip(poles,poles[1:]))+fence(800,2400,"rail","#7a5f48",FOOT,70)
    rows=[(x,1200+(x-1200)*3.2)for x in range(-200,2700,150)]  # wheat rows run from the yard (y 790) to the bottom of the frame
    near=floor("#c9a95a","grass",9)+"".join(P(f"M{a} 790L{b} 790L{d:.0f} 1080L{c:.0f} 1080Z",("#d6b65e","#c2a04c")[k%2],N)for k,((a,c),(b,d))in enumerate(zip(rows,rows[1:])))
    near+="".join(S(f"M{x} {y}l-8-{h}M{x+10} {y}l3-{h+10}M{x+20} {y}l12-{h-6}",col,3.5)for x,y,h,col in((k*83%2400,830+k*37%250,30+k*29%50,("#b08d3a","#e3c56a","#9a7a30")[k%3])for k in range(110)))
    return far,mid,near

def cloudsea(x0,x1,y,h,c,seed=1):  # cloud tops seen from above: an inked, bumpy crest over a shaded body
    rng,d,x=random.Random(seed),f"M{x0} {y+h}V{y}",x0
    while x<x1:
        w=min(rng.randint(60,150),x1-x);d+=f"A{w/2:.0f} {w*.4:.0f} 0 0 1 {x+w} {y+rng.randint(-14,14) if x+w<x1 else y}";x+=w
    return P(d+f"V{y+h}Z",c,'stroke="var(--line, #2b2118)" stroke-width="5"')+R(x0,y+h*.55,x1-x0,h*.45,dk(c,.1),N)

def undergrowth(seed=1,n=46,leaf="#3f6f2e"):  # the forest floor between the paths: grass tufts, small ferns, fallen leaves, mushrooms
    rng,o=random.Random(seed),""
    for i in range(n):
        x,y=(i*53+rng.randint(0,40))*2400//(n*53),rng.randint(850,1060);k=rng.uniform(.8,1.5)
        if i%6==5: o+=E(x,y,9*k,16*k,"#e8dcc0")+P(f"M{x-24*k:.0f} {y-10*k:.0f}q{24*k:.0f}-{34*k:.0f} {48*k:.0f} 0Z","#b8452f")
        elif i%3==0: o+="".join(E(x+rng.randint(-60,60),y+rng.randint(-14,14),11,6,c)for c in("#c98a3a","#a8562e","#d8b04a"))
        else: o+=S("".join(f"M{x} {y}q{dx*.3*k:.0f}-{h*.7*k:.0f} {dx*k:.0f}-{h*k:.0f}"for dx,h in((-34,30),(-18,52),(0,62),(20,50),(36,28))),leaf,6)
    return o

def beach(seed=1,n=40):  # sand close up: wind ripples, shells, a starfish here and there, tufts of marram
    rng,o=random.Random(seed),""
    for i in range(n):
        x,y=(i*53+rng.randint(0,40))*2400//(n*53),rng.randint(870,1060);k=rng.uniform(.8,1.4)
        if i%10==4: o+=P("M"+"L".join(f"{x+(24 if q%2==0 else 9)*k*math.sin(q*math.pi/5):.0f} {y-(24 if q%2==0 else 9)*k*.7*math.cos(q*math.pi/5):.0f}"for q in range(10))+"Z","#d9704a")
        elif i%5==2: o+=P(f"M{x-15*k:.0f} {y}q{15*k:.0f}-{30*k:.0f} {30*k:.0f} 0q{-15*k:.0f} {9*k:.0f} {-30*k:.0f} 0Z","#f3e3d3")+S(f"M{x} {y+2}v{-14*k:.0f}M{x-6} {y+2}l-3{-10*k:.0f}M{x+6} {y+2}l3{-10*k:.0f}","#a88a78",3)
        elif i%5==0: o+=S("".join(f"M{x} {y}q{dx*.3*k:.0f}-{h*.7*k:.0f} {dx*k:.0f}-{h*k:.0f}"for dx,h in((-30,34),(-12,56),(10,60),(30,38))),"#7d8f4e",6)
        else: o+=S(f"M{x-50*k:.0f} {y}q{25*k:.0f}-{12*k:.0f} {50*k:.0f} 0t{50*k:.0f} 0","#b08f5e",5)
    return o

def forest_lore():  # mixed woods at the lore density: far fir lines in haze, tiered firs and birches through the figures' band, shafts of light
    far=hills(700,80,"#7f9f86",31,trees=30)+"".join(tree(x,"pine",160+(x*7)%90,"#6f9a86",y=FOOT-30,seed=x)for x in range(40,2400,100))
    mid="".join(tree(x,"pine",h,"#3f7a3a",y=FOOT,seed=x)for x,h in((100,620),(430,520),(1000,470),(1460,560),(1980,600),(2300,520)))+"".join(tree(x,"birch",h,"#7fae4a",y=FOOT,seed=x)for x,h in((260,470),(760,430),(1230,450),(1700,480),(2140,440)))
    mid+="".join(light(x,60,x+170,240,-10,FOOT,"#fff1c0",.12)for x in(560,1340,1860))
    near=floor("#5e7a3e","grass",31)+G(P("M1100 930L1460 900L1468 930L1108 958Z","#8a6a44")+E(1104,944,10,15,"#c9a87a"))+"".join(S(f"M{x} 1000q-30-40-60-40M{x} 1000q0-50 10-70M{x} 1000q30-40 64-36","#4f8a3a",6)for x in(200,860,1900,2250))+rocks(620,160,"#8a8f84",FRONT,31)+rocks(1780,140,"#8a8f84",FRONT,32)+flowers(900,1500,14,seed=31)+undergrowth(31)
    return far,mid,near

def below(y0=850,seed=1):  # the land far below, seen from the air: field patches, a river, roads, a town's lights
    rng=random.Random(seed);o=R(0,y0,2400,1080-y0,"#86a873",N)
    for _ in range(70):
        x,y,w,h=rng.randint(-100,2400),rng.randint(y0,1060),rng.randint(80,200),rng.randint(16,40)
        o+=P(f"M{x} {y}h{w}l{-h*.6:.0f} {h}h{-w}Z",rng.choice(("#9dbb7d","#c9b77a","#7c9b66","#b0c58a","#a08f64")),N)
    o+=S("M-50 900C400 880 700 1000 1100 960S1800 880 2450 940","#6fa3c4",16)+S("M0 1000L2400 905M600 1080L1500 850","#d8d0b4",4)
    o+="".join(C(x+rng.randint(-34,34),y+rng.randint(-9,9),3.5,"#ffe9a0",N)for x,y in((420,930),(1500,900),(1960,990))for _ in range(9))
    return o+R(0,y0,2400,46,"#ffffff",f'{N} opacity=".35"')

def inkclouds(y,c="#f4f3df",seed=1,n=5,s=1.0,spread=60):  # comic cumulus: a key line round each bank, a shaded belly, a lit crown
    rng,o=random.Random(seed),""
    for i in range(n):
        x,yy,k=(i+rng.uniform(.1,.9))*W/n,y+rng.randint(-spread,spread),s*rng.uniform(.6,1.4)
        lobes=[(x+a*k,yy+b*k,r*k,f)for a,b,r,f in((-90,16,78,dk(c,.14)),(100,18,84,dk(c,.14)),(0,22,120,dk(c,.14)),(-70,0,70,c),(70,2,78,c),(0,-22,86,c))]
        o+=sway(x,yy,"".join(E(a,b,r,r*.62,"none",'stroke="var(--line, #2b2118)" stroke-width="7"')for a,b,r,_ in lobes)+"".join(E(a,b,r,r*.62,f,N)for a,b,r,f in lobes)+E(x-30*k,yy-34*k,40*k,25*k,lt(c,.5),N),"bob")
    return o

def stormbands(spots,c):  # long torn banks of storm cloud: (x, y, length, depth), a bumpy inked crown over a flat, ragged foot
    o=""
    for x,y,w,h in spots:
        rng,n=random.Random(x*7+y),max(5,round(w/90));d=f"M{x} {y}"
        for i in range(n):
            top=lambda t:y-h*math.sin(math.pi*t)**.7
            x1=x+w*(i+1)/n;d+=f"Q{x+w*(i+.5)/n:.0f} {top((i+.5)/n)-rng.randint(18,38):.0f} {x1:.0f} {top((i+1)/n) if i<n-1 else y:.0f}"
        d+=f"Q{x+w*.8:.0f} {y+h*.3:.0f} {x+w*.55:.0f} {y+h*.1:.0f}T{x} {y}Z"
        o+=sway(x+w/2,y,P(d,c)+S(f"M{x+w*.16:.0f} {y-h*.28:.0f}q{w*.16:.0f}-{h*.3:.0f} {w*.34:.0f}-{h*.12:.0f}M{x+w*.56:.0f} {y-h*.3:.0f}q{w*.12:.0f}-{h*.2:.0f} {w*.24:.0f} 0",lt(c,.35),6),"bob")
    return o

def openair():  # the open sky (the stage's own: day, dusk or night): inked cloud banks at three depths, the land far below
    far=below(820)+S("M80 200q260-30 520-6M700 120q300-26 560 4M1500 230q240-24 480 0M1900 150q200-20 380 6","#ffffff",6,'opacity=".55"')+inkclouds(770,"#eef0e2",3,4,.6,30)+inkclouds(330,"#f4f3df",5,3,.8,90)
    mid=inkclouds(250,"#eef0e2",14,7,.5,70)+inkclouds(460,"#eef0e2",16,7,.45,60)+inkclouds(600,"#f4f3df",4,6,.8,60)+inkclouds(140,"#f4f3df",6,4,.8,50)+crows(((620,330,1.2),(690,300,1),(760,322,1.1),(1540,250,1),(1610,225,.9),(1690,246,1.1)),"#3a3f52")
    near=inkclouds(1010,"#f4f3df",8,5,1.4,30)+inkclouds(10,"#f4f3df",9,3,1.6,20)
    return far,mid,near

def skywreck():  # the open sky where the fortress breaks up: its burning hull overhead, debris tumbling past
    far,mid,near=openair()
    wreck=P("M-80 100H620L760 230L540 310L420 520L210 430L-80 480Z","#566977")+P("M40 160H560L470 230H80Z",lt("#566977",.15))+"".join(P(f"M{x-10} {y+60}q-46-60-6-120q10 34 30 40q-6-60 34-100q0 56 34 78q16-20 14-44q44 70 4 146q-56 34-110 0Z","#e16643",N)+P(f"M{x+10} {y+58}q-20-40 10-70q8 24 22 26q0-34 22-54q6 40 18 60q8 30-12 42q-30 14-60-4Z","#f5b54a",N)for x,y in((240,330),(420,290),(550,255)))+"".join(E(x,y,70,45,"#7c8790",f'{N} opacity=".6"')for x,y in((320,190),(450,150),(570,120)))
    mid=G(wreck)+"".join(sway(x,y,G(P("M-45-30L50-10L20 45L-40 20Z","#566977")+P("M-12-25L25-12L10 25Z",lt("#566977",.15))),"bob")for x,y in((760,350),(1050,210),(1450,390),(1780,280),(2150,450)))+mid
    return far,mid,near+G(P("M0 950l180-70 110 90-170 110Z","#566977")+P("M2300 940l100-80 120 70-95 130Z","#566977"))

SETS={n:f()for n,f in {'kitchen':kitchen,'bathroom':bathroom,'suburb':suburb,'redroom':redroom,'airstrip':airstrip,'budapest':budapest,'command':command,'skyfort':skyfort,'vormir':vormir,'graveyard':graveyard,'rink':rink,'shadowcity':shadowcity,'snowprison':snowprison,'farm':farm,'tower':tower,'vormiredge':vormiredge,'openair':openair,'skywreck':skywreck,'field_lore':field_lore,'forest_lore':forest_lore}.items()}

def prop(body,view,height):return view,G(body),'0 0'
PLANE=(P('M-330-108Q-344-196-300-206L-258-204L-214-128Z','#c84b43')+P('M-330-104Q-200-150-40-156L60-158Q150-156 200-138Q262-128 268-100Q262-72 190-60L-60-58Q-220-70-330-92Z','#efe8d4')+P('M-330-98Q-200-96 268-92Q258-70 190-60L-60-58Q-220-70-330-92Z',dk('#efe8d4',.14),N)
 +P('M40-157L74-192H150L196-140Q120-132 40-157Z','#8fc4d8')+S('M108-192V-144','#efe8d4',6)+S('M-300-112Q-60-128 250-108','#c84b43',7)+P('M-90-96L-40-84H110L70-106H-40Z','#c84b43')+''.join(C(x,-132,11,'#8fc4d8') for x in(-130,-90,-50,-10))
 +S('M110-62L130-30M160-64L136-30M-250-74L-262-26','#5d656b',7)+wheel(134,-24,24)+wheel(-264,-15,15)+R(262,-114,22,30,'#5d656b')
 +rotor(286,-99,90,P('M281-99Q272-160 286-190Q300-160 291-99Z','#3a3f48')+P('M281-99Q272-38 286-8Q300-38 291-99Z','#3a3f48')+C(286,-99,10,'#c84b43')))
PROPS={'propplane':prop(PLANE,'-350 -235 690 237',230),}
BOXES={k:v for k,v in {'propplane':230,}.items()}
