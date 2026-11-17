# RQ1 cases: bge-reranker-base on results/rerank_per_query_title.csv

Breaks (retriever had a relevant passage at rank 1, bge-reranker-base does not): 51. Fixes: 129 (random sample of 30 shown).

## Breaks

### BREAK | id 4382392 | occupation

**Q:** What is Henry Feilden's occupation?  
**Answers:** politician, political leader, political figure, polit., pol  
**Gold page:** Henry Feilden (Conservative politician) | pop 58  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant, gold page] score 2.805: *Henry Feilden (Conservative politician)* | Henry Master Feilden (21 February 1818 – 5 September 1875) was an English Conservative Party politician.
- **bge-reranker-base top-1 (retriever pos 5)** [not relevant] score 4.250: *Henry Wemyss Feilden* | Colonel Henry Wemyss Feilden, CB (6 October 1838 – 8 June 1921) was a British Army officer, Arctic explorer and naturalist.

Why (fill in): 

---

### BREAK | id 2062111 | occupation

**Q:** What is Kazuyoshi Sekine's occupation?  
**Answers:** playwright, dramatist, playwrite, scriptwriter  
**Gold page:** Kazuyoshi Sekine | pop 72  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant, gold page] score 7.765: *Kazuyoshi Sekine* | Kazuyoshi Sekine (関根和美 Sekine Kazuyoshi), also known as Kazumi Sekine, is a Japanese film director, a dramatist, and a movie producer and the president of Sekine Production production company (関根プロ). He mainly directs movies produced by independent film studios. He is married to the actress Izumi Ak ...
- **bge-reranker-base top-1 (retriever pos 8)** [not relevant] score 8.279: *Gen Sekine* | in his twenties, Sekine started breeding dogs, for which he later earn celebrity status in the industry for popularizing the Alaskan Malamute breed in the country. Some claim sources claim that he was also responsible for the boom of Siberian Huskies. Sekine originally ran a pet shop and animal leas ...

Why (fill in): 

---

### BREAK | id 3930846 | occupation

**Q:** What is Domingo Eyzaguirre's occupation?  
**Answers:** politician, political leader, political figure, polit., pol  
**Gold page:** Domingo Eyzaguirre | pop 47  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 3

- **Retriever top-1** [relevant, gold page] score -1.110: *Domingo Eyzaguirre* | Domingo de Eyzaguirre y Arechavala (July 17, 1775 – April 22, 1854) was a Chilean politician and philanthropist. He was born in Santiago, Chile, the son of the Basque Domingo Eyzaguirre Escutasolo and of María Rosa de Arechavala y Alday. He studied in the seminary of his native City, and showed rema ...
- **bge-reranker-base top-1 (retriever pos 4)** [not relevant, gold page] score 1.819: *Domingo Eyzaguirre* | classes than to his own pecuniary interest. He improved the yield of some of the poorest lands by his knowledge of chemistry, introduced modern agricultural implements, and, by giving his laborers better than the accustomed wages and caring for their moral and material welfare, soon assembled a colo ...

Why (fill in): 

---

### BREAK | id 2827342 | occupation

**Q:** What is Guillem Ramon de Gironella's occupation?  
**Answers:** troubadour  
**Gold page:** Guillem Ramon de Gironella | pop 63  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant, gold page] score -0.267: *Guillem Ramon de Gironella* | Cor es de bos aips complida ; deu esser enantida ; sa valors, s'ap si m'acueill; ; enquer n'er meils que d'Enida ; can Erecs l'ac enrequida, ; quar mais la tem e l'am meils. Guillem Ramon de Gironella was a late thirteenth-century Catalan troubadour. His poetry, while difficult, is highly original a ...
- **bge-reranker-base top-1 (retriever pos 2)** [not relevant, gold page] score 0.415: *Guillem Ramon de Gironella* | (lord of Gironella), but Guillem Ramon was not the feudal lord of Gironella nor even a nobleman, but a cleric. Whether Cerverí was confused or Guillem Ramon only took up his clerical career late in life is not known. In two of his cansos&mdash;"Gen m'apareill" and "La clara lutz del bel jorn"&mdash; ...

Why (fill in): 

---

### BREAK | id 6445857 | place of birth

**Q:** In what city was Xue Fei born?  
**Answers:** Beijing, Peking, Beiping, Peiping, Yanjing, Zhongdu  
**Gold page:** Xue Fei (footballer) | pop 65  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 4

- **Retriever top-1** [relevant] score -6.064: *Xue Jiye* | Xue Jiye (born in 1965 in Dalian, Liaoning) is a Chinese painter and sculptor. He graduated from Guangzhou Academy of Fine Arts in 1988 and currently lives and works in Beijing. Xue Jiye and his work have been featured in various art exhibitions both in China and abroad, including the Guangdong Art  ...
- **bge-reranker-base top-1 (retriever pos 10)** [not relevant] score 0.802: *Xie Fei (politician)* | Xie, a Hakka, was born in Hekou Town, Lufeng County, Guangdong Province. He secretly participated in the Communist Party's activities in 1947, and joined Communist Party of China in July 1949. In 1955, he was appointed as a member of CPC's Lufeng County Standing Committee, and the director of its pr ...
- **First relevant under bge-reranker-base (rank 4, retriever pos 5)** score -2.861: *Xue Zizheng* | Xue was born in Lirang Town of Liangshan County in Sichuan Province of China in 1905, which was during the Qing Dynasty. In his early years, he studied at school in Wuchang and Nanjing. He is a graduate of Shanghai University, Communist University of the Toilers of the East, and Lenin Military-Polit ...

Why (fill in): 

---

### BREAK | id 2415819 | place of birth

**Q:** In what city was Pierre-Yves Barré born?  
**Answers:** Paris, City of Light, Paris, France  
**Gold page:** Pierre-Yves Barré | pop 57  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 6

- **Retriever top-1** [relevant] score -5.886: *François Poullain de la Barre* | François Poullain de la Barre was born on July 1647 in Paris, France, to a family with judicial nobility. He added "de la Barre" to his name later in life. After graduating in 1663 with a master of arts, he spent three years at the College of Sorbonne where he studied theology. In 1679, he became an ...
- **bge-reranker-base top-1 (retriever pos 2)** [not relevant] score 4.131: *Barré (automobile)* | Barré was born in Cholet on 25 June 1864, but in 1888 relocated to nearby Parthenay, where he worked as a gunsmith. Six years later he moved again, establishing himself in 1894 at Niort in the rue Ricard Il, as a manufacturer and renter of cycles. France was in the middle of a massive cycling boom,  ...

Why (fill in): 

---

### BREAK | id 2471916 | place of birth

**Q:** In what city was Louis Joseph Troost born?  
**Answers:** Paris, City of Light, Paris, France  
**Gold page:** Louis Joseph Troost | pop 77  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 3

- **Retriever top-1** [relevant] score -0.340: *Gerard Troost* | Troost was born in Den Bosch, Netherlands, to Anna Cornelia (Van Heeck) and Everardus Josephus Troost. He received the degree of Doctor of Medicine from the University of Leyden, and of Master in Pharmacy, in 1801, from the University of Amsterdam. After a brief practice at Amsterdam and the Hague,  ...
- **bge-reranker-base top-1 (retriever pos 2)** [not relevant] score 3.550: *Troost* | Axel Troost (born 1954), German politician ; Benoist Troost (1786–1859), Dutch-born physician, publisher and community leader in Kansas City, Missouri. ; Named after him: Troost Avenue, a major north-south street in Kansas City, Missouri ; Cornelis Troost (1697–1750), Dutch painter ; Gerard Troost ( ...

Why (fill in): 

---

### BREAK | id 6113871 | place of birth

**Q:** In what city was Vitaliy Sobko born?  
**Answers:** Kharkiv, Kharkov, Chárkiv, Harkov, Khar'kov, Kharkoff  
**Gold page:** Vitaliy Sobko | pop 60  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 4

- **Retriever top-1** [relevant, gold page] score 2.467: *Vitaliy Sobko* | Vitaliy Sobko began his football career in Metalist Youth in Kharkiv. He transferred to FC Kremin Kremenchuk during 2009 winter transfer window.
- **bge-reranker-base top-1 (retriever pos 2)** [not relevant, gold page] score 6.588: *Vitaliy Sobko* | Vitaliy Ivanovych Sobko (Віталій Іванович Собко; born 27 July 1987) is a Ukrainian football midfielder.

Why (fill in): 

---

### BREAK | id 3680895 | genre

**Q:** What genre is Chaotic?  
**Answers:** novella  
**Gold page:** Chaotic (novella) | pop 55  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant, gold page] score 3.140: *Chaotic (novella)* | Chaotic, part of the Women of the Otherworld series, is a novella written by Kelley Armstrong. It was published in an anthology of supernatural-themed novellas, called "Dates From Hell." This novella takes place between Haunted and Broken in the Women of the Otherworld series.
- **bge-reranker-base top-1 (retriever pos 2)** [not relevant] score 8.734: *Chaotic (TV series)* | Chaotic is an animated science fantasy television series produced by 4Kids Entertainment. It was animated by Canadian studio Bardel Entertainment for season 1 and South Korean studio Dong Woo Animation for season 2 and 3. It is based on the Danish trading card game of the same name. Much of the plot ...

Why (fill in): 

---

### BREAK | id 6275770 | genre

**Q:** What genre is Bridge?  
**Answers:** J-pop, Japanese pop, jpop  
**Gold page:** Bridge (Speed album) | pop 66  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant, gold page] score -1.839: *Bridge (Speed album)* | Bridge is an album by J-pop girlband Speed, released on November 27, 2003. This album was released as part of the "Save the Children" charity project in 2003. It contains their new singles Be My Love and Walking In the Rain/Stars to Shine Again. The album is unique in that it is produced by differen ...
- **bge-reranker-base top-1 (retriever pos 9)** [not relevant] score -1.514: *The Bridge (Letter Kills album)* | The Bridge is the debut and only studio album by American punk-emo band Letter Kills. Produced by Jim Wirt, the album was released on July 2, 2004 through Island Records. It peaked at number 130 on the Bill top 200 albums chart, but spawned no hit singles. When the group started working on a follow  ...

