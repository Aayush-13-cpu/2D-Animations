@id nasruddin-the-holy-fool
@title Mulla Nasruddin, the Holy Fool
@channel osho
@order 3
@logline He looks for his key under the lamp because the light is better there. Ten jokes from seven hundred years of Mulla Nasruddin, each one a trap, and the thing you catch in it is your own mind.
#nasruddin nasruddin amused voice=am_puck:0.98 | Nasruddin | Mulla, the Mulla, Hodja | The holy fool | A village teacher of Anatolian legend, said to have lived in the thirteenth century. Every joke ever told seems to have happened to him. | A huge white turban, a grey beard, a purple robe. | Innocent, sly, unembarrassable. | Grand gestures at the wrong moment. | fool | Laugh, and look again
#neighbour man curious voice=am_adam:1.0 | Neighbour | the neighbour, his neighbour | The neighbour with the pot | A decent man who believes what suits him. | A blue tunic. | Helpful, a little greedy. | Scratches his head, counts on his fingers. | everyman | We believe what pays
#son child curious voice=af_sky:1.05 | Son | his son, the boy | Nasruddin's son | He sees exactly what his father is doing. | A yellow tunic. | Bright, patient. | Tugs a sleeve, runs. | child | Children see the donkey
#wife woman amused voice=af_bella:0.98 | Wife | his wife | Nasruddin's wife | She has heard them all before. | A golden headscarf, a pink dress. | Practical, quick. | Hands on hips. | everyman | Somebody has to be right
#host householder pride voice=am_onyx:0.96 | Host | the host, the rich man | The rich man who gives a feast | He knows what everybody is worth. | A white turban banded in gold, a wine red robe. | Grand, anxious. | Bows to clothes. | king | The world feeds the coat
#scholar minister pride voice=bm_lewis:1.0 | Scholar | the scholar, the professor of grammar | The scholar in the boat | He has corrected everybody he ever met. | A white cap, a long white coat. | Precise, pitying. | One finger always raised. | skeptic | Grammar doesn't float
#officer merchant cunning voice=bm_daniel:0.94 | Officer | the officer, the customs man | The man at the border | Thirty years of searching the wrong thing. | A black cap, a moustache, a sand coloured coat. | Suspicious, tireless. | Pokes, sniffs, narrows his eyes. | other | It was right in front of you
#friend servant cunning voice=am_eric:1.0 | Friend | his friend, the friend | The friend who makes a bet | He loves winning, even from a cold man. | A cloth cap, a plain tunic. | Cheerful, stingy. | Rubs his hands. | everyman | Your own rules will come to dinner
#tamer king pride voice=am_michael:0.94 | Tamerlane | the conqueror, the king | The conqueror in the hot spring | The legends put him and the Mulla in the same town, and nobody else dared to joke with him. | A scarlet robe, a gold crown, a thick beard. | Vain, dangerous, easily bored. | Fills a room. Waits for praise. | king | Take off the robe, and what is left?
#stranger beggar hope voice=am_fenrir:0.98 | Stranger | the stranger | The friend of the friend of the friend | He has come about the soup. | A brown beard, a staff. | Hungry, confident. | Knocks, sits down at once. | other | Wisdom gets thinner at every door
#viewer teen curious voice=am_liam:1.0 | Viewer | the viewer | You, on an ordinary day | A young person in our own time. | Spiky hair, a red top. | Busy. | Looks everywhere but there. | seeker | The key is in the house

