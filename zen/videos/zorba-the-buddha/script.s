@id zorba-the-buddha
@title Zorba the Buddha
@channel osho
@order 12
@logline Three monks who laughed in marketplaces, a Zen master who only ate his rice, and a funeral that ended in fireworks. Osho's picture of a whole human being: one who can feast and dance like Zorba, and sit in silence like the Buddha.
#osho osho calm voice=bm_fable:0.84 | Osho | the teacher, the master | The teacher who tells the story | An Indian teacher, 1931 to 1990, who in his later years spoke of a new kind of human being he called Zorba the Buddha. | A long grey beard, a bald crown, a white robe. | Amused, unhurried, very still. | Sits in his chair, one hand moving slowly. | other | Both wings
#hotei monk joy voice=bm_george:0.9 | Old monk | the old monk, the oldest, the eldest monk | The oldest of the three laughing monks | A wandering monk of old China whose name nobody kept. | A shaved head, a patched saffron robe, a round belly. | Delighted by everything, afraid of nothing. | Laughs with his whole body, belly first. | monk | Have the last laugh
#second crowd_monks_2 joy voice=bm_daniel:0.95 | Second monk | the second monk | The second laughing monk | The old monk's companion on the road for thirty years. | A shaved head, a grey robe. | Gentle, mischievous. | Laughs with his eyes shut. | monk | He won the bet
#third crowd_monks_3 joy voice=am_eric:0.95 | Third monk | the third monk, the youngest monk | The third laughing monk | The youngest of the three, still learning how to laugh without a reason. | A shaved head, a brown robe. | Warm, a little shy. | Dances when the others laugh. | monk | How else could we say goodbye
#dazhu zenmaster serene voice=bm_lewis:0.86 | Dazhu | the master, the Zen master | The master who eats his rice | Dazhu Huihai, a Zen master of Tang China, about twelve hundred years ago. | A thin old man in a dark robe. | Plain, amused, completely present. | Eats slowly, answers in few words. | monk | When hungry, eat
#yuan master pride voice=am_michael:0.98 | Yuan | the scholar, the visitor | The scholar who came to test him | A master of the monastery rules, proud of knowing every one of them. | A tall man in a stiff formal robe. | Clever, suspicious, honest in the end. | Bows correctly, frowns often. | seeker | Everybody does that
#rich man worried voice=am_adam:0.97 | The rich man | the rich man, the businessman | The half who only enjoys | A man of our own time who has done everything right. | A good suit, a tired face. | Busy, restless, quietly lost. | Checks his phone, never sits still. | everyman | There must be more than this
#ascetic ascetic angry voice=bm_daniel:0.9 | The hermit | the hermit, the ascetic | The half who only renounces | A man who has given up everything and lives alone on a mountain. | Thin, bearded, in rags. | Severe, holy, joyless. | Sits rigid, frowns at the valley. | seeker | Pleasure is a trap
#viewer teen weary voice=am_puck:1.0 | Viewer | the viewer | You, tomorrow morning | A young person in our own time. | Spiky hair, a red top. | Tired, curious, willing to try. | Wakes up slowly. | seeker | Why not laugh?

== Fireworks | A town in old China, at night
-- town_zen night fx=sparkle
cast: second~crowd_monks_2@760 third~crowd_monks_3@1160< crowd~crowd_east@1560*6
props: pyre@960,850,1.3 fire@960,780,1.0 s1=star@700,260,0.7 s2=star@1260,200,0.8 s3=star@990,140,0.6
[a=crowd,second,third e=crowd:shocked,second:joy,third:joy in=s1:pop@bang d=crowd:cower@bang p=1] A funeral fire is burning in the square of a small town, and from inside it, something goes bang.
[a=crowd,second,third e=crowd:fear,second:joy,third:joy in=s2:pop@red,s3:pop@green d=crowd:cower@green p=0.8] Then again. Red stars, and green stars, climbing out of the flames into the dark.
[a=second,third e=second:joy,third:joy d=second:laugh@laugh,third:laugh@laugh p=1] Two old monks stand beside the pyre and laugh until they can hardly stand.
[a=crowd,second,third e=crowd:amused,second:joy,third:joy d=crowd:laugh@begins p=1.5] And after a long moment of confusion, the whole town begins to laugh with them.
[a=second,third e=second:serene,third:joy d=second:bless:third@prank p=2] The man on the fire was their friend. This was his last prank, and the last thing he ever taught.
[a=second,third,crowd e=second:serene,third:serene,crowd:curious d=third:meditate@understand p=2.5] To understand it, you need a strange idea about what a human being could be.

