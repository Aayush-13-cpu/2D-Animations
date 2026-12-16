"""Zen locations composed from the shared lit cut-out kit."""
from kit import *
from kit import far as air

def ghat(x,y=FOOT,c="#c88f58"):
 o=shadow(x,y,400)
 for i in range(7):
  w=760-i*80; yy=y-i*38;o+=P(f"M{x-w/2:.0f} {yy:.0f}H{x+w/2:.0f}L{x+w/2-48:.0f} {yy-38:.0f}H{x-w/2+48:.0f}Z",c if i%2 else lt(c,.1))+S(f"M{x-w/2+48:.0f} {yy-35:.0f}H{x+w/2-48:.0f}",dk(c,.3),3)
 return G(o)
def temple(x,y=FOOT,c="#d8a15a",roof="#a9513e"):
 return G(shadow(x,y,145)+block(x-115,y-255,230,255,c)+door(x,"#604235",72,150,y)+window(x-63,y-205,42,70,"#f6d783",roof)+window(x+63,y-205,42,70,"#f6d783",roof)+P(f"M{x-145} {y-250}L{x} {y-455}L{x+145} {y-250}Z",roof)+P(f"M{x} {y-455}L{x+35} {y-365}H{x-35}Z",lt(roof,.25))+C(x,y-470,13,"#e5c267"))
def charpoy(x,y=FRONT,c="#7b5134"):
 return G(shadow(x,y,135)+"".join(R(x+d,y-95,12,95,dk(c,.2)) for d in(-120,108))+R(x-125,y-98,250,16,c)+R(x-125,y-45,250,14,c)+"".join(S(f"M{x-110+i*20} {y-92}V{y-48}","#d8bd82",3) for i in range(12))+"".join(S(f"M{x-112} {y-88+i*9}H{x+112}","#d8bd82",2) for i in range(5)))
def berth(x,y,flip=False,c="#936244"):
 o=shadow(x,y,190)+R(x-180,y-300,14,300,dk(c,.25))+R(x+166,y-300,14,300,dk(c,.25))
 for yy in(y-250,y-95):o+=block(x-170,yy,340,32,c)+R(x-150,yy-72,280,68,"#d6c79f")+R(x+(-50 if flip else 50),yy-68,70,28,"#f2ead5",'rx="8"')
 return G(o)
def haystack(x,y=FRONT,w=200,c="#d9b65c"):
 return G(shadow(x,y,w*.55)+P(f"M{x-w/2} {y}Q{x-w*.42} {y-w*.6} {x} {y-w*.72}Q{x+w*.42} {y-w*.6} {x+w/2} {y}Z",c)+P(f"M{x+w*.1} {y-w*.7}Q{x+w*.42} {y-w*.6} {x+w/2} {y}H{x+w*.2}Q{x+w*.28} {y-w*.4} {x+w*.1} {y-w*.7}Z",dk(c,.16),N)+"".join(S(f"M{x-w*.3+i*w*.12:.0f} {y-8-(i*37)%50}l10-26M{x-w*.22+i*w*.12:.0f} {y-50-(i*23)%36}l8-18",dk(c,.28),3) for i in range(5)))
def pupils(xs,y,seed=1):  # children at their desks, facing the teacher (and us)
 o=""
 for i,x in enumerate(xs):
  k=(i*7+seed*3)%5; skin=("#b98056","#a56c45","#c99468","#93603c","#b47a50")[k]; shirt=("#e9e2d2","#8fb3c4","#e6c98a","#c9808a","#a9c9a0")[(k+i)%5]
  o+=P(f"M{x-34} {y}Q{x-34} {y-46} {x} {y-48}Q{x+34} {y-46} {x+34} {y}Z",shirt)+C(x-27,y-74,6,skin)+C(x+27,y-74,6,skin)+C(x,y-76,27,skin)+P(f"M{x-28} {y-78}Q{x-28} {y-108} {x} {y-108}Q{x+28} {y-108} {x+28} {y-78}Q{x+10} {y-94} {x-6} {y-90}Q{x-20} {y-92} {x-28} {y-78}Z","#2a2220")+C(x-9,y-74,3,"#2b2118",N)+C(x+9,y-74,3,"#2b2118",N)+S(f"M{x-6} {y-62}q6 {(k%3-1)*4} 12 0","#6b3d2a",2.5)
 return G(o)
