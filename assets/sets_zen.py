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
def salad(x,y=FRONT):
 o=shadow(x,y,245)+block(x-250,y-160,500,160,"#b45d4d")+R(x-232,y-246,464,70,"#c5e5dc")+S(f"M{x-220} {y-255}V{y-350}H{x+220}V{y-255}","#718f91",8)+R(x-225,y-360,450,10,"#b9e6df")
 for i,c in enumerate(("#d77755","#77a15d","#e3bf58","#c86d50","#5f8f67")):o+=E(x-165+i*82,y-195,31,12,"#e4dcc2")+E(x-165+i*82,y-198,22,7,c)
 return G(o)
def jet(x,y=FOOT):
 return G(shadow(x,y,500,.3)+P(f"M{x-500} {y-105}Q{x-340} {y-180} {x+210} {y-165}L{x+510} {y-95}L{x+300} {y-52}H{x-390}Z","#e8e7dc")+P(f"M{x+120} {y-165}L{x+260} {y-330}L{x+340} {y-320}L{x+285} {y-150}Z","#c4d0cd")+P(f"M{x-40} {y-54}L{x+110} {y+48}L{x-5} {y+35}L{x-180} {y-55}Z","#bdc9c6")+"".join(E(x-280+i*75,y-125,20,12,"#658892") for i in range(7))+R(x-470,y-92,920,24,dk("#e8e7dc",.18)))

def village():
 sky,mud,tile,leaf="#b9d6dc","#c78355","#8f4938","#4e8057"
 far=clouds(150,"#f7ead0",2,4,.8)+hills(685,90,air("#708f72",sky),3,"soft",20)+temple(2130,740,"#d1a36d",tile)
 mid=tree(1160,"banyan",570,leaf,"#674635",FOOT,3)+house(360,"mud",380,255,mud,tile,FOOT,4)+house(1820,"mud",420,280,"#d59b61",tile,FOOT,8)+well(770,FOOT,"#a89a86",tile)+stall(2180,240,"#c95a45","cloth",FOOT,5)+jars(80,4,mud,2,FOOT)
 near=floor("#d9ad75","dirt",3)+charpoy(440)+jars(700,4,mud,5)+fence(1020,1360,"rail","#8b633e")+vehicle(1620,"tractor","#7d7e54",FRONT,.6)+bush(2070,200,leaf,FRONT,4,"#f4c542")+flowers(1400,1560,16,810,900,seed=7)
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
 mid=R(710,155,900,420,teak)+R(740,180,840,360,chalk)+picture(1160,335,400,190,"india",ochre,9)+shelf(2040,FOOT,220,420,5,"books",teak,4)+hang(1440,105,"fan")+sconce(620,350)+sconce(1740,350)
 near=floor("#a96949","boards",4)+"".join(desk(x,270,98,teak,FRONT-i*30) for i in range(2) for x in range(260+i*65,2220,330))+rug(1200,935,280,"#92513e",ochre)
 return far,mid,near
def nightgarden():
 navy,green,flower,gold,stone="#233750","#356b58","#e7a078","#e7be64","#6a655d"
 far=R(-10,-10,W+20,790,navy,N)+hills(690,80,air("#274c52",navy),9,"soft",16)+P("M0 650H2400V790H0Z",stone)+arch(1200,580,430,"#8d8878",FOOT,navy)
 mid=tree(1190,"blossom",690,green,"#5e4539",FOOT,19)+post(250,300,"lamp",gold,FOOT)+post(2180,300,"lamp",gold,FOOT,True)+bench(560,270,"#76523c",FOOT,True)+bench(1840,270,"#76523c",FOOT,True)+bush(390,240,green,FOOT,8,flower)+bush(2010,240,green,FOOT,9,flower)
 near=floor("#395c56","grass",8)+P("M1080 776H1330L1560 1080H840Z","#8f8a78",N)+"".join(E(x,y,w,12,"#a8a28e",N) for x,y,w in((1200,800,90),(1180,846,120),(1230,900,150),(1190,966,180),(1220,1040,220)))+flowers(80,2320,44,790,940,(flower,gold,"#f6dfba"),12)
 return far,mid,near
def railcar():
 wallc,teak,berthc,view,brass="#9a694e","#6f4939","#9f694b","#87c7c1","#d6b36d"
 far=wall(wallc,"metal",12,dado="#754a40")+light(230,290,430,760,160,850,"#dfeec6",.1)+light(1840,290,1650,760,160,850,"#dfeec6",.1)
 mid=window(330,180,410,310,view,teak,(2,2),bars=True)+window(2060,180,410,310,view,teak,(2,2),bars=True)+berth(850,FOOT,False,berthc)+berth(1540,FOOT,True,berthc)+hang(1200,110,"fan")+hang(1200,265,"lantern",brass)+S("M40 115H2360",brass,9)+"".join(hang(x,155,"oil",brass) for x in(180,2220))
 near=floor("#704b42","boards",9)+crates(220,3,"#9a7148",FRONT,3)+jars(2110,3,"#9c6947",4)+rug(1200,930,300,"#6f3f3d",brass)
 return far,mid,near