== The Key | A street at night
-- city night era=levant
cast: nasruddin@860!kneel neighbour@1900<
props: lamp@1130,600,1.4
[a=nasruddin e=nasruddin:worried d=nasruddin:walk:960+kneel@searching] It's the middle of the night, and Mulla Nasruddin is on his hands and knees under a street lamp, searching.
[a=neighbour,nasruddin e=neighbour:curious in=neighbour:walk d=neighbour:walk:1300,nasruddin:look:neighbour] His neighbour comes by.
[neighbour>nasruddin e=neighbour:worried d=neighbour:point:nasruddin@lost] Mulla, what have you lost?
[nasruddin>neighbour e=nasruddin:sad d=nasruddin:raise@key g=think:nasruddin/key~key] My key.
[a=neighbour,nasruddin e=neighbour:determined,nasruddin:hope d=neighbour:kneel@stones,nasruddin:work@hour p=0.5] So the neighbour gets down too. They look between the stones, and under the leaves. They look for an hour.
[neighbour>nasruddin e=neighbour:weary d=neighbour:stand@exactly+reach:nasruddin@drop] Mulla, where exactly did you drop it?
[nasruddin>neighbour e=nasruddin:calm,neighbour:shocked d=nasruddin:stand@house+point@house,neighbour:cower@house p=0.8] In my house.
[neighbour>nasruddin e=neighbour:angry d=neighbour:scream@here] In your house? Then why are we looking for it out here?
[nasruddin>neighbour e=nasruddin:joy,neighbour:despair d=nasruddin:bless:neighbour@light p=1.5] Because there's more light here.
-- metro night
cast: viewer@640
props: lamp@860,600,1.5 phone@640
[a=viewer e=viewer:curious d=viewer:hold:phone@laugh g=list:coins=money~money/phone=likes~likes/crown=a_better_job~job] You can laugh. Then think where you've been looking. Money. Likes. A better job. The lamps out there are wonderful.
[a=viewer e=viewer:surprise d=viewer:drop:phone@lost+look g=think:viewer/house~house p=1] But what was it that you lost? And which house did you lose it in?

== Who Was He? | Seven hundred years of jokes
-- desert day
cast: nasruddin@420 crowd~crowd@1500*5
props: donkey@620,850,1.2
[a=nasruddin,crowd e=nasruddin:happy,crowd:joy d=nasruddin:ride:donkey@turkey,crowd:wave m=donkey:walk:900 g=map:Turkey~turkey+list:@nasruddin=Hodja_in_Turkey~turkey/@elder=Mulla_in_Iran~iran/@merchant=Juha_in_Cairo~arabs] In Turkey they call him Hodja. In Iran he's the Mulla. The Arabs call him Juha. Everybody is sure that he was theirs.
[a=nasruddin,crowd e=crowd:amused d=nasruddin:raise@teacher,crowd:laugh g=count:700_years~hundred] He may have been a real teacher, seven hundred years ago. Or he may just be where all the good jokes go to live.
-- garden day era=levant
cast: nasruddin@1240 son@560
props: gate=irongate@900,850,1.5
[a=son,nasruddin e=son:curious,nasruddin:amused d=son:walk:820@tomb+point:gate@gate,nasruddin:wave:son g=stamp:LOCKED~locked o=tomb] The town of Aksehir will show you his tomb. It has a huge gate, with a huge padlock, and it's locked.
[a=son,nasruddin e=son:joy,nasruddin:joy d=son:run:1060@round,nasruddin:hug:son@wall p=1.2] There's no wall. You just walk round it. Even dead, he's still telling one.

