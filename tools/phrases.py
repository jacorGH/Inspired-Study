# Better wording, or a name, for the descriptive phrases in the who-is-this tables.
# One rule per line:  BOOK chapters:verses | phrase (regular expression) | @entity-id  or  plain words  [| words to quote with the entity]
# '*' means any. The first matching rule wins. Written by hand from the surrounding verses.
import re
RULES = r'''
# --- "one", "some" and "another": say of whom
MAT 8:9 | (?i:another) | one of his soldiers
MAT 13:4 | (?i:some) | the seed that fell by the path
MAT 15:30 | (?i:others) | many other sick people
MAT 18:12 | (?i:one) | the lost sheep
MAT 21:8 | (?i:others) | others in the crowd
MAT 22:5 | (?i:one) | one of the invited guests
MAT 22:35 | (?i:one) | the lawyer
MAT 23:15 | (?i:one) | the convert
MAT 27:47 | (?i:some) | some of the bystanders
MRK 4:4 | (?i:some) | the seed that fell by the path
MRK 9:17 | (?i:one) | the boy’s father
MRK 11:8 | (?i:others) | others in the crowd
MRK 12:5 | (?i:another) | another servant
MRK 14:18 | (?i:one) | one of the twelve
MRK 14:47 | (?i:one) | one of the bystanders (Peter, in John 18:10)
LUK 5:29 | (?i:others) | the other dinner guests
LUK 6:2 | (?i:some) | some of the Pharisees
LUK 7:8 | (?i:another) | one of his soldiers
LUK 7:36 | (?i:one) | @person:Simon.6 | one of the Pharisees
LUK 7:41 | (?i:one) | the first debtor
LUK 8:3 | (?i:others) | the other women
LUK 8:5 | (?i:some) | the seed that fell by the path
LUK 14:20 | (?i:another) | another invited guest
LUK 15:4 | (?i:one) | the lost sheep
LUK 22:47 | (?i:one) | @person:Judas.2 | he that was called Judas
LUK 22:50 | (?i:one) | one of those with Jesus (Peter, in John 18:10)
JHN 3:27 | (?i:one) | a person
JHN 4:38 | (?i:others) | those who worked before them
JHN 5:43 | (?i:another) | someone who comes in his own name
JHN 6:64 | (?i:some) | those who did not believe
JHN 7:44 | (?i:some) | some of the crowd
JHN 11:46 | (?i:some) | some of the Jews
JHN 12:29 | (?i:others) | others in the crowd
JHN 13:29 | (?i:some) | some of the disciples
JHN 15:13 | (?i:one) | a person
JHN 18:26 | (?i:one) | a servant of the high priest
JHN 19:32 | (?i:the other) | the other man crucified with Jesus
JHN 21:18 | (?i:another) | someone else
ACT 1:24 | (?i:one) | the one God has chosen
ACT 2:13 | (?i:others) | others in the crowd
ACT 4:32 | (?i:one) | any of the believers
ACT 15:24 | (?i:some) | the men who had troubled them
ACT 17:4 | (?i:some) | some of the Jews
ACT 17:20 | (?i:some) | these strange teachings
ACT 17:28 | (?i:some) | some of their poets
ACT 19:9 | (?i:some) | those who would not believe
ACT 19:31 | (?i:some) | some of the officials of Asia
ROM 3:3 | (?i:some) | those who did not believe
ROM 14:5 | (?i:one) | each person
1CO 3:4 | (?i:another) | someone else
1CO 4:18 | (?i:some) | those who are puffed up
1CO 8:7 | (?i:some) | those with a weak conscience
1CO 12:11 | (?i:one) | @deity:HolySpirit | that one and the selfsame Spirit
1CO 14:30 | (?i:another) | another person sitting there
PHP 1:15 | (?i:some) | some of the preachers
1TI 1:8 | (?i:one) | anyone
1TI 1:19 | (?i:some) | those who put away a good conscience
1TI 6:10 | (?i:some) | those who coveted money
1TI 6:21 | (?i:some) | those who strayed from the faith
HEB 11:36 | (?i:others) | others who suffered for their faith
HEB 13:2 | (?i:some) | some who welcomed strangers
REV 13:3 | (?i:one) | one of the beast’s heads
REV 13:17 | (?i:one) | anyone
REV 17:10 | (?i:the other) | the king still to come
GEN 2:21 | (?i:one) | one of Adam’s ribs
GEN 10:25 | (?i:the one) | @person:Peleg | the name of one was Peleg
GEN 41:44 | (?i:one) | anyone in Egypt
GEN 42:13 | (?i:the one) | @person:Joseph.10 | one is not
GEN 42:16 | (?i:one) | one of the brothers
GEN 42:27 | (?i:the one) | one of the brothers
GEN 42:32 | (?i:the one) | @person:Joseph.10 | one is not
GEN 44:28 | (?i:the one) | @person:Joseph.10 | the one went out from me
EXO 16:29 | (?i:one) | anyone
EXO 21:18 | (?i:one) | the man who struck him
EXO 21:18 | (?i:his other) | the injured man
EXO 33:20 | (?i:the one) | anyone
NUM 35:30 | (?i:one) | a single witness
DEU 21:15 | (?i:the one) | the loved wife
DEU 21:15 | (?i:the other) | the unloved wife
DEU 25:5 | (?i:one) | the brother who died
JDG 17:5 | (?i:one) | one of Micah’s sons
JDG 19:15 | (?i:one) | anyone in the town
JDG 21:1 | (?i:one) | any of them
1SA 9:3 | (?i:one) | one of the servants
1SA 26:22 | (?i:one) | one of the young men
2SA 1:15 | (?i:one) | one of the young men
2SA 2:21 | (?i:one) | one of the young men
2SA 12:1 | (?i:the other) | the poor man
2SA 14:6 | (?i:the one) | the son who killed his brother
2SA 14:6 | (?i:the other) | the son who was killed
1KI 5:6 | (?i:one) | anyone
1KI 8:46 | (?i:one) | anyone
2CH 6:36 | (?i:one) | anyone
2KI 6:12 | (?i:one) | one of the king’s servants
2KI 10:21 | (?i:one) | anyone
2KI 10:24 | (?i:the one) | the guard who lets a man escape
2KI 17:27 | (?i:one) | one of the priests
2KI 17:28 | (?i:one) | one of the priests
1CH 1:19 | (?i:the one) | @person:Peleg | the name of the one was Peleg
1CH 16:21 | (?i:one) | anyone
PSA 105:14 | (?i:one) | anyone
NEH 11:1 | (?i:one) | one in ten of the people
JOB 21:23 | (?i:one) | a man who dies in full strength
JOB 21:25 | (?i:another) | a man who dies in bitterness
PSA 20:7 | (?i:some) | those who trust in chariots and horses
PSA 27:4 | (?i:one) | one thing
ECC 4:10 | (?i:the one) | one of the two
ECC 4:12 | (?i:the one) | someone alone
ISA 6:3 | (?i:one) | one of the seraphim
ISA 6:6 | (?i:one) | one of the seraphim
ISA 44:5 | (?i:another) | someone else
DAN 7:6 | (?i:another) | the third beast, like a leopard
ZEC 8:21 | (?i:another) | the people of another city
ZEC 11:6 | (?i:the one) | each man
EZK 46:17 | (?i:one) | one of the prince’s servants
# --- questions and "he that" clauses: say who is meant, not just "who"
JHN 15:16 | what | whatever they ask
1KI 4:13 | the Ben of Geber | the son of Geber
PRO 31:(6|7) | (the )?bitter of life | the heavyhearted
JHN 14:13 | what | whatever they ask
JER 30:21 | that | whoever dares to come near
MAT 5:40 | the one willing you | anyone who wants to sue you
MAT 26:51 | one of those | one of those with Jesus (Peter, in John 18:10)
LUK 1:3 | also to me | the writer (traditionally Luke)
JHN 8:25 | what | what he has said from the beginning
ACT 19:40 | not one cause | any cause
ACT 26:22 | than what | what the prophets and Moses foretold
ROM 9:7 | are all children | Abraham’s children
ROM 14:14 | nothing is | nothing
1CO 4:7 | What | what they were given
1CO 15:48 | As | the man of dust
1CO 15:48 | as | the man from heaven
HEB 10:10 | will | God’s will
HEB 10:25 | so much | how close the day is
1PE 1:15 | is holy | @deity:Lord | he which hath called you
REV 1:19 | the things that | the things that are now
REV 5:2 | Who is | whoever is worthy
LEV 13:13 | the disease | the person with the disease
1SA 28:7 | a woman of mistress.* | the medium at Endor
PSA 99:6 | those who called on | those who called on his name
PSA 118:4 | the fear of the LORD | those who fear the LORD
PSA 150:6 | the breath | everything that has breath
ECC 11:6 | this | the morning sowing
ECC 11:6 | that | the evening sowing
ISA 19:7 | is sown of Nile | everything sown by the Nile
ISA 32:11 | at ease | the women at ease
ISA 40:31 | those who wait for | those who wait for the LORD
ISA 50:10 | the fears of the LORD | anyone who fears the LORD
DAN 3:29 | there is | no other god
2PE 3:5 | the one having been composed.* | what God’s word did
1KI 18:17 | that | @person:Elijah | he that troubleth Israel
MAT 6:27 | Who | anyone who worries
MAT 10:26 | the one concealed which | what is covered up
MAT 10:38 | he who | anyone who does not take up his cross
MAT 19:25 | Who | anyone who could be saved
MAT 23:12 | He who | whoever exalts himself
MAT 27:9 | the one having been priced whom | @person:Jesus.2 | him that was valued
MRK 2:7 | Who | whoever can forgive sins
MRK 4:9 | He who | whoever has ears to hear
MRK 7:20 | the one going forth that | what comes out of a person
MRK 9:39 | who | anyone who does a miracle in his name
MRK 10:26 | who | anyone who could be saved
MRK 10:29 | who | anyone who leaves home or family for Jesus
LUK 5:21 | Who | whoever can forgive sins
LUK 8:13 | those who | those on the rocky ground
LUK 8:34 | those feeding them that | the men who fed the pigs
LUK 11:11 | Which | any father among them
LUK 12:25 | Which | anyone who worries
LUK 14:5 | your Which | any one of them
LUK 17:31 | the one who | whoever is on the housetop
LUK 18:26 | who | anyone who could be saved
LUK 22:24 | their which | whichever of them is greatest
JHN 1:33 | whom | @person:Jesus.2 | upon whom thou shalt see the Spirit descending
JHN 6:60 | who | anyone who could accept it
JHN 7:20 | who | whoever is trying to kill him
ACT 15:8 | the heart-knowing.* | @deity:Lord | God, which knoweth the hearts
ROM 3:8 | some that | those who make this claim
ROM 6:2 | the to sin | sin
ROM 10:6 | Who | whoever would go up to heaven
ROM 10:7 | Who | whoever would go down to the deep
ROM 11:35 | who | anyone who gave to God first
1CO 7:24 | that | the situation each was called in
1CO 9:7 | (Who|who) | the worker in the example
GAL 3:10 | Cursed is everyone who | everyone who does not keep the whole law
PHP 1:28 | those opposing you which | those who oppose them
1TI 3:16 | Who | @person:Jesus.2 | manifest in the flesh
2TI 2:2 | the things which | the things he heard from Paul
HEB 1:13 | which | any of the angels
HEB 3:16 | Who | those who heard and rebelled
HEB 3:18 | whom | those who disobeyed
HEB 13:2 | the Of hospitality | hospitality
JAS 3:13 | Who | whoever is wise
JUD 1:22 | those who | those who doubt
REV 6:17 | who | anyone who could stand
REV 13:4 | who | anyone who could fight the beast
REV 15:4 | Who | anyone at all
PRO 14:21 | the one who shows favor to | the one who is kind to the poor
PRO 19:17 | the one who shows favor to | the one who is kind to the poor
PRO 28:7 | the one who associates with | the one who keeps company with gluttons
LAM 1:12 | those you who pass by | those who pass by
# --- New Testament: names behind titles and forms of address
MAT 4:* | the devil | @deity:Satan
LUK 4:* | the devil | @deity:Satan
* *:* | the (devil|Devil|evil one) | @deity:Satan
MAT 26:18 | the Teacher | @person:Jesus.2
MRK 14:14 | the Teacher | @person:Jesus.2
LUK 22:11 | the Teacher | @person:Jesus.2
LUK 1:(11|13|18|19) | (an|the) angel.* | @deity:Gabriel
LUK 2:(33|34|48|51) | his mother | @person:Mary
LUK 2:(33|48) | (his|your) father | @person:Joseph.4
JHN 8:44 | your father | @deity:Satan | your father the devil
MAT 12:(46|47|48|49) | (his|your|my) mother | @person:Mary
MRK 3:(31|32|33|34) | (his|your|my) mother | @person:Mary
JHN 2:* | (the mother of Jesus|his mother) | @person:Mary
JHN 19:(25|26|27) | (his mother|the mother) | @person:Mary
MAT 9:18 | a ruler | @person:Jairus
MAT 26:(62|63|64|65) | the high priest | @person:Caiaphas
MRK 10:(49|50|51) | the blind man | @person:Bartimaeus
ACT 23:(26|33|34|35) | the governor | @person:Felix
ACT 7:(31|32|33) | the Lord | @deity:Lord
REV 2:8 | the First.* | @person:Jesus.2 | the first and the last
REV 21:5 | the one sitting.* | @deity:Lord | he that sat upon the throne
REV 22:* | the Lamb | @person:Jesus.2
MAT 2:9 | the king | @person:Herod
MAT 14:9 | the king | @person:Herod.2
MRK 6:* | the king | @person:Herod.2
ACT 26:26-30 | (O king|the king) | @person:Agrippa
ACT 25:24-26 | O king | @person:Agrippa
MAT 8:2-25 | Lord | @person:Jesus.2
MAT 12:38 | Teacher | @person:Jesus.2
MAT 14:28-30 | Lord | @person:Jesus.2
MAT 15:22-27 | Lord | @person:Jesus.2
MAT 16:22 | Lord | @person:Jesus.2
MAT 17:15 | Lord | @person:Jesus.2
MAT 20:30-33 | Lord | @person:Jesus.2
MAT 22:16-36 | Teacher | @person:Jesus.2
MAT 26:49 | Rabbi | @person:Jesus.2
MRK 12:14-32 | Teacher | @person:Jesus.2
LUK 1:76 | child | @person:John
LUK 1:49 | the Mighty One | @deity:Lord
LUK 2:29 | Lord | @deity:Lord
LUK 2:29 | your servant | @person:Simeon.2
LUK 5:5-12 | (Master|Lord) | @person:Jesus.2
LUK 7:40 | Teacher | @person:Jesus.2
LUK 8:24-45 | Master | @person:Jesus.2
LUK 9:33-61 | (Master|Lord|Teacher) | @person:Jesus.2
LUK 10:17-40 | Lord | @person:Jesus.2
LUK 12:41 | Lord | @person:Jesus.2
LUK 20:21-39 | Teacher | @person:Jesus.2
LUK 19:38 | King | @person:Jesus.2
LUK 5:20 | Man | the paralyzed man
LUK 22:60 | Man | the man who questioned Peter
JHN 1:9 | the Light | @person:Jesus.2
JHN 4:31 | Rabbi | @person:Jesus.2
JHN 8:4 | Teacher | @person:Jesus.2
JHN 11:3-39 | Lord | @person:Jesus.2
JHN 13:14 | the Lord | @person:Jesus.2
JHN 20:2-18 | (the Lord|my Lord) | @person:Jesus.2
JHN 19:26 | Woman | @person:Mary
JHN 13:33 | Little children | his disciples
JHN 21:5 | Children | his disciples
JHN 11:49 | One | @person:Caiaphas
JHN 19:35 | the one having seen | the one who saw it
1JN 5:20 | the true | him that is true
2TH 2:7 | the one restraining.* | the one who holds it back
JHN 13:23 | one | the disciple whom Jesus loved
JHN 5:5 | man | the man who had been ill for thirty-eight years
JHN 4:46 | royal official | a royal official
JHN 9:13 | blind | the man who had been blind
JHN 7:25 | some | some people of Jerusalem
JHN 18:3 | officers | the officers
JHN 11:55 | many | many people
MAT 12:18 | my servant | @person:Jesus.2
MAT 26:14 | one | @person:Judas.2
MAT 3:7 | Brood of vipers | the Pharisees and Sadducees
LUK 3:7 | Offspring of vipers | the crowds who came to be baptized
MAT 12:34 | Offspring of vipers | the Pharisees
MAT 23:33 | Serpents | the scribes and Pharisees
MAT 6:30 | O you of little faith | the people listening ("O ye of little faith")
MAT 8:26 | O you of little faith | his disciples
MAT 16:8 | O you of little faith | his disciples
LUK 12:28 | O you of little faith | his disciples
MAT 17:17 | generation | the people there ("O faithless generation")
LUK 21:5 | some | those asking about the temple
LUK 10:1 | others | the seventy others he sent out
LUK 13:23 | them | the people listening
LUK 12:56 | Hypocrites | the crowds
LUK 15:4 | man | a man with a hundred sheep
MAT 18:12 | man | a man with a hundred sheep
LUK 15:8 | woman | a woman with ten silver coins
LUK 11:5 | Who | anyone listening ("which of you")
LUK 14:28 | Which | anyone listening ("which of you")
LUK 17:7 | Which | anyone listening ("which of you")
LUK 14:1 | one | the Pharisee whose house it was
LUK 14:7 | .* | the invited guests
LUK 17:15 | One | one of the ten lepers
LUK 22:4 | captains | the captains of the temple guard
LUK 22:52 | captains of the temple | the captains of the temple guard
LUK 13:1 | some | some who were there
LUK 9:(59|61) | another | another man
LUK 14:31 | king | a king
LUK 16:25 | Child | the rich man
LUK 4:28 | all of with anger | everyone in the synagogue
LUK 11:(15|16) | (Some|Others) | some of the crowd
LUK 19:(16|18|20) | Lord | the nobleman, now king
LUK 19:20 | the another | another servant
LUK 12:19 | Soul | the rich man himself ("Soul")
LUK 14:19 | another | another guest
LUK 12:16 | Of a man | the rich man
LUK 19:16 | the first | the first servant
REV 7:13 | one | one of the elders
1CO 15:36 | Fool | the one asking ("thou fool")
ROM 9:20 | man | the one arguing with God ("O man")
REV 18:20 | .*heaven | heaven
LUK 16:7 | another | another debtor
LUK 23:39 | criminals | one of the criminals
LUK 7:41 | debtors | the two debtors
LUK 12:13 | one | a man in the crowd
LUK 20:35 | .* | those counted worthy of that age
LUK 6:42 | (Hypocrite|Brother) | whoever finds fault with others
MAT 7:5 | Hypocrite | whoever finds fault with others
MAT 7:22 | Many | many people
MAT 24:10 | many | many people
MAT 8:21 | Another | another disciple
MAT 20:13 | Friend | one of the workers ("friend")
MAT 20:21 | sons | James and John, the sons of Zebedee
MAT 25:20 | the one having received | the servant given five talents
MAT 25:22 | talents | the servant given two talents
MAT 25:24 | the one having received | the servant given one talent
MAT 25:(20|22|24) | Master | their master
MAT 27:48 | one | one of the bystanders
MAT 13:5 | Other | other seeds
MRK 4:(5|8) | other | other seeds
MRK 4:16 | these | those sown on rocky ground
MAT 18:24 | .*debtor.* | a servant who owed ten thousand talents
MAT 19:3 | man | a man
MAT 21:19 | fig tree | a fig tree
MAT 26:7 | fragrant oil | the ointment
MAT 27:52 | saints | the saints who were raised
MRK 1:5 | region | the people of Judea
MRK 5:34 | Daughter | the woman who was healed
MAT 9:22 | daughter | the woman who was healed
LUK 8:48 | Daughter | the woman who was healed
MRK 12:6 | son | his son
MRK 16:12 | two | two of them
MRK 14:4 | some | some of those at the table
MRK 10:46 | the son of Timaeus | @person:Bartimaeus
ACT 1:15 | the number of names | the believers gathered there
ACT 2:29 | the patriarch | @person:David
ACT 3:2 | man | the lame man
ACT 14:8 | man | a crippled man at Lystra
ACT 3:(12|17) | (Men|brothers) | the people of Israel listening
ACT 4:8 | Rulers of the people | the rulers and elders
ACT 4:24 | Sovereign Lord | @deity:Lord
ACT 5:35 | Men | the council
ACT 6:9 | certain of those | some from the synagogue
ACT 7:(2|26) | Men | the council
ACT 7:51 | Stiff-necked | the council ("ye stiffnecked")
ACT 7:42 | O house of Israel | the house of Israel
ACT 7:18 | king | a new king
ACT 9:11 | Tarsus | @person:Paul
ACT 10:27 | many | many people
ACT 11:12 | the man | @person:Cornelius
ACT 11:20 | some | some believers from Cyprus and Cyrene
ACT 12:12 | many | many believers
ACT 13:1 | teachers | the prophets and teachers at Antioch
ACT 13:10 | .*deceit.* | @person:Bar-jesus | full of all subtilty and all mischief
ACT 15:2 | others | the others sent with them
ACT 15:(7|13) | Men | the apostles and elders
ACT 17:18 | Some | some of the philosophers
ACT 17:22 | Men | the men of Athens
ACT 18:24 | A Jew | @person:Apollos
ACT 23:3 | wall | the high priest ("thou whited wall")
ACT 26:10 | many | many of the believers
ACT 27:*  | the centurion | @person:Julius
ACT 28:16 | the centurion | @person:Julius
ACT *:* | Men | the people being spoken to
ROM 2:(1|3) | man | whoever judges others ("O man")
ROM 11:7 | rest | the rest of Israel
ROM 3:12 | All | everyone
ROM 7:2 | married woman | a married woman
ROM 11:21 | branches | the natural branches
ROM 14:2 | One | one person
1CO 7:37 | He who | the one who stands firm
1CO 11:5 | woman | any woman
1CO 13:4 | the love | love
1CO 15:35 | body | the body
2CO 5:4 | the tent | @person:Paul
2CO 10:12 | some | some who commend themselves
EPH 3:8 | the very least.* | @person:Paul | less than the least of all saints
EPH 4:1 | the prisoner | @person:Paul | the prisoner of the Lord
EPH 3:1 | the prisoner.* | @person:Paul | the prisoner of Jesus Christ
PHP 3:18 | Many | many people
1TH 4:4 | each | each of you
2TH 3:11 | some | some in the church
1TI *:* | (my child|man of God|my true child.*) | @person:Timothy
2TI *:* | (my child|my beloved child|beloved child) | @person:Timothy
1TI 1:6 | some | some people
1TI 5:4 | grandchildren | children or grandchildren
TIT 1:4 | .*child.* | @person:Titus
PHM 1:7 | brother | @person:Philemon
PHM 1:20 | brother | @person:Philemon
PHM 1:10 | my child | @person:Onesimus
PHM 1:2 | church | the church in Philemon's house
HEB 1:5 | which | any of the angels
HEB 2:10 | .*archetype.* | @person:Jesus.2 | the captain of their salvation
HEB 12:2 | founder | @person:Jesus.2 | the author and finisher of our faith
HEB 5:1 | high priest | every high priest
HEB 10:11 | priest | every priest
HEB 6:7 | Land | the land
HEB 11:(35|36) | others | others who suffered for their faith
JAS 2:20 | man | the person arguing ("O vain man")
JAS 3:1 | your many teachers | teachers
JAS 4:8 | you double-minded | the readers ("ye double minded")
1PE 1:21 | believe | the readers, who believe through Christ
2PE 2:(1|10) | (false teachers|Bold) | the false teachers
2PE 2:18 | those escaping.* | people just escaping from error
1JN 5:13 | the of God | @person:Jesus.2 | the Son of God
1JN 3:17 | Whoever | whoever has this world's goods
2JN 1:5 | lady | the elect lady
2JN 1:1 | those having known.* | all who know the truth
3JN 1:* | Beloved | @person:Gaius.4
JUD 1:8 | .*dreaming.* | the ungodly intruders ("filthy dreamers")
REV 1:4 | churches | the seven churches
REV 1:13 | One like the Son of Man | @person:Jesus.2 | one like unto the Son of man
REV 14:14 | like the Son of Man | one like the Son of man
REV 2:1 | church | the church in Ephesus
REV 2:8 | the church | the church in Smyrna
REV 2:12 | church | the church in Pergamum
REV 2:18 | church | the church in Thyatira
REV 3:1 | church | the church in Sardis
REV 3:7 | church | the church in Philadelphia
REV 3:14 | church | the church in Laodicea
REV 3:7 | the Holy One | @person:Jesus.2 | he that is holy, he that is true
REV 9:7 | the locusts was | the locusts
REV 17:16 | horns | the ten horns
REV 19:11 | .*sitting.* | @person:Jesus.2 | he that sat upon the white horse
REV 21:9 | one | one of the seven angels
* *:* | (T|t)welve | the Twelve
* *:* | eleven | the Eleven
# --- Genesis to Deuteronomy
GEN 2-3:* | (the|a) man | @person:Adam
GEN 2-3:* | (the|a|his) (woman|wife) | @person:Eve
GEN 4:(1|25) | his wife | @person:Eve
GEN 24:21-61 | the man | Abraham's servant
GEN 24:* | (the|a) (girl|young woman) | @person:Rebekah
GEN 27:* | (his|your|our) father | @person:Isaac
GEN 27:* | (his|my) mother | @person:Rebekah
GEN 33:14 | his servant | @person:Israel
GEN 37:* | (his|their|your) father | @person:Israel
GEN 38:(24|25|26) | the woman | @person:Tamar
GEN 40:* | baked | the chief baker
GEN 42-50:* | (his|their|your) father | @person:Israel
EXO 18:* | (the father-in-law of Moses|his father-in-law) | @person:Jethro
GEN 21:* | my son | @person:Isaac
GEN 22:7 | my father | @person:Abraham
GEN 22:(7|8) | my son | @person:Isaac
GEN 18:3 | my lord | @deity:Lord
GEN 18:12 | my lord | @person:Abraham
GEN 19:2 | my lords | the two angels
GEN 19:34 | my father | @person:Lot
GEN 23:* | my lord | @person:Abraham
GEN 24:18 | my lord | Abraham's servant
GEN 24:* | (my master|his master|my lord) | @person:Abraham
GEN 27:(1|37) | my son | @person:Esau
GEN 27:* | my son | @person:Israel
GEN 27:* | my father | @person:Isaac
GEN 31:(14|16) | our father | @person:Laban
GEN 31:35 | my lord | @person:Laban
GEN 32:(4|5|18) | my lord | @person:Esau
GEN 33:* | (my lord|my brother) | @person:Esau
GEN 35:2 | all | everyone with him
GEN 37:33 | my son | @person:Joseph.10
GEN 39:* | (my master|his master) | @person:Potiphar
GEN 42:38 | my son | @person:Benjamin
GEN 43:29 | my son | @person:Benjamin
GEN 44:5 | my (master|lord) | @person:Joseph.10
GEN 42-44:* | my lord | @person:Joseph.10
GEN 44:32 | my father | @person:Israel
GEN 47:18-25 | my lord | @person:Joseph.10
GEN 45-50:* | my father | @person:Israel
GEN 49:9 | my son | @person:Judah.4
EXO 15:9 | enemy | the enemy
EXO 16:22 | bread of twice | twice as much bread
EXO 28:3 | skilled of heart | the skilled workers
EXO 32:22 | my lord | @person:Moses
EXO 36:8 | skilled of artisans | the skilled workers
LEV 1:2 | any | anyone
LEV 4:27 | a member of any | anyone of the common people
LEV 14:* | the one the one purifying himself | the one being cleansed
LEV 15:13 | the one the one discharging | the man with a discharge
NUM 11:28 | my lord | @person:Moses
NUM 12:11 | my lord | @person:Moses
NUM 25:14 | Israelite | the Israelite man, Zimri
NUM 32:* | my lord | @person:Moses
NUM 36:2 | my lord | @person:Moses
DEU 4:4 | the held fast | the people of Israel
DEU 21:11 | a woman of beautiful of appearance | a beautiful woman
DEU 26:5 | nation | the people of Israel
DEU 26:5 | my father | @person:Israel | my father
EXO 4:23 | my son | the people of Israel
# --- Joshua to Kings
JOS 2:* | the woman | @person:Rahab
RUT 1-3:* | her mother-in-law | @person:Naomi
RUT 3:* | the man | @person:Boaz
RUT 3:* | (a|the) woman | @person:Ruth
RUT 4:* | the kinsman-redeemer | the nearer kinsman
1SA 1:(18|23|26) | the woman | @person:Hannah
1SA 17:* | (the|this) .*Philistine | @person:Goliath
1SA 19:17 | my enemy | @person:David
1SA 21:(4|5|6) | the priest | @person:Ahimelech
1SA 26:18 | his servant | @person:David
2SA 1:* | the young man | the young Amalekite
2SA 11:(2|3|4|5) | (the|a) woman | @person:Bathsheba
2SA 23:1 | the man | @person:David
1KI 1:33 | your lord | @person:David
1KI 17:* | the man of (the )?God | @person:Elijah | the man of God
1KI 20-22:* | (the king|the king of Israel) | @person:Ahab
2CH 18:* | (the king|the king of Israel) | @person:Ahab
2CH 5-9:* | the king | @person:Solomon
2CH 10:* | the king | @person:Rehoboam
2KI 1:* | the man of (the )?God | @person:Elijah | the man of God
2KI 4-8:* | the man of (the )?God | @person:Elisha | the man of God
2KI 13:19 | the man of (the )?God | @person:Elisha | the man of God
2KI 4:(8|13|16|17) | (a|the) woman | the woman of Shunem
2KI 4:(20|22|30) | (his mother|the mother of the child) | the woman of Shunem
2KI 18:* | .*shaqeh | @person:Rabshakeh | the Rabshakeh
ISA 36:* | .*shaqeh | @person:Rabshakeh | the Rabshakeh
DAN 9:21 | the man | @deity:Gabriel
JOS 7:19 | my son | @person:Achan
JOS 5:14 | my lord | the captain of the LORD's host
JDG 4:18 | my lord | @person:Sisera
JDG 6:22 | alas | @person:Gideon
JDG 9:(17|18) | my father | @person:Gideon
JDG 11:35 | my daughter | Jephthah's daughter
JDG 11:36 | my father | @person:Jephthah
JDG 13:(6|8) | the man of the God | the angel, taken for a man of God
RUT 2:13 | my lord | @person:Boaz
RUT *:* | my daughter | @person:Ruth
RUT 3:12 | closer | a nearer kinsman
1SA 1:(15|26) | my lord | @person:Eli
1SA 3:(6|16) | my son | @person:Samuel
1SA 9:5 | my father | @person:Kish
1SA 18:17 | my .*daughter.* | @person:Merab
1SA 20:2 | my father | @person:Saul.2
1SA 20:29 | my brother | David's brother
1SA 9:* | the man of the God | @person:Samuel | the man of God
1SA 16:16 | our lord | @person:Saul.2
1SA 17-28:* | (the king|O king|my lord the king) | @person:Saul.2
1SA 20:30 | son | @person:Jonathan.3
1SA 20:42 | Jonathan | @person:Jonathan.3
1SA 20:42 | David | @person:David
1SA 22:3 | my father | @person:Jesse
1SA 22:12 | my lord | @person:Saul.2
1SA 24:(6|8|10) | (my lord|my master) | @person:Saul.2
1SA 24:11 | my father | @person:Saul.2 | my father
1SA 24:16 | my son | @person:David
1SA 25:* | my lord | @person:David
1SA 26:(17|21|25) | my son | @person:David
1SA 26:(15|16|17|18|19) | (my lord|your lord|the king) | @person:Saul.2
1SA 29:8 | my lord | @person:Achish
2SA 1:10 | my lord | @person:David
2SA 1:26 | my brother | @person:Jonathan.3
2SA 3-24:* | (the king|O king|my lord|our lord|my lord the king|your lord) | @person:David
2SA 11:11 | my lord Joab | @person:Joab
2SA 13:12 | my brother | @person:Amnon
2SA 13:25 | my son | @person:Absalom
2SA 16:11 | my son.* | @person:Absalom
2SA 20:9 | my brother | @person:Amasa
2SA 13:* | my sister | @person:Tamar.2
2SA 18:22 | my son | @person:Ahimaaz.2
2SA 2:15 | (two|ten) | the twelve young men
1KI 1:* | (the king|O king|my lord|our lord) | @person:David
1KI 2-10:* | (the king|O king|my lord) | @person:Solomon
1KI 11:17 | certain | some of the Edomites
1KI 12:1-18 | the king | @person:Rehoboam
1KI 12:26-33 | the king | @person:Jeroboam
1KI 13:* | the king | @person:Jeroboam
1KI 18:(7|13) | my lord | @person:Elijah
2KI 2:19 | my lord | @person:Elisha
2KI 4:(16|28) | my lord | @person:Elisha
2KI 4:39 | one | one of the prophets' sons
2KI 5:3 | my lord | @person:Naaman.3
2KI 5:18 | my master | the king of Syria
2KI 6:12 | my lord | the king of Syria
2KI 5:(20|22) | my master | @person:Elisha
2KI 8:12 | my lord | @person:Elisha
2KI 9:1 | one | one of the prophets' sons
2KI 11:* | the king | @person:Joash.3
2KI 16:* | the king | @person:Ahaz
2KI 17:29 | nation | each nation
2KI 18:17 | rab-saris.* | the Rabsaris
2KI 18-20:* | the king | @person:Hezekiah
2KI 22-23:* | the king | @person:Josiah
2KI 22:5 | the of the doers | the workmen
1CH 21:* | (my lord|the king) | @person:David
2CH 8-9:* | the king | @person:Solomon
2CH 29-32:* | the king | @person:Hezekiah
2CH 32:6 | commanders of military | the military commanders
2CH 34-35:* | the king | @person:Josiah
EZR 8:24 | ten | the priests he set apart
NEH 2:* | (the king|O king) | @person:Artaxerxes
NEH 9:2 | the descent of Israelite | the people of Israel
EST *:* | (the king|O king) | @person:Ahasuerus
GEN 32:11 | my brother | @person:Esau
1KI 2:20 | my mother | @person:Bathsheba
1KI 2:15 | my brother | @person:Solomon
1KI 18:10 | my lord | @person:Ahab
1KI 20:4 | my lord | @person:Ben-hadad
2KI 5:3 | my master | @person:Naaman.3
2KI 8:14 | his master | @person:Ben-hadad
2CH 2:15 | my lord | @person:Solomon
1CH 22:11 | my son | @person:Solomon
PSA 147:5 | our Lord | @deity:Lord
PRO *:* | my son | the young man being taught ("my son")
# --- poetry
PSA 110:* | my Lord | the king David calls "my Lord"
JOB 7:8 | sees | @deity:Lord
JOB 24:15 | the of an adulterer | an adulterer
JOB 24:4 | poor of land | the poor of the land
JOB 41:1 | leviathan | Leviathan
JOB 40:15 | behemoth | Behemoth
PSA 104:26 | leviathan | Leviathan
PSA 72:1 | king | the king
PSA 45:10 | daughter | the king's bride
PSA 107:10 | prisoners of misery | prisoners in misery
PSA 148:3 | stars of shining | the shining stars
PSA 80:1 | the O shepherd | @deity:Lord | Shepherd of Israel
PSA 17:7 | savior | @deity:Lord
PSA 136:3 | the Lord of the lords | @deity:Lord | the Lord of lords
PRO 19:7 | the of one who is poor | the poor man
PRO 9:4 | lacks of sense | those who lack sense
PRO 1:22 | simple | the simple
ECC *:* | teacher | the Preacher
SNG *:* | (my sister|my dove|my darling|my bride|my love|the most beautiful|daughter of prince|my friend|O most beautiful.*|bride).* | the woman in the song
SNG *:* | (my beloved|my lover|your beloved|the one whom .*loves) | the man in the song
# --- the prophets
ISA 5:22 | heroes | those who are heroes at drinking wine
ISA 8:9 | distant of lands | distant lands
ISA 22:2 | city | the city (Jerusalem)
ISA 22:17 | strong man | @person:Shebna | O mighty man
ISA 23:16 | prostitute | the city of Tyre
ISA 33:15 | the one who shuts | the one who lives rightly
ISA 36:(4|13) | rabshakeh | @person:Rabshakeh
ISA 41:2 | righteousness | the one raised up from the east
ISA 41:21 | the king of Jacob | @deity:Lord | the King of Jacob
ISA 47:8 | lover of pleasures | the city of Babylon
ISA 53:11 | righteous | my righteous servant
ISA 54:1 | barren | the barren woman (a picture of Zion)
ISA 54:11 | afflicted | the afflicted city (Zion)
ISA 57:3 | offspring | the unfaithful people
ISA 61:3 | the mourn of Zion | those who mourn in Zion
ISA 63:1 | this | the one coming from Edom
ISA 63:18 | the people of your holy | God's holy people
JER 3:4 | my father | @deity:Lord
JER 3:(6|8) | faithless | faithless Israel
JER 3:7 | treacherous | Judah, her treacherous sister
JER 26:* | the king | @person:Jehoiakim
JER 36:* | the king | @person:Jehoiakim
JER 37-38:* | (the king|my lord) | @person:Zedekiah.3
JER 40:2 | captain of guard | @person:Nebuzaradan
JER 46:20 | beautiful | the land of Egypt
JER 50:32 | arrogant | the city of Babylon
EZK 1:5 | living creatures | the four living creatures
EZK 7:7 | .*inhabitant.* | the people of the land
EZK 16:37 | all | Jerusalem's lovers
EZK 12:14 | all | everyone around him
EZK 17:13 | the family of the royal | the royal son he put on the throne
EZK 19:3 | one | one of her cubs
EZK 19:5 | another | another of her cubs
EZK 22:(3|5) | (city|the unclean of the name) | the city of Jerusalem
EZK 24:9 | the city of the bloody | the city of Jerusalem
EZK 28:16 | cherub | the king of Tyre
EZK 32:30 | princes of north | the princes of the north
EZK 39:17 | birds of every kind of bird | the birds
EZK 44:21 | priest | any priest
EZK *:* | son of man | @person:Ezekiel
DAN 1:10 | my lord | @person:Nebuchadnezzar
DAN 1-4:* | (the king|O king|my lord) | @person:Nebuchadnezzar
DAN 5:* | (the king|O king) | @person:Belshazzar
DAN 6:* | (the king|O king) | @person:Darius.3
DAN 6:26 | god | @deity:Lord
DAN 7:9 | ancient of days | @deity:Lord | the Ancient of days
DAN 7:16 | one | one of those standing there
DAN 7:24 | another | another king
DAN 8:17 | son of man | @person:Daniel.3
DAN 10:(11|19) | man of greatly beloved | @person:Daniel.3 | man greatly beloved
DAN 10:(16|17|19) | my lord | the heavenly messenger
DAN 11:21 | the one who is despicable | a contemptible king
HOS 12:14 | his Lord | @deity:Lord
AMO 7:12 | seer | @person:Amos.3 | O thou seer
MIC 6:10 | house of wicked | the house of the wicked
NAM 3:4 | prostitute | the city of Nineveh
HAB 1:12 | rock | @deity:Lord
HAB 3:3 | Holy | @deity:Lord
ZEC 1-6:* | my lord | the angel speaking with him
* *:* | (the|your) Holy( One)? of Israel | @deity:Lord | the Holy One of Israel
* *:* | (God|GOD|Lord GOD|the Almighty|the Most High) | @deity:Lord
* *:* | (the Lord|my Lord|O Lord|Lord) | @deity:Lord
'''
NTB = set('MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE 1JN 2JN 3JN JUD REV'.split())
R = []
for line in RULES.split('\n'):
    line = line.strip()
    if not line or line[0] == '#': continue
    parts = [x.strip() for x in line.split(' | ')]; loc, pat, out = parts[0], parts[1], parts[2]; quote = parts[3] if len(parts) > 3 else None
    b, _, cv = loc.partition(' '); c, _, v = cv.strip().partition(':')
    def rng(t):
        if t == '*': return None
        m = re.fullmatch(r'\(([\d|]+)\)', t)
        if m: return {int(x) for x in m.group(1).split('|')}
        a, _, z = t.partition('-'); return set(range(int(a), int(z or a) + 1))
    R.append((b, rng(c), rng(v.strip()), re.compile(pat), out, quote, line))
