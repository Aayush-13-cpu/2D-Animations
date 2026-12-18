@id the-empty-boat
@title The Empty Boat
@channel osho
@order 1
@logline A boat rams a man in the fog, and he is furious until he sees that nobody is in it. Chuang Tzu's smallest story, the odd life of the man who told it, and the question it asks of everyone you are angry with.
#chuang master amused voice=bm_fable:0.86 | Chuang Tzu | the old man, the storyteller | The man who told the story | A minor official in a lacquer garden, about 300 BC, who laughed at kings, logicians and himself. Osho gave a whole series of talks on him. | Grey beard, orange robe, a faint gold halo. | Playful, untouchable, kind. | Lazy and loose, sits when others stand, laughs with his whole body. | master | Cross the river with nobody in your boat
#boatman farmer calm voice=am_eric:0.97 | Boatman | the man, the rower | The man whose boat is hit | An ordinary man with a market to get to. | A straw hat, a green tunic. | Careful, quick to burn. | Rows, jumps up, shouts with both arms. | everyman | Anger needs somebody to land on
#driver teen curious voice=am_puck:1.0 | Driver | the driver | You, on an ordinary day | A young person in our own time, late and annoyed. | Spiky hair, a red top, jeans. | Restless. | Throws their hands up, checks the time. | everyman | Most collisions were never aimed at you
#stranger blind worried voice=bm_daniel:0.9 | Stranger | the old stranger | The man who bumps into people | A blind man in a crowded street. | A bandage over the eyes, a staff. | Gentle. | Feels his way with the staff. | other | Look again before you shout
#envoy samurai pride voice=am_onyx:0.95 | Envoy | the messenger, the official | The king's messenger | He carries the offer that every clever man in China is waiting for. | Dark blue silk, a topknot. | Polished, impatient. | Bows exactly as deep as he has to. | other | Power cannot imagine being refused
#shi crowd_east_5 contempt voice=am_adam:0.97 | Carpenter Shi | the carpenter, the master carpenter | A carpenter who can price any tree | He has never looked at a tree without seeing planks. | A straw hat, a brown tunic. | Brisk, proud of his eye. | Points, measures, walks on. | everyman | Useful to whom?
#apprentice child curious voice=af_sky:1.02 | Apprentice | the apprentice, the boy | The carpenter's boy | He still looks at trees as trees. | A yellow tunic. | Full of questions. | Runs ahead, tugs, stares. | child | Wonder comes before use
#oak elder serene voice=bm_lewis:0.82 | Oak | the tree, the oak | The tree, in a dream | A sacred oak that has spent centuries being good for nothing. | A long white beard, a violet robe. | Slow and dry. | Barely moves. | master | Uselessness can be a hiding place
#ding crowd_east_2 calm voice=am_michael:0.9 | Cook Ding | the cook | The cook whose knife never dulls | A kitchen worker who has turned carving into a dance. | A plain russet tunic. | Unhurried, exact. | Sways, turns, finds the gap. | other | Follow the empty places
#lord emperor_east curious voice=bm_george:0.92 | Lord Wenhui | the lord, the prince | The lord who comes down to the kitchen | A ruler who learns how to live from his cook. | A yellow robe, a flat black hat with beads. | Curious, generous. | Leans in, forgets his rank. | king | A kitchen can teach a palace
#hui seeker curious voice=am_liam:1.0 | Hui Shi | the logician, his friend | Chuang Tzu's best friend and worst opponent | A famous logician who wanted proof of everything. | A teal tunic, black hair. | Sharp, loyal, exasperated. | Jabs the air, folds his arms. | skeptic | You can win every argument and miss the fish
#wife dancer love voice=af_nicole:0.9 | Wife | his wife, the wife | Chuang Tzu's wife | She shared his poverty and raised his children. | A bun, a rose and gold robe. | Warm. | Smiles, touches his arm. | lover | What comes also goes
#marquis shogun pride voice=bm_lewis:1.0 | Marquis | the rich man | The rich man with no rice to spare today | He has money, land and excellent intentions. | A dark blue robe, a tall black hat. | Generous about next year. | Waves things away with a big sleeve. | other | Kindness that comes later is not kindness
#sleeper man_ragged weary voice=am_fenrir:0.95 | Sleeper | the sleeping man | The man in the second boat | Somebody who rowed all night and dozed off. | A patched brown tunic. | Exhausted. | Slumped, then startled. | other | Even a full boat can be adrift