== The Donkey and the Critics | The road to market
-- hills day
cast: nasruddin@620 son@400 crowd~crowd@1560*5
props: donkey@620,850,1.2
[a=nasruddin,son e=nasruddin:happy,son:happy d=nasruddin:ride:donkey,son:walk:560@son m=donkey:walk:820@market] One morning he sets off for the market with his son. He rides. The boy walks.
[a=crowd,nasruddin,son e=crowd:contempt,nasruddin:shame d=crowd:point@shame,nasruddin:cower@shame] Shame, say the first people they meet. A big strong man rides, and the little child has to walk!
[a=nasruddin,son e=son:joy d=nasruddin:drop:donkey@down,son:ride:donkey@up] So the Mulla gets down, and the boy gets up.
-- desert dusk
cast: son@500 nasruddin@760 crowd~crowd@1560*5
props: donkey@500,850,1.2
[a=son,nasruddin,crowd e=son:happy,nasruddin:weary,crowd:contempt d=son:ride:donkey,nasruddin:walk:980@old,crowd:shake@shame m=donkey:walk:720@sits] Shame, say the next. The lazy boy sits there like a king, and makes his poor old father walk!
[a=nasruddin,son e=nasruddin:worried,son:worried d=nasruddin:ride:donkey@both] So they both get on.
-- field day
cast: son@560 nasruddin@340 crowd~crowd@1560*5
props: donkey@560,850,1.2
[a=crowd,nasruddin,son e=crowd:rage,nasruddin:shame,son:fear d=son:ride:donkey,nasruddin:ride:donkey,crowd:raise@murderers m=donkey:walk:760] Murderers! say the next. Two great lumps on one little donkey!
[a=nasruddin,son e=nasruddin:weary,son:weary d=nasruddin:drop:donkey@off,son:drop:donkey@off] So they both get off, and walk behind it.
-- mountain day
cast: son@420 nasruddin@680 crowd~crowd@1560*5
props: donkey@1000,850,1.2
[a=crowd,nasruddin,son e=crowd:amused,nasruddin:despair,son:weary d=crowd:laugh@fools,nasruddin:walk:780,son:walk:520 m=donkey:walk:1120] Fools! say the next. They have a donkey, and they walk!
-- city day era=levant
cast: nasruddin@620 son@960 crowd~crowd@1560*6
props: donkey@620,850,1.2
[a=nasruddin,son,crowd e=nasruddin:despair,son:weary,crowd:shocked d=nasruddin:shoulder:donkey@carrying,son:raise@carrying,crowd:point@town] And that's how they come into town, carrying the donkey.
[son>nasruddin e=son:worried,nasruddin:weary d=son:reach:nasruddin@done] Father, what should we have done?
[nasruddin>son e=nasruddin:love,son:curious d=nasruddin:drop:donkey+hug:son@somebody t p=1.5] Whatever you do, somebody will be ashamed of you. So please yourself, and be kind to the donkey.

-- town dawn era=levant
cast: nasruddin@760< crowd~crowd_kids@300*5 neighbour@1300<
props: donkey@760,850,1.2
[a=nasruddin,crowd,neighbour e=nasruddin:pride,crowd:joy,neighbour:shocked d=nasruddin:ride:donkey@sitting,crowd:walk,neighbour:point:nasruddin@backwards m=donkey:walk:960] Another day, he goes through town sitting backwards on that donkey, with his students walking behind him.
[neighbour>nasruddin e=neighbour:worried d=neighbour:walk:1240] Mulla, you're the wrong way round!
[nasruddin>neighbour e=nasruddin:calm d=nasruddin:raise@rude g=list:@child=my_back_to_them~back/donkey=their_backs_to_me~theirs] If I face the front, my students get my back, which is rude. If they walk ahead, I get theirs.
[nasruddin>neighbour e=nasruddin:joy,neighbour:despair d=nasruddin:bless:neighbour@everybody,neighbour:cower p=1] This way, everybody is polite.
-- garden dusk era=levant
cast: nasruddin@640 neighbour@1080<
props: barn=hut@1560,850,1.3 braying=donkey@1720,838,1.2
[neighbour>nasruddin e=neighbour:happy,nasruddin:worried in=neighbour:walk d=neighbour:wave:nasruddin@borrow] Mulla, could I borrow that donkey of yours?
[nasruddin>neighbour e=nasruddin:sad d=nasruddin:raise@lent o=donkey] I'm so sorry. I've lent it to my brother.
[a=neighbour,nasruddin e=neighbour:cunning,nasruddin:shocked in=braying:pop@bray d=neighbour:point:braying@behind,nasruddin:cower@loud m=braying:hop@loud g=sing:neighbour~loud] And at that moment, from behind the barn, the donkey begins to bray, long and loud.
[nasruddin>neighbour e=nasruddin:rage,neighbour:shame d=nasruddin:walk:820@believe p=1.2] So who are you going to believe? Me, or a donkey?