USED = {}
ADJ = set('wicked godless righteous afflicted deceitful ruthless simple poor needy mighty wise foolish senseless hungry humble faithful faithless blameless blind slain aged clean unclean upright proud arrogant escaped captive treacherous crafty evil oppressed innocent rich dead living holy strong weak rebellious stubborn lazy diligent violent insolent guilty perverse'.split())
ANOUN = set('man person woman king priest prophet nation city enemy orphan prostitute adulteress creditor sluggard fool seer lion vine cedar creature male snake animal bird prince body servant slave shepherd warrior soldier judge ruler stranger foreigner widow virgin brother neighbor friend scribe eunuch thief murderer witness messenger watchman hunter potter farmer sower builder field house tree river sheep goat ox donkey horse camel dog eagle serpent mountain hill stone altar gift offering sword'.split())
SAID = {
 'the elect sojourners of the Dispersion of Pontus Galatia Cappadocia Asia': 'the believers Peter is writing to', 'those having obtained a faith through the righteousness of God': 'the believers Peter is writing to',
 'the one entering in by the door shepherd': 'the shepherd of the sheep', 'the one judging another’s servant To the own master': 'the one judging another’s servant', 'the one having been born of God sin': 'the one born of God',
 'the one not loving his brother whom': 'the one who does not love his brother', 'the one sitting on it his name was Death': 'the rider named Death', 'the one having endured to the end he': 'the one who endures to the end',
 'the one not having even that which': 'the one who does not have', 'the one having looked intently into the law perfect that of freedom': 'the one who looks into the perfect law of freedom', 'the one having a part in the resurrection first': 'the one who has a part in the first resurrection',
 'the one having dipped with Me the hand': 'the one who dipped his hand with me', 'the one looking upon a woman in order': 'the one who looks at a woman lustfully', 'the one speaking the glory the own': 'the one who speaks on his own', 'the one eating of Me the flesh': 'the one who eats my flesh',
 'the one not judging himself in what': 'the one who does not condemn himself', 'the governor of under Aretas the king': 'the governor under King Aretas', 'the poor the crippled the lame the blind': 'the poor, the crippled, the lame and the blind', 'the poor the crippled the lame': 'the poor, the crippled and the lame',
 'the poor the crippled': 'the poor and the crippled', 'one of the citizens the country': 'a citizen of that country', 'one of the own household': 'one of his own household', 'the of God': 'the things of God', 'the one loving the of himself wife himself': 'the one who loves his own wife', 'your any': 'any of you',
 'the gate of the on of the south': 'the south gate', 'the young men of the commanders of the provincial': 'the young men of the provincial commanders', 'the officer of the priest of the chief': 'the chief priest’s officer', 'the one O you who dwell': 'the one who dwells there', 'the one O you who do': 'the one who does this',
 'the one O bearer of news': 'the one who brings news', 'the one O watchman': 'the watchman', 'her the lovers': 'her lovers', 'your a third': 'a third of you', 'the in the ambush': 'the men in the ambush', 'the half of the tribe of Manasseh': 'half the tribe of Manasseh', 'the commanders of the men of the war': 'the commanders of the army',
 'those are the ones who came up': 'those who came up', 'the one of one about to perish': 'the one about to perish', 'an one': 'one of them', 'those of tortuous ones': 'the devious', 'the one of one who hears': 'the one who hears', 'the one of one who hated me': 'the one who hated me'}