== The Collision | A river in China
-- sea dawn fx=fog
cast: boatman@700,800
props: hull@700,870,2.7 waves=water@960,1160,1 other=hull@2500,870,2.4
[a=boatman e=boatman:calm d=boatman:work@rowing] A man is rowing across a wide river, in a fog so thick that he can't see the end of his oar.
[a=boatman e=boatman:worried d=boatman:point:other@straight m=other:walk:1640@comes] Out of the white comes another boat. It is heading straight at him.
[boatman e=boatman:angry d=boatman:wave dl=shout] Hey! Steer away!
[a=boatman e=boatman:shocked d=boatman:jump@hits m=other:run:1500@hits,hull:hop@hits] It doesn't steer. It hits him, hard, and the cold water comes over the side.
[boatman e=boatman:rage d=boatman:strike:other@blind dl=shout] Are you blind? Are you asleep? Look where you're going!
[a=boatman e=boatman:rage d=boatman:raise@curse+look:other@face p=0.6] He has a good curse ready, for the whole family. He leans over to see his enemy's face.
[a=boatman e=boatman:surprise d=boatman:reach:other@nobody p=1.5] And there is nobody there.
[a=boatman e=boatman:calm d=boatman:sit@empty m=other:walk:1620@river] The boat is empty. It had come loose somewhere upstream, and the river had brought it to him.
[a=boatman e=boatman:curious d=boatman:stand@strange g=think:boatman/cloud~gone p=1.2] And here is the strange part. The anger is gone. Where did it go?
-- downtown day
cast: driver@620
props: mine=car@620,850,1.5 theirs=car@-420,850,1.5
[a=driver e=driver:rage d=driver:raise@know m=theirs:run:1240@cuts] Twenty-three centuries later, a car cuts in front of you, and you know exactly how that man felt.
[a=driver e=driver:curious d=driver:point:theirs@somebody g=list:car=the_car_that_cut_in~car/phone=the_text_with_no_reply~text/@townslady=the_rude_one~rude p=1 o=hull] The car. The text with no reply. The rude one in the queue. Was there really somebody in the boat?

