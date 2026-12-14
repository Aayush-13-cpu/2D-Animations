"""Gospel places: dense painterly cutouts composed from kit.py."""
from kit import *
from kit import far as air

def shade(): return R(0,0,115,1080,"#1c1430",f'{N} opacity=".27"')+R(2285,0,115,1080,"#1c1430",f'{N} opacity=".27"')
def benchtiers(x,y,w,c,n=3):
 o=shadow(x,y,w*.55)
 for i in range(n): o+=block(x-(w-i*78)/2,y-i*48-48,w-i*78,48,c)
 return G(o)
def cross(x,y,h,c): return G(shadow(x,y,70)+R(x-13,y-h,26,h,c)+R(x-82,y-h*.66,164,22,c)+R(x-11,y-h+8,7,h-16,lt(c,.2),N))
def tomb(x,y,w,c): return G(shadow(x,y,w*.58)+P(f'M{x-w/2} {y}V{y-350}Q{x-w*.1} {y-480} {x} {y-485}Q{x+w*.28} {y-430} {x+w/2} {y-340}V{y}Z',c)+P(f'M{x-w*.46} {y-10}V{y-340}Q{x-w*.1} {y-450} {x} {y-465}V{y-10}Z',lt(c,.16),N)+P(f'M{x-140} {y}V{y-190}Q{x} {y-305} {x+140} {y-190}V{y}Z','#29272b'))
def wheel(x,y,r,fire,pale):  # a wheel of fire (Daniel 7:9): flames round a burning rim
 o=''.join(f'<g transform="rotate({a} {x} {y})">'+P(f'M{x-11} {y-r}q-12 -34 12 -62q20 30 10 62Z',fire,N)+'</g>' for a in range(0,360,30))
 o+=C(x,y,r,'none',f'stroke="{fire}" stroke-width="20"')+C(x,y,r,'none',f'stroke="{pale}" stroke-width="6"')
 return o+''.join(f'<g transform="rotate({a} {x} {y})">'+S(f'M{x} {y}V{y-r}',pale,6)+'</g>' for a in range(0,360,45))+C(x,y,14,pale,N)
def throne(x,y):
 fire,gold,pale="#e76b2e","#e6aa48","#fff1b5"; o=C(x,y-250,330,pale,N+' opacity=".10"')+C(x,y-250,230,pale,N+' opacity=".14"')
 o+=wheel(x-215,y-70,74,fire,pale)+wheel(x+215,y-70,74,fire,pale)
 o+=P(f'M{x-112} {y-60}V{y-400}Q{x} {y-500} {x+112} {y-400}V{y-60}Z',gold)+P(f'M{x-82} {y-70}V{y-385}Q{x} {y-460} {x+82} {y-385}V{y-70}Z',dk(gold,.28))+P(f'M{x-82} {y-70}V{y-385}Q{x-50} {y-420} {x-20} {y-432}V{y-70}Z',dk(gold,.14),N)
 o+=block(x-140,y-185,280,34,lt(gold,.18))+block(x-140,y-155,44,110,gold)+block(x+96,y-155,44,110,gold)+block(x-96,y-151,192,106,"#b5483a")
 o+=C(x,y-455,20,pale)+block(x-210,y-48,420,26,"#f3dfa6")+block(x-260,y-24,520,28,"#e2c57e")
 return G(o)
def boatmast(x,y,w=330,c="#714a33"): return boat(x,w,c,y,"#d7c69b")+S(f'M{x} {y-250}V{y-420}M{x} {y-410}l{w*.4:.0f} 250','#5d4635',6)