def rangoli(x,y,rx,cols=("#e8662c","#f0a02c","#d94a6a","#f6efdc")):  # a wheel of petals laid on the floor
 from math import cos,sin,pi
 o=E(x,y,rx,rx*.26,"none",f'stroke="{cols[0]}" stroke-width="9"')+E(x,y,rx*.82,rx*.21,"none",f'stroke="{cols[3]}" stroke-width="4"')
 for n,r,c,w in((20,.9,cols[1],.07),(14,.6,cols[2],.08),(8,.32,cols[0],.09)): o+="".join(E(x+rx*r*cos(2*pi*i/n),y+rx*.26*r*sin(2*pi*i/n),rx*w,rx*w*.5,c,N) for i in range(n))
 return o+E(x,y,rx*.12,rx*.05,cols[1],N)
def jet(x,y=FOOT):
 return G(shadow(x,y,500,.3)+P(f"M{x-500} {y-105}Q{x-340} {y-180} {x+210} {y-165}L{x+510} {y-95}L{x+300} {y-52}H{x-390}Z","#e8e7dc")+P(f"M{x+120} {y-165}L{x+260} {y-330}L{x+340} {y-320}L{x+285} {y-150}Z","#c4d0cd")+P(f"M{x-40} {y-54}L{x+110} {y+48}L{x-5} {y+35}L{x-180} {y-55}Z","#bdc9c6")+"".join(E(x-280+i*75,y-125,20,12,"#658892") for i in range(7))+R(x-470,y-92,920,24,dk("#e8e7dc",.18)))

def village():
 sky,mud,tile,leaf="#b9d6dc","#c78355","#8f4938","#4e8057"
 far=clouds(150,"#f7ead0",2,4,.8)+hills(685,90,air("#708f72",sky),3,"soft",20)+temple(2130,740,"#d1a36d",tile)
 mid=tree(1160,"banyan",570,leaf,"#674635",FOOT,3)+house(360,"mud",380,255,mud,tile,FOOT,4)+house(1820,"mud",420,280,"#d59b61",tile,FOOT,8)+well(770,FOOT,"#a89a86",tile)+stall(2180,240,"#c95a45","cloth",FOOT,5)+jars(80,4,mud,2,FOOT)
 near=floor("#d9ad75","dirt",3)+charpoy(440)+jars(700,4,mud,5)+fence(1020,1360,"rail","#8b633e")+haystack(1640)+bush(2070,200,leaf,FRONT,4,"#f4c542")+flowers(1400,1560,16,810,900,seed=7)
 return far,mid,near
def river():
 sky,sandc,waterc,sail,stone="#b9d8df","#d2ab74","#4f93a0","#e0b65c","#9a8c78"
 far=clouds(120,"#fff3da",6,5)+hills(640,120,air("#6f9488",sky,.35),5,"soft",20)+water(650,790,waterc,4)+G(temple(2080,690)+temple(1850,680))+"".join(tree(x,"palm",230,"#5f8f5a",y=672,seed=x) for x in (1640,1720,2260,2330))
 mid=boat(1180,260,"#7a4f30",735,sail)+boat(1560,170,"#80533a",712)+P("M0 782V742Q420 700 820 752T1500 768T2400 744V782Z",sandc,N)+tree(330,"banyan",520,"#5c8a50","#6b4a34",FOOT,3)+ghat(1990,FOOT,"#c88f58")
 near=floor(sandc,"dirt",5)+P("M0 850Q600 800 1200 846T2400 836V930Q1800 900 1200 936T0 930Z",lt(sandc,.14),N)+S("M0 872Q600 824 1200 868T2400 858M0 908Q600 876 1200 914T2400 900",dk(sandc,.2),6)+bush(150,190,"#6f9455",FRONT,2)+jars(2150,3,"#b5683c",4)+rocks(620,150,stone,FRONT,6)
 return far,mid,near