== The Man Who Asked | China, around 300 BC
-- palace day
cast: lord@1060< envoy@640 crowd~crowd_soldiers@1560*6
props: map=scroll@-300,850,1.3 sword@1060
[a=lord,envoy,crowd e=lord:menace,envoy:pride,crowd:determined in=map:pop@kingdoms d=lord:hold:sword@war,envoy:bow:lord,crowd:raise@war g=count:7_kingdoms~seven o=chuang] The story comes from China, in an age when seven kingdoms had been at war for longer than anyone could remember.
[a=envoy,lord e=envoy:cunning,lord:curious d=envoy:hold:map@plan,lord:reach:envoy@clever] Every ruler wanted clever men around him, and every clever man had a plan to sell.
-- garden day
cast: chuang@700 hui@1120<
props: lotus@960,865,1.3
[a=chuang,hui e=chuang:amused,hui:worried d=chuang:lie@nothing,hui:shake@nothing] And in a garden of lacquer trees worked a minor official who was selling nothing at all.
[a=chuang,hui e=chuang:serene,hui:curious d=chuang:sit@called,hui:walk:960@called g=carve:CHUANG_TZU/Master_Chuang~chuang] He was called Chuang Tzu. He was poor, he was funny, and he would not take anything seriously, least of all himself.
-- ashram day fx=rays
cast: driver~crowd_orange_2@860< crowd~crowd_orange@1440*12
props: armchair@420,850,1.4 book@-300,850,1.5
[a=driver,crowd e=driver:curious,crowd:calm in=crowd:walk d=crowd:sit@summer,driver:bow:armchair@osho+sit@talks g=year:1974] In the summer of 1974, in an ashram in India, Osho gave day after day of talks about this one old man.
[a=driver,crowd e=driver:awe,crowd:awe in=book:pop@book d=driver:hold:book@book,crowd:bow@boat g=carve:THE_EMPTY_BOAT~named o=hull] When they became a book, it was named after the shortest of his stories. The one about the boat.
-- openair day fx=petals
cast: chuang@960,700
props: butterfly@-200,560,3.4
[a=chuang e=chuang:joy in=butterfly:fly@butterfly d=chuang:fly] Once, he said, he dreamed that he was a butterfly, dancing about in the sunlight, with no idea that he was Chuang Tzu.
-- garden night fx=fireflies
cast: chuang@900,850!lie hui@1280<
props: mat@860,862,1.6 butterfly@560,600,1.5
[a=chuang,hui e=chuang:surprise,hui:curious in=hui:walk d=chuang:stand@woke,hui:look:chuang] Then he woke up, and there he was again, an old man on a mat.
[chuang>hui e=chuang:amused,hui:shocked d=chuang:point:butterfly@butterfly,hui:cower@which] So which is it? A man who dreamed he was a butterfly? Or a butterfly, dreaming now that he's a man?

== The Other Boat | Who hit you?
-- zen day
cast: chuang@700 driver@1120<
props: cushion@700
[a=chuang,driver e=chuang:calm,driver:worried d=chuang:sit@noticed,driver:look:chuang g=list:thorns=a_hurt~hurt/@farmer=somebody_to_blame~blame] The old man had noticed that anger needs two things. It needs a hurt, and it needs somebody to blame.
[a=chuang,driver e=chuang:amused,driver:surprise d=chuang:raise@take,driver:raise@nothing p=0.8] Take away the somebody, and the anger has nothing to stand on.
-- town day
cast: driver~man@520 stranger@1500< crowd~crowd_east@1700*5
props: jar@-300,850,1.3 bits=shards@900,850,1.4
[a=driver,stranger e=driver:angry,stranger:calm in=jar:pop@jar d=driver:hold:jar@jar+walk:820@hurrying,stranger:walk:1240@late] A man is hurrying through a market with a jar in his arms. He is late, and he is already angry with the day.
[a=stranger,driver e=stranger:worried,driver:shocked d=stranger:walk:1060@somebody,driver:drop:jar@goes] Somebody walks straight into him, and the jar goes.
[driver>stranger e=driver:rage,stranger:fear out=jar:vanish@are in=bits:pop@are d=driver:strike:stranger,stranger:cower dl=shout] Are you blind?
[a=driver,stranger e=driver:shame,stranger:sad d=driver:look:stranger@sees,stranger:reach:driver@old p=1.2] And then he sees the bandage, and the stick. Yes. The old stranger is blind.
[a=driver,stranger,crowd e=driver:love,stranger:calm d=driver:reach:stranger@arm,stranger:nod,crowd:bow@home p=0.6] The fist opens. He takes the old man's arm, and walks him home. The jar is still broken. Only the story has changed.
-- metro dusk
cast: driver@620 crowd~crowd_modern@1340*12
props: phone@-300,850,1.4
[a=driver,crowd e=driver:weary,crowd:weary in=phone:pop@worry d=driver:hold:phone@worry,crowd:walk@steering] Most people who hit you are not aiming. They are drifting on their own worry, in their own fog, with nobody steering.
[a=driver,crowd e=driver:curious d=driver:raise@look,crowd:sit@empty g=think:driver/hull~boats p=0.8] Look closely, and a lot of those boats are nearly empty too.
-- deep night fx=fog
cast: chuang@960,800!sit
props: hull@960,870,2.7 waves=water@960,1160,1
[a=chuang e=chuang:cunning d=chuang:stand@turns p=1] That's the comfortable half of the story. But Chuang Tzu doesn't stop there. He turns the boat around.
[chuang e=chuang:amused d=chuang:point@yours g=carve:WHO_IS_IN_YOURS?~yours t p=1.5] Never mind who is in the other boat. Who is sitting in yours?