== The Pot That Died | A matter of logic
-- town day era=levant
cast: nasruddin@620 neighbour@1080<
props: big=pot@620,850,1.15 small=pot@1300,850,0.7
[a=nasruddin,neighbour e=nasruddin:calm,neighbour:happy in=small:pop@little d=nasruddin:give:big:neighbour@back] He borrows a big pot from his neighbour. A week later he brings it back, with a little pot inside it.
[neighbour>nasruddin e=neighbour:curious d=neighbour:point:small@this] What's this?
[nasruddin>neighbour e=nasruddin:joy,neighbour:surprise d=nasruddin:embrace:neighbour@congratulations] Congratulations! Your pot has had a baby!
[a=neighbour e=neighbour:cunning d=neighbour:hold:small@keeps p=0.6] The neighbour thinks that he's mad. But he keeps the baby.
-- town dusk era=levant
cast: neighbour@1080< nasruddin@620
props: big=pot@1080,850,1.1
[a=nasruddin,neighbour e=nasruddin:calm,neighbour:happy d=neighbour:give:big:nasruddin@borrows,nasruddin:bow@smile] A month later, the Mulla borrows the big pot again. He gets it with a smile.
-- room day era=levant
cast: neighbour@1060< nasruddin@620
[neighbour>nasruddin e=neighbour:worried,nasruddin:grief in=neighbour:walk d=neighbour:raise@pot] It's been weeks, Mulla. Where's my pot?
[nasruddin>neighbour e=nasruddin:grief,neighbour:shocked d=nasruddin:weep@dead,neighbour:cower@dead] I'm so sorry. Your pot is dead.
[neighbour>nasruddin e=neighbour:rage d=neighbour:point:nasruddin@die dl=shout] Dead? How can a pot die?
[nasruddin>neighbour e=nasruddin:cunning,neighbour:shame d=nasruddin:walk:780@baby p=1.5] You believed that it had a baby.
[a=neighbour,nasruddin e=neighbour:shame,nasruddin:amused d=neighbour:sit@pays,nasruddin:bless:neighbour p=0.8] We'll believe anything, as long as it pays. We only discover logic when it sends us the bill.

== Eat, My Coat | The rich man's feast
-- hall night era=levant
cast: nasruddin~nasruddin_ragged@420 host@1080 crowd~crowd@1560*6
props: table@1240,850,1.6 bread@1240,766,1.2
[a=nasruddin,host,crowd e=nasruddin:happy,host:contempt,crowd:contempt in=nasruddin:walk d=nasruddin:bow:host@clothes,host:shake@clothes,crowd:shake] The rich man of the town is having a feast. Nasruddin comes straight from work, in his old clothes.
[a=nasruddin,host,crowd e=nasruddin:sad,host:pride d=nasruddin:sit@end,host:walk:1240@food out=nasruddin:walk@past p=0.6] Nobody says hello. They put him at the far end, and the food goes past him, and he goes home.
-- hall dusk era=levant
cast: nasruddin~nasruddin_coat@-200 host@1100< crowd~crowd@1560*6
props: table@860,850,1.6 bowl@860,760,1.3
[a=nasruddin,host,crowd e=nasruddin:pride,host:joy,crowd:awe in=nasruddin:walk d=nasruddin:walk:620@back,host:bow:nasruddin@fur,crowd:bow@fur] And he comes back, in a magnificent coat, trimmed with fur.
[a=host,nasruddin e=host:love,nasruddin:calm d=nasruddin:sit@table,host:hold:bowl@brings] Now they bow. Now he has the best seat at the table, and the host brings him the soup himself.
[a=nasruddin,host,crowd e=nasruddin:serene,host:shocked,crowd:shocked d=nasruddin:hold:bowl@bowl+pour@pours,host:cower@sleeve] Nasruddin takes the bowl. And he pours it, slowly, down his own sleeve.
[nasruddin e=nasruddin:love d=nasruddin:bless@eat p=0.8] Eat, my coat. Eat.
[host>nasruddin e=host:shocked,nasruddin:calm d=host:reach:nasruddin@doing] Mulla! What are you doing?
[nasruddin>host e=nasruddin:amused,host:shame d=nasruddin:stand@coat+point:host@invited t p=1.5] It's the coat that you invited.