def schoolroom():
 plaster,chalk,teak,blue,ochre="#d8bb82","#294b46","#795038","#9ccfcd","#c99a55"
 far=wall(plaster,"plaster",8,dado="#b08a61")+window(270,120,220,260,blue,teak,(2,3))+picture(1810,205,240,180,"india",ochre,2)+picture(2120,200,150,190,"portrait",ochre,3)+light(170,190,350,430,120,850,"#fff0bf",.12)
 mid=R(710,155,900,420,teak)+R(740,180,840,360,chalk)+picture(1160,335,400,190,"india",ochre,9)+shelf(2040,FOOT,220,420,5,"books",teak,4)+hang(1440,105,"fan")+hang(960,105,"fan")
 near=floor("#a96949","boards",4)+"".join(desk(x,270,98,teak,FRONT-30) for x in range(325,2220,330))+pupils(range(215,2260,165),FRONT-84)+"".join(desk(x,270,98,teak,FRONT) for x in range(260,2220,330))
 return far,mid,near
def nightgarden():
 navy,green,flower,gold,stone="#233750","#356b58","#e7a078","#e7be64","#6a655d"
 far=R(-10,-10,W+20,790,navy,N)+hills(690,80,air("#274c52",navy),9,"soft",16)+P("M0 650H2400V790H0Z",stone)+arch(1200,580,430,"#8d8878",FOOT,navy)
 mid=tree(1190,"blossom",690,green,"#5e4539",FOOT,19)+post(250,300,"lamp",gold,FOOT)+post(2180,300,"lamp",gold,FOOT,True)+bench(560,270,"#76523c",FOOT,True)+bench(1840,270,"#76523c",FOOT,True)+bush(390,240,green,FOOT,8,flower)+bush(2010,240,green,FOOT,9,flower)
 near=floor("#395c56","grass",8)+P("M1080 776H1330L1560 1080H840Z","#8f8a78",N)+"".join(E(x,y,w,12,"#a8a28e",N) for x,y,w in((1200,800,90),(1180,846,120),(1230,900,150),(1190,966,180),(1220,1040,220)))+flowers(80,2320,44,790,940,(flower,gold,"#f6dfba"),12)
 return far,mid,near
def railcar():  # a wooden third-class carriage: the country runs past the windows
 wood,teak,seat,brass,sky="#b9793f","#6f4426","#8f4f3a","#d6b36d","#bfe3e6"
 wins=[(150+i*440,170,330,300) for i in range(5)]
 land=lambda ox: R(ox,160,2400,330,sky,N)+G(hills(370,90,"#9fc3b4",31,"soft",0)+hills(430,60,"#86ab6e",32,"dunes",0),f'transform="translate({ox} 0)"')+R(ox,455,2400,60,"#cfa868",N)+"".join(at(ox+x,470,tree(0,"palm" if i%3==0 else "round",150+30*(i%3),("#5f8f5a","#6fa05e")[i%2],y=0,seed=i),1) for i,x in enumerate(range(120,2400,330)))+"".join(at(ox+x,468,house(0,"mud",130,70,"#d9a066","#a9513e",0,False,i),1) for i,x in enumerate((470,1330,2060)))
 poles=lambda ox: "".join(R(ox+x,120,14,400,"#5d4534",N)+R(ox+x-34,190,82,10,"#5d4534",N) for x in (300,1100,1900))+S(f"M{ox} 196Q{ox+300} 240 {ox+700} 196T{ox+1500} 196T{ox+2400} 196","#5d4534",3)
 clip='<clipPath id="railwin">'+"".join(R(x,y,w,h,"#fff",'rx="16"') for x,y,w,h in wins)+"</clipPath>"
 far=wall(wood,"panel",12,dado=teak)+clip+'<g clip-path="url(#railwin)"><g class="scroll" data-w="2400" data-v="5">'+land(0)+land(2400)+'</g><g class="scroll" data-w="2400" data-v="22">'+poles(0)+poles(2400)+"</g></g>"+"".join(G(R(x,y,w,h,"none",f'rx="16" stroke="{teak}" stroke-width="16"')+R(x+4,y+h*.5,w-8,8,teak)+S(f"M{x+30} {y+h*.45:.0f}L{x+90} {y+24}","#ffffff",6,'opacity="0.6"')+R(x-22,y+h+4,w+44,16,lt(wood,.2))) for x,y,w,h in wins)
 def bay(x,flip): # facing benches, slatted, a luggage rack over them
  return G(R(x-190,470,24,310,teak)+R(x-200,470,44,14,lt(teak,.2))+P(f"M{x-166} 560H{x-60}Q{x-40} 560 {x-40} 590V690H{x-166}Z",seat)+S(f"M{x-160} 596H{x-46}M{x-160} 632H{x-46}",dk(seat,.25),3)+block(x-170,690,180,26,seat)+R(x-150,716,14,63,teak)+R(x-14,716,14,63,teak))
 mid="".join(bay(x,False) for x in(130,1010,1890))+"".join(f'<g transform="translate({2*x} 0) scale(-1 1)">{bay(x,True)}</g>' for x in(570,1450,2330))+S("M0 128H2400",brass,8)+"".join(S(f"M{x} 128v44","#8a6a3c",5) for x in range(60,2400,220))+"".join(at(x,122,R(-56,-58,112,58,c,'rx="8"')+S("M-20-58v-12h40v12",dk(c,.3),5)+R(-40,-58,10,58,dk(c,.25),N)+R(30,-58,10,58,dk(c,.25),N)) for x,c in((300,"#8a5a34"),(820,"#4f6f86"),(1240,"#a5483a"),(1700,"#8a5a34"),(2140,"#5f7a52")))+hang(760,60,"fan")+hang(1640,60,"fan")+hang(1200,60,"lantern",brass)
 near=floor("#8a5a3c","boards",9)+S("M0 800H2400",dk("#8a5a3c",.3),6)
 return far,mid,near