def caesarea():  # the cliff at Caesarea Philippi: Pan's cave with the spring running out of it, gods in their niches, Caesar's temple
 from props_story import idol
 sky,rock,moss,marble,waterc="#a9d3e0","#cf9f6b","#6f9455","#f3eee0","#5aa5bd"
 far=clouds(110,"#fff2d4",9,4)+hills(560,150,air("#8fa78a",sky,.5),4,"soft",10)+shade()
 cliff=P('M-10 782V250L120 190L300 210L420 120L640 150L820 90L1010 120L1180 70L1340 130L1480 110L1560 230L1660 300V782Z',rock)+P('M820 90L1010 120L1180 70L1340 130L1480 110L1560 230L1660 300V782H1420L1380 520L1290 330L1120 240L900 260L760 200Z',dk(rock,.13),N)+P('M-10 250L120 190L300 210L420 120L640 150L600 190L420 180L300 270L130 250L-10 320Z',lt(rock,.28),N)+S('M180 330l70 60l-20 90M700 260l50 70l-10 60M1480 330l-40 70l30 80M1010 190l30 70',dk(rock,.3),5)+"".join(E(x,y,r,r*.3,moss,N) for x,y,r in((160,196,90),(520,132,120),(920,104,110),(1250,96,120),(1500,150,70)))
 def niche(x,y,w,h,kind): return P(f'M{x-w/2} {y}V{y-h+w/2}Q{x-w/2} {y-h} {x} {y-h}Q{x+w/2} {y-h} {x+w/2} {y-h+w/2}V{y}Z',dk(rock,.5))+P(f'M{x-w/2-12} {y-h+w/2}Q{x-w/2-12} {y-h-16} {x} {y-h-16}Q{x+w/2+12} {y-h-16} {x+w/2+12} {y-h+w/2}',"none",f'stroke="{lt(rock,.35)}" stroke-width="10"')+(at(x,y-2,idol(kind),h/190) if kind else "")+R(x-w/2-14,y-2,w+28,14,lt(rock,.25))
 cave=P('M700 782V560Q720 400 880 380Q1050 390 1080 560V782Z',"#2a1f2c")+P('M760 782V590Q780 470 880 455Q980 470 1010 590V782Z',"#17101c",N)+P('M800 782Q820 700 890 690Q960 700 980 782Z',waterc,N)+S('M820 760q30-14 60 0t60 0M850 730q20-10 40 0t40 0',"#dff3f7",4)
 temple=G(shadow(1960,FOOT,330)+steps(1960,640,4,marble,FOOT)+R(1700,330,520,370,dk(marble,.12))+door(1960,"#5d4636",130,270,700,False)+"".join(column(x,370,46,marble,700,"ionic") for x in(1710,1810,2110,2210))+R(1660,300,600,42,marble)+P('M1650 302L1960 170L2270 302Z',marble)+P('M1720 290L1960 190L2200 290Z',dk(marble,.12),N)+C(1960,254,24,"#e2b752"))
 mid=G(cliff+cave+niche(300,560,110,210,"goat")+niche(500,520,120,230,"spring")+niche(1230,540,120,230,"goat")+niche(1420,580,110,200,"spring")+niche(620,330,80,130,"spring")+niche(1130,310,80,120,"goat"))+temple+tree(60,"olive" if False else "round",300,moss,y=FOOT,seed=3)
 near=floor("#b9a06e","dirt",5)+P('M830 776Q880 850 800 900T620 1080H1010Q1020 960 1000 900T960 776Z',waterc,N)+S('M850 820q30-12 60 0M780 900q40-14 80 0t80 0M700 1000q50-16 100 0t100 0',"#dff3f7",5)+rocks(700,150,"#a98a62",FRONT,3)+rocks(1090,170,"#a98a62",FRONT,8)+bush(380,160,moss,FRONT,4,"#f4c542")+bush(1480,170,moss,FRONT,6)+flowers(1150,1440,14,820,880,("#e85d6a","#fff4dc"),3)
 return far,mid,near