== Dragging Your Tail in the Mud | The king's offer
-- river day
cast: chuang@620 envoy@2000
props: net@620 brook=stream@960,1085,1 f1=fish@960,1010,1
[a=chuang e=chuang:calm d=chuang:hold:net@fishing m=f1:hop@fishing] To see what he meant, look at how he lived. One day he is fishing.
[a=envoy,chuang e=envoy:pride,chuang:neutral in=envoy:walk d=envoy:walk:1080@arrives+bow:chuang@bows,chuang:look@shoes] A messenger arrives from the king of Chu, in very good shoes, and bows.
[envoy>chuang e=envoy:pride,chuang:calm d=envoy:raise@kingdom,chuang:drop:net@whole] His Majesty would like to trouble you with the care of his whole kingdom.
[a=chuang,envoy e=chuang:calm,envoy:surprise d=chuang:shake@turn,envoy:cower@even g=list:crown=power~power/coins=money~money/horse=horses~horses] It is the offer every clever man in China dreams of. Power, money, horses. Chuang Tzu doesn't even turn round.
[chuang>envoy e=chuang:cunning,envoy:curious d=chuang:point:envoy@king g=think:chuang/turtle~turtle] I hear the king has a sacred turtle. It has been dead for three thousand years.
-- palace dusk
cast: lord@1200< crowd~crowd_council@420*4
props: box=chest@820,850,1.7
[a=lord,crowd e=lord:pride,crowd:awe d=lord:reach:box@silk,crowd:bow@temple g=think:lord/turtle~box] He keeps it wrapped in silk, in a box, in the temple of his ancestors, and everybody bows to it.
-- river dusk
cast: chuang@660 envoy@1080<
props: brook=stream@960,1085,1 turtle@860,890,1.1
[chuang>envoy e=chuang:curious,envoy:worried d=chuang:reach:envoy@rather m=turtle:walk:960] Tell me. Would that turtle rather be dead and worshipped, or alive, and dragging its tail in the mud?
[envoy>chuang e=envoy:shame d=envoy:bow:chuang@alive] Alive, of course. In the mud.
[chuang>envoy e=chuang:joy,envoy:shocked d=chuang:laugh@tail,envoy:cower@away m=turtle:walk:1300] Then go away! I'm dragging my tail in the mud.
[a=envoy,chuang e=envoy:contempt,chuang:serene d=chuang:lie@nobody out=envoy:walk@climbs p=1 o=hull] The messenger climbs back up the bank in his very good shoes. Nobody important had been in the boat for him to hit.