def indhome():  # one mud-walled room at night: a lamp in its niche, the moon in the window
 mud,ochre,red,blue="#c58a5c","#d9a866","#a5483a","#6d86b8"
 far=wall(mud,"plaster",17,dado="#a96f48")+window(560,170,230,250,"#33406e","#6f4426",(2,2),bars=True)+C(600,240,26,"#f6efd0",N)+light(560,300,900,520,200,850,"#bcd0f0",.1)+G(P("M1500 480V330Q1570 250 1640 330V480Z",dk(mud,.3))+P("M1545 470Q1570 490 1600 468L1590 482H1556Z","#c98a4a"))+C(1570,430,120,"#ffd98a",N+' opacity=".22"')+P("M1570 462Q1556 440 1570 414Q1586 440 1570 462Z","#ffc24a")
 mid=G(S("M900 210H1360","#6f4426",8)+P("M930 210H1060L1050 420H940Z",red)+P("M1080 210H1190L1200 380H1076Z",ochre)+P("M1220 210H1330L1322 440H1226Z",blue)+S("M960 260v130M1010 260v130M1120 250v100M1270 260v150",dk(red,.2),3))+shelf(2060,FOOT,260,400,4,"books","#7a5232",3)+door(250,"#7a4a2c",170,330,FOOT,True,False,"#d9b98a")+picture(1800,260,150,190,"portrait","#a5722e",5)
 near=floor("#b98055","sand",6)+jars(1880,4,"#b5683c",5)+jars(420,3,"#a5603a",8)+E(1180,930,420,54,"#a9503e",N)+E(1180,930,380,45,"#c9744e",N)+S("M820 930q60-18 120 0t120 0 120 0 120 0 120 0 120 0","#e6c98a",5)
 return far,mid,near