== What Am I Worth? | The conqueror in the hot spring
-- cave day
cast: tamer@1100<!sit nasruddin@620
props: belt=robe@1100 spring=water@960,1160,1
[a=tamer,nasruddin e=tamer:pride,nasruddin:calm d=tamer:stand@conqueror,nasruddin:bow:tamer@conqueror g=think:tamer/crown~conqueror] They say that he once shared a hot spring with Tamerlane, the conqueror of half the world, who liked to be admired.
[tamer>nasruddin e=tamer:cunning,nasruddin:surprise d=tamer:raise@worth g=think:tamer/scales~worth] Tell me, Mulla. If I were a slave in the market, what would I be worth?
[nasruddin>tamer e=nasruddin:calm,tamer:shocked d=nasruddin:walk:780@twenty g=count:20_gold_pieces~twenty] About twenty gold pieces.
[tamer>nasruddin e=tamer:rage,nasruddin:calm d=tamer:hold:belt+scream@alone dl=shout] Twenty? The silk robe alone is worth that!
[nasruddin>tamer e=nasruddin:happy,tamer:shame d=nasruddin:point:belt@robe p=1.5] Yes. I was counting the robe.
[a=tamer,nasruddin e=tamer:amused,nasruddin:serene d=tamer:laugh@laughed,nasruddin:pray@head p=0.6] Nobody else in that empire could have said it. The king laughed, and the Mulla kept his head.

== Half Your Life | The scholar in the boat
-- sea day
cast: nasruddin@620,800 scholar@1120,800<!sit
props: hull@870,870,2.9 river=water@960,1160,1
[a=nasruddin,scholar e=nasruddin:calm,scholar:pride d=nasruddin:work@ferry,scholar:raise@grammar] For a while he runs a ferry across the river. One day, his passenger is a professor of grammar.
[scholar>nasruddin e=scholar:contempt d=scholar:point:nasruddin@grammar] Tell me, ferryman. Have you ever studied grammar?
[nasruddin>scholar e=nasruddin:happy d=nasruddin:laugh@never] Me? No, never.
[scholar>nasruddin e=scholar:pride,nasruddin:neutral d=scholar:stand@half p=0.8] Then half your life has been wasted.
-- sea storm fx=rain,lightning
cast: nasruddin@620,800 scholar@1120,800<
props: hull@870,870,2.9 river=water@960,1160,1
[a=scholar,nasruddin e=scholar:fear,nasruddin:calm d=scholar:cower@storm,nasruddin:work@water m=hull:hop@storm] Then the storm hits, and the boat begins to fill with water.
[nasruddin>scholar e=nasruddin:curious d=nasruddin:reach:scholar@swim m=hull:hop@professor] Tell me, professor. Have you ever learned to swim?
[scholar>nasruddin e=scholar:despair d=scholar:scream@no m=hull:hop@no dl=shout] No!
[nasruddin>scholar e=nasruddin:sad,scholar:shocked d=nasruddin:bless:scholar@all m=hull:hop@sinking p=1.5] Then all of your life has been wasted. We're sinking.
-- deep day
cast: viewer@960,760
props: books@560,912,1.4 sea=water@960,1160,1
[a=viewer e=viewer:pride d=viewer:swim:1160@water g=many:book/1000/about_water~every p=1] You can read every book about water there is, and it isn't the same as getting wet.

== Keeping the Lions Away | It works
-- hills dusk
cast: nasruddin@420 neighbour@1200<
props: bread@420 k1=seed@560,850,1.3 k2=seed@640,850,1.3 k3=seed@720,850,1.3
[a=nasruddin,neighbour e=nasruddin:determined,neighbour:curious in=k1:pop@throwing,k2:pop@crumbs,k3:pop@ground d=nasruddin:hold:bread@evening+walk:820@house,neighbour:look:nasruddin g=think:nasruddin/hut~house] Every evening, he walks round and round his house, throwing crumbs on the ground.
[neighbour>nasruddin e=neighbour:worried d=neighbour:walk:1060] What on earth is that for?
[nasruddin>neighbour e=nasruddin:pride d=nasruddin:raise@lions g=think:nasruddin/@lioness~lions] It keeps the lions away.
[neighbour>nasruddin e=neighbour:amused d=neighbour:laugh@thousand o=lion] But there isn't a lion for a thousand miles!
[nasruddin>neighbour e=nasruddin:joy,neighbour:surprise d=nasruddin:hug:neighbour@works p=1.2] You see how well it works!