Why (fill in): 

---

### BREAK | id 5998755 | country

**Q:** In what country is Tina?  
**Answers:** United States of America, the United States of America, America, U.S.A., USA, U.S.  
**Gold page:** Tina, West Virginia | pop 50  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant] score 1.415: *This Is Not Art* | This Is Not Art (TiNA) is a national festival of new media and arts organized in Newcastle, New South Wales, Australia each year over the October long weekend since 1998. TiNA is dedicated to the work and ideas of artistic communities not generally included in other major Australian arts festivals o ...
- **bge-reranker-base top-1 (retriever pos 4)** [not relevant] score 1.789: *Tina (singer)* | Tina (born Martina Csillagová; 11 March 1984) is a Slovak singer. She won the Best Female Singer prize at the Slávik Awards in 2011 and 2012. Tina co-hosted the 2011 edition of Czech/Slovak television series SuperStar alongside Leoš Mareš. She returned to host alongside Mareš in the first two series ...

Why (fill in): 

---

### BREAK | id 3785558 | country

**Q:** In what country is Cora?  
**Answers:** United States of America, the United States of America, America, U.S.A., USA, U.S.  
**Gold page:** Cora, West Virginia | pop 79  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 3

- **Retriever top-1** [relevant] score 4.050: *Committee for Relevant Art* | Committee for Relevant Art (CORA) is a Nigerian not for profit platform of artists, art critics and aficionados, and a publisher. The members describe themselves as cultural landscapists, and focus on social involvement and debate of cultural issues. The organization was founded on June 2, 1991, by  ...
- **bge-reranker-base top-1 (retriever pos 4)** [not relevant] score 7.412: *Cora (hypermarket)* | Cora is a retail group of hypermarkets of Belgian origin located in France and elsewhere in Europe. Cora was founded in 1974 by the supermarket holding Louis Delhaize Group after taking over three Carrefour hypermarkets located in Belgium. These three were originally established around 1969 as a joi ...

Why (fill in): 

---

### BREAK | id 428077 | country

**Q:** In what country is Rafael Erich's cabinet?  
**Answers:** Finland, Republic of Finland, Finnia, Land of Thousand Lakes, fi, Suomi  
**Gold page:** Erich Cabinet | pop 53  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant] score -7.430: *Second presidency of Alan García* | Pinilla to go to the Ministry of Women and another for Luis Alva Castro go to the Ministry of Defense of Peru, but also speculated that Mercedes Cabanillas take that position. However, on 19 December were announced ministerial changes and changes were 6, 2 rotations and four new ministers, who swore ...
- **bge-reranker-base top-1 (retriever pos 2)** [not relevant] score -5.165: *Luis Arce* | Sixteen members of the ministerial cabinet were inaugurated on 9 November. Arce's cabinet comprises thirteen men and four women. A Minister of Energy remained unappointed until 13 November when the position was merged with that of Minister of Hydrocarbons. Both Ministries are managed by Franklin Mol ...
- **First relevant under bge-reranker-base (rank 2, retriever pos 8)** score -5.868: *List of foreign ministers in 2014* | Argentina - Héctor Timerman (2010–2015) ; Bolivia - David Choquehuanca (2006–2017) ; Brazil - Luiz Alberto Figueiredo (2013–2015) ; Chile - ; Alfredo Moreno Charme (2010–2014) ; Heraldo Muñoz (2014–2018) ; Colombia - María Ángela Holguín (2010–2018) ; Ecuador - Ricardo Patiño (2010–2016) ; Guyana -  ...

Why (fill in): 

---

### BREAK | id 425031 | country

**Q:** In what country is El Carmen Rivero Tórrez?  
**Answers:** Bolivia, Plurinational State of Bolivia, bo, bol, 🇧🇴, Republic of Bolivia  
**Gold page:** El Carmen Rivero Tórrez | pop 64  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 4

- **Retriever top-1** [relevant] score -3.163: *El Carmen Airport* | El Carmen Airport is an airport serving the Bobonaza River village of Montalvo in Pastaza Province, Ecuador. The runway is within a bend of the river, and approaches to either end will cross the water. The Montalvo-El Carmen non-directional beacon (ident: MTL) is located near the runway.
- **bge-reranker-base top-1 (retriever pos 5)** [not relevant] score -0.932: *El Carmen, Chile* | According to the 2002 census of the National Statistics Institute, El Carmen spans an area of 664.3 sqkm and has 12,845 inhabitants (6,567 men and 6,278 women). Of these, 4,426 (34.5%) lived in urban areas and 8,419 (65.5%) in rural areas. The population fell by 9.3% (1316 persons) between the 1992  ...

Why (fill in): 

---

### BREAK | id 1949764 | country

**Q:** In what country is Tegher?  
**Answers:** Armenia, Republic of Armenia, 🇦🇲, ARM, AM  
**Gold page:** Tegher, Armenia | pop 93  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant] score 2.953: *Tegher Monastery* | Tegher Monastery (Տեղեր or Տեղերի Վանք; also Tegheri Vank) is an early 13th-century Armenian monastery and church located on the southeastern slopes of Mount Aragats near the modern village of Tegher, and across the gorge from the village of Byurakan in the Aragatsotn Province of Armenia. It was bui ...
- **bge-reranker-base top-1 (retriever pos 10)** [not relevant] score 3.235: *Direction Generale de L'Hydraulique et de l'Electrification Rurales* | Direction Generale de L'Hydraulique et del'Electrification Rurales (DGHER) is a hydraulic and electricity scheme in Burundi. Also known as Direction Generale de l'Hydraulique et des Energies Rurales, the World Bank has been involved with the funding.

Why (fill in): 

---

### BREAK | id 1918483 | country

**Q:** In what country is New York State Route 157?  
**Answers:** United States of America, the United States of America, America, U.S.A., USA, U.S.  
**Gold page:** New York State Route 157 | pop 78  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant] score -7.475: *New York State Route 155* | New York State Route 155 (NY 155) is a 16.85 mi state highway located entirely within Albany County in the Capital District of New York. The western terminus of the route is at NY 85A in Voorheesville. The eastern terminus is at NY 32 in Watervliet. NY 155 mainly serves as a connection to the Albany ...
- **bge-reranker-base top-1 (retriever pos 10)** [not relevant] score 3.663: *List of highways numbered 157* | Ellipse sign 157.svg New Jersey Route 157 ; New Mexico 157.svg New Mexico State Road 157 ; NY-157.svg New York State Route 157 ; NY-157A.svg New York State Route 157A ; NC 157.svg North Carolina Highway 157 ; PA-157.svg Pennsylvania Route 157 ; South Carolina 157.svg South Carolina Highway 157 ; Sec ...
- **First relevant under bge-reranker-base (rank 2, retriever pos 6)** score -0.410: *New York State Route 155* | Trails Golf Course and past several housing developments before reaching the center of the hamlet, where it crosses US 20 (Western Avenue). At this junction, maintenance jurisdiction switches from the New York State Department of Transportation to Albany County, and the route becomes concurrent with ...

Why (fill in): 

---

### BREAK | id 5614172 | country

**Q:** In what country is Robinson?  
**Answers:** United States of America, the United States of America, America, U.S.A., USA, U.S.  
**Gold page:** Robinson, Minnesota | pop 79  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant] score -2.608: *Expeditie Robinson* | Expeditie Robinson is a popular reality television program in the Netherlands and Flanders (Belgium) that debuted in 2000. It was the second production worldwide of a format first shown in Swedish TV in 1997. The format, most notable under the title Survivor, has since then also been produced in man ...
- **bge-reranker-base top-1 (retriever pos 6)** [not relevant] score -1.840: *Sozhasingarayer Robinson* | Sozhasingarayer Robinson , also widely known as simply S. Robinson (born 23 June 1980 in Pondicherry, India) is a professional Indian basketball player. He currently plays for the Tamil Nadu Basketball Team which competes in the India National Cup.
- **First relevant under bge-reranker-base (rank 2, retriever pos 3)** score -1.887: *Robinsonekspedisjonen* | Robinsonekspedisjonen is a popular Norwegian reality television program debuting in 1999. In the fall of 1998 TV3 purchased the broadcast rights to air their own version of Expedition Robinson. Norway was one of the first countries to adopt the Robinson format following its success in both Sweden an ...

Why (fill in): 

---

### BREAK | id 2100090 | country

**Q:** In what country is Donji Matejevac?  
**Answers:** Serbia, 🇷🇸, Republic of Serbia, Republika Srbija, rs, Srbija  
**Gold page:** Donji Matejevac | pop 78  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 3

- **Retriever top-1** [relevant] score -7.382: *Donji Milanovac* | Donji Milanovac is a town in eastern Serbia. It is situated in the Majdanpek municipality, in the Bor District. It is located on the right bank of Lake Đerdap on the Danube. The population of the town is 2,410 people (2011 census). Its name means "Lower Milanovac" (there is an Upper Milanovac, as we ...
- **bge-reranker-base top-1 (retriever pos 9)** [not relevant] score -2.647: *Donji Meljani* | Donji Meljani is a village in Croatia. It is connected by the D2 highway.
- **First relevant under bge-reranker-base (rank 3, retriever pos 7)** score -5.927: *Donji Milanovac* | Donji Milanovac lies on remains of an 8000-year-old Mesolithic settlement of the Lepenski Vir, and of the Roman town of Taliata. Since the founding of the first settlement, Donji Milanovac was moved three times. It was originally established as a settlement called Banja which was moved some 10 km up ...

Why (fill in): 

---

### BREAK | id 2025404 | country

**Q:** In what country is Rozsochatec?  
**Answers:** Czech Republic, CZR, cz, Česko, Česká republika, ČR  
**Gold page:** Rozsochatec | pop 53  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant] score -10.190: *David Rozgonyi* | Rozgonyi has visited over fifty countries, including most recently India, Cambodia, Thailand, Myanmar, Hungary, The Czech Republic, Slovakia, Croatia, Montenegro, Bosnia and Herzegovina, and Germany (2006–2007); and Russia, Ukraine, Albania, Macedonia, Serbia (2008), Romania, Bulgaria, Cyprus, Greec ...
- **bge-reranker-base top-1 (retriever pos 5)** [not relevant] score -5.159: *Rožnov pod Radhoštěm* | 🇩🇪 Bergen, Germany ; 🇭🇺 Körmend, Hungary ; 🇸🇰 Považská Bystrica, Slovakia ; 🇵🇱 Śrem, Poland Rožnov pod Radhoštěm is twinned with:
- **First relevant under bge-reranker-base (rank 2, retriever pos 3)** score -5.238: *Rožňava* | 🇷🇸 Bačka Topola, Serbia ; 🇨🇿 Český Těšín, Czech Republic ; 🇵🇱 Cieszyn, Poland ; 🇭🇺 Lipótváros (Budapest), Hungary ; 🇭🇺 Szerencs, Hungary Rožňava is twinned with:

Why (fill in): 

---

### BREAK | id 4904058 | director

**Q:** Who was the director of La cruz?  
**Answers:** Alejandro Agresti  
**Gold page:** La cruz (film) | pop 76  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant, gold page] score 5.821: *La cruz (film)* | La cruz is a 1997 Argentine drama film directed by Alejandro Agresti. It was screened in the Un Certain Regard section at the 1997 Cannes Film Festival.
- **bge-reranker-base top-1 (retriever pos 9)** [not relevant] score 6.309: *La cruz y la espada* | In December 1933 it was revealed that Miguel de Zárraga, Paul Schofield, and William DuBois were writing the original screenplay for the film. Also announced was that Ernesto Lecuona, José Mojica, and Troy Sanders would be composing music for the film. The picture was the first of several scheduled  ...

Why (fill in): 

---

### BREAK | id 311014 | director

**Q:** Who was the director of Vanity?  
**Answers:** Adrian Brunel, Adrian Hope Brunel  
**Gold page:** Vanity (1935 film) | pop 54  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant, gold page] score 4.121: *Vanity (1935 film)* | Vanity is a 1935 British comedy film directed by Adrian Brunel and starring Jane Cain, Percy Marmont and John Counsell. The plot concerns a conceited actress, convinced of the general adoration in which she is held, faking her own death in order to gratify herself by observing the depth of grief cau ...
- **bge-reranker-base top-1 (retriever pos 5)** [not relevant] score 4.581: *Vanity (1947 film)* | Vanity (Italian:Vanità) is a 1947 Italian historical melodrama film directed by Giorgio Pastina and starring Walter Chiari, Liliana Laine and Dina Galli. The film is based on a play by Carlo Bertolazzi. Chiari was awarded a Nastro d'Argento for best debut performance. It was made at the Icet Studios ...

Why (fill in): 

---

### BREAK | id 2187704 | capital of

**Q:** What is Kluczewsko the capital of?  
**Answers:** Gmina Kluczewsko  
**Gold page:** Kluczewsko | pop 65  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant, gold page] score -0.310: *Kluczewsko* | Kluczewsko is a village in Włoszczowa County, Świętokrzyskie Voivodeship, in south-central Poland. It is the seat of the gmina (administrative district) called Gmina Kluczewsko. It lies approximately 9 km north of Włoszczowa and 50 km west of the regional capital Kielce. The village has a population ...
- **bge-reranker-base top-1 (retriever pos 3)** [not relevant] score 0.497: *Kluczewko* | Kluczewko is a part of the Szczecin City, Poland situated on the right bank of Oder river, south-east of the Szczecin Old Town, and south-west of Szczecin-Dąbie.

Why (fill in): 

---

### BREAK | id 5386404 | screenwriter

**Q:** Who was the screenwriter for Party?  
**Answers:** Jay Woelfel  
**Gold page:** Party (1994 film) | pop 64  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 4

- **Retriever top-1** [relevant, gold page] score 2.486: *Party (1994 film)* | Party is a 1994 short film starring Gary Coleman, Floyd Harden, DeAnna Hawkins, Ron Litman and Greg Nassief. The film was directed by Eric Swelstad and produced by Johnnie J. Young of J&E Studio Productions, from a script by Jay Woelfel based on a story by Nathaniel Hawthorne. The film was shot in 1 ...
- **bge-reranker-base top-1 (retriever pos 9)** [not relevant] score 5.203: *Francis Hsueh and Steven Hahn* | In fall 2005, Hsueh and Hahn completed their first film, Party, a feature-length documentary about New York's Asian nightlife. They shot, directed, edited, scored, produced and financed it themselves. The film features intersecting stories of several party promoters and partygoers, as well as a voic ...

Why (fill in): 

---

### BREAK | id 5907057 | screenwriter

**Q:** Who was the screenwriter for The Accused?  
**Answers:** Mario Soffici, Marco Denevi, Marco Denev  
**Gold page:** The Accused (1960 film) | pop 56  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant, gold page] score 4.097: *The Accused (1960 film)* | The Accused (Los Acusados) is a 1960 Argentine crime drama directed and written by Antonio Cunill Jr.. The film was based on a screen play by Marco Denevi. The film starred Mario Soffici and Silvia Legrand.
- **bge-reranker-base top-1 (retriever pos 7)** [not relevant] score 5.339: *Accused (2010 TV series)* | be here. We see the crime and we see the punishment. Nothing else. No police procedure, thanks very much, no coppers striding along corridors with coats flapping. Just crime and punishment – the two things that matter most in any crime drama." McGovern was the lead writer for the series, with co-wri ...

Why (fill in): 

---

### BREAK | id 5907058 | screenwriter

**Q:** Who was the screenwriter for The Accused?  
**Answers:** Mario Soffici, Marco Denevi, Marco Denev  
**Gold page:** The Accused (1960 film) | pop 56  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant, gold page] score 4.097: *The Accused (1960 film)* | The Accused (Los Acusados) is a 1960 Argentine crime drama directed and written by Antonio Cunill Jr.. The film was based on a screen play by Marco Denevi. The film starred Mario Soffici and Silvia Legrand.
- **bge-reranker-base top-1 (retriever pos 7)** [not relevant] score 5.339: *Accused (2010 TV series)* | be here. We see the crime and we see the punishment. Nothing else. No police procedure, thanks very much, no coppers striding along corridors with coats flapping. Just crime and punishment – the two things that matter most in any crime drama." McGovern was the lead writer for the series, with co-wri ...

Why (fill in): 

---

### BREAK | id 1108231 | composer

**Q:** Who was the composer of Miss You?  
**Answers:** Charles Tobias, Harry Tobias  
**Gold page:** Miss You (1929 song) | pop 73  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 4

- **Retriever top-1** [relevant, gold page] score 1.758: *Miss You (1929 song)* | "Miss You" is a 1929 song by the Tobias brothers: Charles Tobias, Harry Tobias and Henry Tobias. It was the three brothers' first published song, and their first hit, but one of the few songs where all three collaborated. The song was revived for the 1942 film Strictly in the Groove when it was sung ...
- **bge-reranker-base top-1 (retriever pos 2)** [not relevant] score 7.127: *Miss You (Rolling Stones song)* | "Miss You" is a song by the English rock band the Rolling Stones, released on Rolling Stones Records in May 1978. It was released as the first single one month in advance of their album Some Girls. "Miss You" was written by Mick Jagger and Keith Richards. It peaked at number one on the Billboard Hot ...

Why (fill in): 

---

### BREAK | id 1108230 | composer

**Q:** Who was the composer of Miss You?  
**Answers:** Charles Tobias, Harry Tobias  
**Gold page:** Miss You (1929 song) | pop 73  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 4

- **Retriever top-1** [relevant, gold page] score 1.758: *Miss You (1929 song)* | "Miss You" is a 1929 song by the Tobias brothers: Charles Tobias, Harry Tobias and Henry Tobias. It was the three brothers' first published song, and their first hit, but one of the few songs where all three collaborated. The song was revived for the 1942 film Strictly in the Groove when it was sung ...
- **bge-reranker-base top-1 (retriever pos 2)** [not relevant] score 7.127: *Miss You (Rolling Stones song)* | "Miss You" is a song by the English rock band the Rolling Stones, released on Rolling Stones Records in May 1978. It was released as the first single one month in advance of their album Some Girls. "Miss You" was written by Mick Jagger and Keith Richards. It peaked at number one on the Billboard Hot ...

Why (fill in): 

---

### BREAK | id 632979 | sport

**Q:** What sport does Sol Ky-Ong play?  
**Answers:** judo  
**Gold page:** Sol Kyong | pop 75  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 5

- **Retriever top-1** [relevant, gold page] score -7.874: *Sol Kyong* | Sol Kyong ( or ; born June 8, 1990) is a North Korean judoka. She represents the sports team of the Pyongyang University of Mechanical Engineering.
- **bge-reranker-base top-1 (retriever pos 8)** [not relevant] score -5.992: *On Byung-hoon* | On was a member of the U-20 National side in 2005, and played 7 games.

Why (fill in): 

---

### BREAK | id 957958 | sport

**Q:** What sport does Francisco Javier Lloret Martínez play?  
**Answers:** association football, football, soccer  
**Gold page:** Javi Salero | pop 66  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 4

- **Retriever top-1** [relevant] score -8.670: *José Martínez Morote* | José Martínez Morote (born 5 February 1984 in Hellín, Albacete) is a Paralympic athlete from Spain competing mainly in category T20 track and field events. He has an intellectual disability, attended school in Cruz de Mayo and serves as a mentor to local track and field athletes. While he originally ...
- **bge-reranker-base top-1 (retriever pos 6)** [not relevant] score -3.335: *Joan Lino Martínez* | Martínez was born to a Cuban father and Spanish mother. After his switch from Cuba to Spain, he did not compete internationally until 2004, when he won the bronze medal in the Olympic Games. In 2005, he became European indoor champion, and in the 2005 World Championships, he finished fourth with 8.2 ...
- **First relevant under bge-reranker-base (rank 4, retriever pos 2)** score -7.746: *José Martínez Morote* | Morote started competing in athletics when he was 16 years old. Prior to taking up the sport, he was involved with football but switched to athletics after a teacher suggested his speed with the ball was better suited for athletics. He has competed in international competitions in Tunisia, Hungary,  ...