== Two Halves | Pune, India
-- ashram night fx=fireflies
cast: osho~osho_robe@1100<!sit crowd~crowd_orange@700*6!sit
props: armchair@1100
[a=osho,crowd e=osho:serene,crowd:curious d=osho:sit@sat+bless@talked p=0.8] For many years, a teacher called Osho sat in a chair like this one every evening, and talked to whoever came.
[a=osho,crowd e=osho:amused,crowd:curious d=osho:raise@two p=0.6] He liked to say that humanity had been cut into two halves, and that each half was starving.
[a=osho,crowd e=osho:calm,crowd:curious d=osho:reach@real p=0.6] One half said that only this world is real. Money, food, comfort, and a body to enjoy them with.
[a=osho,crowd e=osho:calm,crowd:surprise d=osho:shake@trap,crowd:bow@trap p=0.8] The other half said that this world is a trap, and real life begins only when you give it up.
[a=osho,crowd e=osho:amused,crowd:amused d=osho:shake@both,crowd:laugh@miserable p=1] He thought both were wrong, and that both were miserable, in exactly opposite ways.
[a=osho,crowd e=osho:calm,crowd:curious d=osho:point@centuries p=0.6] For centuries the religions had taught the second way. The body was a prison. Pleasure was a sin.
[a=osho,crowd e=osho:calm,crowd:shame d=crowd:cower@guilty p=0.8] So people went on enjoying things anyway, and felt guilty every time they did.
[osho>crowd e=osho:amused,crowd:curious d=osho:bless@outside p=0.8] The one who only enjoys becomes rich outside, and poor inside.
[osho>crowd e=osho:calm,crowd:curious d=osho:reach@inside p=1] The one who only renounces becomes rich inside, and forgets how to eat, or sing, or love.
[a=osho,crowd e=osho:serene,crowd:awe d=osho:raise@name g=carve:ZORBA_THE_BUDDHA~zorba p=1.5] So he gave his picture of a whole human being a strange name. Zorba the Buddha.
[a=osho,crowd e=osho:amused,crowd:curious d=osho:bless@novel p=0.8] Zorba comes from a Greek novel. An old workman who dances on the beach when everything he built has fallen down.
[a=osho,crowd e=osho:serene,crowd:serene d=osho:meditate@silence,crowd:meditate@silence p=1.5] The Buddha is the man under the tree, sitting in perfect silence, awake.
[a=osho,crowd e=osho:amused,crowd:joy d=osho:raise@both,crowd:laugh@compromise p=1.5] Osho wanted both in one body. Not a compromise between them. Each of them, completely.

== The Two Hungers | Our own time
-- downtown day
cast: rich@700
props: phone@700 car@1500,850,1
[a=rich e=rich:worried d=rich:hold:phone@half p=0.6] Here is the first half, in a city you know. A man who has done everything right.
[a=rich e=rich:pride d=rich:walk:1200@car p=0.6] The apartment, the car, the holidays, the job that makes his parents proud.
[a=rich e=rich:weary d=rich:hold:phone@scrolling p=0.8] He works twelve hours, and then he relaxes by scrolling through other people's holidays.
[a=rich e=rich:despair d=rich:drop:phone@hole p=1.2] And every night, somewhere between dinner and the next episode, he feels a hole open up in the middle of him.
[a=rich e=rich:determined d=rich:reach@fill p=0.8] He tries to fill it the only way he was taught. Another purchase. Another promotion. Another trip.
[a=rich e=rich:sad d=rich:sit@inside p=1.5] Nobody ever told him that the hole is on the inside, and that nothing from the outside can reach it.
-- cave day
cast: ascetic@900!sit
[a=ascetic e=ascetic:pride d=ascetic:meditate@mountain p=1] And here is the other half. A man who has given everything up, and lives alone on a mountain.
[a=ascetic e=ascetic:angry d=ascetic:shake@betrayal p=0.8] One meal a day, the cold floor of a cave to lie on, and every pleasure counted as a betrayal.
[a=ascetic e=ascetic:contempt d=ascetic:ears@music p=0.8] He is holy, and very serious, and he cannot stand the sound of music from the village below.
[a=ascetic e=ascetic:sad d=ascetic:pray@hungry p=1.2] He is hungry too. His hunger simply faces the other way.
[a=ascetic e=ascetic:weary d=ascetic:meditate@starves p=2] One man starves his soul to feed his body. The other starves his body, and calls it a soul.