== A Fish in the Road | No rice in the house
-- town dusk
cast: chuang@560 marquis@1100<
props: bowl@560
[a=chuang,marquis e=chuang:weary,marquis:pride in=chuang:walk d=chuang:hold:bowl@rice,marquis:look:chuang] He paid for that mud. One winter there's no rice, and he has to go to a rich man with an empty bowl.
[marquis>chuang e=marquis:happy,chuang:hope d=marquis:bless:chuang@course g=count:300_gold_pieces~hundred] Of course! In the spring, when my taxes come in, I'll lend you three hundred pieces of gold.
[chuang>marquis e=chuang:cunning,marquis:curious d=chuang:bow:marquis@kind+point@road] How kind. You know, on my way here, I heard a voice calling me from the road.
-- hills day
cast: chuang@560
props: rut=puddle@1000,870,1.7 fish@1000,866,1.3
[a=chuang e=chuang:curious d=chuang:walk:760@fish m=fish:hop@fish] It was a fish, lying in a wheel rut, in an inch of water.
[a=chuang e=chuang:amused d=chuang:kneel:fish@spare m=fish:hop@bucket g=think:chuang/bucket~bucket] Friend, said the fish, could you spare me a bucket of water?
[a=chuang e=chuang:pride d=chuang:stand@course+bless:fish@river m=fish:hop@whole] Of course, I said! In the spring I'll go to the king of the south, and have him send you the whole river.
-- city dusk
cast: chuang@660 marquis@1100<
props: bowl@660 stall=table@900,850,1.2 fish@900,770,1.2
[chuang>marquis e=chuang:cunning,marquis:shame in=fish:pop@fish d=chuang:hold:bowl@spring,marquis:cower@dried p=0.8] And the fish said, in the spring, you'd better look for me on the dried fish stall.
[a=chuang,marquis e=chuang:amused,marquis:amused d=chuang:laugh@joked,marquis:laugh@joked p=1] We aren't told if he got his rice. But even hungry, with a fool in front of him, he didn't shout. He joked.

== The Useless Tree | Good for nothing
-- forest day
cast: shi@420 apprentice@200
props: shrine=tree@1260,850,2.5 ox=oxen@1600,850,1
[a=shi,apprentice e=shi:pride,apprentice:awe in=shi:walk,apprentice:run d=apprentice:run:1000@oak,shi:walk:760 g=count:1000_oxen~thousand m=ox:walk:1540] A master carpenter and his boy pass an oak so wide that a thousand oxen could stand in its shade.
[apprentice>shi e=apprentice:joy,shi:contempt d=apprentice:point:shrine@wood] Master, look! I have never seen so much wood!
[shi>apprentice e=shi:contempt,apprentice:sad d=shi:shake@boat+walk:560@nothing g=list:hull=it_sinks~sinks/chest=it_rots~rots/@elder=good_for_nothing~nothing] Make a boat of it, and it sinks. Make a box, and it rots. That tree is good for nothing.
-- room night
cast: shi@900,850!lie oak@1300<
props: mat@860,862,1.6
[a=shi,oak e=shi:weary,oak:serene in=oak:appear@tree d=shi:sit@tree,oak:look:shi] That night, in a dream, the tree comes to see him.
[oak>shi e=oak:amused,shi:fear d=oak:point:shi@fruit,shi:cower@broken g=list:tree=broken_for_fruit~fruit/pyre=cut_for_timber~timber] The trees with good fruit get their branches broken. The trees with good timber get cut down.
[oak>shi e=oak:pride,shi:shame d=oak:raise@useless t p=1.2] I have worked for centuries at being useless. It has been very useful to me.
-- field dawn
cast: shi@640 apprentice@1000< chuang@1440<
[a=shi,apprentice e=shi:awe,apprentice:happy d=shi:hug:apprentice@quiet,apprentice:look:shi p=0.6] In the morning, the carpenter is very quiet. He has spent his whole life asking only one question about trees.
[chuang>shi e=chuang:amused,shi:curious in=chuang:walk d=chuang:bless:shi@useless t p=1.2] Everybody knows the use of being useful. Nobody knows the use of being useless.