Why (fill in): 

---

### BREAK | id 331490 | sport

**Q:** What sport does Walter Pfeiffer play?  
**Answers:** association football, football, soccer  
**Gold page:** Walter Pfeiffer (footballer) | pop 77  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant] score -3.942: *Siegfried Pfeiffer* | Dr Siegfried Pfeiffer (19 October 188315 February 1959) was a Swiss international footballer. He played mainly as striker, but also as midfielder. Between the years 1899 und 1908 Pfeiffer played a total of 72 games for FC Basel scoring a total of 28 goals. He was also member of the FC Basel board of ...
- **bge-reranker-base top-1 (retriever pos 3)** [not relevant] score 1.236: *Walter Pfeiffer (rower)* | Waldemar Herbert "Walter" Pfeiffer (15 May 1892 – 11 May 1950), listed by one source as William Pfeiffer, was a South Australian rower. He was a three-time national champion who represented Australia at the 1924 Summer Olympics in the men's eight.
- **First relevant under bge-reranker-base (rank 2, retriever pos 6)** score 0.545: *Pfeiffer Falcons* | The 1981 Women's Field Hockey team became Pfeiffer's first team to win a National Championship. Steven Armstrong of Edinburgh, Scotland became Pfeiffer's first individual National Champion in 1995 winning the NAIA National Golf Championship at Bailey Ranch, Tulsa, Oklahoma. In 2009, varsity student- ...

Why (fill in): 

---

### BREAK | id 1319519 | sport

**Q:** What sport does 1990–91 British Basketball League season play?  
**Answers:** basketball, hoops, b-ball, basket ball, BB, Basketball  
**Gold page:** 1990–91 British Basketball League season | pop 87  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant] score -5.735: *2010–11 British Basketball League season* | The 2010–2011 season was the 24th campaign of the British Basketball League since the league's establishment in 1987. This season saw the league reduced to 12 teams with the withdrawal of London Capital during the summer and was the first campaign ever to not feature a club from the capital city Lon ...
- **bge-reranker-base top-1 (retriever pos 7)** [not relevant] score 3.247: *1993–94 British Basketball League season* | (1) Thames Valley Tigers vs. (8) Derby Bucks (2) Worthing Bears vs. (7) Leicester City Riders (3) Manchester Giants vs. (6) Birmingham Bullets (4) Guildford Kings vs. (5) London Towers
- **First relevant under bge-reranker-base (rank 2, retriever pos 8)** score 0.228: *1993–94 British Basketball League season* | The 1993–1994 BBL season was known as the Budweiser League for sponsorship reasons. The season featured a total of 13 teams, playing 36 games each. The BBL secured a three year £1 million sponsorship deal with Budweiser and the divisions were re-organised once again. The Budweiser League would be ti ...

Why (fill in): 

---

### BREAK | id 2252492 | sport

**Q:** What sport does WTA South Orange play?  
**Answers:** tennis, lawn tennis, lawntennis  
**Gold page:** Eastern Grass Court Championships | pop 64  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant] score -1.794: *South Orange Open* | The South Orange Open, formerly known as the Eastern Grass Court Championships, is a defunct Grand Prix affiliated tennis tournament played from 1970 to 1983. It was held in South Orange, New Jersey in the United States and played on outdoor grass courts from 1970-1974, and then played on outdoor cl ...
- **bge-reranker-base top-1 (retriever pos 7)** [not relevant] score -0.894: *Melanie South* | Open where she lost in the first round to Alisa Kleybanova. She entered the main draw of the Wimbledon Championships courtesy of another wildcard and gave No. 28 seed Alona Bondarenko a battle in round one. South was eventually defeated in three sets. After Wimbledon, South attempted to qualify for  ...

Why (fill in): 

---

### BREAK | id 5168782 | sport

**Q:** What sport does FIBT World Championships 1939 play?  
**Answers:** bobsleigh, bobsledding, bobsled, bobsleighing, Bobsled  
**Gold page:** FIBT World Championships 1939 | pop 92  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 4

- **Retriever top-1** [relevant] score -5.027: *FIL European Luge Championships 1939* | The FIL European Luge Championships 1939 took place in Reichenberg, Czechoslovakia (then under control of Nazi Germany, now Liberec, Czech Republic) for the second time under the auspices of the Fédération Internationale de Bobsleigh et de Tobogganing (FIBT - International Bobsleigh and Tobogganing  ...
- **bge-reranker-base top-1 (retriever pos 10)** [not relevant] score -0.031: *1939 in sports* | World Figure Skating Championships: ; Men's champion – Graham Sharp, Great Britain ; Ladies' champion – Megan Taylor, Great Britain ; Pair skating champion – Maxi Herber & Ernst Baier, Germany

Why (fill in): 

---

### BREAK | id 6020866 | sport

**Q:** What sport does Tony Wagstaff play?  
**Answers:** association football, football, soccer  
**Gold page:** Tony Wagstaff | pop 99  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant, gold page] score 3.295: *Tony Wagstaff* | Anthony (Tony) Wagstaff (born 19 February 1944 in Wombwell) was an English footballer who played for Reading and Sheffield United in the position of Midfielder. Wagstaff became an apprentice at Bramall Lane in June 1960, turning professional in March 1961. Following promotion to Division One in Apri ...
- **bge-reranker-base top-1 (retriever pos 2)** [not relevant, gold page] score 3.716: *Tony Wagstaff* | matches, which was the best scoring spell of his career. Many believed that his apparent lack of pace and power reduced the effectiveness of such a skilled player. When his brother Barry made the Blades first team, the pair were often in and out of the side. By the time United were relegated to Divi ...

Why (fill in): 

---

### BREAK | id 6045815 | sport

**Q:** What sport does Turkish Seniors Open play?  
**Answers:** golf, Golf  
**Gold page:** Turkish Seniors Open | pop 82  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 5

- **Retriever top-1** [relevant] score -5.701: *Tunisian Seniors Open* | The Tunisian Seniors Open was a senior (over 50s) men's professional match play golf tournament played on the European Seniors Tour. It was played in late 1992 and then from 2001 to 2003. It was held at Port El Kantaoui Golf Club, Port El Kantaoui, Tunisia which had previously hosted the Tunisian Op ...
- **bge-reranker-base top-1 (retriever pos 9)** [not relevant] score -1.393: *Turkey* | 2017–18 CEV Women's Champions League for the fourth time in their history. The traditional national sport of Turkey has been yağlı güreş (oil wrestling) since Ottoman times. Edirne Province has hosted the annual Kırkpınar oil wrestling tournament since 1361, making it the oldest continuously held sp ...

Why (fill in): 

---

### BREAK | id 4339770 | sport

**Q:** What sport does Harry Clay play?  
**Answers:** association football, football, soccer  
**Gold page:** Harry Clay | pop 54  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant] score -8.852: *Thomas Clay* | In 1923 Thomas had been a trialist for Leicestershire County Cricket Club and between 1926 and 1929 during his time at Spurs he took up cricket coaching at Public Schools including Highgate, St Paul's and Berkhamsted. He coached Dutch football side HVV Den Haag between 1937 and 1939. After retiring  ...
- **bge-reranker-base top-1 (retriever pos 6)** [not relevant] score -5.959: *Liz Clay* | Clay was a keen dancer when she was young. She became interested in athletics after watching her younger brother Harry compete, and joined Hornsby Little Athletics as an under-10. She made her junior international debut at the 2014 World Juniors in the 100m hurdles, but had to withdraw from the team ...
- **First relevant under bge-reranker-base (rank 2, retriever pos 7)** score -7.352: *Thomas Clay* | Tommy Clay (19 November 1892 – 21 February 1949) was a professional footballer who played fullback for Leicester Fosse (the original name for Leicester City), Tottenham Hotspur and England during the 1910s and 1920s.

Why (fill in): 

---

### BREAK | id 5188636 | sport

**Q:** What sport does Miroslav Milutinović play?  
**Answers:** association football, football, soccer  
**Gold page:** Miroslav Milutinović | pop 28  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant, gold page] score 8.091: *Miroslav Milutinović* | Miroslav Milutinović (Serbian Cyrillic: Mиpocлaв Mилутинoвић; born February 1, 1985 in Zvornik, SR Bosnia and Herzegovina, SFR Yugoslavia) is a Bosnian-Herzegovinian retired football defender who last played for Kolubara Lazarevac.
- **bge-reranker-base top-1 (retriever pos 5)** [not relevant] score 8.964: *Miloš Milutinović* | During his club career, Milutinović played for FK Bor, FK Partizan, OFK Beograd, FC Bayern Munich, RCF Paris, and Stade Français Paris. In the 1955–56 season, he scored two goals in the first ever European Champion Clubs' Cup match, a 3–3 draw between FK Partizan and Sporting Clube de Portugal, then ...

Why (fill in): 

---

### BREAK | id 2266361 | sport

**Q:** What sport does Maltese Women's Cup play?  
**Answers:** association football, football, soccer  
**Gold page:** Maltese Women's Cup | pop 76  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant, gold page] score 2.558: *Maltese Women's Cup* | The Maltese Women's Knock-Out is the annual cup competition for women's football teams in Malta. Established in 1995–96, the competition is organised by the Malta Football Association.
- **bge-reranker-base top-1 (retriever pos 7)** [not relevant] score 5.388: *Malta women's national football team* | The team first appeared in official competitions in the 2005 European Championship's qualifying, debuting on August 10, 2003 in Bucharest with a 3–0 loss to Romania. Malta lost all eight games, scoring once and conceding 35. The team's first goal was scored by Sarah Caruana on November 16, 2003, aga ...