def jailcell():  # a cell: block wall, one high window, a bunk on chains, a drain of light
 grey,blue,steel="#9aa39f","#7f8d92","#5b666c"
 blocks="".join(S(f"M0 {y}H2400",dk(grey,.16),3)+"".join(S(f"M{x} {y}v86",dk(grey,.16),3) for x in range(60+90*(i%2),2400,180)) for i,y in enumerate(range(0,780,86)))
 far=R(0,0,2400,790,grey,N)+blocks+R(0,560,2400,230,blue,N)+S("M0 560H2400",dk(blue,.3),6)+light(1500,210,1130,560,250,850,"#fff3c9",.22)+window(1500,150,230,190,"#bfe0e6",steel,(1,1),sill=True,bars=True)
 tally="".join(S(f"M{x+i*14} 420v44",dk(grey,.4),5) for x in(640,730,820) for i in range(4))+"".join(S(f"M{x-8} 458l66-32",dk(grey,.4),5) for x in(640,730))
 mid=tally+G(S("M1780 330L1700 610M2150 330L2230 610",steel,7)+block(1690,610,560,30,steel)+R(1700,572,540,40,"#d9d3c2",'rx="8"')+R(2120,548,110,34,"#f2ede0",'rx="12"')+P("M1700 596H2000V640Q1850 660 1700 640Z","#a5673a"))+G(R(260,640,120,139,"#e3e6e2",'rx="10"')+E(320,640,62,16,"#f6f8f6")+R(290,560,70,70,"#d5dad6",'rx="6"'))+hang(1150,70,"bulb","#ffe39a")
 near=floor("#8f9692","flags",6)+P("M960 800L1500 800L1740 1080H780Z","#fff3c9",N+' opacity=".14"')
 return far,mid,near
def lecturehall():
 blue,red,gold,wood,cream="#32465f","#813849","#d0a15a","#694638","#e8d8b7"
 far=wall(blue,"panel",14,dado="#27394f")+"".join(banner(x,40,110,290,red,C(x,180,22,gold,N)) for x in(350,2050))+hang(1200,115,"chandelier",gold)
 mid=curtain(0,470,red,780,6)+curtain(1930,2400,red,780,6)+R(560,610,1280,180,wood)+R(680,570,1040,50,gold)+table(1200,370,110,wood,red,FOOT)+sign(1200,540,"LECTURE",260,52,red,cream,False,28)+post(720,250,"lamp",gold,FOOT)+post(1680,250,"lamp",gold,FOOT,True)
 near=floor("#564052","boards",10)+heads(0,560,850,2,"#343548",30,48,3)+heads(1840,2400,850,6,"#343548",30,48,3)
 return far,mid,near
def bombayflat():
 cream,teak,sea,red,green="#e5cda8","#6f4d3c","#609aa5","#9e4b43","#527258"
 far=wall(cream,"paper",11,dado="#9e7659")+window(1810,115,460,410,sea,teak,(3,3),curtain=red)+light(1580,300,1670,630,100,850,"#fff1c4",.12)+picture(1260,220,210,160,"landscape","#a2723d",6)
 mid=shelf(80,FOOT,430,630,8,"books",teak,3)+shelf(540,FOOT,390,630,8,"books",teak,4)+shelf(2070,FOOT,230,510,6,"books",teak,8)+plant(1510,200,green,"#b76d42",FOOT,"leafy",3)+hang(1160,95,"fan")
 near=floor("#ad6e52","boards",12)+rug(1250,955,350,red,"#d6ae5e")+table(420,250,100,teak,None,FRONT)+lamp(2050,210,"#d4a34b",FRONT)
 return far,mid,near
def ashram():
 sky,ivory,jade,waterc,brass="#bdd9df","#f3eedc","#56846d","#4d9193","#c99d54"
 far=clouds(120,"#fff8df",15,3,.8)+hills(685,90,air(jade,sky),7,"soft",16)+water(700,FOOT,waterc,8)+light(400,200,650,700,0,850,"#fff7d2",.14)
 mid=P("M140 720V250Q1200 5 2260 250V720Z",ivory)+P("M140 250Q1200 10 2260 250L2200 285Q1200 85 200 285Z",lt(ivory,.2))+"".join(column(x,520,52,"#d8cfb7",FOOT,"lotus") for x in(250,580,920,1480,1820,2150))+tree(95,"palm",360,jade,"#6a4d37",FOOT,2)+tree(2300,"palm",360,jade,"#6a4d37",FOOT,3)+table(1200,300,120,"#89583d",ivory,FOOT)+chair(1200,"#76513f",False,FOOT,150,"#e8dfc4")
 near=floor("#d4d0bf","marble",14,"#b5c0b8")+rangoli(1200,945,330)+heads(180,500,820,5,"#8d4f3d",20,54,1)+heads(1900,2220,820,6,"#8d4f3d",20,54,1)+bush(400,180,jade,FRONT,2)+bush(2000,180,jade,FRONT,3)
 return far,mid,near