== The Knife That Never Dulled | Cook Ding
-- hall day
cast: ding@760 lord@1400<
props: block=table@1040,850,1.5 ox=beef@1040,750,1.15 knife@760
[a=ding,lord e=ding:calm,lord:curious in=lord:walk d=ding:hold:knife@cook+dance@dance,lord:look:ding] A cook is carving an ox for his lord, and it doesn't look like work. It looks like a dance.
[lord>ding e=lord:awe,ding:calm d=lord:raise@skill] How can anyone have so much skill?
[ding>lord e=ding:calm,lord:curious d=ding:walk:790@three+point:ox@spaces p=0.5] When I began, all I could see was an ox. After three years, I stopped seeing the ox. I saw the spaces.
-- hall dusk
cast: ding@620< lord@1120<
props: block=table@300,850,1.4 ox=beef@300,750,1.05 knife@620
[ding>lord e=ding:amused,lord:surprise d=ding:hold:knife@cook+strike:ox@hacks,lord:raise@month g=list:knife=a_month~month/knife=a_year~year] A bad cook hacks, and he needs a new knife every month. A good one cuts, and he needs a new one every year.
[ding>lord e=ding:serene,lord:awe d=ding:hold:knife@mine,lord:cower@nineteen g=count:19_years~nineteen] I've had mine for nineteen years. The edge is as fresh as the day I bought it.
[ding>lord e=ding:calm d=ding:reach:lord@room t p=1] There is room between the bones. A blade with no thickness goes where there is room.
[a=lord,ding e=lord:joy,ding:shame d=lord:bow:ding@bows,ding:bow:lord@cook p=0.8] And the lord bows to the cook. He had come down for his dinner, and he had been told how to live.
[a=lord,ding e=lord:curious,ding:serene d=ding:walk:840@through,lord:look:ding g=think:ding/hull~boat p=1] It's the empty boat again. There is nothing in it to get hit, so it slips through.

== The Pot and the Song | His wife
-- field dusk
cast: chuang@660 wife@1040<
props: basket@1040
[a=chuang,wife e=chuang:love,wife:love d=wife:hold:basket@shared,chuang:hug:wife@wife p=0.5] But what about the things that really do hit you? Chuang Tzu had a wife, who had shared his mud and his jokes.
[a=chuang,wife e=chuang:grief,wife:serene d=chuang:kneel:wife@died,wife:bless:chuang out=wife:vanish@died p=1.5] And then she died.
-- room dusk
cast: hui@1500 chuang@760!sit
props: pot@850,850,1.5
[a=hui,chuang e=hui:sad,chuang:serene in=hui:walk d=hui:walk:1200@comes,chuang:strike:pot@drumming] His best friend, Hui Shi, comes to weep with him. He finds him on the floor, drumming on a pot, and singing.
[hui>chuang e=hui:shocked,chuang:calm d=hui:point:chuang@old] She grew old with you! Not to cry is bad enough. But singing?
[chuang>hui e=chuang:grief,hui:worried d=chuang:weep@grieve p=0.8] When she died, do you think I didn't grieve, like anyone else?
-- cosmos night
cast: chuang@560 wife@1180<
props: halo=glow@1180,850,1
[chuang>wife e=chuang:calm,wife:serene in=halo:fade@breath,wife:appear@body d=chuang:look:wife g=list:cloud=no_breath~breath/@dancer=a_body~body/baby=a_birth~born] But then I looked back, to before she was born. No breath. No body. Then a change, and there she was.
[chuang>wife e=chuang:love,wife:love d=chuang:reach:wife@change,wife:wave:chuang@winter out=wife:vanish@winter,halo:vanish@winter g=list:lily=spring~spring/sun=summer~summer/tree=autumn~autumn/cloud=winter~winter p=1] Now there is one more change. It goes round, like spring, and summer, and autumn, and winter.
-- mountain dusk
cast: chuang@640 hui@1040<
props: rock@640
[a=chuang,hui e=chuang:serene,hui:grief d=chuang:sit@felt,hui:kneel:chuang@river p=1.2] He never said that he felt nothing. He felt all of it. He just wouldn't shout at the river for being a river.