def arena():  # sand, a ring wall, and every seat taken
 sky,stone,sandc,red="#e8b27a","#c9a777","#dcb980","#9b2f28"
 tiers="".join(R(0,y,2400,62,mix(stone,"#8a6a4a",i*.12),N)+heads(20,2390,y+30,3+i,("#6b4f44","#5d4550","#70564a","#604a3c","#6f5048")[i],24,50,1)+S(f"M0 {y+62}H2400",dk(stone,.3),5) for i,y in enumerate(range(210,520,62)))
 far=R(0,90,2400,150,air(stone,sky,.35))+"".join(P(f"M{x} 240V150Q{x+45} 96 {x+90} 150V240Z",dk(stone,.35),N) for x in range(30,2400,150))+tiers
 mid=R(0,520,2400,262,stone)+R(0,520,2400,24,lt(stone,.3))+"".join(S(f"M{x} 544V782",dk(stone,.14),3) for x in range(80,2400,170))+G(P("M980 782V620Q1060 560 1200 556Q1340 560 1420 620V782Z",dk(stone,.45))+"".join(S(f"M{x} 590V782","#5d5148",9) for x in range(1020,1410,48))+S("M990 660H1410M990 730H1410","#5d5148",8))+"".join(banner(x,470,90,200,red,C(x,560,20,"#e2b752",N)) for x in(430,760,1640,1970))+at(1200,520,G(P("M-210 0V-70H210V0Z",red)+P("M-230-70L0-150L230-70Z",lt(red,.1))+R(-60,-60,120,60,"#e2b752")))
 near=floor(sandc,"sand",7)+rocks(300,120,"#b89468",FRONT,2)+rocks(2080,140,"#b89468",FRONT,3)+E(1200,960,620,60,lt(sandc,.2),N)
 return far,mid,near
def templecourt():
 sky,stone,gold,red,ink="#b8d4df","#d7c08b","#e2b752","#9e4b38","#45352f"
 far=clouds(125,"#fff3d2",2,4)+hills(650,55,air("#a89977",sky,.5),3,"soft",8)+R(0,470,2400,312,air(stone,"#8a7350",.35))+''.join(R(x,520,54,262,air("#6d5a44",stone,.3),N)+R(x-9,505,72,18,lt(stone,.1),N) for x in range(40,2400,118))+shade()
 mid=block(720,230,960,549,stone)+P('M690 230L1200 70L1710 230Z',lt(stone,.2))+P('M800 218L1200 100L1600 218Z',dk(stone,.1),N)+C(1200,172,34,gold)+R(700,226,1000,30,gold)+door(1200,ink,210,330,FOOT,True,True,gold)+''.join(column(x,500,70,"#efe0b4",FOOT,"ionic") for x in (800,960,1440,1600))+banner(880,300,74,220,red,C(880,390,18,gold))+banner(1520,300,74,220,red,C(1520,390,18,gold))+steps(1200,1180,5,"#cbb78a",FOOT+6)
 mid+=''.join(column(x,560,62,"#e8d6a2",FOOT,"ionic") for x in (110,330,2070,2290))+R(40,200,380,34,lt(stone,.1))+R(1980,200,380,34,lt(stone,.1))+heads(430,660,690,4,"#6b5646",17,46)+heads(1750,1960,690,7,"#6b5646",17,46)+light(1120,100,900,440,200,850,"#fff1bb",.14)
 near=floor("#b69c75","flags",1)+G(shadow(330,FRONT,130)+block(220,FRONT-150,220,150,"#b9a274")+block(204,FRONT-164,252,22,"#cdb98c")+P(f'M250 {FRONT-164}q20-60 50-20q10-70 44-18q26-62 44 12q26-28 22 26z','#e8782b')+sway(330,FRONT-190,P(f'M330 {FRONT-200}q-40-70 10-130q-10 60 40 80z','#d9d2c0',N+' opacity=".45"')))+jars(1960,4,"#b76c3c",3)+stall(2180,240,"#8d5a3a","bread",FRONT,3)
 return far,mid,near
def sinai():
 sky,red,ochre,green,goat="#b9d8e5","#9d5747","#c87b55","#596c48","#e0c08a"
 far=clouds(100,"#fff0cd",5,3)+hills(650,170,air(red,sky,.35),7,"peaks",0)+hills(690,90,air(red,sky,.15),12,"mesa",0)+shade()
 m='M430 782L610 610L700 590L800 430L880 415L990 250L1060 262L1130 130L1215 168L1290 120L1390 290L1450 300L1560 480L1640 492L1760 640L1840 655L1990 782Z'
 mid=P(m,ochre)+P('M1290 120L1390 290L1450 300L1560 480L1640 492L1760 640L1840 655L1990 782H1500L1440 560L1330 430L1300 260Z',dk(ochre,.22),N)+P('M1130 130L1060 262L990 250L880 415L800 430L760 500L930 470L1010 340L1090 330L1180 190Z',lt(ochre,.2),N)+S('M820 782L900 600L1000 560M1130 782L1180 560L1120 420M1400 782L1380 640L1460 590M1240 330L1260 470','#8f4f3a',5)
 mid+=rocks(230,420,"#855244",FOOT,2)+rocks(2120,420,"#855244",FOOT,3)+tree(330,"acacia",290,green,"#624434",FOOT,4)+tree(2080,"acacia",320,green,"#624434",FOOT,5)
 near=floor("#b87855","dirt",4)+rocks(330,250,"#825547",FRONT,6)+rocks(2040,230,"#825547",FRONT,8)+bush(610,150,"#70804c",FRONT,7)+bush(1830,170,"#70804c",FRONT,8)+flowers(720,920,10,830,1040,("#d89a48",),2)
 return far,mid,near