Why (fill in): 

---

### BREAK | id 4109854 | author

**Q:** Who is the author of Fire?  
**Answers:** Alan Rodgers  
**Gold page:** Fire (Rodgers novel) | pop 62  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant, gold page] score 3.456: *Fire (Rodgers novel)* | Fire is an apocalyptic science fiction/horror novel by Alan Rodgers, published in 1990 as an original paperback from Bantam Books. It was reprinted by specialty publisher Wildside Press in 2000.
- **bge-reranker-base top-1 (retriever pos 5)** [not relevant] score 4.075: *Fire (Cashore novel)* | Fire is a fantasy novel by Kristin Cashore, a companion book to her debut novel, Graceling. It tells the story of a young monster in the shape of a human who is hated because of her difference and supernatural abilities. The novel debuted at number four on The New York Times Best Seller list and won ...

Why (fill in): 

---

### BREAK | id 668466 | author

**Q:** Who is the author of Carnival of Souls?  
**Answers:** Melissa Marr, M. A. Marr, Melissa A Marr  
**Gold page:** Untamed City: Carnival of Secrets | pop 69  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 3

- **Retriever top-1** [relevant, gold page] score 4.648: *Untamed City: Carnival of Secrets* | Untamed City: Carnival of Secrets, formerly published as Carnival of Souls is a young adult fantasy novel by author Melissa Marr. It was published by HarperTeen, a division of HarperCollins, in September 2012. Marr has stated that there will be at least one sequel to the book.
- **bge-reranker-base top-1 (retriever pos 6)** [not relevant] score 6.673: *Carnival of Souls* | named as a precursor to the works of various filmmakers, including David Lynch, George A. Romero, Lucrecia Martel and James Wan. The film was used for a RiffTrax Live event in October 2016, where former Mystery Science Theater 3000 cast members Bill Corbett, Kevin Murphy and Michael J. Nelson riffed ...

Why (fill in): 

---

### BREAK | id 1114616 | author

**Q:** Who is the author of Saint?  
**Answers:** Lino Rulli  
**Gold page:** Saint (book) | pop 29  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 3

- **Retriever top-1** [relevant, gold page] score -0.225: *Saint (book)* | Saint: Why I Should Be Canonized Right Away is a book written by American Catholic radio host Lino Rulli. It was released on September 3, 2013 and is the sequel to Rulli's 2011 book, Sinner.
- **bge-reranker-base top-1 (retriever pos 2)** [not relevant] score 3.420: *Saint (novel)* | Saint is a 2006 mystery novel written by Ted Dekker. It is the second in the series of the 'Project Showdown' Books which are also called 'The Paradise Novels'.

Why (fill in): 

---

### BREAK | id 6213518 | author

**Q:** Who is the author of World of Wonder?  
**Answers:** Fletcher Pratt, Irvin Lester, George U. Fletcher, Murray Fletcher Pratt  
**Gold page:** World of Wonder (anthology) | pop 51  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant, gold page] score 4.958: *World of Wonder (anthology)* | World of Wonder is an anthology of science fiction and fantasy stories edited by Fletcher Pratt, published in hardcover by Twayne in 1951. No subsequent editions were issued.
- **bge-reranker-base top-1 (retriever pos 2)** [not relevant] score 5.399: *Worlds of Wonder (collection)* | Worlds of Wonder is a collection of three science fiction works by Olaf Stapledon: a short novel, a novella and a short story. It was published in 1949 by Fantasy Publishing Company, Inc. in an edition of 500 copies. All of the stories had originally been published in the United Kingdom.

Why (fill in): 

---

### BREAK | id 4124871 | author

**Q:** Who is the author of For a Living?  
**Answers:** Peter Oresick  
**Gold page:** For a Living | pop 37  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 3

- **Retriever top-1** [relevant, gold page] score 1.258: *For a Living* | edited by Nicholas Coles and Peter Oresick, both of the University of Pittsburgh. It is a companion volume to their critically acclaimed Working Classics: Poems on Industrial Life, an anthology of blue-collar work poetry. For a Living remains in print since its first publication in 1995 by the Unive ...
- **bge-reranker-base top-1 (retriever pos 2)** [not relevant, gold page] score 3.175: *For a Living* | Ai · Maggie Anderson · John Ashbery · Dorothy Barresi · Jan Beatty · Wanda Coleman · Jim Daniels · Toi Derricotte · Cornelius Eady · Martín Espada · Alice Fulton · Tess Gallagher · Dana Gioia · Albert Goldbarth · Judy Grahn · Edward Hirsch · David Ignatow · Denis Johnson · Lawrence Joseph · Maxine H ...

Why (fill in): 

---

### BREAK | id 4034856 | author

**Q:** Who is the author of Empire?  
**Answers:** H. Beam Piper, Henry Beam Piper, Horace Beam Piper, Herbert Beam Piper  
**Gold page:** Empire (H. Beam Piper book) | pop 82  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 3

- **Retriever top-1** [relevant, gold page] score 3.689: *Empire (H. Beam Piper book)* | Empire is a collection of short stories by American writer H. Beam Piper, edited by John F. Carr. The book was published in 1981 by Ace Books, and again in 1986. Most of these stories take place in his Terro-Human Future History, with the sole exception being "The Return".
- **bge-reranker-base top-1 (retriever pos 6)** [not relevant] score 5.517: *Empire (graphic novel)* | Empire is a 1978 graphic novel written by Samuel R. Delany and illustrated by Howard Chaykin.

Why (fill in): 

---

### BREAK | id 5332462 | author

**Q:** Who is the author of Old Money?  
**Answers:** Wendy Wasserstein  
**Gold page:** Old Money (play) | pop 86  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant, gold page] score 2.268: *Old Money (play)* | Old Money is a play written by Wendy Wasserstein. The play is "a comedy of manners, one that examines the theme of materialism."
- **bge-reranker-base top-1 (retriever pos 4)** [not relevant] score 5.301: *Nelson W. Aldrich Jr.* | Nelson W. Aldrich Jr. (born 1935) is an American editor and the author of Old Money: The Mythology of Wealth in America (Alfred A. Knopf, 1988; Allworth Press, 1996) and George, Being George (Random House, 2008), the story of author and socialite George Plimpton told via first hand accounts of many  ...

Why (fill in): 

---

### BREAK | id 3980147 | author

**Q:** Who is the author of Eclipse?  
**Answers:** James Swallow  
**Gold page:** Eclipse (Judge Dredd novel) | pop 69  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 3

- **Retriever top-1** [relevant, gold page] score 5.675: *Eclipse (Judge Dredd novel)* | Eclipse (2004) is an original novel written by James Swallow and based on the long-running British science fiction comic strip Judge Dredd. It is Swallow's first Judge Dredd novel.
- **bge-reranker-base top-1 (retriever pos 7)** [not relevant] score 7.331: *Eclipse (Bedford novel)* | Eclipse is a 2005 science fiction novel by K. A. Bedford. It follows the story of James Dunne, an officer of the Royal Interstellar Service Academy whose first assignment becomes a nightmare when he is drafted into the First Contact Team.

Why (fill in): 

---

### BREAK | id 5141442 | author

**Q:** Who is the author of Men and Women?  
**Answers:** David Belasco  
**Gold page:** Men and Women (play) | pop 91  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant, gold page] score 3.700: *Men and Women (play)* | Men and Women is an American play written by David Belasco and Henry Churchill de Mille. It was featured on Broadway in 1890, opening at Proctor's Twenty-Third Street Theater on October 21, 1890. The cast included Maude Adams. It proved successful with audiences, and played for over 200 performances ...
- **bge-reranker-base top-1 (retriever pos 8)** [not relevant] score 5.575: *Men and Women (poetry collection)* | Men and Women is a collection of fifty-one poems in two volumes by Robert Browning, first published in 1855. While now generally considered to contain some of the best of Browning's poetry, at the time it was not received well and sold poorly.

Why (fill in): 

---

### BREAK | id 4089904 | author

**Q:** Who is the author of Falling?  
**Answers:** Anne Provoost  
**Gold page:** Falling (Provoost novel) | pop 83  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant, gold page] score 3.319: *Falling (Provoost novel)* | Falling (1994) (orig. Dutch Vallen) is a novel by the Flemish author Anne Provoost.
- **bge-reranker-base top-1 (retriever pos 3)** [not relevant] score 9.158: *Falling (Howard novel)* | Falling (ISBN: 0-330-36889-3) is a 1999 novel by British writer Elizabeth Jane Howard. It was later filmed as a drama for ITV.

Why (fill in): 

---

### BREAK | id 5347073 | author

**Q:** Who is the author of Opus?  
**Answers:** Michael Hollinger  
**Gold page:** Opus (play) | pop 92  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 4

- **Retriever top-1** [relevant, gold page] score 0.668: *Opus (play)* | Opus is a 2006 play written by Michael Hollinger.
- **bge-reranker-base top-1 (retriever pos 4)** [not relevant] score 6.897: *Opus (manga)* | Opus is a Japanese seinen manga series written and illustrated by Satoshi Kon. The story is about a manga artist who is pulled into the world of the manga he is concluding and forced to confront his characters. The manga was serialized in the manga magazine Comic Guys from October 1995 until the mag ...

Why (fill in): 

---

### BREAK | id 1688613 | capital

**Q:** What is the capital of Gmina Brzeszcze?  
**Answers:** Brzeszcze  
**Gold page:** Gmina Brzeszcze | pop 74  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 4