== The Smuggler | Thirty years at the border
-- mountain dusk
cast: nasruddin@300 officer@1080<
props: donkey@520,850,1.2 straw=basket@1260,850,1.3 straw2=basket@1370,850,1.2 gate=irongate@1640,850,1.25
[a=nasruddin,officer e=nasruddin:happy,officer:cunning in=nasruddin:walk,donkey:walk d=nasruddin:walk:420,officer:point:donkey@officer] Every week he comes to the border gate with a donkey, and two baskets of straw. The officer is sure that he's smuggling.
[a=officer,nasruddin e=officer:determined,nasruddin:calm d=officer:hold:straw@straw+shake@nothing,nasruddin:raise@sleeves] He searches the straw. He searches the saddle, and the hooves, and the Mulla's sleeves. He finds nothing.
-- forest storm fx=rain
cast: nasruddin@820 officer@1240<
props: donkey@560,850,1.2 straw=basket@1240,850,1.3
[a=officer,nasruddin e=officer:rage,nasruddin:amused d=officer:strike:straw@straw,nasruddin:wave:officer@week g=stamp:NOTHING_FOUND~nothing] Week after week. Year after year. He burns the straw, he soaks the straw, he tastes the straw. Nothing.
[a=nasruddin,officer e=nasruddin:pride,officer:despair d=nasruddin:walk:960@richer,officer:kneel@richer m=donkey:walk:700@richer g=many:coins/30/years~richer p=0.6] And every year, the Mulla gets a little richer.
-- isle dusk
cast: officer~man_ragged@1060< nasruddin@640
props: c1=cup@860,850,1.4
[officer>nasruddin e=officer:weary,nasruddin:happy in=officer:walk d=officer:sit@retired,nasruddin:give:c1:officer@touch] I'm retired now. I can't touch you. Please, Mulla, tell me. What were you smuggling?
[nasruddin>officer e=nasruddin:joy,officer:shocked d=nasruddin:hug:officer@donkeys,officer:cower@donkeys g=many:donkey/1560/donkeys~donkeys o=donkey p=1.5] Donkeys.

== The Moon in the Well | A rescue
-- garden night fx=fireflies
cast: nasruddin@420
props: well@860,850,1.7 rope@420 drowned=moon@860,738,0.55 skymoon=moon@1400,240,1.5
[a=nasruddin e=nasruddin:fear d=nasruddin:walk:640@well+look:well@well g=think:nasruddin/moon~moon] One night he looks down a well, and gets a terrible fright. The moon has fallen in.
[a=nasruddin e=nasruddin:determined d=nasruddin:hold:rope@rope+walk:740@throws+drop:rope@down+reach:well@pulls p=0.4] He finds a rope, and throws it down, and it catches on a stone. And he pulls, and he pulls.
[a=nasruddin e=nasruddin:joy out=drowned:vanish@snaps,rope:vanish@snaps d=nasruddin:fall@back+look:skymoon@sky p=0.8] The rope snaps. He lands flat on his back. And there it is, up in the sky, where it belongs.
[nasruddin e=nasruddin:pride d=nasruddin:stand@hard+raise@back p=1] That was hard work. But I got it back up there.
[a=nasruddin e=nasruddin:serene d=nasruddin:bow@proud g=list:sun=the_sunrise~sunrise/cloud=the_weather~weather/@teen=the_children~children] What have you been proud of lately, that was going to happen anyway? The sunrise? The weather? Your children growing up?

== Dinner by Candlelight | A bet
-- mountain night
cast: nasruddin@860 friend@420
[friend>nasruddin e=friend:cunning,nasruddin:pride d=friend:point:nasruddin@night g=think:friend/coins~silver o=coin,coins,purse,fire] I bet you a silver coin that you can't last one night up here, with no fire and no blanket.
[a=nasruddin,friend e=nasruddin:weary d=nasruddin:cower@freezes out=friend:walk@freezes g=think:nasruddin/candle~candle p=0.5] He freezes until morning. But he does it. There was one candle, he says, in a window, miles away. It kept him company.
-- hills dawn
cast: nasruddin@620 friend@1080<
props: purse@1080
[friend>nasruddin e=friend:joy,nasruddin:shocked d=friend:hold:purse+laugh@candle o=candle,fire] Ah, a candle! Then you had a fire. You warmed yourself at it. You lose!
[nasruddin>friend e=nasruddin:calm,friend:happy d=nasruddin:bow:friend@quite+reach:friend@dinner p=0.5] Quite right. You must come to my house, and have dinner.
-- room night era=levant
cast: nasruddin@1100< friend@560 wife@1440<
props: hung=pot@860,660,1.5 candle@860,850,1.1
[a=friend,nasruddin,wife e=friend:weary,nasruddin:calm,wife:amused d=friend:sit@eight,nasruddin:look:hung,wife:laugh in=hung:lower@midnight g=stamp:MIDNIGHT~midnight] He arrives at six. At eight, there's no dinner. At ten, there's no dinner. At midnight, he goes to look.
[friend>nasruddin e=friend:rage,nasruddin:calm d=friend:stand@candle+point:candle@candle] You've hung the pot from the ceiling, and lit one candle under it! That will never cook!
[nasruddin>friend e=nasruddin:joy,friend:shame d=nasruddin:bless:friend@warm,friend:cower@warm p=1.5] Be patient. If a candle can warm a man from the next mountain, it can boil a soup.