def ranch():
 sky,gold,rust,sage,barn="#b9d9df","#cfa462","#a85d43","#617950","#743f35"
 far=clouds(120,"#fff3da",2,4)+hills(600,190,air("#a67c58",sky,.4),12,"mesa",0)+hills(690,110,air(gold,sky,.15),13,"dunes",14)
 mid=house(1740,"barn",440,330,"#b5543c",barn,FOOT,5)+house(1290,"cabin",330,220,"#d9b87a",barn,FOOT,7)+post(410,390,"power","#6c5a48",FOOT)+post(40,390,"power","#6c5a48",FOOT)+wires(40,410,410,3,"#6c5a48",28)+vehicle(860,"pickup",rust,FOOT+4,.9)+fence(1980,2400,"rail","#795642",FOOT,110)+fence(0,640,"rail","#795642",FOOT,110)+tree(250,"juniper",320,sage,"#68513b",FOOT,6)+tree(2220,"juniper",320,sage,"#68513b",FOOT,7)+G(S("M2080 779L2110 470M2160 779L2130 470M2090 680H2150M2098 590H2142","#6c5a48",8)+"".join(f'<g transform="rotate({a} 2120 450)">'+P("M2112 450L2106 372H2134L2128 450Z","#d8d2c2")+"</g>" for a in range(0,360,45))+C(2120,450,10,"#6c5a48"))
 near=floor("#bd8957","dirt",16)+P("M560 776H820L1500 1080H300Z",lt("#bd8957",.16),N)+S("M640 790L520 1080M760 790L1180 1080",dk("#bd8957",.2),7)+bush(420,170,sage,FRONT,2)+bush(2050,210,sage,FRONT,3)+crates(180,3,"#a97849",FRONT,2)+rocks(1860,150,"#a07a5c",FRONT,3)
 return far,mid,near

def commune():
 sky,hill,lake,roof,wallc="#bdd8da","#b48c60","#55959b","#a35643","#d4bd87"
 far=clouds(130,"#f6e8c8",5,4,.9)+hills(600,180,air(hill,sky,.35),17,"mesa",0)+hills(680,90,air(hill,sky,.1),11,"dunes",16)+water(690,FOOT,lake,4)
 hall=block(860,520,760,259,wallc)+"".join(R(x,560,76,170,"#3d4a50")+R(x+6,566,64,158,"#f3d58c",N)+R(x+34,566,8,158,"#3d4a50",N) for x in (890,990,1330,1430,1530) if x<1560)+door(1200,"#7a4a2c",150,215,FOOT,False,False,"#f0d9a5")+P("M800 530L920 400H1560L1680 530Z",roof)+P("M920 400H1560L1580 422H900Z",lt(roof,.2),N)+"".join(S(f"M{x} 404L{x+(x-1240)*.16:.0f} 526",dk(roof,.2),4) for x in range(960,1540,60))+C(1240,456,34,"#f0d9a5")+P("M1240 474q-24-12 0-38q24 26 0 38z","#c66a43",N)
 mid=G(shadow(1240,FOOT,440)+hall)+"".join(tent(90+i*170,150,150,("#e2c183","#d99a5a")[i%2],FOOT) for i in range(4))+"".join(tent(1990+i*140,130,130,"#d5c394",FOOT) for i in range(3))+vehicle(1800,"bus","#c66a43",FOOT+4,.8)+flag(760,360,(roof,"#f0d9a5",lake),FOOT)+sign(690,690,"WELCOME",190,50,"#6f6049","#f4ead4")
 near=floor("#c18b5e","dirt",18)+P("M1090 776H1390L1640 1080H800Z",lt("#c18b5e",.16),N)+bush(150,200,"#65805a",FRONT,2,"#f4c542")+bush(2200,200,"#65805a",FRONT,3,"#e8785a")+crates(1900,3,"#b18454",FRONT,4)+flowers(330,760,16,815,870,("#f4c542","#e8785a","#fff4dc"),3)
 return far,mid,near