def sanhedrin():
 night,plaster,stone,amber,robe="#403a43","#706258","#a89a7b","#e4ae4c","#544a52"
 far=wall(plaster,"stone",4,782,dado="#514944")+P('M820 310Q1200 85 1580 310V660H820Z',stone)+P('M820 310Q1200 85 1200 660H820Z',lt(stone,.14),N)+shade()
 mid=''.join(column(x,570,58,"#d8c9a5",FOOT,"ionic") for x in (130,350,2050,2270))+''.join(hang(x,135,"oil",amber) for x in (560,820,1580,1840))+benchtiers(600,760,650,"#887967")+benchtiers(1800,760,650,"#887967")+benchtiers(1200,690,360,"#aa9676")+chair(1200,"#654d3d",False,690,175,"#8b4034")+heads(340,900,585,10,robe,22,55,2)+heads(1500,2060,585,11,robe,22,55,2)+shelf(2120,720,170,260,4,"scrolls","#704b31",4)+sconce(1100,470)+sconce(1300,470)
 near=floor("#74695f","tiles",5,"#574d49")+rug(1200,940,220,"#884536",amber,True)+desk(390,420,90,"#71462e",FRONT)+desk(2010,420,90,"#71462e",FRONT)+jars(650,3,"#ab653b",3,FRONT)+crates(1730,2,"#a47b49",FRONT,4)
 return far,mid,near
def golgotha():
 sky,storm,rock,bone,wood="#9ebdca","#596373","#876c59","#c7aa7d","#56392f"
 wallc="#8e7963"
 far=clouds(150,"#d4d9d4",8,6)+hills(660,115,storm,6,"peaks",0)+shade()
 mid=P('M0 782V430H60V395H110V430H170V395H220V430H280V395H330V430H400V782Z',wallc)+P('M0 782V430H60V395H110V430H150V782Z',lt(wallc,.12),N)+''.join(S(f'M{x} {y}h54',dk(wallc,.25),4) for x,y in ((40,500),(130,560),(300,520),(330,640),(30,660)))+arch(250,170,250,bone,FOOT,"#392f30",30)+P('M480 782Q760 640 1010 610Q1180 520 1400 560Q1700 520 1860 640Q2120 690 2400 720V782Z',rock)+P('M1010 610Q1180 520 1400 560Q1560 540 1660 570Q1500 620 1300 625T1010 610Z',lt(rock,.16),N)+C(1180,668,20,dk(rock,.4),N)+C(1262,664,22,dk(rock,.4),N)+P('M1205 712l18-28l18 28z',dk(rock,.4),N)+cross(760,700,250,wood)+cross(1640,640,250,wood)+heads(1850,2330,735,4,"#49434a",20,56)+rocks(620,230,rock,FOOT,4)+rocks(2080,240,rock,FOOT,5)+light(1080,200,960,700,0,850,"#e8e7c8",.12)
 near=floor("#80664f","dirt",6)+rocks(330,280,rock,FRONT,8)+rocks(2080,300,rock,FRONT,9)+G(S(f'M1830 {FRONT}V{FRONT-250}','#5d4635',10)+P(f'M1818 {FRONT-250}l12-44l12 44z','#b9bcc0')+S(f'M1872 {FRONT}V{FRONT-250}','#5d4635',10)+P(f'M1860 {FRONT-250}l12-44l12 44z','#b9bcc0')+E(1851,FRONT-70,52,66,"#9e3a32")+C(1851,FRONT-70,14,"#e2b752"))
 return far,mid,near