== The Happiness of Fish | An argument on a bridge
-- river dawn
cast: chuang@700 hui@1120<
props: brook=stream@960,1085,1 f1=fish@520,1000,1.1 f2=fish@1320,1015,1
[a=chuang,hui e=chuang:happy,hui:neutral in=chuang:walk,hui:walk d=chuang:look:f1,hui:walk:1060 m=f1:hop@friends,f2:hop@bridge] Those two friends could argue about anything. One morning, they stop beside a bridge.
[chuang>hui e=chuang:joy,hui:curious d=chuang:point:f1@fish m=f1:hop,f2:walk:1200] Look at them, darting about. That's what makes a fish happy.
[hui>chuang e=hui:contempt,chuang:amused d=hui:point:chuang@fish] You're not a fish. How do you know what makes a fish happy?
[chuang>hui e=chuang:cunning,hui:surprise d=chuang:bow:hui@me] You're not me. How do you know that I don't know?
[a=hui,chuang e=hui:pride,chuang:calm d=hui:raise@proof g=carve:PROVE_IT~proof] Hui Shi wants proof. If you can't prove a thing from the outside, then for him, nobody knows it.
[chuang>hui e=chuang:serene,hui:weary d=chuang:sit@here,hui:shake@river m=f1:hop@here t p=1.2] I know it by standing here, above the river.
-- hills dusk
cast: chuang@700
props: grave=mound@1080,850,1.5
[a=chuang e=chuang:sad in=chuang:walk d=chuang:kneel:grave@grave p=1] Years later, Chuang Tzu stands at his friend's grave, and says that he has nobody left to talk to.
[a=chuang e=chuang:grief d=chuang:weep@miss g=think:chuang/hull~boat p=1] Even an empty boat can miss another boat.

== The Funeral He Refused | Crows and worms
-- forest night fx=fireflies
cast: chuang@760,850!lie apprentice@1180< crowd~crowd_east@1600*6
props: mat@720,862,1.7
[a=chuang,crowd,apprentice e=chuang:weary,crowd:sad,apprentice:grief in=apprentice:walk d=apprentice:kneel:chuang@students,crowd:weep@dying] When Chuang Tzu himself is dying, his students begin to plan a splendid funeral.
[chuang>apprentice e=chuang:amused,apprentice:sad d=chuang:sit@coffin g=list:moon=jade~moon/star=pearls~stars p=0.6] I have the sky for a coffin. The moon is my jade, and the stars are my pearls. What else do I need?
[apprentice>chuang e=apprentice:worried d=apprentice:reach:chuang@crows g=think:apprentice/birds~crows o=apprentice] But master, we're afraid that the crows will eat you.
[chuang>apprentice e=chuang:joy,apprentice:surprise d=chuang:laugh@rob,apprentice:cower@worms p=1] Above the ground, it's the crows. Below the ground, it's the worms. Why rob one to feed the other?
[a=apprentice,crowd,chuang e=apprentice:amused,crowd:amused,chuang:serene d=apprentice:laugh,crowd:laugh,chuang:bless:apprentice@death p=1.2 o=hull] There was nobody in that boat who could be insulted. Not even by death.