== Rice | Tang China, about twelve hundred years ago
-- hall_zen day
cast: dazhu@1060<!sit yuan@700
props: bowl@1060
[a=dazhu e=dazhu:serene d=dazhu:hold:bowl+eat@eating p=0.8] Twelve hundred years ago in China, a Zen master called Dazhu was eating his lunch.
[a=yuan,dazhu e=yuan:pride,dazhu:serene in=yuan:walk@visitor p=0.6] A visitor arrived. He was an expert in the monastery rules, and he had come to see whether this famous master was real.
[yuan>dazhu e=yuan:curious,dazhu:amused d=yuan:bow:dazhu@master] Master, do you still practise? Do you still make an effort on the Way?
[dazhu>yuan e=dazhu:amused,yuan:curious d=dazhu:bless:yuan@certainly p=0.4] Certainly.
[yuan>dazhu e=yuan:curious,dazhu:amused d=yuan:reach:dazhu@how] How?
[dazhu>yuan e=dazhu:serene,yuan:surprise d=dazhu:hold:bowl+eat@hungry p=1] When I am hungry, I eat. When I am tired, I lie down.
[yuan>dazhu e=yuan:angry,dazhu:amused d=yuan:wave@everybody] But everybody does that!
[dazhu>yuan e=dazhu:amused,yuan:curious d=dazhu:shake@no+point:yuan@hundred] No. When they eat, they are not eating. They are thinking of a hundred other things.
[dazhu>yuan e=dazhu:serene,yuan:awe d=dazhu:bless:yuan@difference p=1.5] And when they lie down, they are still arguing with the whole day. That is the difference.
[a=yuan,dazhu e=yuan:awe,dazhu:serene d=yuan:bow:dazhu@quiet out=yuan:walk@away p=1.5] The scholar went away very quiet. The answer had sounded like nothing at all.
[a=dazhu e=dazhu:serene d=dazhu:hold:bowl+eat@rice p=2] Dazhu went back to his rice. Totally. As if nothing else in the universe existed.
[a=dazhu e=dazhu:calm d=dazhu:meditate@lunch o=desk p=1.5] Think of your own lunch today. Eaten at a desk, over a screen, half tasted, already forgotten.
[a=dazhu e=dazhu:serene d=dazhu:hold:bowl@totality p=2] Osho called this totality. Whatever you do, be all of it. That one word is the door between Zorba and the Buddha.

== The Laughing Monks | China, long ago
-- town_zen day
cast: hotei@760 second~crowd_monks_2@560 third~crowd_monks_3@960 crowd~crowd_east@1500*6
[a=hotei,second,third e=hotei:joy,second:joy,third:joy in=hotei:walk,second:walk,third:walk p=0.8] Osho loved to tell an old story about three monks in China whose names nobody remembers.
[a=hotei,second,third e=hotei:joy,second:amused,third:joy d=hotei:laugh@known p=0.6] They were known only as the laughing monks, because laughing was the only thing they ever did.
[a=hotei,second,third e=hotei:joy,second:joy,third:joy d=hotei:laugh@laugh,second:laugh@laugh,third:laugh@laugh p=0.6] They would walk into a market, stand in the very middle of it, and laugh.
[a=hotei,second,third e=hotei:joy,second:joy,third:joy d=hotei:laugh@bellies,second:dance@feet p=0.8] No sermon. No explanation. They held their bellies and laughed from the soles of their feet.
[a=crowd e=crowd:contempt d=crowd:shake@fools p=0.8] At first people stopped and stared, and somebody always said what everyone was thinking. Three fools.
[a=crowd,hotei e=crowd:amused,hotei:joy d=crowd:laugh@corner o=fire p=0.6] But laughter spreads like fire in dry grass. A child would start, then a fishwife, then a soldier in the corner.
[a=crowd,hotei,second,third e=crowd:joy,hotei:joy,second:joy,third:joy d=crowd:dance@market p=1] Within an hour, the whole market would be laughing, and nobody could have told you why.
[a=hotei,second,third e=hotei:serene,second:joy,third:joy out=hotei:walk,second:walk,third:walk@next p=1] And at the height of it, the three would quietly pick up their bundles and walk on to the next town.
[a=crowd e=crowd:serene d=crowd:meditate@thinking p=2] Osho said that for one hour, nobody in that market was thinking. And that hour did more for them than a hundred sermons.