ODD = [(r'^the one ([\w-]+) (my|our|their|your|his|her)$', r'\2 \1'), (r'^those (\w+) (my|our|their|your|his|her)$', r'\2 \1'), (r'^(is|was|were|are) (?=(the|a|an|all|more|four) )', ''), (r'^the men of the men$', 'the people'), (r'^those of (?=those |the )', ''), (r'^those of (?=shorn )', 'the '), (r'^those the (?!Father)', 'the '), (r'^the one (?=the )', ''), (r'^the one of the one ', 'the one '), (r'^the of (?=(the|a|an|my|your|his|her|their|our) )', ''), (r'^the of (?=\w)', 'the '), (r'\bof the of\b', 'of the'), (r'\bof of\b', 'of')]
def tidy_phrase(p):
    p = re.sub(r'\bthe O (?=\w)', 'the ', p); p = re.sub(r'\ball of the\b', 'all the', p); p = p.replace('the man of the God', 'the man of God').replace('a man of the God', 'a man of God')
    p = re.sub(r'\bangel of (the )?Lord$', 'angel of the LORD', p); p = re.sub(r'^any$', 'anyone', p); p = re.sub(r'^One$', 'one', p)
    if p in SAID: return SAID[p]
    # word-for-word glosses that don't read as English
    for pat, out in ODD: p = re.sub(pat, out, p)
    if p in ADJ: return 'the ' + p
    if p in ANOUN: return ('an ' if p[0] in 'aeiou' else 'a ') + p
    return p
def better(b, c, v, phrase):
    """-> ('e', entity, quoted words) | ('n', words, changed)"""
    for (rb, rc, rv, pat, out, quote, line) in R:
        if rb != '*' and rb != b: continue
        if rc is not None and c not in rc or rv is not None and v not in rv: continue
        if out == '@deity:Lord' and rb == '*' and b in NTB: continue
        if not pat.fullmatch(phrase): continue
        USED[line] = USED.get(line, 0) + 1
        if out[0] == '@': return ('e', out[1:], quote or phrase)
        return ('n', out.replace('("', '(“').replace('")', '”)'), True)
    q = tidy_phrase(phrase)
    return ('n', q, q != phrase)