def gardentomb():
 sky,cliff,olive,lily,path="#b9d7df","#b09c78","#64754d","#fff2cf","#74835e"
 far=clouds(125,"#fff1ce",9,4)+hills(630,110,path,4,"soft",12)+shade()
 c='M700 782L735 600L800 560L830 420L930 360L1010 300L1180 270L1300 285L1440 250L1590 310L1660 400L1760 440L1800 580L1870 640L1890 782Z'
 mid=tree(260,"olive",420,olive,"#694b35",FOOT,3)+P(c,cliff)+P('M1440 250L1590 310L1660 400L1760 440L1800 580L1870 640L1890 782H1600L1560 600L1480 470Z',dk(cliff,.2),N)+P('M735 600L800 560L830 420L930 360L1010 300L1180 270L1120 380L980 430L920 560L860 600Z',lt(cliff,.2),N)+S('M900 700L960 600M1500 440L1560 520M1690 560L1720 680M1060 420L1150 400','#8a7553',6)
 mid+=P('M1085 782V590Q1200 470 1315 590V782Z','#2a272c')+S('M1085 782V590Q1200 470 1315 590V782','#8a7553',16)+P('M1120 782V760H1280V782Z','#4a4240',N)+C(1440,680,104,"#cbb994")+C(1440,680,104,"#cbb994",N)+C(1428,668,78,lt("#cbb994",.2),N)+S('M1400 640q30-30 70-12M1390 710q44 34 94 8','#9a8560',6)
 mid+=tree(590,"cypress",470,"#4e7048","#654837",FOOT,4)+tree(2000,"olive",420,olive,"#694b35",FOOT,5)+tree(2230,"cypress",480,"#4e7048","#654837",FOOT,6)+light(1120,150,1010,450,200,850,"#fff0bb",.16)
 near=floor("#71845f","grass",7)+P('M1080 780H1320L1480 1080H920Z','#b9a67c',N)+flowers(340,760,24,820,1030,(lily,"#d8ae62"),4)+flowers(1660,2070,22,820,1030,(lily,"#d8ae62"),5)+bush(480,210,"#637b4e",FRONT,7)+bush(1940,210,"#637b4e",FRONT,8)+rocks(780,190,cliff,FRONT,6)+rocks(1700,190,cliff,FRONT,7)
 return far,mid,near
def upperroom():
 wallc,beam,night,tablec,red="#72594a","#44362e","#172638","#815333","#8f3c35"
 far=wall(wallc,"plaster",8,782,dado="#493a33")+''.join(window(x,180,250,270,night,"#9d815f",(2,2),True,None,True) for x in (250,2150))+R(0,0,2400,120,beam)+''.join(S(f'M{x} 0L{x+170} 230M{x+280} 0L{x+105} 230',beam,20) for x in range(-80,2400,430))+door(1200,"#694633",180,280,FOOT,False,False,"#9d805d")+shade()
 mid=''.join(hang(x,120,"oil","#d9a34a") for x in (480,900,1500,1920))+table(1200,1040,115,tablec,"#e5c985",FOOT,things=''.join(E(-410+i*95,-15,20,8,"#e9d08c")+C(-410+i*95,-29,4,"#a55532") for i in range(9)))+''.join(P(f'M{x} 780l90-58l90 58z',red) for x in (430,660,1740,1970))+jars(280,4,"#b56b3d",2,FOOT)+jars(2060,4,"#b56b3d",3,FOOT)+light(180,80,640,350,220,850,"#e8cf8a",.1)
 near=floor("#60483b","boards",8)+bench(410,260,beam,FRONT,True)+bench(1990,260,beam,FRONT,True)+crates(610,2,"#9a6d43",FRONT,2)+crates(1790,2,"#9a6d43",FRONT,3)
 return far,mid,near