== The Bet | A village, years later
-- forest dusk
cast: hotei@960!lie second~crowd_monks_2@700 third~crowd_monks_3@1220< crowd~crowd_east@1640*5
[a=hotei,second,third e=hotei:serene,second:joy,third:joy d=second:kneel:hotei@died p=1] Years later, in a village at the edge of a forest, the oldest of the three died quietly in the night.
[a=crowd e=crowd:grief d=crowd:pray@weep p=0.8] The villagers gathered to weep. Now, at last, they thought, the other two will have to be serious.
[a=second,third e=second:joy,third:joy d=second:laugh@laughing,third:dance@dancing p=0.8] Instead the two old monks were laughing and dancing around the body, as if it were a wedding.
[a=crowd e=crowd:angry d=crowd:point:second@shame p=0.6] The village was shocked, and said so. Had these men no shame at all?
[second>crowd e=second:joy,crowd:surprise d=second:dance@bet] For thirty years the three of us had a bet. Which one of us would go first?
[second>crowd e=second:amused,crowd:curious d=second:point:hotei@won+laugh@defeat] He won. We are laughing at our own defeat.
[third>crowd e=third:serene,crowd:awe d=third:bless:hotei@goodbye p=1.5] And he laughed with us for thirty years. How else could we say goodbye to him?
[a=second,third,crowd e=second:serene,third:serene,crowd:curious d=second:reach:hotei@wishes p=0.8] Then they told the village his last wishes. Don't wash my body. Don't change my clothes.
[a=second,third,crowd e=second:amused,third:amused,crowd:surprise d=third:shake@dust p=1.5] I was never dirty, he had told them. I laughed my whole life. No dust could stick to me.

== The Last Laugh | That night
-- town_zen night fx=sparkle
cast: second~crowd_monks_2@760 third~crowd_monks_3@1160< crowd~crowd_east@1560*6
props: pyre@960,850,1.3 fire@960,780,1.0 s1=star@700,260,0.7 s2=star@1260,200,0.8 s3=star@990,140,0.6
[a=second,third,crowd e=second:serene,third:serene,crowd:sad d=crowd:bow@pyre p=1] So they carried him into the square in his old clothes, laid him on the pyre, and set it alight.
[a=crowd e=crowd:grief d=crowd:pray@silent p=1.5] The town stood around it, silent, waiting for the sadness to begin.
[a=crowd e=crowd:shocked in=s1:pop@bang d=crowd:cower@bang p=0.6] And then the fire went bang.
[a=crowd,second,third e=crowd:surprise,second:joy,third:joy in=s2:pop@red,s3:pop@gold p=0.8] Red stars, and green, and gold. The old man had filled his clothes with fireworks.
[a=second,third e=second:joy,third:joy d=second:laugh@joke,third:laugh@joke p=0.8] He had planned his own funeral as a joke. And the joke was on death.
[a=crowd,second,third e=crowd:joy,second:joy,third:joy d=crowd:laugh@everybody p=1] Somebody laughed. Then everybody did. A whole town, around a burning body, laughing until the tears came.
[a=second,third e=second:serene,third:serene d=second:bless:third@lesson p=1.5] That was his last lesson. Death is not the opposite of life. It is the last thing life does.
[a=second,third,crowd e=second:serene,third:awe,crowd:serene d=third:meditate@celebration p=2.5] And if a life has been a celebration, why should its last moment be anything else?