def lecturehall():
 blue,red,gold,wood,cream="#32465f","#813849","#d0a15a","#694638","#e8d8b7"
 far=wall(blue,"panel",14,dado="#27394f")+"".join(banner(x,40,110,290,red,C(x,180,22,gold,N)) for x in(350,2050))+hang(1200,115,"chandelier",gold)
 mid=curtain(0,470,red,780,6)+curtain(1930,2400,red,780,6)+R(560,610,1280,180,wood)+R(680,570,1040,50,gold)+table(1200,370,110,wood,red,FOOT)+sign(1200,540,"LECTURE",260,52,red,cream,False,28)+post(720,250,"lamp",gold,FOOT)+post(1680,250,"lamp",gold,FOOT,True)
 near=floor("#564052","boards",10)+heads(0,560,850,2,"#343548",30,48,3)+heads(1840,2400,850,6,"#343548",30,48,3)+rug(1200,970,380,red,gold)
 return far,mid,near
def bombayflat():
 cream,teak,sea,red,green="#e5cda8","#6f4d3c","#609aa5","#9e4b43","#527258"
 far=wall(cream,"paper",11,dado="#9e7659")+window(1810,115,460,410,sea,teak,(3,3),curtain=red)+light(1580,300,1670,630,100,850,"#fff1c4",.12)+picture(1260,220,210,160,"landscape","#a2723d",6)
 mid=shelf(80,FOOT,430,630,8,"books",teak,3)+shelf(540,FOOT,390,630,8,"books",teak,4)+shelf(2070,FOOT,230,510,6,"books",teak,8)+armchair(1250,red,FOOT,200,180)+plant(1510,200,green,"#b76d42",FOOT,"leafy",3)+hang(1160,95,"fan")
 near=floor("#ad6e52","boards",12)+rug(1250,955,350,red,"#d6ae5e")+table(420,250,100,teak,None,FRONT)+lamp(2050,210,"#d4a34b",FRONT)+jars(1740,3,"#b66f45",5)
 return far,mid,near
def ashram():
 sky,ivory,jade,waterc,brass="#bdd9df","#f3eedc","#56846d","#4d9193","#c99d54"
 far=clouds(120,"#fff8df",15,3,.8)+hills(685,90,air(jade,sky),7,"soft",16)+water(700,FOOT,waterc,8)+light(400,200,650,700,0,850,"#fff7d2",.14)
 mid=P("M140 720V250Q1200 5 2260 250V720Z",ivory)+P("M140 250Q1200 10 2260 250L2200 285Q1200 85 200 285Z",lt(ivory,.2))+"".join(column(x,520,52,"#d8cfb7",FOOT,"lotus") for x in(250,580,920,1480,1820,2150))+tree(95,"palm",360,jade,"#6a4d37",FOOT,2)+tree(2300,"palm",360,jade,"#6a4d37",FOOT,3)+table(1200,300,120,"#89583d",ivory,FOOT)+chair(1200,"#76513f",False,FOOT,150,"#e8dfc4")
 near=floor("#d4d0bf","marble",14,"#b5c0b8")+rug(1200,950,300,"#b88656",ivory)+heads(180,500,820,5,"#8d4f3d",20,54,1)+heads(1900,2220,820,6,"#8d4f3d",20,54,1)+bush(400,180,jade,FRONT,2)+bush(2000,180,jade,FRONT,3)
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
 mid=G(shadow(1240,FOOT,440)+hall)+"".join(tent(90+i*170,150,150,("#e2c183","#d99a5a")[i%2],FOOT) for i in range(4))+"".join(tent(1990+i*140,130,130,"#d5c394",FOOT) for i in range(3))+vehicle(1800,"bus","#c66a43",FOOT+4,.8)+flag(760,360,(roof,"#f0d9a5",lake),FOOT)+sign(690,690,"RANCHO",190,50,"#6f6049","#f4ead4")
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
 mid=salad(1170,FOOT)+"".join(sofa(x,310,coral,FOOT,125,2) for x in(350,1970))+"".join(table(x,150,84,"#795043",None,FOOT) for x in(530,1790))+"".join(hang(x,135,"pendant","#e1a34f") for x in(240,700,1450,2140))
 near=floor("#eee5c9","tiles",21,"#9bb9b5")+R(200,790,590,25,steel)+"".join(chair(x,"#7e5142",False,FRONT,120,coral) for x in(920,1090,1260,1430))+rug(1200,970,320,red,"#e1ba63")
 return far,mid,near