def capernaum():
 sky,plaster,reeds,lightc,wood="#b8d7df","#b7a17b","#826849","#fff0b5","#704b34"
 far=R(0,0,2400,790,sky,N)+clouds(90,"#fff7e2",3,3)+shade()
 hole='M0 0H2400V782H0Z M900 0L870 96L960 150L1080 128L1190 168L1330 140L1450 160L1540 92L1500 0Z'
 mid=P(hole,plaster,'fill-rule="evenodd"')+P('M0 0H620V782H0Z',lt(plaster,.1),N)+P('M1780 0H2400V782H1780Z',dk(plaster,.14),N)+R(0,600,2400,182,dk(plaster,.2),N)+S('M0 600H2400',dk(plaster,.4),5)
 mid+=''.join(R(x,0,34,150,wood)+R(x-12,150,58,16,dk(wood,.2)) for x in (80,330,580,1790,2040,2290))+R(0,96,880,30,wood)+R(1540,96,860,30,wood)+''.join(S(f'M{x} {y}l{dx} {dy}',reeds,9) for x,y,dx,dy in ((890,100,-34,66),(950,146,-20,74),(1070,130,14,60),(1200,166,-16,70),(1330,142,24,64),(1450,158,10,76),(1530,100,36,60)))+S('M1010 0V330M1390 0V330','#8a6b45',7)
 mid+=door(420,"#5b3d2b",210,340,FOOT,True,True,"#8f7a56")+heads(340,500,560,7,"#5b4a44",22,52)+window(2080,300,170,150,"#a9d4ea",wood,(2,2),False,None,True)+shelf(1660,FOOT,190,250,3,"jars",wood,3)+light(960,470,820,780,60,850,lightc,.3)+P('M640 600h60l-16 20h-30z',dk(plaster,.35),N)+sconce(690,420)
 near=floor("#8b7961","dirt",9)+''.join(S(f'M{x} {y}l{dx} 10',reeds,8) for x,y,dx in ((930,860,60),(1100,905,-46),(1330,875,54),(1500,930,-60),(1010,960,40)))+bench(330,230,wood,FRONT)+jars(2080,4,"#b1683b",3)
 return far,mid,near
def throneroom():
 night,cloud,fire,pale,river="#142239","#45566c","#e86b2f","#fff1b8","#e2592c"
 far=R(0,0,2400,782,night,N)+C(1200,430,620,"#3b3f63",N+' opacity=".6"')+C(1200,430,430,"#7a5a5c",N+' opacity=".5"')+clouds(230,"#56657a",6,7,1.3)+clouds(420,"#6b7488",9,6,1.2)+shade()
 mid=light(1020,360,760,900,0,850,pale,.2)+clouds(640,"#8d90a0",12,8,1.5)+steps(1200,900,5,"#e8cf8a",FOOT)+throne(1200,690)+heads(60,700,700,3,"#c9b98c",17,44,3)+heads(1700,2340,700,4,"#c9b98c",17,44,3)
 near=floor("#8f94a6","marble",9,"#6f7690")+P('M1090 776Q1010 850 1130 910T980 1080H1470Q1330 960 1390 900T1310 776Z',river)+P('M1150 776Q1090 850 1200 915T1110 1080H1340Q1250 980 1310 900T1250 776Z',"#f6b24a",N)+''.join(S(f'M{x} {y}q30 -16 60 0t60 0','#fff1b8',5) for x,y in ((1150,830),(1190,900),(1130,980),(1200,1040)))
 return far,mid,near
def nicaea():
 plaster,gold,marble,red,night="#837d75","#d5ae55","#d6d0bd","#864238","#514b4d"
 far=wall(plaster,"marble",2,782,dado="#706a65")+P('M735 782V330Q1200-160 1665 330V782Z',gold)+P('M790 782V350Q1200-90 1610 350V782Z',lt(gold,.14),N)+''.join(C(820+i*95,690-(i%2)*22,30,lt(gold,.45),N)+P(f'M{790+i*95} 782q0-70 30-70q30 0 30 70z',('#8a4b42','#4f6b86','#6f7d4c')[i%3],N) for i in range(9) if i not in (3,4,5))+S('M1200 190V430M1120 310H1280','#fff0a7',28)+shade()
 mid=''.join(column(x,540,62,"#e6ddc2",FOOT,"corinthian") for x in (110,310,540,1860,2090,2290))+''.join(hang(x,130,"oil","#dda84c") for x in (650,1750))+benchtiers(440,760,610,"#80786f")+benchtiers(1960,760,610,"#80786f")+chair(1200,"#8b6037",False,730,220,red)+heads(200,710,590,5,night,20,54,2)+heads(1690,2210,590,6,night,20,54,2)+light(1070,250,880,650,30,850,"#ffeeb2",.15)
 near=floor("#bcb6aa","marble",2,"#8e9ca3")+rug(1200,970,270,red,gold,True)+bench(450,270,"#74523a",FRONT,True)+bench(1950,270,"#74523a",FRONT,True)+jars(650,3,"#b16942",4,FRONT)+jars(1750,3,"#b16942",5,FRONT)
 return far,mid,near