- **Retriever top-1** [relevant] score -4.762: *Brzeszcze* | Brzeszcze (German: Brisk) is a town in Oświęcim County, Lesser Poland Voivodeship in southern Poland, near Oświęcim. , Brzeszcze has about 12,000 citizens. The history of the town dates back to the 15th century, and it was probably founded by Flemish settlers. Brzeszcze lies along regional roads nr. ...
- **bge-reranker-base top-1 (retriever pos 9)** [not relevant] score -2.337: *Brzesko, West Pomeranian Voivodeship* | Brzesko (German Brietzig) is a village in the administrative district of Gmina Pyrzyce, within Pyrzyce County, West Pomeranian Voivodeship, in north-western Poland. It lies approximately 9 km east of Pyrzyce and 44 km south-east of the regional capital Szczecin. Before 1945 the area was part of Germ ...
- **First relevant under bge-reranker-base (rank 4, retriever pos 2)** score -4.707: *Brzeszcze* | The economy of the town focuses on an anthracite coal mine "Brzeszcze-Silesia" which is the biggest employer in the region, and one of the biggest in the entire Voivodeship. In the Second Polish Republic, it was the only large coal mine which belonged to the Polish state. During the war, the mine wa ...

Why (fill in): 

---

### BREAK | id 5702088 | capital

**Q:** What is the capital of canton of Gordes?  
**Answers:** Gordes  
**Gold page:** Canton of Gordes | pop 61  
**Ranks of first relevant passage:** retriever 1, bge-reranker-base 2

- **Retriever top-1** [relevant, gold page] score -0.857: *Canton of Gordes* | The canton of Gordes is a French former administrative division in the department of Vaucluse and region Provence-Alpes-Côte d'Azur. It was disbanded following the French canton reorganisation which came into effect in March 2015. It consisted of 8 communes, which joined the canton of Apt in 2015.
- **bge-reranker-base top-1 (retriever pos 10)** [not relevant] score 1.054: *Gordes* | Neighboring villages are Venasque and Murs to the north, Joucas and Roussillon to the east, Goult, Saint-Pantaléon, Beaumettes and Oppède to the south and Cabrières-d'Avignon and Saumane-de-Vaucluse to the west.

Why (fill in): 

---

## Fixes (sample)

### FIX | id 4430730 | country

**Q:** In what country is Rizuiyeh?  
**Answers:** Iran, Islamic Republic of Iran, Persia, ir, Islamic Rep. Iran, 🇮🇷  
**Gold page:** Rizuiyeh | pop 25  
**Ranks of first relevant passage:** retriever 2, bge-reranker-base 1

- **Retriever top-1** [not relevant] score -7.462: *Riasanites* | Poland, USSR and Yemen
- **bge-reranker-base top-1 (retriever pos 5)** [relevant] score 1.833: *Razuiyeh, Hormozgan* | Razuiyeh (, also Romanized as Razū’īyeh; also known as Razoo) is a village in Mosaferabad Rural District, Rudkhaneh District, Rudan County, Hormozgan Province, Iran. At the 2006 census, its population was 305, in 60 families.

Why (fill in): 

---

### FIX | id 2738003 | occupation

**Q:** What is Arcangelo Ghisleri's occupation?  
**Answers:** journalist, journo, journalists  
**Gold page:** Arcangelo Ghisleri | pop 85  
**Ranks of first relevant passage:** retriever 9, bge-reranker-base 1

- **Retriever top-1** [not relevant] score -1.089: *Arcangelo* | S. Michele Arcangelo, archangel in Jewish, Christian, and Islamic teachings ; Andrea di Cione Arcangelo (1308–1368), Italian painter, sculptor, and architect active in Florence ; Antonio di Arcangelo, Italian painter, active in Florence in a Renaissance style, between 1520 and 1538 ; Arcangelo Calif ...
- **bge-reranker-base top-1 (retriever pos 9)** [relevant] score 0.816: *Ghislieri* | Ghislieri ; Michele Ghislieri (1504–1572), also known as Pope Pius V. ; Ghislieri College ; Ghislieri Choir and Consort, Giulio Prandi Ghisleri ; Arcangelo Ghisleri (1855–1938), an Italian journalist. The Ghislieri, or less commonly Ghisleri, were an ancient Bolognese aristocratic family :

Why (fill in): 

---

### FIX | id 65541 | place of birth

**Q:** In what city was Shagari Mohammed born?  
**Answers:** Kano  
**Gold page:** Shagari Mohammed | pop 82  
**Ranks of first relevant passage:** retriever 2, bge-reranker-base 1

- **Retriever top-1** [not relevant] score -0.330: *Shehu Shagari* | Shehu Usman Shagari was born on 25 February 1925 in Shagari to a Sunni Muslim Fulani family. Shagari was founded by his great-grandfather, Ahmadu Rufa'i. He was raised in a polygamous family, and was the sixth child born into the family. His father, Aliyu Shagari, was the Magajin Shagari (magaji mea ...
- **bge-reranker-base top-1 (retriever pos 2)** [relevant, gold page] score 7.618: *Shagari Mohammed* | Shehu Mohammed Shagari (born 29 November 1990 in Kano) is a Nigerian footballer who is currently playing in the Nigerian Premier League for Kano Pillars F.C..

Why (fill in): 

---

### FIX | id 6029039 | author

**Q:** Who is the author of Transcension?  
**Answers:** Damien Broderick, Damien Francis Broderick, D. Broderick, D Broderick, Roger Delaney, Edgar Grieve  
**Gold page:** Transcension (novel) | pop 42  
**Ranks of first relevant passage:** retriever 2, bge-reranker-base 1

- **Retriever top-1** [not relevant, gold page] score 2.799: *Transcension (novel)* | Transcension was first published in the United States on 19 February 2002 by Tor Books in hardback format. In March 2003 it was republished in paperback format. Transcension won the 2002 Aurealis Award for best science fiction novel and was a short-list nominee for the 2003 Ditmar Award for best Aus ...
- **bge-reranker-base top-1 (retriever pos 2)** [relevant, gold page] score 6.837: *Transcension (novel)* | Transcension is a 2002 science fiction novel by Damien Broderick. It follows the story of lawyer Mohammed Kasim Abdel-Malik who after being killed his body is placed in cryonic suspension his mind is used as a source for an artificial intelligence, Aleph.

Why (fill in): 

---

### FIX | id 4724551 | place of birth

**Q:** In what city was John Mant born?  
**Answers:** Darling Point, Darling Point, New South Wales, Darling Point, New South Wales, Australia  
**Gold page:** John Mant | pop 50  
**Ranks of first relevant passage:** retriever 5, bge-reranker-base 1

- **Retriever top-1** [not relevant] score -6.224: *Vincent de Roulet* | De Roulet was born in Los Angeles, California. He lived there until moving to Manhasset, New York in 1954.
- **bge-reranker-base top-1 (retriever pos 5)** [relevant, gold page] score 5.241: *John Mant* | Lieutenant Colonel John Francis Mant OBE (8 February 1897 – 19 November 1985) was an Australian solicitor. He was born at Darling Point to solicitor William Hall Mant and Frances Gordon, née McCrae, a granddaughter of Georgiana McCrae. His godfather was A. B. Paterson. Mant attended Sydney Grammar S ...

Why (fill in): 

---

### FIX | id 5932478 | composer

**Q:** Who was the composer of The Hope?  
**Answers:** Frederik Magle, Frederik Reesen Magle, Magle, Frederick Magle  
**Gold page:** The Hope (Magle) | pop 75  
**Ranks of first relevant passage:** retriever 3, bge-reranker-base 1

- **Retriever top-1** [not relevant] score -6.681: *Stephen A. Hope* | Stephen Ackerman Hope (September 15, 1931 – June 8, 2003) was an American music editor.
- **bge-reranker-base top-1 (retriever pos 3)** [relevant] score 3.513: *Frederik Magle* | In 2001 his work, The Hope, for brass band, choir, organ and percussion, was given its first performance during the commemoration of the 200th anniversary of the Battle of Copenhagen. The composition was commissioned by the Admiral Danish Fleet in cooperation with the Reformed Church in Copenhagen,  ...

Why (fill in): 

---

### FIX | id 5939255 | director

**Q:** Who was the director of The Loudwater Mystery?  
**Answers:** Walter West, Walter Alabaster West  
**Gold page:** The Loudwater Mystery (film) | pop 93  
**Ranks of first relevant passage:** retriever 2, bge-reranker-base 1

- **Retriever top-1** [not relevant, gold page] score -3.209: *The Loudwater Mystery (film)* | A detective investigating the death of an aristocrat eventually deduces he was murdered by his secretary.
- **bge-reranker-base top-1 (retriever pos 3)** [relevant, gold page] score 7.874: *The Loudwater Mystery (film)* | The Loudwater Mystery is a 1921 British silent crime film directed by Walter West and starring Gregory Scott, Pauline Peters and Clive Brook. It was based on the 1920 novel The Loudwater Mystery by Edgar Jepson.

Why (fill in): 

---

### FIX | id 3333872 | sport

**Q:** What sport does Andrés Bottiglieri play?  
**Answers:** association football, football, soccer  
**Gold page:** Andrés Bottiglieri | pop 84  
**Ranks of first relevant passage:** retriever 2, bge-reranker-base 1

- **Retriever top-1** [not relevant, gold page] score 2.798: *Andrés Bottiglieri* | Born in Córdoba, Argentina, Bottiglieri was signed by Italian Serie D team Sporting Genzano in September 2008. In December 2008 he left for Valle d'Aosta and scored 2 goals. In August 2009, he was signed by fellow Serie D team Savona and won promotion to professional league as Group A champion.
- **bge-reranker-base top-1 (retriever pos 2)** [relevant, gold page] score 7.209: *Andrés Bottiglieri* | Andrés Bottiglieri (born 20 December 1988) is an Italian Argentine footballer.

Why (fill in): 

---

### FIX | id 5773456 | author

**Q:** Who is the author of Skin?  
**Answers:** Mo Hayder, Beatrice Clare Dunkel, Clare Damaris Bastin, Candy Davis, Theo Clare, Clare Dunkel  
**Gold page:** Skin (Hayder novel) | pop 69  
**Ranks of first relevant passage:** retriever 6, bge-reranker-base 1