def smalltown():
 sky,green,brick,cream,red="#bad8d0","#77936d","#b66649","#dec98d","#a7443d"
 far=hills(670,95,air(green,sky),19,"soft",18)
 mid=house(350,"western",500,290,brick,"#71483c",FOOT,4)+sign(350,535,"GENERAL",310,58,"#6f4937","#f4e4b8",False)+house(1050,"western",340,280,cream,red,FOOT,7)+house(1510,"suburb",300,360,"#f2ead7","#5d6570",FOOT,3)+house(2040,"western",330,240,"#cf8358","#754a3b",FOOT,9)+vehicle(700,"pickup",red,FOOT,.75)+post(1830,320,"lamp","#4b4d48",FOOT)+flag(1450,390,(red,"#f4ead4","#456f92"),FOOT)
 near=floor("#8b8b7d","road",20,"#4f5357")+post(920,210,"lamp","#4a4d4c",FRONT)+sign(2130,690,"POST",150,48,red,"#f4ead4")+fence(120,530,"picket","#eadfc8")+bush(120,180,green,FRONT,1)+bush(2300,180,green,FRONT,2)
 return far,mid,near
def diner():
 mint,coral,cream,steel,red="#aed7cf","#cb6c58","#f2dfad","#617578","#b64f46"
 far=wall(mint,"plaster",21,dado="#789da0")+window(350,110,620,370,"#9bc9cf",steel,(3,2))+light(100,400,260,650,100,850,"#fff2c3",.1)+sign(1960,175,"DINER",350,85,coral,cream,False,48)
 mid="".join(sofa(x,310,coral,FOOT,125,2) for x in(350,1970))+"".join(table(x,150,84,"#795043",None,FOOT) for x in(530,1790))+"".join(hang(x,135,"pendant","#e1a34f") for x in(240,700,1450,2140))
 near=floor("#eee5c9","tiles",21,"#9bb9b5")+R(200,790,590,25,steel)+"".join(chair(x,"#7e5142",False,FRONT,120,coral) for x in(1500,1680))
 return far,mid,near
def courtroom():
 wallc,wood,flagc,cream,blue="#79634f","#714837","#a84943","#d6c59d","#456b89"
 far=wall(wallc,"panel",22,dado="#5d473d")+C(1200,190,92,"#c79a48")+C(1200,190,74,"#e2bd6a")+P("M1200 140l14 34 38 2-30 24 10 38-32-21-32 21 10-38-30-24 38-2z","#a5722e")+"".join(column(x,640,52,cream,FOOT,"ionic") for x in(130,520,1880,2270))
 def panels(x,y,w,h,n,c): return block(x,y,w,h,c)+"".join(R(x+14+i*(w-20)/n,y+26,(w-20)/n-12,h-44,dk(c,.12))+R(x+20+i*(w-20)/n,y+32,(w-20)/n-24,6,lt(c,.25),N) for i in range(n))
 mid=shadow(1200,FOOT,560)+chair(1200,"#4a2f24",False,470,190,flagc)+panels(900,430,600,349,4,"#8d5a3e")+block(870,410,660,26,"#a36c4a")+panels(700,600,220,179,2,wood)+panels(1480,600,220,179,2,wood)+G(R(1330,382,16,28,"#4a2f24")+E(1338,380,34,10,"#e2bd6a"))+flag(760,400,(flagc,cream,blue),FOOT)+flag(1640,400,(blue,cream,flagc),FOOT)+panels(1990,620,400,159,4,wood)+heads(2010,2380,600,5,"#4a3a37",24,56,2)
 near=floor("#8c6248","boards",22)+panels(0,FRONT-96,480,104,4,wood)
 return far,mid,near

def runway():
 night,terminal,glow,concrete,white="#263650","#4c6370","#f2cb70","#344452","#e8e8dc"
 far=R(-10,-10,W+20,790,night,N)+R(80,420,1500,250,terminal)+"".join(R(120+i*48,470,26,32,glow,N) for i in range(29))+R(1950,240,130,450,"#526a79")+R(1970,285,90,70,"#9ad0cd")
 mid=G(S("M1840 779V560","#8a949c",8)+P("M1840 560L1960 580V606L1840 616Z","#e8662c")+P("M1880 567V610M1920 573V609","none"))+"".join(E(x,782,12,6,glow,N) for x in range(80,2380,105))+vehicle(380,"fueltruck","#c9d2d0",FOOT,.55)+vehicle(2050,"van","#738d91",FOOT,.55)
 near=floor(concrete,"road",23,"#293846")+"".join(crates(250+i*160,2,"#9d754f",FRONT,2+i) for i in range(3))+P("M0 900H2400V990H0Z",dk(concrete,.2),N)+"".join(R(x,938,120,12,"#f2e7c4",N) for x in range(40,2400,240))
 return far,mid,near