== You Are Right | Judge Nasruddin
-- hall day era=levant
cast: nasruddin@960 neighbour@480 host@1480< wife@700
[a=nasruddin,neighbour,host e=nasruddin:pride,neighbour:angry,host:angry d=nasruddin:raise@judge,neighbour:point:host@quarrel,host:shake@quarrel] They make him a judge. The first man tells his side of the quarrel, and tells it very well.
[nasruddin>neighbour e=nasruddin:happy,neighbour:joy d=nasruddin:bless:neighbour@right,neighbour:raise@right] You're right!
[a=host,nasruddin e=host:rage d=host:walk:1260@second+scream@side] The second man jumps up, and shouts out his side of it.
[nasruddin>host e=nasruddin:happy,host:joy d=nasruddin:bless:host@right] You're right!
[wife>nasruddin e=wife:worried,nasruddin:curious in=wife:walk d=wife:raise@both] Husband! They can't both be right!
[nasruddin>wife e=nasruddin:joy,wife:amused d=nasruddin:hug:wife@right,wife:laugh@right p=1.5] You're right too!
[a=nasruddin,neighbour,host,wife e=nasruddin:serene,neighbour:calm,host:calm d=nasruddin:bow:neighbour@stood,neighbour:bow:host@inside,host:bow:neighbour@inside p=0.8] It sounds like a man who can't decide. Or like the only man in the room who has stood inside every story in it.

== The Shortest Sermon | Three Fridays
-- palace day era=levant
cast: nasruddin@620 crowd~crowd@1340*14
[a=crowd,nasruddin e=crowd:hope,nasruddin:pride in=nasruddin:walk d=crowd:sit@sermon,nasruddin:raise@sermon] The village begs him for a sermon. So he climbs up in front of everybody.
[nasruddin e=nasruddin:curious,crowd:worried d=nasruddin:point@know,crowd:shake@say] Good people, do you know what I'm about to say?
[a=crowd,nasruddin e=crowd:shame,nasruddin:contempt d=crowd:cower@no] No, they say.
[nasruddin e=nasruddin:contempt,crowd:shocked d=nasruddin:wave@point out=nasruddin:walk@point p=0.6] Then what's the point of talking to people who know nothing?
-- palace dusk era=levant
cast: nasruddin@620 crowd~crowd@1340*14
[a=crowd,nasruddin e=crowd:cunning,nasruddin:pride in=nasruddin:walk d=crowd:raise@yes,nasruddin:point@week] The next week, he asks them again. Yes, they all shout, we do!
[nasruddin e=nasruddin:happy,crowd:shocked d=nasruddin:wave@home out=nasruddin:walk@home] Wonderful. Then you don't need me. I'm going home.
-- palace dawn era=levant
cast: nasruddin@620 crowd~crowd@1340*14
[a=crowd,nasruddin e=crowd:cunning,nasruddin:calm in=nasruddin:walk d=crowd:raise@half,nasruddin:listen] The third week, they have a plan. Half of them shout yes, and half of them shout no.
[nasruddin e=nasruddin:joy,crowd:surprise d=nasruddin:bless@half,crowd:cower@tell p=1.5] Perfect! Then the half who know can tell the half who don't.
[a=crowd,nasruddin e=crowd:amused,nasruddin:serene d=crowd:laugh@sermon out=nasruddin:walk@told p=1] Perhaps that was the sermon. Everybody in that room was waiting to be told.