- **Retriever top-1** [not relevant] score 3.680: *Skin (Dekker novel)* | Tagline: Don't trust your eyes, at all. Skin is a contemporary Christian fiction science fiction/horror novel released in April 2007 by Ted Dekker. Dekker's novel, Skin was published by Thomas Nelson with the purpose to connect the Circle Trilogy, the Project Showdown books, and an upcoming series o ...
- **bge-reranker-base top-1 (retriever pos 6)** [relevant, gold page] score 5.827: *Skin (Hayder novel)* | Skin (2009) is a novel by British writer Mo Hayder. The novel is the fourth to feature her series character Jack Caffery.

Why (fill in): 

---

### FIX | id 3051449 | religion

**Q:** What is the religion of Ignacy Tokarczuk?  
**Answers:** Catholic Church, Roman Catholic Church, Church, Roman Apostolic Catholic Church  
**Gold page:** Ignacy Tokarczuk | pop 67  
**Ranks of first relevant passage:** retriever 3, bge-reranker-base 1

- **Retriever top-1** [not relevant] score -2.261: *Olga Tokarczuk* | Tokarczuk is a leftist, an atheist, and a feminist. She has been criticized by some nationalist groups in Poland as unpatriotic, anti-Christian and a promoter of eco-terrorism. She has denied the allegations, has described herself as a "true patriot" and said that groups criticizing her are xenophob ...
- **bge-reranker-base top-1 (retriever pos 3)** [relevant] score 0.810: *Ignacy* | Sachs (Warsaw, 1927), Polish, naturalized French economist ; Ignacy Schwarzbart (1888–1961), prominent Polish Zionist ; Ignacy Szymański (1806–1874), Polish and American soldier ; Ignacy Tłoczyński (1911–2000), Polish tennis player ; Ignacy Tokarczuk (born 1918), Polish prelate of the Roman Catholic ...

Why (fill in): 

---

### FIX | id 1111661 | sport

**Q:** What sport does Guyana women's national field hockey team play?  
**Answers:** field hockey, hockey  
**Gold page:** Guyana women's national field hockey team | pop 85  
**Ranks of first relevant passage:** retriever 4, bge-reranker-base 1

- **Retriever top-1** [not relevant, gold page] score -0.925: *Guyana women's national field hockey team* | 2010 – 5th place ; 2014 – 6th place ; 2018 – 7th place
- **bge-reranker-base top-1 (retriever pos 4)** [relevant, gold page] score 4.437: *Guyana women's national field hockey team* | The Guyana women's national field hockey team represents Guyana in women's international field hockey competitions.

Why (fill in): 

---

### FIX | id 5822683 | sport

**Q:** What sport does Stephen Connor play?  
**Answers:** association football, football, soccer  
**Gold page:** Stephen Connor | pop 74  
**Ranks of first relevant passage:** retriever 2, bge-reranker-base 1

- **Retriever top-1** [not relevant] score -9.970: *Stephen Brenner* | Stephen Brenner (born 1974 in Waterford, Ireland) is an Irish sportsperson. He plays hurling as a goalkeeper with his local club De La Salle and was a member of the Waterford senior inter-county team from the 1990s until the 2000s.
- **bge-reranker-base top-1 (retriever pos 3)** [relevant] score 4.493: *Steve Connor* | Steve Connor (born October 5, 1961) is an author, speaker, leadership coach, and former NFL football player. He is the founder of Sports Outreach International, and has worked with athletes and sports organizations on every continent except Antarctica. His books have been distributed worldwide.

Why (fill in): 

---

### FIX | id 2982750 | author

**Q:** Who is the author of The Amazon?  
**Answers:** Nikolai Leskov, M. Stebnitsky, Nikolai Semyonovich Leskov  
**Gold page:** The Amazon (novella) | pop 85  
**Ranks of first relevant passage:** retriever 3, bge-reranker-base 1

- **Retriever top-1** [not relevant] score -1.303: *Conan and the Amazon* | Conan and the Amazon is a fantasy novel by American writer John Maddox Roberts, featuring Robert E. Howard's sword and sorcery hero Conan the Barbarian. It was first published in paperback by Tor Books in April 1995. It was reprinted by Tor in April 1999.
- **bge-reranker-base top-1 (retriever pos 3)** [relevant, gold page] score 5.320: *The Amazon (novella)* | The Amazon (Вои′тельница; translated also as The Warrior Woman) is a short novel by Nikolai Leskov, first published in the April (vol.1; No.7) 1866 issue of Otechestvennye Zapiski, with a dedication to the painter Mikhaylo Mikeshin whom the author was friends at the time. It was included into the co ...

Why (fill in): 

---

### FIX | id 3332240 | place of birth

**Q:** In what city was Andrian Mardiansyah born?  
**Answers:** Indonesia, Republic of Indonesia, id, ID, INA, IDN  
**Gold page:** Andrian Mardiansyah | pop 69  
**Ranks of first relevant passage:** retriever 2, bge-reranker-base 1

- **Retriever top-1** [not relevant, gold page] score -3.168: *Andrian Mardiansyah* | }
- **bge-reranker-base top-1 (retriever pos 2)** [relevant, gold page] score 7.951: *Andrian Mardiansyah* | Andrian Mardiansyah (born November 14, 1978) is an Indonesian football player and manager who previously plays as midfielder for Persikota Tangerang, Persija Jakarta, Persib Bandung, Deltras Sidoarjo, PSIS Semarang, Persikabo Bogor, Persiba Balikpapan, Persidafon Dafonsoro and the Indonesia national ...

Why (fill in): 

---

### FIX | id 5245724 | place of birth

**Q:** In what city was Robert Zawada born?  
**Answers:** Jedlnia-Letnisko  
**Gold page:** Robert Zawada | pop 44  
**Ranks of first relevant passage:** retriever 2, bge-reranker-base 1

- **Retriever top-1** [not relevant] score -4.984: *Robert Zakanitch* | Robert Zakanitch was born in 1935 in Elizabeth, New Jersey and grew up in Rahway. He lived and worked in New York City. At the time of his June 3 through September 17, 2017 exhibition in the Hudson River Museum, he had recently moved his residence and studio to Yonkers, New York (as stated in the ex ...
- **bge-reranker-base top-1 (retriever pos 2)** [relevant, gold page] score 8.299: *Robert Zawada* | Robert Paweł Zawada (born 7 June 1944 in Jedlnia-Letnisko, Radom County) is a former Polish handball player who competed in the 1972 Summer Olympics. In 1972 he was part of the Polish team which finished tenth in the Olympic tournament. He played two matches and scored three goals.

Why (fill in): 

---

### FIX | id 3199498 | author

**Q:** Who is the author of A Positive?  
**Answers:** Kaaron Warren  
**Gold page:** A Positive | pop 68  
**Ranks of first relevant passage:** retriever 2, bge-reranker-base 1

- **Retriever top-1** [not relevant] score -7.324: *Malcolm VandenBurg* | Positive Under Pressure jointly authored with Gael Lindenfield, published by Avenue Books (24 April 2006) ; Dilemmas and Solutions in Global Drug Development, published by Brookwood Medical Publications (January 2003) ; Good Clinical Practice for Investigators, ROSTRUM Publications (July 1990)
- **bge-reranker-base top-1 (retriever pos 4)** [relevant, gold page] score 4.217: *A Positive* | "A Positive" is a 1998 horror short story by Kaaron Warren.

Why (fill in): 

---

### FIX | id 3668918 | country

**Q:** In what country is Centre?  
**Answers:** Belgium, Kingdom of Belgium, BEL, be, 🇧🇪, BE  
**Gold page:** Centre, Wallonia | pop 44  
**Ranks of first relevant passage:** retriever 4, bge-reranker-base 1

- **Retriever top-1** [not relevant] score -1.508: *South Centre (organization)* | The South Centre is an intergovernmental organisation of developing nations, established by an intergovernmental Agreement (Treaty), which came into force on 31 July 1995, with its headquarters in Geneva, Switzerland. It functions as an independent policy think tank, whilst also holding Observer Sta ...
- **bge-reranker-base top-1 (retriever pos 9)** [relevant] score 2.220: *Centre region, Hainaut* | The Centre or the Région du Centre is a region within the province of Hainaut in Wallonia, Belgium. It is located between the cities of Mons, Charleroi, Thuin and Brabant.

Why (fill in): 

---

### FIX | id 1368451 | sport

**Q:** What sport does 1998–99 Slovenian Basketball League play?  
**Answers:** basketball, hoops, b-ball, basket ball, BB, Basketball  
**Gold page:** 1998–99 Slovenian Basketball League | pop 62  
**Ranks of first relevant passage:** retriever 2, bge-reranker-base 1

- **Retriever top-1** [not relevant, gold page] score 2.718: *1998–99 Slovenian Basketball League* | P=Matches played, W=Matches won, L=Matches lost, F=Points for, A=Points against, Pts=Points 1ZM Lumar merged with Branik after the season.
- **bge-reranker-base top-1 (retriever pos 2)** [relevant, gold page] score 5.966: *1998–99 Slovenian Basketball League* | The 1998–99 Slovenian Basketball League, known as Liga Kolinska for sponsorship reasons, was the eighth season of the Premier A Slovenian Basketball League, the highest professional basketball league in Slovenia.

Why (fill in): 

---

### FIX | id 5951347 | director

**Q:** Who was the director of The Resolve?  
**Answers:** Henry Otto  
**Gold page:** The Resolve | pop 75  
**Ranks of first relevant passage:** retriever 5, bge-reranker-base 1

- **Retriever top-1** [not relevant] score -1.416: *Resolved (film)* | Resolved is a 2007 documentary film concerning the world of high school policy debate. The film was written and directed by Greg Whiteley of New York Doll fame. The film captured the "Audience Award" title at its debut on June 23, 2007 at the Los Angeles Film Festival. The film was produced by One P ...
- **bge-reranker-base top-1 (retriever pos 5)** [relevant, gold page] score 6.478: *The Resolve* | The Resolve is a 1915 American silent short drama film directed by Henry Otto starring Ed Coxen, Lizette Thorne, and Winifred Greenwood.

Why (fill in): 

---

### FIX | id 4350340 | country

**Q:** In what country is Hatnagoda?  
**Answers:** Sri Lanka, Democratic Socialist Republic of Sri Lanka, Ceylon, Taprobane, Serendib, Ceylan  
**Gold page:** Hatnagoda | pop 30  
**Ranks of first relevant passage:** retriever 2, bge-reranker-base 1

- **Retriever top-1** [not relevant] score -4.125: *Hatna* | Hatna is a village in the southern state of Karnataka, India, located in the Mandya district.
- **bge-reranker-base top-1 (retriever pos 3)** [relevant] score 0.172: *Index of Sri Lanka–related articles (H)* | 353) Hathugoda ; 354) Hatiya Island ; 355) Hatiya Upazila ; 356) Hatiyaldeniya ; 357) Hatiyalwela ; 358) Hatnagoda ; 359) Hatrick Hodi Maga ; 360) Hatthikuchchi ; 361) Hatthikuchchi Museum ; 362) Hatton National Bank ; 363) Hatton railway station (Sri Lanka) ; 364) Hatton, Sri Lanka ; 365) Hatugoda  ...