def courtroom():
 wallc,wood,flagc,cream,blue="#79634f","#714837","#a84943","#d6c59d","#456b89"
 far=wall(wallc,"panel",22,dado="#5d473d")+C(1200,190,92,"#c79a48")+C(1200,190,74,"#e2bd6a")+P("M1200 140l14 34 38 2-30 24 10 38-32-21-32 21 10-38-30-24 38-2z","#a5722e")+"".join(column(x,640,52,cream,FOOT,"ionic") for x in(130,520,1880,2270))
 def panels(x,y,w,h,n,c): return block(x,y,w,h,c)+"".join(R(x+14+i*(w-20)/n,y+26,(w-20)/n-12,h-44,dk(c,.12))+R(x+20+i*(w-20)/n,y+32,(w-20)/n-24,6,lt(c,.25),N) for i in range(n))
 mid=shadow(1200,FOOT,560)+chair(1200,"#4a2f24",False,470,190,flagc)+panels(900,430,600,349,4,"#8d5a3e")+block(870,410,660,26,"#a36c4a")+panels(700,600,220,179,2,wood)+panels(1480,600,220,179,2,wood)+G(R(1330,382,16,28,"#4a2f24")+E(1338,380,34,10,"#e2bd6a"))+flag(760,400,(flagc,cream,blue),FOOT)+flag(1640,400,(blue,cream,flagc),FOOT)+panels(1990,620,400,159,4,wood)+heads(2010,2380,600,5,"#4a3a37",24,56,2)
 near=floor("#8c6248","boards",22)+rug(1200,940,360,flagc,cream)+panels(0,FRONT-96,480,104,4,wood)
 return far,mid,near

def runway():
 night,terminal,glow,concrete,white="#263650","#4c6370","#f2cb70","#344452","#e8e8dc"
 far=R(-10,-10,W+20,790,night,N)+R(80,420,1500,250,terminal)+"".join(R(120+i*48,470,26,32,glow,N) for i in range(29))+R(1950,240,130,450,"#526a79")+R(1970,285,90,70,"#9ad0cd")
 mid=jet(1250,FOOT)+P("M600 775L760 570H840L780 775Z",white)+S("M680 660H860M720 615V775",concrete,7)+"".join(E(x,782,12,6,glow,N) for x in range(80,2380,105))+vehicle(380,"fueltruck","#c9d2d0",FOOT,.55)+vehicle(2050,"van","#738d91",FOOT,.55)
 near=floor(concrete,"road",23,"#293846")+"".join(crates(250+i*160,2,"#9d754f",FRONT,2+i) for i in range(3))+rug(1200,1000,240,"#465765",glow,True)
 return far,mid,near
def samadhi():
 marble,jade,gold,rose,leaf="#f2f0e5","#9fc8be","#d1a957","#cf5d64","#51805d"
 far=wall(marble,"marble",24,dado="#d4ded9")+window(420,100,440,480,jade,"#777b73",(2,3))+window(1980,100,440,480,jade,"#777b73",(2,3))+light(260,340,420,600,100,850,"#ffffff",.18)+light(1820,340,1750,600,100,850,"#ffffff",.18)
 mid=arch(1200,720,500,"#fbfaf1",FOOT,None,50)+"".join(plant(x,300,leaf,"#b07855",FOOT,"leafy",i) for i,x in enumerate((160,650,1750,2240)))+hang(1200,110,"chandelier",gold)+P("M830 760H1570L1490 690H910Z",marble)+P("M910 690H1490L1435 625H965Z",lt(marble,.08))+R(1100,595,200,38,"#f7f3e7")+"".join(C(1150+i*35,588,10,rose if i%2 else gold,N) for i in range(5))
 near=floor("#d7ddd8","marble",24,"#b6c7c2")+rug(1200,945,360,"#f6f1df",gold)+bench(420,250,"#8d7456",FRONT,True)+bench(1980,250,"#8d7456",FRONT,True)
 return far,mid,near

SETS={"indvillage":village(),"indriver":river(),"schoolroom":schoolroom(),"nightgarden":nightgarden(),"railcar":railcar(),"lecturehall":lecturehall(),"bombayflat":bombayflat(),"ashram":ashram(),"ranch":ranch(),"commune":commune(),"smalltown":smalltown(),"diner":diner(),"courtroom":courtroom(),"runway":runway(),"samadhi":samadhi()}