== The Soup of the Soup | A hare for dinner
-- room dusk era=levant
cast: nasruddin@1100< friend@500 stranger@700
props: table@840,850,1.5 b1=bowl@960,772,1.2
[a=friend,nasruddin e=friend:happy,nasruddin:happy out=friend:vanish@table d=friend:sit@hare,nasruddin:reach:friend@soup] A friend brings him a hare from the country, and soon there's a wonderful soup on the table.
[a=stranger,nasruddin,friend e=stranger:hope,nasruddin:calm in=stranger:walk@knocks d=nasruddin:wave:stranger@soup] The next week, a stranger knocks. I'm a friend of the man who brought the hare. He gets soup too.
[a=stranger,nasruddin e=stranger:pride,nasruddin:weary d=stranger:sit@friend,nasruddin:shake@friend g=many:@beggar/12/friends~friend] The week after that, it's a friend of the friend of the man who brought the hare.
[a=nasruddin,stranger e=nasruddin:cunning,stranger:surprise d=nasruddin:hold:b1@puts+look:stranger@bowl+drop:b1@water] So Nasruddin puts down a bowl of hot water.
[stranger>nasruddin e=stranger:shocked d=stranger:look:nasruddin+stand@this] What is this?
[nasruddin>stranger e=nasruddin:happy,stranger:shame d=nasruddin:bow:stranger@soup p=1.5] That's the soup of the soup of the hare.
-- lecturehall night
cast: viewer@620
props: book@620
[a=viewer e=viewer:curious d=viewer:hold:book@wisdom g=route:HE_SAID>THEY_SAID>I_READ>I_HEARD] Most of what we call wisdom has come to us like that, from mouth to mouth to mouth.
[a=viewer e=viewer:surprise d=viewer:drop:book@hare g=think:viewer/bowl~warm p=1] It's warm. But is there any hare in it?

== The Holy Fool | Why Osho loved him
-- ashram day
cast: nasruddin@1040 viewer~crowd_orange_2@620 crowd~crowd_orange@1560*10
[a=viewer,crowd,nasruddin e=viewer:joy,crowd:joy,nasruddin:amused in=nasruddin:appear@stories d=viewer:laugh@laugh,crowd:laugh@laugh,nasruddin:bow:viewer@thirty] Osho told these stories for thirty years, in the middle of the most serious talks. He trusted a laugh more than a sermon.
[a=viewer,nasruddin e=viewer:surprise,nasruddin:cunning d=viewer:cower@caught,nasruddin:point:viewer@caught g=think:viewer/mirror~mirror p=0.8] For one second, while you're laughing, nobody is defending anything. And in that second, you've been caught in the mirror.
-- city night era=levant
cast: nasruddin@1000<!kneel viewer@300
props: lamp@800,600,1.4
[a=viewer,nasruddin e=viewer:curious,nasruddin:worried in=viewer:walk d=nasruddin:work@knees,viewer:walk:580@street] So here he is again, under the street lamp, on his hands and knees.
[viewer>nasruddin e=viewer:amused,nasruddin:surprise d=viewer:reach:nasruddin@house,nasruddin:stand@house] Mulla. It's in the house.
[nasruddin>viewer e=nasruddin:worried d=nasruddin:point@dark p=0.8] I know. But it's dark in there.
[a=nasruddin,viewer e=nasruddin:hope,viewer:curious d=viewer:hold:lamp@lamp+give:lamp:nasruddin@take p=1] Yes. That's the only thing that was ever wrong with it. So take the lamp, and go in.
-- indhome night
cast: nasruddin@420
props: lamp@420 key@1120,850,1.4
[a=nasruddin e=nasruddin:hope d=nasruddin:hold:lamp@small+walk:960@nobody p=1] It's small in there, and nobody has swept for years. Nobody is watching. There's no applause.
[a=nasruddin e=nasruddin:awe d=nasruddin:kneel:key@floor+look:key p=1.5] And there, on the floor, exactly where he dropped it.
[a=nasruddin e=nasruddin:joy d=nasruddin:hold:key@looking q=ask:What_are_you_looking_for_under_the_lamp? p=2] What have you been looking for out there, just because the light was better?