Why (fill in): 

---

### FIX | id 2137084 | country

**Q:** In what country is Veliko Korenovo?  
**Answers:** Croatia, Republic of Croatia, HR, HRV, hr, 🇭🇷  
**Gold page:** Veliko Korenovo | pop 41  
**Ranks of first relevant passage:** retriever 2, bge-reranker-base 1

- **Retriever top-1** [not relevant] score -9.105: *Veliki Koren* | Veliki Koren (Großwurzen ) is an uninhabited settlement in the Municipality of Krško in eastern Slovenia. The area is part of the traditional region of Lower Carniola. It is now included with the rest of the municipality in the Lower Sava Statistical Region.
- **bge-reranker-base top-1 (retriever pos 2)** [relevant, gold page] score 8.313: *Veliko Korenovo* | Veliko Korenovo is a village in Croatia.

Why (fill in): 

---

### FIX | id 5878640 | author

**Q:** Who is the author of Talent?  
**Answers:** Christopher Golden  
**Gold page:** Talent (comics) | pop 97  
**Ranks of first relevant passage:** retriever 2, bge-reranker-base 1

- **Retriever top-1** [not relevant] score -1.526: *Talent, Oregon* | Robert Arellano (1969– ), author and professor ; John Beeson (1803–1889), abolitionist and Native American advocate
- **bge-reranker-base top-1 (retriever pos 2)** [relevant, gold page] score 5.126: *Talent (comics)* | Talent is a comic book series written by Christopher Golden and Tom Sniegoski, drawn by Paul Azaceta, published by Boom! Studios.

Why (fill in): 

---

### FIX | id 5525700 | country

**Q:** In what country is Rahzan?  
**Answers:** Iran, Islamic Republic of Iran, Persia, ir, Islamic Rep. Iran, 🇮🇷  
**Gold page:** Rahzan | pop 72  
**Ranks of first relevant passage:** retriever 4, bge-reranker-base 1

- **Retriever top-1** [not relevant] score -6.833: *Razan Malash* | Razan Malash is a Palestinian journalist, television presenter and correspondent for several TV channels in Spain and Portugal. Born in Jerusalem, Razan lived and worked in Palestine, Turkey and then moved to Madrid, where she obtained her PhD on the use of propaganda in radical groups. She currentl ...
- **bge-reranker-base top-1 (retriever pos 4)** [relevant] score -6.129: *Razan, Chalus* | Razan (, also Romanized as Razān) is a village in Kuhestan Rural District, Kelardasht District, Chalus County, Mazandaran Province, Iran. At the 2006 census, its population was 63, in 13 families.

Why (fill in): 

---

### FIX | id 466871 | sport

**Q:** What sport does Nicolaas Cortlever play?  
**Answers:** chess, International Chess, Modern European Chess, Western Chess, chess game  
**Gold page:** Nicolaas Cortlever | pop 93  
**Ranks of first relevant passage:** retriever 2, bge-reranker-base 1

- **Retriever top-1** [not relevant] score -7.385: *George Cortlever* | Johan George Cortlever (4 August 1885 in Amsterdam – 14 April 1972 in Amsterdam) was a Dutch backstroke swimmer and water polo player who competed in the 1908 Summer Olympics and in the 1920 Summer Olympics. In 1908, he competed in the 100 metre backstroke competition, but he was eliminated in the f ...
- **bge-reranker-base top-1 (retriever pos 2)** [relevant] score 3.699: *Cortlever* | Nicolaas Cortlever, (1915–1995), Dutch chess master ; Johan Cortlever, (1885–1972), Dutch swimmer Cortlever is a surname. Notable people with the surname include:

Why (fill in): 

---

### FIX | id 5102920 | place of birth

**Q:** In what city was Martin Simonson born?  
**Answers:** Gothenburg, Göteborg  
**Gold page:** Martin Simonson | pop 99  
**Ranks of first relevant passage:** retriever 3, bge-reranker-base 1

- **Retriever top-1** [not relevant] score -2.051: *Erik Simonson* | Simonson was born in Duluth, Minnesota.
- **bge-reranker-base top-1 (retriever pos 3)** [relevant, gold page] score 9.091: *Martin Simonson* | Martin Simonson is a Swedish scholar, novelist, and translator, specialized in fantasy literature and science fiction. He teaches at the University of the Basque Country in Spain, and is mainly known for being the Spanish translator of some of the works of J.R.R. Tolkien. Simonson, who was born in G ...

Why (fill in): 

---

### FIX | id 3869212 | occupation

**Q:** What is David M. Westcott's occupation?  
**Answers:** politician, political leader, political figure, polit., pol  
**Gold page:** David M. Westcott | pop 49  
**Ranks of first relevant passage:** retriever 2, bge-reranker-base 1

- **Retriever top-1** [not relevant, gold page] score -0.468: *David M. Westcott* | Westcott was likely born in Cornwall, New York in 1769. He was the son of Justice Westcott and his wife Mary.
- **bge-reranker-base top-1 (retriever pos 2)** [relevant, gold page] score 7.126: *David M. Westcott* | Col. David Mandeville Westcott (ca. 1769 – April 21, 1841) was an American politician and newspaper editor from New York.

Why (fill in): 

---

### FIX | id 2845284 | sport

**Q:** What sport does Jin Zhiyang play?  
**Answers:** association football, football, soccer  
**Gold page:** Jin Zhiyang | pop 87  
**Ranks of first relevant passage:** retriever 2, bge-reranker-base 1

- **Retriever top-1** [not relevant, gold page] score 2.288: *Jin Zhiyang* | Jin Zhiyang started his playing career with the Beijing youth team and subsequently the senior Beijing team. His greatest achievement came when he won the national league title in 1973 with the Beijing team. He would retire shortly afterwards to begin his management career.
- **bge-reranker-base top-1 (retriever pos 2)** [relevant, gold page] score 8.204: *Jin Zhiyang* | Jin Zhiyang (Simplified Chinese: 金志扬, born January 10, 1944) is a Chinese football coach and a former player. He is mainly noted within China for his loyal service towards Beijing as both a successful player and then later as a coach for the team where his greatest achievements was when he managed t ...

Why (fill in): 

---

### FIX | id 4586694 | country

**Q:** In what country is Ittamalliyagoda?  
**Answers:** Sri Lanka, Democratic Socialist Republic of Sri Lanka, Ceylon, Taprobane, Serendib, Ceylan  
**Gold page:** Ittamalliyagoda | pop 44  
**Ranks of first relevant passage:** retriever 2, bge-reranker-base 1

- **Retriever top-1** [not relevant] score -4.894: *Ittamadu* | Ittamadu is an area in Bangalore city in India. Other nearby areas are Hosakerehalli, AG's Layout and Bhuvaneshwari Nagar.
- **bge-reranker-base top-1 (retriever pos 4)** [relevant] score -3.523: *Peliyagoda* | Peliyagoda is a town in the Western Province of Sri Lanka, lying mostly on the north shore of the Kelani River. As of 2001 it had an estimated population of 29,880. The Airport Expressway's entry point and the Toll Plaza starts from the Peliyagoda section of the highway.

Why (fill in): 

---

### FIX | id 1076870 | place of birth

**Q:** In what city was Jean-Georges Lefranc de Pompignan born?  
**Answers:** Montauban, Rive-Civique  
**Gold page:** Jean Georges Lefranc de Pompignan | pop 68  
**Ranks of first relevant passage:** retriever 5, bge-reranker-base 1

- **Retriever top-1** [not relevant] score -0.061: *Jean-Jacques Lefranc, Marquis de Pompignan* | Jean-Jacques Lefranc (also Le Franc), Marquis de Pompignan (10 August 1709 – 1 November 1784) was a French man of letters and erudition, who published a considerable output of theatrical work, poems, literary criticism, and polemics; treatises on archeology, nature, travel and many other subjects; a ...
- **bge-reranker-base top-1 (retriever pos 5)** [relevant, gold page] score 9.149: *Jean Georges Lefranc de Pompignan* | Jean Georges Lefranc de Pompignan (22 February 1715 in Montauban – 29 December 1790 in Paris) was a French clergyman, younger brother of Jean-Jacques Lefranc, Marquis de Pompignan. Pompignan was the archbishop of Vienne against whose defense of the faith Voltaire launched the good-natured mockery of ...

Why (fill in): 

---

### FIX | id 2096935 | country

**Q:** In what country is Konjsko Brdo?  
**Answers:** Croatia, Republic of Croatia, HR, HRV, hr, 🇭🇷  
**Gold page:** Konjsko Brdo | pop 90  
**Ranks of first relevant passage:** retriever 2, bge-reranker-base 1

- **Retriever top-1** [not relevant, gold page] score -5.309: *Konjsko Brdo* | The population in 2011 was 118.
- **bge-reranker-base top-1 (retriever pos 2)** [relevant, gold page] score 8.418: *Konjsko Brdo* | Konjsko Brdo is a village in the municipality of Perušić, Lika-Senj County, Croatia.

Why (fill in): 

---