def deep():
 dark,blue,lightc,star,foam="#101b30","#27445c","#fff0b8","#f6d879","#84b5bd"
 stars=''.join(C((i*397)%2400,20+(i*173)%430,2+i%3,star,N) for i in range(70))
 far=R(0,0,2400,782,dark,N)+stars+''.join(C(1200,560,r,lightc,N+f' opacity="{o}"') for r,o in ((420,.07),(290,.10),(170,.16)))+P('M900 600A300 300 0 0 1 1500 600Z',lightc,N+' opacity=".75"')+shade()
 mid=water(590,790,"#345e74",4)+P('M1060 596H1340L1560 790H840Z',lightc,N+' opacity=".30"')+''.join(S(f'M0 {630+i*44}Q300 {596+i*44} 600 {630+i*44}T1200 {630+i*44}T1800 {630+i*44}T2400 {630+i*44}',foam,5,'opacity=".7"') for i in range(4))
 near=floor("#315b70","water",5)+P('M840 776H1560L1800 1080H600Z',lightc,N+' opacity=".16"')+''.join(S(f'M0 {830+i*60}Q300 {800+i*60} 600 {830+i*60}T1200 {830+i*60}T1800 {830+i*60}T2400 {830+i*60}',foam,6,'opacity=".6"') for i in range(4))
 return far,mid,near
def studyroom():
 wallc,wood,night,amber,red="#5c4437","#714931","#17263b","#e5af4b","#8b3c35"
 far=wall(wallc,"panel",3,782,dado="#3f302d")+shelf(80,755,550,570,7,"books",wood,2)+shelf(1810,755,500,570,7,"books",wood,3)+window(1200,160,300,310,night,"#9c7b55",(2,2),True,None,True)+picture(850,300,190,130,"map",amber,2)+picture(1550,300,190,130,"map",amber,3)+shade()
 mid=desk(1200,730,120,wood,FOOT,things=P('M-190-14l115-55l115 55l-115 22z','#dcc58e')+P('M35-14l90-45l90 45l-90 18z','#dcc58e')+C(220,-35,16,amber)+S('M220-50l42-70','#e1dbc5',5))+chair(1200,"#6f482f",False,FOOT,170,red)+S('M1680 760L1800 430M1730 700H1815M1750 640H1835M1770 580H1855','#966b45',14)+lamp(730,210,amber,FOOT)+plant(430,170,"#55784b","#b06b3e",FOOT,"leafy",2)+jars(1490,3,"#ad653b",3,FOOT)+light(1080,160,1010,450,250,850,"#f5e5b0",.12)
 near=floor("#50372e","boards",3)+rug(1200,940,380,red,amber)+crates(480,3,"#9b7042",FRONT,4)+bench(1980,250,wood,FRONT,True)
 return far,mid,near
def lakehouse():
 sky,hill,waterc,wood,fire="#b8d9df","#71827c","#57929d","#744b32","#e36c31"
 far=clouds(115,"#fff1cd",5,4)+hills(620,150,hill,4,"peaks",8)+water(625,782,waterc,3)+house(220,"judean",370,260,"#b7a078",wood,FOOT,True,2)+house(2140,"judean",380,270,"#b7a078",wood,FOOT,True,3)+shade()
 mid=boatmast(530,760,370,wood)+boatmast(1350,760,350,"#704932")+boat(1930,300,"#80533a",FOOT,None,True)+S('M1730 775H2300M1900 775V645M2120 775V640','#7b6047',12)+''.join(S(f'M{x} 760v-185l{(-70 if i%2 else 70)}-75','#4e6d52',10) for i,x in enumerate((90,160,2250,2320)))+P('M975 765q35-62 70 0q35-68 70 0q35-54 70 0',fire)+C(1045,746,42,"#4c4037",N)+jars(1600,3,"#ad653c",4,FOOT)+crates(760,3,"#a47745",FOOT,3)
 near=floor("#cba66e","sand",4)+fence(220,650,"rail","#76513a",FRONT,75)+fence(1800,2190,"rail","#76513a",FRONT,75)+bush(430,200,"#668452",FRONT,3)+bush(2020,200,"#668452",FRONT,4)+rocks(700,210,"#8d806a",FRONT,5)+rocks(1740,210,"#8d806a",FRONT,6)
 return far,mid,near