# Stable animation props.  The two place-critical props remain complete figures.
def prop(body,box,anchor="0 0"): return box,G(body),anchor
# an open-top Rolls: whoever rides it sits in it (engine draws them behind this body), seen from the chest up
ROLLS=(P("M30-74L66-118L72-118L48-74Z","#bfe0ea")+S("M66-118L46-74","#8d9499",5)+P("M-226-36Q-232-74-196-80L-120-84Q-96-70-60-72L34-76L176-70Q214-66 222-40V-26H-226Z","#d8d6cc")
 +P("M-120-84Q-96-70-60-72L34-76L30-62Q-60-54-128-66Z","#8a3a34")+P("M-226-44H222V-26H-226Z",dk("#d8d6cc",.16),N)+S("M-206-58H204","#f5f3ea",4)+S("M-40-70V-32M34-72V-32",dk("#d8d6cc",.35),3)+S("M-26-58h16","#8d9499",5)
 +R(196,-82,20,50,"#c5c9cc")+S("M201-78V-36M206-78V-36M211-78V-36","#7d858a",2)+C(206,-92,5,"#e6c368")+C(186,-62,9,"#ffe9a8")+R(-230,-64,9,14,"#d8342c")+S("M-232-24H226","#aeb4b8",8)
 +wheel(-142,-28,30)+wheel(140,-28,30))
PROPS={
 "rolls":prop(ROLLS,"-236 -128 474 130"),
 "oxcart":prop(P("M-205-55Q-265-92-230-126Q-184-145-128-100L-88-53","#d7d0b0")+P("M-118-55L40-55M-85-55l-15 38","#73513d")+P("M10-45L35-150H192L220-45Z","#9b633f")+P("M28-150Q112-238 205-150Z","#d3b171")+wheel(128,-58,58,"#654639","#d7a35d",10),"-270 -245 500 245"),
 "podium":prop(block(-50,-115,100,115,"#a56547"),"-60 -150 130 150"),"armchair":prop(armchair(0,"#c5d1c8",0,180,170),"-115 -190 230 190"),"mala":prop(E(0,-45,55,40,"#8f5a38"),"-70 -105 140 150"),"books":prop("".join(R(-60+i*5,-(i+1)*11,120-(i%3)*13,11,("#b55345","#d39b5b","#5d7e72")[i%3]) for i in range(7)),"-70 -95 145 95"),"saladbar":prop(salad(0,0),"-120 -160 240 160")}
BOXES={"rolls":118,"oxcart":220,"podium":130,"armchair":170,"mala":60,"books":80,"saladbar":130}
PROPS.update({
 "flask":prop(P("M-17-50V-95H17V-50L48-7Q0 8-48-7Z","#bfd9d0"),"-55 -105 110 105"), "tape":prop(R(-70,-55,140,55,"#82908a")+E(-38,-30,20,20,"#e4d9bb")+E(38,-30,20,20,"#e4d9bb"),"-80 -65 160 65"),
 "passport":prop(R(-42,-60,84,60,"#537b70"),"-50 -70 105 70"), "gavel":prop(P("M-45-35L32-10L42-26L-35-51Z","#80523b"),"-55 -90 110 90"), "townsign":prop(sign(0,-85,"TOWN",190,48,"#a57046","#fff6dc",False,20),"-105 -125 220 125"),
 "newspaper":prop(R(-60,-48,120,48,"#e7ddc7")+S("M-45-35H35M-45-22H45","#88908a",4),"-70 -65 145 65"), "jetliner":prop(jet(0,0),"-350 -180 700 235"), "bonfire":prop(P("M-78 0L-48-45L-15 0L15-48L55 0L80-28L95 0Z","#765044")+P("M-35-5Q-62-65-15-112Q-8-68 18-130Q58-70 32-5Z","#e46a37"),"-100 -145 210 145"),
 "garland":prop("".join(C(-55+i*14,-28-abs(4-i)*5,9,"#e4a53e") for i in range(9)),"-70 -65 145 75"), "woolcap":prop(P("M-45 0Q-45-53 0-53Q45-53 45 0Z","#876b62"),"-60 -65 120 80"), "microphone":prop(R(-4,-125,8,125,"#475254")+E(0,-138,18,25,"#758481"),"-45 -170 90 170"),
 "bunkbed":prop(berth(0,0),"-100 -110 205 110"), "slate":prop(R(-42,-52,84,52,"#405a58"),"-55 -65 110 65"), "umbrella":prop(P("M-68-40Q0-125 68-40Z","#c65b55")+S("M0-42V0Q18 8 18-6","#704d43",4),"-80 -140 160 140"), "sandalpair":prop(E(-25,-8,28,10,"#9e6e42")+E(28,-8,28,10,"#b77c48"),"-60 -40 120 40"), "mirror_tall":prop(R(-48,-195,96,195,"#b9b49f")+R(-35,-180,70,160,"#9bc5c1"),"-60 -205 120 205")})
BOXES.update({"flask":50,"tape":60,"passport":60,"gavel":40,"townsign":150,"newspaper":50,"jetliner":210,"bonfire":150,"garland":60,"woolcap":40,"microphone":150,"bunkbed":100,"slate":50,"umbrella":70,"sandalpair":34,"mirror_tall":200})