def samadhi():
 marble,jade,gold,rose,leaf="#f2f0e5","#9fc8be","#d1a957","#cf5d64","#51805d"
 far=wall(marble,"marble",24,dado="#d4ded9")+window(420,100,440,480,jade,"#777b73",(2,3))+window(1980,100,440,480,jade,"#777b73",(2,3))+light(260,340,420,600,100,850,"#ffffff",.18)+light(1820,340,1750,600,100,850,"#ffffff",.18)
 mid=arch(1200,720,500,"#fbfaf1",FOOT,None,50)+"".join(plant(x,300,leaf,"#b07855",FOOT,"leafy",i) for i,x in enumerate((160,650,1750,2240)))+hang(1200,110,"chandelier",gold)
 near=floor("#d7ddd8","marble",24,"#b6c7c2")+rangoli(1200,945,300,(gold,rose,"#e8a6a0","#ffffff"))+bench(420,250,"#8d7456",FRONT,True)+bench(1980,250,"#8d7456",FRONT,True)
 return far,mid,near

SETS={"indvillage":village(),"indriver":river(),"schoolroom":schoolroom(),"nightgarden":nightgarden(),"railcar":railcar(),"lecturehall":lecturehall(),"bombayflat":bombayflat(),"ashram":ashram(),"ranch":ranch(),"commune":commune(),"smalltown":smalltown(),"diner":diner(),"courtroom":courtroom(),"runway":runway(),"samadhi":samadhi(),"indhome":indhome(),"jailcell":jailcell()}

# Stable animation props.  The two place-critical props remain complete figures.
def prop(body,box,anchor="0 0"): return box,G(body),anchor
# an open-top Rolls: whoever rides it sits in it (engine draws them behind this body), seen from the chest up
ROLLS=(P("M30-74L66-118L72-118L48-74Z","#bfe0ea")+S("M66-118L46-74","#8d9499",5)+P("M-226-36Q-232-74-196-80L-120-84Q-96-70-60-72L34-76L176-70Q214-66 222-40V-26H-226Z","#d8d6cc")
 +P("M-120-84Q-96-70-60-72L34-76L30-62Q-60-54-128-66Z","#8a3a34")+P("M-226-44H222V-26H-226Z",dk("#d8d6cc",.16),N)+S("M-206-58H204","#f5f3ea",4)+S("M-40-70V-32M34-72V-32",dk("#d8d6cc",.35),3)+S("M-26-58h16","#8d9499",5)
 +R(196,-82,20,50,"#c5c9cc")+S("M201-78V-36M206-78V-36M211-78V-36","#7d858a",2)+C(206,-92,5,"#e6c368")+C(186,-62,9,"#ffe9a8")+R(-230,-64,9,14,"#d8342c")+S("M-232-24H226","#aeb4b8",8)
 +wheel(-142,-28,30)+wheel(140,-28,30))
PROPS={
 "rolls":prop(ROLLS,"-236 -128 474 130"),
 "armchair":prop(armchair(0,"#c5d1c8",0,180,170),"-115 -190 230 190"),"books":prop("".join(R((i%3)*6.5-60+(i*37%11-5),-(i+1)*11,120-(i%3)*13,11,("#b55345","#d39b5b","#5d7e72")[i%3]) for i in range(7)),"-70 -95 145 95"),}
BOXES={"rolls":118,"armchair":170,"books":80,}
PROPS.update({
 "jetliner":prop(jet(0,0),"-350 -180 700 235"), "bunkbed":prop(berth(0,0),"-100 -110 205 110"), "umbrella":prop(P("M-68-40Q0-125 68-40Z","#c65b55")+S("M0-42V0Q18 8 18-6","#704d43",4),"-80 -140 160 140"), })
BOXES.update({"jetliner":210,"bunkbed":100,"umbrella":70,})