== Who Is in Your Boat | Emptying it
-- suburb day
cast: driver@700 wife~townslady@1120<
props: phone@-300,850,1.4
[a=driver,wife e=driver:rage,wife:worried in=phone:pop@message d=driver:hold:phone@message,wife:reach:driver@dare g=think:driver/crown~who o=hull] Now watch your own boat. A message comes in, and somebody inside you jumps up. How dare they? Do they know who I am?
[a=driver e=driver:pride d=driver:raise@name g=list:crown=my_name~name/shield=my_opinions~opinions/chest=my_old_wounds~wounds] He is made of your name, your opinions, and your old wounds. And he is always on duty.
-- railcar night
cast: driver@960!sit
props: bag@1070,850,1
[a=driver e=driver:weary d=driver:hold:bag@insult g=stamp:TEN_YEARS_AGO~ago] He keeps things. An insult from ten years ago is still in the bag, and he takes it everywhere.
[a=driver e=driver:sad d=driver:drop:bag@forgot p=1] The person who said it forgot about it the same evening.
-- zen night
cast: chuang@1040< driver@620
[a=chuang,driver e=chuang:calm,driver:angry d=driver:scream@fight+sit@swallow,chuang:shake@fight] You don't have to fight him. Osho warned that anger you swallow doesn't go away. It goes underground, and waits.
[chuang>driver e=chuang:serene,driver:curious d=chuang:sit@watch,driver:meditate@watch p=1.5] Just watch. Watch who it is that stands up to shout.
-- openair dusk
cast: driver@960,700
props: c1=cloud@420,420,1.6 c2=cloud@1500,360,1.4
[a=driver e=driver:calm d=driver:meditate m=c1:walk:760@heat,c2:walk:1240@words p=1] The heat in the chest. The words in the mouth. The story, how dare they, after everything I've done.
[a=driver e=driver:serene d=driver:meditate m=c1:walk:2300@goes,c2:walk:-400@goes p=1.5] Nobody has to push it away. It comes, and you see it, and it goes.
-- downtown dusk
cast: driver@520 stranger~crowd_modern_5@1120<
[a=stranger,driver e=stranger:rage,driver:calm in=stranger:walk d=stranger:scream@doormat,driver:walk:840@round g=think:driver/hull~boat] It doesn't make you a doormat. An empty boat can still be steered. It can still go round a rock.
[a=driver,stranger e=driver:amused,stranger:surprise d=driver:wave:stranger@missing,stranger:shake@missing p=0.8] There's only one thing missing. The passenger who takes it all personally.

== The Same River | One more time
-- deep dawn fx=fog
cast: boatman@620,800 sleeper@1500,800<!lie
props: hull@620,870,2.5 waves=water@960,1160,1 other=hull@1500,870,2.3
[a=boatman,sleeper e=boatman:calm,sleeper:weary d=boatman:work@rowing] So here is the river again, the next morning. The same fog. The same man, rowing.
[a=boatman,sleeper e=boatman:shocked d=boatman:cower@out m=other:hop@hits,hull:hop@hits p=0.5] And out of the white comes another boat, and it hits him just as hard.
[a=boatman,sleeper e=boatman:angry d=boatman:point:sleeper@somebody p=1.2] But this time, there is somebody in it.
-- sea day fx=fog
cast: boatman@620,800 sleeper@1440,800<!lie
props: hull@620,870,2.5 river=water@960,1160,1 other=hull@1440,870,2.3
[a=boatman,sleeper e=boatman:rage d=boatman:raise@curse p=1] A man, fast asleep. And up comes the heat, and the good old curse is already in his mouth.
[a=boatman e=boatman:surprise d=boatman:look:sleeper g=think:boatman/hull~remembers p=1.2] And then he remembers the empty one, on this same river.
[boatman>sleeper e=boatman:happy,sleeper:shocked d=boatman:wave:sleeper@morning,sleeper:stand@morning] Good morning!
[a=sleeper,boatman e=sleeper:fear,boatman:joy d=sleeper:cower@shouted,boatman:laugh@laughing] The man wakes up, and waits to be shouted at. And he hears somebody laughing.
[a=sleeper,boatman e=sleeper:joy,boatman:joy d=sleeper:laugh@laughs,boatman:wave:sleeper@fog m=other:walk:1700@fog p=1.2] So he laughs too. And the two of them drift apart, into the fog.
-- garden dawn
cast: chuang@960 driver@560
props: creek=stream@960,1085,1 b=hull@1480,1000,1
[a=chuang,driver e=chuang:amused,driver:curious d=chuang:point:b@same,driver:sit@bang p=0.8] The same river. The same boat. The same bang. The only thing that had changed was who was sitting in his.
[a=chuang,driver e=chuang:serene,driver:serene d=chuang:bow:driver@next,driver:bow:chuang@next q=ask:Is_there_really_somebody_in_the_boat? p=2] So the next time something hits you in the fog, look over the side first. Is there really somebody in the boat?