def catacomb():
 stone,deepc,plaster,amber,tablec="#65594f","#29282a","#a59073","#e5a94d","#76523b"
 far=R(0,0,2400,790,deepc,N)+''.join(sconce(x,y) for x,y in ((1150,560),(1260,590)))+shade()
 w='M0 0H2400V782H0Z'+''.join(f'M{x-150} 782V420Q{x} 230 {x+150} 420V782Z' for x in (1200,))
 mid=P(w,stone,'fill-rule="evenodd"')+P('M1050 782V420Q1200 230 1350 420V782H1318V436Q1200 280 1082 436V782Z',plaster)
 for x0 in (90,380,670,1470,1760,2050):
  for y in (330,500,650): mid+=block(x0-8,y-8,256,112,lt(stone,.08))+R(x0,y,240,96,deepc)+P(f'M{x0+16} {y+96}q10-34 60-34h80q50 0 66 34z',"#8f8372")
 mid+=P('M300 230q34-44 80 0q-46 44-80 0l-26-22v44z','none','stroke="#d8b570" stroke-width="8"')+S('M1640 190v76m-30-50h60m-56 30q26 44 52 0','#d8b570',8)+S('M2050 190l60 80m0-80l-60 80m30-86v92q0-40 30-46','#d8b570',7)+''.join(hang(x,300,"oil",amber) for x in (620,1780))+light(1120,160,1010,420,330,850,"#e8b45a",.16)
 near=floor("#55463e","flags",7)+rocks(250,220,stone,FRONT,2)+jars(2130,4,"#aa633b",3)+table(1900,250,80,tablec,"#d9cdb2",FRONT,things=E(0,-14,34,12,"#c58a4a")+P('M-84-10v-30h24v30z',"#b9814a"))
 return far,mid,near
SETS={n:globals()[n]() for n in ('caesarea','arena','templecourt','sinai','sanhedrin','golgotha','gardentomb','upperroom','capernaum','throneroom','nicaea','deep','studyroom','lakehouse','catacomb')}

def prop(b,h,v='-110 -240 220 240'): return (v,G(b),'0 0')
PROPS={
 'stonepile':prop(rocks(0,210,'#79756b',0,2),40),'lightfigure':prop(C(0,-196,66,'#fff3c0',N+' opacity=".35"')+''.join(S(f'M0-196m{86*dx:.0f} {86*dy:.0f}l{24*dx:.0f} {24*dy:.0f}','#f0c96e',6) for dx,dy in((0,-1),(.7,-.7),(-.7,-.7),(1,-.1),(-1,-.1)))+P('M-24-168L-92-128l12 20 62-28zM24-168L92-128l-12 20-62-28z','#fff3c0')+P('M-28-168Q0-182 28-168L50-26H-50Z','#fffbe6')+P('M-28-168Q-14-176-2-177L-8-26H-50Z','#f6df9a',N)+C(0,-196,27,'#fffbe6')+C(-58,-26,28,'#eef3fb')+C(58,-26,28,'#eef3fb')+C(-20,-32,34,'#eef3fb')+C(24,-34,32,'#eef3fb')+P('M-92 0q-8-30 24-30h136q32 0 24 30z','#eef3fb',N),250),
 'ladder':prop(S('M-72 0l48-225M72 0L24-225M-38-178h76M-51-126h102M-61-74h122M-70-23h140','#8a6345',15),200),}
BOXES={'stonepile':40,'lightfigure':250,'ladder':200,}