== Two Wings | Pune, India
-- ashram night fx=fireflies
cast: osho~osho_robe@1100<!sit crowd~crowd_orange@700*6!sit
props: armchair@1100
[a=osho,crowd e=osho:amused,crowd:joy d=crowd:laugh@laughed p=1] When Osho told that story, his listeners usually laughed. And then they went very quiet.
[a=osho,crowd e=osho:calm,crowd:curious d=osho:shake@sickness p=0.8] He thought seriousness was a sickness that religion had mistaken for holiness.
[osho>crowd e=osho:amused,crowd:amused d=osho:raise@prayer,crowd:laugh@faces p=0.8] A real laugh is closer to prayer than a thousand long faces in a temple.
[a=osho,crowd e=osho:serene,crowd:curious d=osho:bless@wings p=1] Meditation and celebration were, for him, the two wings of one bird.
[osho>crowd e=osho:amused,crowd:amused d=osho:shake@circles,crowd:laugh@circles p=1] With one wing you can flap as hard as you like. You will only go round in circles.
[a=osho,crowd e=osho:calm,crowd:curious d=osho:point@city p=0.8] The rich man in the city has one wing. The hermit in the cave has the other.
[osho>crowd e=osho:calm,crowd:shame d=osho:reach@animal p=0.8] Zorba without the Buddha becomes a hungry animal. Always eating, never full.
[osho>crowd e=osho:calm,crowd:surprise d=osho:shake@ghost p=0.8] The Buddha without Zorba becomes a pale ghost. Always holy, never alive.
[a=osho,crowd e=osho:joy,crowd:joy d=osho:bless@fly,crowd:dance@wedding p=1] Together, they fly. You can work, and cook a good meal, and dance at your daughter's wedding.
[a=osho,crowd e=osho:serene,crowd:serene d=crowd:meditate@silence,osho:meditate@silence p=1.5] And you can sit in silence for an hour, watch your own breathing, and know that you are more than this body.
[osho>crowd e=osho:serene,crowd:awe d=osho:bless@totally p=1.5] Not one or the other. Both, totally. Laugh totally. And when it is time to be silent, be totally silent.
[a=osho,crowd e=osho:amused,crowd:amused d=osho:raise@rice,crowd:laugh@rice p=2] That is all Dazhu meant about his rice. And all the old monk meant with his fireworks.

== Tomorrow Morning | Your room
-- bombayflat dawn
cast: viewer@920!lie
props: bed@920,850,1.3
[a=viewer e=viewer:weary d=viewer:lie@wake p=0.8] Osho gave people a simple practice for this, and it costs nothing. Tomorrow morning, when you wake up, don't get up yet.
[a=viewer e=viewer:calm d=viewer:raise@stretch p=0.8] Before you open your eyes, stretch the way a cat stretches. Every muscle, slowly.
[a=viewer e=viewer:joy d=viewer:laugh@laugh p=1] Then laugh. For no reason at all. Three minutes. Five, if you can.
[a=viewer e=viewer:amused d=viewer:sit@ridiculous+laugh@ridiculousness p=1] It will feel ridiculous. Good. The ridiculousness is the joke, and soon you will be laughing at that.
[a=viewer e=viewer:happy d=viewer:stand@tone p=0.8] The first thing you do sets the tone of the day. Begin it with laughter, and the day tends to follow.
[a=viewer e=viewer:calm d=viewer:sit@breakfast p=0.8] At breakfast, only eat. Taste every mouthful, the way Dazhu tasted his rice.
[a=viewer e=viewer:serene d=viewer:meditate@evening p=1.5] And in the evening, sit for ten minutes doing nothing at all, and let the day settle.
[a=viewer e=viewer:serene d=viewer:lie@wings p=2] That is both wings. A small Zorba in the morning. A small Buddha at night.

== The Road | At first light
-- hills dawn
cast: second~crowd_monks_2@900 third~crowd_monks_3@640
[a=second,third e=second:joy,third:joy in=second:walk,third:walk p=1] Somewhere on a road in old China, two monks are walking to the next town, one fewer than before.
[a=second,third e=second:joy,third:joy d=second:laugh@laughing,third:laugh@laughing p=1] They are still laughing. They knew something the rest of us spend our whole lives forgetting.
[a=second,third e=second:serene,third:serene d=second:bless:third@feast o=table p=1.5] Life is not an exam you are taking. It is a feast you have been invited to.
[a=second,third e=second:amused,third:serene d=third:meditate@ask p=1.5] So here is the question they would leave you with, if they ever stopped laughing long enough to ask it.
[a=second,third e=second:serene,third:serene q=ask:When_did_you_last_laugh_for_no_reason? p=3] When did you last laugh for no reason at all?
