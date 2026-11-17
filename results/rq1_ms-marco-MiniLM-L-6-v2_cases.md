# RQ1 cases: ms-marco-MiniLM-L-6-v2 on results/rerank_per_query_title.csv

Breaks (retriever had a relevant passage at rank 1, ms-marco-MiniLM-L-6-v2 does not): 67. Fixes: 121 (random sample of 30 shown).

## Breaks

### BREAK | id 4382392 | occupation

**Q:** What is Henry Feilden's occupation?  
**Answers:** politician, political leader, political figure, polit., pol  
**Gold page:** Henry Feilden (Conservative politician) | pop 58  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 3

- **Retriever top-1** [relevant, gold page] score 4.146: *Henry Feilden (Conservative politician)* | Henry Master Feilden (21 February 1818 – 5 September 1875) was an English Conservative Party politician.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 5)** [not relevant] score 5.262: *Henry Wemyss Feilden* | Colonel Henry Wemyss Feilden, CB (6 October 1838 – 8 June 1921) was a British Army officer, Arctic explorer and naturalist.

Why (fill in): 

---

### BREAK | id 2827342 | occupation

**Q:** What is Guillem Ramon de Gironella's occupation?  
**Answers:** troubadour  
**Gold page:** Guillem Ramon de Gironella | pop 63  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 5.044: *Guillem Ramon de Gironella* | Cor es de bos aips complida ; deu esser enantida ; sa valors, s'ap si m'acueill; ; enquer n'er meils que d'Enida ; can Erecs l'ac enrequida, ; quar mais la tem e l'am meils. Guillem Ramon de Gironella was a late thirteenth-century Catalan troubadour. His poetry, while difficult, is highly original a ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [not relevant, gold page] score 5.514: *Guillem Ramon de Gironella* | (lord of Gironella), but Guillem Ramon was not the feudal lord of Gironella nor even a nobleman, but a cleric. Whether Cerverí was confused or Guillem Ramon only took up his clerical career late in life is not known. In two of his cansos&mdash;"Gen m'apareill" and "La clara lutz del bel jorn"&mdash; ...

Why (fill in): 

---

### BREAK | id 2901881 | occupation

**Q:** What is Pietro Marcenaro's occupation?  
**Answers:** politician, political leader, political figure, polit., pol  
**Gold page:** Pietro Marcenaro | pop 34  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 6.656: *Pietro Marcenaro* | Pietro Marcenaro (born 2 June 1946 ) is an Italian politician and trade unionist of the centre-left Democratic Party. Since 29 April 2008 he has been President, Commission on Human Rights.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [not relevant, gold page] score 7.239: *Pietro Marcenaro* | Having worked at FIAT in the years following 1975, he joined the Italian Communist Party in 1989 and was secretary of the Piedmont Division of the Italian General Confederation of Labour as well as the Federazione Impiegati Operai Metallurgici , another Italian trade union. He subsequently became re ...

Why (fill in): 

---

### BREAK | id 658003 | occupation

**Q:** What is Frances Josephy's occupation?  
**Answers:** journalist, journo, journalists, politician, political leader, political figure  
**Gold page:** Frances Josephy | pop 54  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant] score 2.217: *Frances Currey* | Frances Currey was born in Indianapolis, Indiana in 1925. She was raised on a farm in Jennings County, Indiana. In the mid-1960s, Currey was a school teacher, teaching third grade in Liberty, Indiana. She had earned her master's degree at Ball State University in Elementary Education. She also studi ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [not relevant] score 4.005: *Frances Joseph-Gaudet* | Frances Joseph-Gaudet (1861 – December 1934) was an American educator, social worker and prison reformer, honored as a saint in the Episcopal Church.

Why (fill in): 

---

### BREAK | id 2737157 | place of birth

**Q:** In what city was Antonio Calcagni born?  
**Answers:** Recanati  
**Gold page:** Antonio Calcagni | pop 64  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 4.717: *Antonio Calcagni* | Antonio Calcagni (1538 in Recanati – 1593) is an Italian sculptor of the Renaissance period. He apprenticed with Girolamo Lombardo in Recanati, where he completed a statue of Pope Gregory XIII (1574) started by Ludovico Lombardi and Ascoli. He also completed a statue of the poet Annibale Caro in bro ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 4)** [not relevant] score 5.161: *Antonio Calza* | Antonio Calza (1658–1725) was an Italian painter of the Baroque period. He was born in Verona to a jeweler. He was the pupil of the Bolognese painter Carlo Cignani, then moved to Rome to work under Jacques Courtois. Guglielmo Capodoro (Paganini) and Giovanni Battista Canziani were his pupils. Calza, ...

Why (fill in): 

---

### BREAK | id 3075565 | place of birth

**Q:** In what city was Annika Billstam born?  
**Answers:** Uppsala, Upsala  
**Gold page:** Annika Billstam | pop 90  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 8.137: *Annika Billstam* | Annika Billstam (born 8 March 1976) is a Swedish orienteering competitor living in Uppsala. Formerly competing for OK Linné in Uppsala, Annika moved to Stockholm and switched to IFK Lidingö in the winter of 2007 before switching back to OK Linné in January 2012. She earned a silver medal in the rela ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [not relevant] score 8.147: *Annika Billström* | Annika Billström (born 7 April 1956 in Härnösand, Västernorrland County) is a Swedish social democratic politician. She was the first female mayor of Stockholm, serving between 2004 and 2006.

Why (fill in): 

---

### BREAK | id 3909798 | place of birth

**Q:** In what city was Diana Estrada born?  
**Answers:** Mexico City, Mexico D.F., Ciudad de México, City of Mexico, Mexico City, Mexico, CDMX  
**Gold page:** Diana Estrada | pop 96  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 3.716: *Diana Estrada* | Diana Karina Estrada Santana is a female beach volleyball player from Mexico, who won the gold medal in the women's beach team competition at the NORCECA Beach Volleyball Circuit 2008 in Guadalajara, Jalisco, partnering Martha Revuelta. Later, in September 2008, she competed with her sister Paola Es ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 3)** [not relevant] score 5.664: *Diana Ayala* | Born in Rio Piedras, Puerto Rico, she and her family moved to New York City when she was a child. They lived in public housing after living in shelters. She received an associate degree in Human Services from Bronx Community College.
- **First relevant under ms-marco-MiniLM-L-6-v2 (rank 2, retriever pos 2)** score 4.427: *Diana Bracho* | Diana Bracho (born Diana Guadalupe Bracho y Bordes Mangel, in Mexico City, Mexico, 12 December 1944) is a Mexican actress.

Why (fill in): 

---

### BREAK | id 3918710 | place of birth

**Q:** In what city was Din Joe Crowley born?  
**Answers:** Rathmore, County Kerry  
**Gold page:** Din Joe Crowley | pop 69  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 6.802: *Din Joe Crowley* | Denis Joseph Crowley (1945 – 19 February 2016) was an Irish Gaelic footballer who played as a midfielder for the Kerry senior team. Born in Rathmore, County Kerry, Crowley was introduced to Gaelic football in his youth. At club level he lined out with Rathmore, however, it was with divisional side E ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 4)** [not relevant] score 7.506: *Joseph Martin Crowley* | Crowley was born on April 29, 1871 in Milwaukee, Wisconsin.

Why (fill in): 

---

### BREAK | id 1180309 | place of birth

**Q:** In what city was Juan Manuel Montero Vázquez born?  
**Answers:** Palencia  
**Gold page:** Juan Manuel Montero Vázquez | pop 60  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 7.859: *Juan Manuel Montero Vázquez* | Juan Manuel Montero Vázquez (29 December 1947 – 21 May 2012) was a Spanish military who held the rank of a General de División Médico and served as the surgeon general of the Spanish armed medical service, called the Inspector General de Sanidad de la Defensa. Montero was born in Palencia. He joined ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 6)** [not relevant] score 8.029: *Juan Manuel Vázquez (handballer)* | Juan Manuel Vazquez (born 23 March 1988) is an Argentine handball player. He was born in Buenos Aires. He defended Argentina at the 2012 London Summer Olympics.

Why (fill in): 

---

### BREAK | id 6449002 | place of birth

**Q:** In what city was Szymon Kataszek born?  
**Answers:** Warsaw, Warszawa, Varshe, Warschau, Varshava, Varšava  
**Gold page:** Szymon Kataszek | pop 89  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant] score 6.626: *Szymon Szurmiej* | Szymon Szurmiej was born on 18 June 1923 in Lutsk, Volhynian Voivodeship as a son of Polish father Jan Szurmiej and Jewish mother, Rebeka (Ryfka) née Biterman. Szurmiej debuted as an actor in 1951 at the Polish Theater in Wrocław. In 1969 he moved to Warsaw, where he has become a general manager of  ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 6)** [not relevant] score 6.753: *Szymon Krzeszowiec* | Szymon Krzeszowiec was born in Tychy, Poland. He started his musical education in the Complex of State Music Schools in Katowice, with Urszula Szygulska. Later, he went to the Karol Szymanowski Secondary Musical School in Katowice and studied there with prof. Paweł Puczek. As a pupil of this school, ...

Why (fill in): 

---

### BREAK | id 2415819 | place of birth

**Q:** In what city was Pierre-Yves Barré born?  
**Answers:** Paris, City of Light, Paris, France  
**Gold page:** Pierre-Yves Barré | pop 57  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant] score 4.761: *François Poullain de la Barre* | François Poullain de la Barre was born on July 1647 in Paris, France, to a family with judicial nobility. He added "de la Barre" to his name later in life. After graduating in 1663 with a master of arts, he spent three years at the College of Sorbonne where he studied theology. In 1679, he became an ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [not relevant] score 6.091: *Barré (automobile)* | Barré was born in Cholet on 25 June 1864, but in 1888 relocated to nearby Parthenay, where he worked as a gunsmith. Six years later he moved again, establishing himself in 1894 at Niort in the rue Ricard Il, as a manufacturer and renter of cycles. France was in the middle of a massive cycling boom,  ...
- **First relevant under ms-marco-MiniLM-L-6-v2 (rank 2, retriever pos 3)** score 6.066: *Jean-Auguste Barre* | Jean Auguste Barre (25 September 1811 &ndash; 5 February 1896) was a French sculptor and medalist. Born in Paris, he was trained by his father Jean-Jacques Barre (1793–1855), a medalist. Barre studied at the École nationale supérieure des Beaux-Arts in Paris under Jean-Pierre Cortot, and he is mainl ...

Why (fill in): 

---

### BREAK | id 6113871 | place of birth

**Q:** In what city was Vitaliy Sobko born?  
**Answers:** Kharkiv, Kharkov, Chárkiv, Harkov, Khar'kov, Kharkoff  
**Gold page:** Vitaliy Sobko | pop 60  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 7

- **Retriever top-1** [relevant, gold page] score 3.276: *Vitaliy Sobko* | Vitaliy Sobko began his football career in Metalist Youth in Kharkiv. He transferred to FC Kremin Kremenchuk during 2009 winter transfer window.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 3)** [not relevant] score 6.453: *Vitaliy Antonov* | Vitaliy Borysovyvch Antonov (born December 12, 1962 in Stryi, Lviv Oblast) is an entrepreneur from Western Ukraine the founder of OKKO Group.

Why (fill in): 

---

### BREAK | id 5169150 | place of birth

**Q:** In what city was Mikael Eriksson born?  
**Answers:** Karlskoga  
**Gold page:** Mikael Eriksson (ice hockey) | pop 50  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 7.327: *Mikael Eriksson (ice hockey)* | Thorbjörn Mikael Eriksson (born January 3, 1987) is a Swedish professional ice hockey forward, currently playing with Växjö Lakers Hockey in the Swedish Elitserien (SEL). Eriksson was born and raised in Karlskoga, Sweden, with Bofors HC as his youth team. After scoring 13 goals and 35 points with Ka ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [not relevant] score 7.350: *Frans Otto Eriksson* | Eriksson was born in Badelunda, Västerås, Sweden. His family moved to Stenby, Adelsö, when he was six years old. At the age of thirteen, Eriksson moved back to Västerås, where he lived until his church confirmation.

Why (fill in): 

---

### BREAK | id 3680895 | genre

**Q:** What genre is Chaotic?  
**Answers:** novella  
**Gold page:** Chaotic (novella) | pop 55  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 5.773: *Chaotic (novella)* | Chaotic, part of the Women of the Otherworld series, is a novella written by Kelley Armstrong. It was published in an anthology of supernatural-themed novellas, called "Dates From Hell." This novella takes place between Haunted and Broken in the Women of the Otherworld series.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [not relevant] score 6.396: *Chaotic (TV series)* | Chaotic is an animated science fantasy television series produced by 4Kids Entertainment. It was animated by Canadian studio Bardel Entertainment for season 1 and South Korean studio Dong Woo Animation for season 2 and 3. It is based on the Danish trading card game of the same name. Much of the plot ...

Why (fill in): 

---

### BREAK | id 6275770 | genre

**Q:** What genre is Bridge?  
**Answers:** J-pop, Japanese pop, jpop  
**Gold page:** Bridge (Speed album) | pop 66  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 5.384: *Bridge (Speed album)* | Bridge is an album by J-pop girlband Speed, released on November 27, 2003. This album was released as part of the "Save the Children" charity project in 2003. It contains their new singles Be My Love and Walking In the Rain/Stars to Shine Again. The album is unique in that it is produced by differen ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 4)** [not relevant] score 5.415: *Alter Bridge* | Alter Bridge's music is often characterized and described as "heavy, yet melodic." Their music has been listed under several genres including hard rock, heavy metal, alternative metal, post-grunge, progressive metal, and alternative rock, with elements of progressive rock, thrash metal, and classic  ...

Why (fill in): 

---

### BREAK | id 5492591 | genre

**Q:** What genre is Progression?  
**Answers:** trance, trance music, Trance  
**Gold page:** Progression (album) | pop 80  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 4.712: *Progression (album)* | Progression is Markus Schulz's second Artist Album and was released in 2007. This progressive trance album was released under exclusive license in the United States and Canada to Ultra Records Inc. The album features the vocals of Kate Cameron, Anita Kelsey, Carrie Skipper and Dauby Talles. It also  ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [not relevant] score 4.770: *Age progression* | Age progression is an occasional theme in anime/manga, motion pictures, cartoons and comics, literature, and stage performances. One of the earliest mentions is the Athena origin legend, who leaped from Zeus's skull fully grown. The protagonist of the Vietnamese Giong legend grew up rapidly.

Why (fill in): 

---

### BREAK | id 1150155 | genre

**Q:** What genre is The Promoter?  
**Answers:** documentary film, documentary movie, doc, film documentary, motion picture documentary, documentary  
**Gold page:** The Promoter (2013 film) | pop 78  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 5.862: *The Promoter (2013 film)* | The Promoter is a 2013 independent feature documentary film made by Ragged Crow film production company. The film was produced by Sam Edwards and directed by Ed Edwards. The Promoter premiered at The London Independent Film Festival in 2013. It won two awards at the United Film Festival: Best Docume ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 3)** [not relevant] score 6.699: *Promoter (entertainment)* | A promoter works in entertainment industries, including music and sports, as an individual or organization in the business of marketing and promoting live, or pay-per-view and similar, events, such as concerts/gigs, sports events, festivals, raves, and nightclub performances.

Why (fill in): 

---

### BREAK | id 5838429 | genre

**Q:** What genre is Strangers?  
**Answers:** science fiction, SF, scifi, sci Fi, sci-Fi, science-fiction  
**Gold page:** Strangers (Dozois novel) | pop 32  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 7.133: *Strangers (Dozois novel)* | Strangers is a science fiction novel by American author Gardner Dozois, published in 1978. The novel was expanded from its original form as a novella, which first appeared in New Dimensions IV (edited by Robert Silverberg) in 1974. The novella was nominated for both the Hugo and Locus Poll Award, an ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [not relevant] score 7.231: *Strangers (French comic book)* | Strangers is a French comic book depicting a superhero team, consisting of many of Editions Lug' most popular heroes, all aliens residing on Earth (hence its name). It was written by Jean-Marc Lofficier and illustrated by various artists for publishers Semic Comics and Image Comics in 2002 and 2003.

Why (fill in): 

---

### BREAK | id 5998755 | country

**Q:** In what country is Tina?  
**Answers:** United States of America, the United States of America, America, U.S.A., USA, U.S.  
**Gold page:** Tina, West Virginia | pop 50  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 4

- **Retriever top-1** [relevant] score 5.197: *This Is Not Art* | This Is Not Art (TiNA) is a national festival of new media and arts organized in Newcastle, New South Wales, Australia each year over the October long weekend since 1998. TiNA is dedicated to the work and ideas of artistic communities not generally included in other major Australian arts festivals o ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 8)** [not relevant] score 6.121: *Tina Lund* | country as Denmark). The show was called "Tina Lund – Tæt på" (translated to English: Tina Lund – Close up). Tina Lund (born 1981 in Dallas, Texas) is a Danish professional equestrian (show jumper) living in Skævinge, Nordsjælland in Danmark Tina Lund is 19 times Danish Champion, three times Nordic  ...
- **First relevant under ms-marco-MiniLM-L-6-v2 (rank 4, retriever pos 7)** score 5.222: *Tina Dico* | Tina Dico (born Tina Dickow Danielsen on 14 October 1977) is a Danish singer-songwriter. She founded her own record label and releases her music independently, enjoying large success with her albums in her home country as well as critical acclaim across Europe. She is inspired by artists such as Tra ...

Why (fill in): 

---

### BREAK | id 4431678 | country

**Q:** In what country is Aminabad?  
**Answers:** Iran, Islamic Republic of Iran, Persia, ir, Islamic Rep. Iran, 🇮🇷  
**Gold page:** Aminabad, Kermanshah | pop 24  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant] score 7.667: *Aminabad, Bostanabad* | Aminabad (, also Romanized as Amīnābād) is a village in Qurigol Rural District, in the Central District of Bostanabad County, East Azerbaijan Province, Iran. At the 2006 census, its population was 37, in 6 families.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [not relevant] score 7.913: *Aminabad, Sindh* | Aminabad (امين آباد) is a subdivision of Hyderabad District in Sindh, Pakistan. It is a mainly Ismaili community, it is located at 28°56'20N 70°48'15E.
- **First relevant under ms-marco-MiniLM-L-6-v2 (rank 2, retriever pos 8)** score 7.670: *Aminabad, Mahabad* | Aminabad (, also Romanized as Amīnābād) is a village in Akhtachi-ye Gharbi Rural District, in the Central District of Mahabad County, West Azerbaijan Province, Iran. At the 2006 census, its population was 68, in 9 families.

Why (fill in): 

---

### BREAK | id 3381798 | country

**Q:** In what country is Arthur?  
**Answers:** United States of America, the United States of America, America, U.S.A., USA, U.S.  
**Gold page:** Arthur, Nevada | pop 72  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 3

- **Retriever top-1** [relevant] score 2.547: *Richard Arthur (Australian politician)* | Arthur was born in Aldershot, Hampshire, England and educated at Dover College. He received a Master of Arts from the University of St Andrews (1885) and a MB ChB from the University of Edinburgh (1888). He worked in the slums of Edinburgh, but contracted typhoid fever. He met and married his wife,  ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 9)** [not relevant] score 5.107: *John Arthur (Ghanaian politician)* | Arthur was born on 4 February 1915 at Anomabo in the Central Region of Ghana (then Gold Coast). He was educated at the Anomabo Wesleyan School where he obtained his Standard 7 Certificate.
- **First relevant under ms-marco-MiniLM-L-6-v2 (rank 3, retriever pos 8)** score 4.528: *Arthur (Besson book series)* | The Arthur series refers to a series of fantasy novels for children written by Luc Besson, a film director and producer, and published from 2002 to 2005 in France, the United States and the United Kingdom. This term also refers to the feature films based on them, which Besson wrote, produced and dir ...

Why (fill in): 

---

### BREAK | id 5353264 | country

**Q:** In what country is Oscar?  
**Answers:** United States of America, the United States of America, America, U.S.A., USA, U.S.  
**Gold page:** Oscar, West Virginia | pop 35  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant] score 1.695: *US-Ireland Alliance* | The Oscar Wilde Award is the award for cinematic contribution by Irish-Americans in the entertainment industries within the US. This award has beed awarded by the US-Ireland Alliance since 2006 before the Oscar season. The event is usually held at the beginning of the year and has a variety of celeb ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 10)** [not relevant] score 4.158: *Oscar Parish* | Oscar Parish (Oscars församling) is a parish in Östermalm's church district (kontrakt) in the Diocese of Stockholm, Sweden. The parish is located in Stockholm Municipality in Stockholm County. The parish forms its own pastorship.
- **First relevant under ms-marco-MiniLM-L-6-v2 (rank 2, retriever pos 8)** score 3.957: *Oscar, Louisiana* | Oscar is an unincorporated community located in the southeastern portion of Pointe Coupee Parish, Louisiana, United States. It is located primarily along Louisiana Highway 1 on the southern end of False River. This community was formerly home to the Oxbow restaurant and Bonaventure's Landing. Oscar' ...

Why (fill in): 

---

### BREAK | id 3416187 | country

**Q:** In what country is Awe?  
**Answers:** United States of America, the United States of America, America, U.S.A., USA, U.S.  
**Gold page:** Awe, Kentucky | pop 91  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant] score 4.780: *AWE (TV network)* | AWE (A Wealth of Entertainment; formerly Wealth TV) is an American lifestyle and entertainment cable network. Privately held by Herring Networks, Inc., the network operates several domestic and international television feeds while its primary production facilities and corporate headquarters are loca ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 4)** [not relevant] score 7.394: *Awe, Nigeria* | Awe is a Local Government Area in Nasarawa State, Nigeria. The LGA's headquarters is in Awe Town. Awe has a population of 116,080 (2005 estimates) and total land mass is 2800 km^2 The postal code of the Local Government is 951103, 951104, 951105.
- **First relevant under ms-marco-MiniLM-L-6-v2 (rank 2, retriever pos 9)** score 5.927: *Advanced Weapons and Equipment India Limited* | Advanced Weapons and Equipment India Limited (AWE) is an Indian state-owned defence company, headquartered in Kanpur, India established in 2021 as part of the restructuring and corporatisation of the Ordnance Factory Board into seven different Public Sector Undertakings. AWE primarily manufactures S ...

Why (fill in): 

---

### BREAK | id 4136000 | country

**Q:** In what country is Francis?  
**Answers:** Canada, Dominion of Canada, British North America, CAN, CA, ca  
**Gold page:** Francis (electoral district) | pop 74  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant] score -2.728: *Francis de Sales* | The island of St. François Atoll ; Saint Francis Hospital & Medical Center in Hartford, CT, United States. ; St. Francis de Sales Broadcast Center in Batangas City, Philippines houses two radio stations under the Catholic Media Network: 99.1 Spirit FM and ALFM 95.9 Radyo Totoo ; St. Francis de Sales ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 6)** [not relevant] score 5.633: *Miguel Francis* | Miguel Francis (born 28 March 1995) is a sprinter born in Montserrat, a British overseas territory who as of 5 April 2017 represents Great Britain internationally. Francis, a resident of Antigua and Barbuda following his evacuation from Montserrat at just 6 months old, competed for that nation prior ...
- **First relevant under ms-marco-MiniLM-L-6-v2 (rank 2, retriever pos 2)** score 4.047: *Pope Francis* | Pope Francis (Franciscus; Francesco; Francisco; born Jorge Mario Bergoglio, 17 December 1936) is the head of the Catholic Church and sovereign of the Vatican City State since 2013. Francis is the first pope to be a member of the Society of Jesus, the first from the Americas, the first from the South ...

Why (fill in): 

---

### BREAK | id 428077 | country

**Q:** In what country is Rafael Erich's cabinet?  
**Answers:** Finland, Republic of Finland, Finnia, Land of Thousand Lakes, fi, Suomi  
**Gold page:** Erich Cabinet | pop 53  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant] score -9.067: *Second presidency of Alan García* | Pinilla to go to the Ministry of Women and another for Luis Alva Castro go to the Ministry of Defense of Peru, but also speculated that Mercedes Cabanillas take that position. However, on 19 December were announced ministerial changes and changes were 6, 2 rotations and four new ministers, who swore ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 10)** [not relevant] score -0.881: *Rafael Paasio* | Paasio I Cabinet ; Paasio II Cabinet
- **First relevant under ms-marco-MiniLM-L-6-v2 (rank 2, retriever pos 4)** score -3.163: *Cabinet of Enrique Peñaranda* | Peñaranda's second cabinet was formed on 11 November 1940 and was the 103rd national cabinet of Bolivia. With the resignation of Arguedas, the offices he held were redistributed to different ministers. In this and future cabinets, the Office of Immigration would be held by the Ministry of Government ...

Why (fill in): 

---

### BREAK | id 2567382 | country

**Q:** In what country is Perth?  
**Answers:** Canada, Dominion of Canada, British North America, CAN, CA, ca  
**Gold page:** Perth (electoral district) | pop 97  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant] score 6.662: *Tourism in Perth* | Tourism in Perth, the capital city of Western Australia, is an important part of the Australian state's economy, contributing to the prosperity of businesses in the city, as well as other regions of the state. Perth had approximately 2.8 million domestic visitors and 0.7 million international visito ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 4)** [not relevant] score 6.683: *Perth, Tasmania* | Perth is a town in the Australian state of Tasmania. It lies 20 km south of Launceston, on the Midland Highway. The town had a population of 2,965 at the 2016 census, and is part of the Northern Midlands Council. Like nearby Longford, Perth is a historic town with many buildings dating back to the e ...

Why (fill in): 

---

### BREAK | id 4498593 | country

**Q:** In what country is Ara?  
**Answers:** India, Bharat, Hindustan, Bharatvarsh, in, IN  
**Gold page:** Ara, Jharkhand | pop 84  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant] score 5.409: *Amateurs Radio Algeriens* | The Amateurs Radio Algeriens (ARA; English: Association of Algerian Radio Amateurs) is a national non-profit organization for amateur radio enthusiasts in Algeria. The organisation was founded on March 23, 1963. Key membership benefits of the ARA include a QSL bureau for those amateur radio operator ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 3)** [not relevant] score 6.406: *Archives and Records Association, Ireland* | The ARA, Ireland is one of eleven ARA regions that span the whole of the UK and Ireland, each with its own regional committee. However, it enjoys a considerably greater level of autonomy than the other ten British regions.
- **First relevant under ms-marco-MiniLM-L-6-v2 (rank 2, retriever pos 2)** score 5.727: *Ara Eivissa* | Ara Eivissa (, Ara) is a political coalition formed in Ibiza in 2019. It was created ahead of the 2019 Spanish general election, the 2019 Balearic election and the 2019 local elections as an electoral alliance formed by Let's Win Ibiza (Guanyem), Republican Left of Catalonia (esquerra) and Equo (eQu ...

Why (fill in): 

---

### BREAK | id 4966829 | country

**Q:** In what country is Lima?  
**Answers:** United States of America, the United States of America, America, U.S.A., USA, U.S.  
**Gold page:** Lima (community), Wisconsin | pop 29  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant] score 3.010: *Lima metropolitan area* | The Lima metropolitan area has become an unofficial megacity (a metropolitan area of more than ten million people) as of 2017. It was the first in the Andean States, the fourth in South America, the fifth in Latin America and the seventh in the Americas. According to the Globalization and World Citi ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 5)** [not relevant] score 5.307: *Metropolis* | The Lima metropolitan area is Peru's capital and largest city with over 10 million inhabitants, more than one third of the total national population.
- **First relevant under ms-marco-MiniLM-L-6-v2 (rank 2, retriever pos 4)** score 4.645: *Peru* | Peru (Perú ; Piruw ; Piruw ), officially the Republic of Peru, is a country in western South America. It is bordered in the north by Ecuador and Colombia, in the east by Brazil, in the southeast by Bolivia, in the south by Chile, and in the south and west by the Pacific Ocean. Peru is a megadiverse  ...

Why (fill in): 

---

### BREAK | id 425031 | country

**Q:** In what country is El Carmen Rivero Tórrez?  
**Answers:** Bolivia, Plurinational State of Bolivia, bo, bol, 🇧🇴, Republic of Bolivia  
**Gold page:** El Carmen Rivero Tórrez | pop 64  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 3

- **Retriever top-1** [relevant] score 3.185: *El Carmen Airport* | El Carmen Airport is an airport serving the Bobonaza River village of Montalvo in Pastaza Province, Ecuador. The runway is within a bend of the river, and approaches to either end will cross the water. The Montalvo-El Carmen non-directional beacon (ident: MTL) is located near the runway.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 10)** [not relevant] score 3.648: *Church of el Carmen (Madrid)* | The Church of el Carmen (Spanish: Iglesia del Carmen) is a church located in Madrid, Spain. It was declared Bien de Interés Cultural in 1983. It was formerly part of the Convento del Carmen Calzado complex.

Why (fill in): 

---

### BREAK | id 5189030 | country

**Q:** In what country is Contest?  
**Answers:** France, fr, FR, République française, La France, Republic of France  
**Gold page:** Contest, Mayenne | pop 44  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant] score 1.577: *OGAE Video Contest* | of the Video Contest were presented on 5 February 2011. The OGAE Video Contest 2011 was the ninth edition of the competition. The contest took place in Wrocław, Poland after Justyna Steczkowska won the 2010 contest for Poland with "Kim tu jestem". Eleven countries participated in the contest. Andorr ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 3)** [not relevant] score 4.074: *List of countries in the Eurovision Song Contest* | The contest has been broadcast in several countries that do not compete, such as the United States, Canada, New Zealand, and China. Since 2000, it has been broadcast online via the Eurovision website. It was also broadcast in several countries East of the Iron Curtain that have since dissolved, such ...
- **First relevant under ms-marco-MiniLM-L-6-v2 (rank 2, retriever pos 8)** score 3.550: *List of Eurovision Song Contest entries (2004–present)* | inclusion within the traditional boundaries of Europe. Several countries from outside of Europe have previously submitted entries into the contest, including countries in Western Asia and North Africa, as well as transcontinental countries with only part of their territory in Europe. Australia, a co ...

Why (fill in): 

---

### BREAK | id 2300498 | country

**Q:** In what country is Vaiea?  
**Answers:** Niue, Niuē, nu, 🇳🇺  
**Gold page:** Vaiea | pop 98  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 3.962: *Vaiea* | Vaiea is one of the fourteen villages of Niue. Its population was 115 as of 2017.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [not relevant] score 5.392: *Vaie* | Vaie is a comune (municipality) in the Metropolitan City of Turin in the Italian region Piedmont, located about 35 km west of Turin in the Susa Valley. As of 31 December 2004, it had a population of 1,413 and an area of 7.1 km2. Vaie borders the following municipalities: Condove, Sant'Antonino di Su ...

Why (fill in): 

---

### BREAK | id 5435300 | country

**Q:** In what country is Peterson?  
**Answers:** United States of America, the United States of America, America, U.S.A., USA, U.S.  
**Gold page:** Peterson, Indiana | pop 47  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 3

- **Retriever top-1** [relevant] score 3.994: *Ferdinand Peterson* | Ferdinand Peterson (also Ferdinand Petersen; 13 March 1887 Lehtse Parish, Järva County – 18 February 1979 Chapel Hill, North Carolina, USA) was an Estonian engineer and politician. From 1918-1919, he was Minister of Roads in Estonian Provisional Government. In 1919, he was a member of Asutav Kogu. I ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 8)** [not relevant] score 5.683: *Gilles Peterson* | Peterson was born in Caen, Normandy, France to a French mother and Swiss father and moved with his family to South London during childhood. He is a French citizen and does not hold dual citizenship with Britain. As of 2018, Peterson lives in Stoke Newington in North London with his wife and two sons ...
- **First relevant under ms-marco-MiniLM-L-6-v2 (rank 3, retriever pos 5)** score 4.175: *Jaime Peterson* | Jaime Peterson (born September 29, 1971) is a Dominican-American former professional basketball player. A 2.06m forward-center, he was born in New York City to Dominican parents. After playing for three different high schools, including a postgraduate year at Maine Central Institute, Peterson played ...

Why (fill in): 

---

### BREAK | id 1918483 | country

**Q:** In what country is New York State Route 157?  
**Answers:** United States of America, the United States of America, America, U.S.A., USA, U.S.  
**Gold page:** New York State Route 157 | pop 78  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant] score 2.294: *New York State Route 155* | New York State Route 155 (NY 155) is a 16.85 mi state highway located entirely within Albany County in the Capital District of New York. The western terminus of the route is at NY 85A in Voorheesville. The eastern terminus is at NY 32 in Watervliet. NY 155 mainly serves as a connection to the Albany ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 10)** [not relevant] score 5.567: *List of highways numbered 157* | Ellipse sign 157.svg New Jersey Route 157 ; New Mexico 157.svg New Mexico State Road 157 ; NY-157.svg New York State Route 157 ; NY-157A.svg New York State Route 157A ; NC 157.svg North Carolina Highway 157 ; PA-157.svg Pennsylvania Route 157 ; South Carolina 157.svg South Carolina Highway 157 ; Sec ...
- **First relevant under ms-marco-MiniLM-L-6-v2 (rank 2, retriever pos 3)** score 5.271: *New York State Route 155* | 155 and CR 157 cross over the New York State Thruway (I-90), and cross through another section of the Albany Pine Bush Preserve. Soon leaving the city of Albany, the routes cross into the town of Colonie after a short stint back in Guilderland. Turning further to the northeast through Colonie, NY 15 ...

Why (fill in): 

---

### BREAK | id 5614172 | country

**Q:** In what country is Robinson?  
**Answers:** United States of America, the United States of America, America, U.S.A., USA, U.S.  
**Gold page:** Robinson, Minnesota | pop 79  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant] score 4.156: *Expeditie Robinson* | Expeditie Robinson is a popular reality television program in the Netherlands and Flanders (Belgium) that debuted in 2000. It was the second production worldwide of a format first shown in Swedish TV in 1997. The format, most notable under the title Survivor, has since then also been produced in man ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 6)** [not relevant] score 5.021: *Sozhasingarayer Robinson* | Sozhasingarayer Robinson , also widely known as simply S. Robinson (born 23 June 1980 in Pondicherry, India) is a professional Indian basketball player. He currently plays for the Tamil Nadu Basketball Team which competes in the India National Cup.
- **First relevant under ms-marco-MiniLM-L-6-v2 (rank 2, retriever pos 8)** score 4.336: *Robinsón Pitalúa* | Robinson Pitalúa Támara (September 3, 1964 &ndash; September 22, 1985) was a Colombian boxer, who represented his native country at the 1984 Summer Olympics in Los Angeles in the Men's Bantamweight division. Born in Montería, Córdoba Pitalúa won the bronze medal in the same weight category a year ea ...

Why (fill in): 

---

### BREAK | id 2100090 | country

**Q:** In what country is Donji Matejevac?  
**Answers:** Serbia, 🇷🇸, Republic of Serbia, Republika Srbija, rs, Srbija  
**Gold page:** Donji Matejevac | pop 78  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant] score 4.605: *Donji Milanovac* | Donji Milanovac is a town in eastern Serbia. It is situated in the Majdanpek municipality, in the Bor District. It is located on the right bank of Lake Đerdap on the Danube. The population of the town is 2,410 people (2011 census). Its name means "Lower Milanovac" (there is an Upper Milanovac, as we ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 3)** [not relevant] score 6.507: *Donji Banjevac* | Donji Banjevac (Cyrillic: Доњи Бањевац) is a village in the municipality of Kakanj, Bosnia and Herzegovina.

Why (fill in): 

---

### BREAK | id 4903474 | director

**Q:** Who was the director of La Rival?  
**Answers:** Chano Urueta, Santiago Eduardo Urueta Sierra  
**Gold page:** La Rival | pop 45  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 9.461: *La Rival* | La Rival ("The Rival") is a 1955 Mexican film. It was directed by Chano Urueta.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [not relevant] score 9.591: *The Rival (film)* | The Rival (La rivale) is a 1955 Italian-French melodrama film directed by Anton Giulio Majano.

Why (fill in): 

---

### BREAK | id 311014 | director

**Q:** Who was the director of Vanity?  
**Answers:** Adrian Brunel, Adrian Hope Brunel  
**Gold page:** Vanity (1935 film) | pop 54  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 3

- **Retriever top-1** [relevant, gold page] score 8.749: *Vanity (1935 film)* | Vanity is a 1935 British comedy film directed by Adrian Brunel and starring Jane Cain, Percy Marmont and John Counsell. The plot concerns a conceited actress, convinced of the general adoration in which she is held, faking her own death in order to gratify herself by observing the depth of grief cau ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 7)** [not relevant] score 9.041: *Vanity (1927 film)* | Vanity is a 1927, American silent drama film directed by Donald Crisp and starring Leatrice Joy. The film was written by Douglas Doty, produced by DeMille Pictures Corporation and distributed by Producers Distributing Corporation.

Why (fill in): 

---

### BREAK | id 2187704 | capital of

**Q:** What is Kluczewsko the capital of?  
**Answers:** Gmina Kluczewsko  
**Gold page:** Kluczewsko | pop 65  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 7.994: *Kluczewsko* | Kluczewsko is a village in Włoszczowa County, Świętokrzyskie Voivodeship, in south-central Poland. It is the seat of the gmina (administrative district) called Gmina Kluczewsko. It lies approximately 9 km north of Włoszczowa and 50 km west of the regional capital Kielce. The village has a population ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [not relevant] score 8.081: *Kluczbork* | Kluczbork (Kreuzburg O.S., ) is a town in southern Poland with 23,554 inhabitants (2019), situated in the Opole Voivodeship. It is the capital of Kluczbork County and an important railroad junction. In Kluczbork the major rail line from Katowice splits into two directions – westwards to Wrocław and  ...

Why (fill in): 

---

### BREAK | id 5965946 | screenwriter

**Q:** Who was the screenwriter for The Worst Years of Our Lives?  
**Answers:** David Trueba  
**Gold page:** The Worst Years of Our Lives | pop 89  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 8.223: *The Worst Years of Our Lives* | Los peores años de nuestra vida (English: The Worst Years of Our Life) is a 1994 Spanish comedy film directed by Emilio Martínez Lázaro and written by David Trueba. The film was nominated for four Goya Awards, winning one.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 4)** [not relevant] score 8.408: *Middle School: The Worst Years of My Life (film)* | On August 4, 2015, it was announced that Steve Carr would direct the film adaptation of James Patterson's 2011 novel Middle School: The Worst Years of My Life, with a script written by Chris Bowman and Hubbel Palmer. Although Carr originally planned his next project to be an R-rated comedy, he accep ...

Why (fill in): 

---

### BREAK | id 5348487 | screenwriter

**Q:** Who was the screenwriter for Oregon?  
**Answers:** Lisa Zwerling  
**Gold page:** Oregon (Awake) | pop 72  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 5.361: *Oregon (Awake)* | The episode was written by consulting producer Lisa Zwerling, and directed by Aaron Lipstadt; it was Zwerling and Lipstadt's first writing credit, and was Lipstadt's first directing credit on the series. This is the second episode that was not written by series creator and executive producer Kyle Ki ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 5)** [not relevant] score 5.495: *Jonathan Raymond* | Jonathan Raymond is an American writer living in Portland, Oregon. He is best known for writing the novels The Half-Life and Rain Dragon, and for writing the short stories or novels for the films Old Joy, Wendy and Lucy, and First Cow, all directed by Kelly Reichardt, with whom he co-wrote the scree ...

Why (fill in): 

---

### BREAK | id 1108231 | composer

**Q:** Who was the composer of Miss You?  
**Answers:** Charles Tobias, Harry Tobias  
**Gold page:** Miss You (1929 song) | pop 73  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 7.499: *Miss You (1929 song)* | "Miss You" is a 1929 song by the Tobias brothers: Charles Tobias, Harry Tobias and Henry Tobias. It was the three brothers' first published song, and their first hit, but one of the few songs where all three collaborated. The song was revived for the 1942 film Strictly in the Groove when it was sung ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 3)** [not relevant] score 7.618: *Robert Uhlmann (composer)* | Miss You" ; 2008 – Arash – "Na Morya" (feat. Anna Semenovich) ; 2009 – Basshunter – "Every Morning" ; 2009 – Aysel Teymurzadeh and Arash – "Always" ; 2009 – Arash – "Kandi" (feat. Lumidee) ; 2010 – Arash – "Broken Angel" (feat. Helena) ; 2010 – Arash – "Dasa Bala" (feat. Timbuktu & Yag) ; 2010 – Bas ...

Why (fill in): 

---

### BREAK | id 1108230 | composer

**Q:** Who was the composer of Miss You?  
**Answers:** Charles Tobias, Harry Tobias  
**Gold page:** Miss You (1929 song) | pop 73  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 7.499: *Miss You (1929 song)* | "Miss You" is a 1929 song by the Tobias brothers: Charles Tobias, Harry Tobias and Henry Tobias. It was the three brothers' first published song, and their first hit, but one of the few songs where all three collaborated. The song was revived for the 1942 film Strictly in the Groove when it was sung ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 3)** [not relevant] score 7.618: *Robert Uhlmann (composer)* | Miss You" ; 2008 – Arash – "Na Morya" (feat. Anna Semenovich) ; 2009 – Basshunter – "Every Morning" ; 2009 – Aysel Teymurzadeh and Arash – "Always" ; 2009 – Arash – "Kandi" (feat. Lumidee) ; 2010 – Arash – "Broken Angel" (feat. Helena) ; 2010 – Arash – "Dasa Bala" (feat. Timbuktu & Yag) ; 2010 – Bas ...

Why (fill in): 

---

### BREAK | id 3198188 | religion

**Q:** What is the religion of Carlo Curis?  
**Answers:** Catholic Church, Roman Catholic Church, Church, Roman Apostolic Catholic Church  
**Gold page:** Carlo Curis | pop 85  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 3

- **Retriever top-1** [relevant] score -5.327: *Edmondo De Amicis* | representation of his theatral drama titled San Paolo, interpreted by the Italian actor and mason Giovanni Emanuel. His book Cuore has been considered for decades an educative textbook largely read and studied in the Italian public schools. Some literary critics noted it substituted the traditional  ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [not relevant] score 3.328: *Carlo Maria Curci* | Carlo Maria Curci (1810 in Naples – June 8, 1891 in Florence) was an Italian theologian from Naples.
- **First relevant under ms-marco-MiniLM-L-6-v2 (rank 3, retriever pos 4)** score 2.813: *Carlo Maria Curci* | Conflict between the Church and Italy" (Il Moderno Dissidio tra la Chiesa e l'Italia, published in 1878) he called for the separation of church and state in Italy. This was followed by "The New Italy and The Old Zealots" (La Nuova Italia ed i Vecchi Zelanti, published in 1881), another attack on the ...

Why (fill in): 

---

### BREAK | id 957958 | sport

**Q:** What sport does Francisco Javier Lloret Martínez play?  
**Answers:** association football, football, soccer  
**Gold page:** Javi Salero | pop 66  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant] score 3.304: *José Martínez Morote* | José Martínez Morote (born 5 February 1984 in Hellín, Albacete) is a Paralympic athlete from Spain competing mainly in category T20 track and field events. He has an intellectual disability, attended school in Cruz de Mayo and serves as a mentor to local track and field athletes. While he originally ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 7)** [not relevant] score 5.820: *Javier Bosma* | Francisco Javier Bosma Mínguez (born 6 November 1969 in Roses, Girona) is a former Spanish beach volleyball player, who won the silver medal in the men's beach volleyball tournament at the 2004 Summer Olympics in Athens together with Pablo Herrera. Javier Bosma started playing beach volleyball in 19 ...
- **First relevant under ms-marco-MiniLM-L-6-v2 (rank 2, retriever pos 3)** score 4.371: *Francisco Javier Gómez Noya* | Gómez took up triathlon at the age of 15 after previously playing football and competing in swimming. However his career suffered a setback in 2000 when a routine medical test by the Consejo Superior de Deportes (CSD) revealed an "abnormal heart valve", leading to a six-year battle between Gómez and ...

Why (fill in): 

---

### BREAK | id 2912427 | sport

**Q:** What sport does Radek Opršal play?  
**Answers:** association football, football, soccer  
**Gold page:** Radek Opršal | pop 31  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 6.328: *Radek Opršal* | Radek Opršal (born 9 May 1978, Ostrava, Czechoslovakia) is a retired Czech footballer.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [not relevant] score 6.683: *Radek Havel (ice hockey)* | Radek Havel (born May 30, 1994) is a Czech professional ice hockey defenceman. He currently plays with Piráti Chomutov in the Czech Extraliga. Havel made his Czech Extraliga debut playing with Piráti Chomutov debut during the 2012–13 Czech Extraliga season.

Why (fill in): 

---

### BREAK | id 3475000 | sport

**Q:** What sport does Diego Díaz Garrido play?  
**Answers:** association football, football, soccer  
**Gold page:** Diego Díaz (Spanish footballer) | pop 62  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant] score 4.508: *Diego Gama (Mexican footballer)* | Diego began his football career at his home town team Toluca in 2010. He progressed through the ranks having successful seasons with the affiliate teams until he was called up to the senior team in 2014. He made his first appearance with the first team August 6, 2014 in a Cup match against Mérida co ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 9)** [not relevant] score 6.737: *Diego Gama (Mexican footballer)* | After spending one year with Atlético Madrid Juvenil A, Diego Gama returned to Toluca to play in the Liga MX. He was given the number 17 shirt. He made his first return appearance on July 25, 2015 during the season opener against Tigres, coming in as a substitute for Enrique Triverio in the 76th min ...
- **First relevant under ms-marco-MiniLM-L-6-v2 (rank 2, retriever pos 2)** score 5.688: *Diego Díaz Ahumada* | On January 2021, he announced his retirement from playing football at professional level due to a knee injury.

Why (fill in): 

---

### BREAK | id 331490 | sport

**Q:** What sport does Walter Pfeiffer play?  
**Answers:** association football, football, soccer  
**Gold page:** Walter Pfeiffer (footballer) | pop 77  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant] score 6.204: *Siegfried Pfeiffer* | Dr Siegfried Pfeiffer (19 October 188315 February 1959) was a Swiss international footballer. He played mainly as striker, but also as midfielder. Between the years 1899 und 1908 Pfeiffer played a total of 72 games for FC Basel scoring a total of 28 goals. He was also member of the FC Basel board of ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 3)** [not relevant] score 6.871: *Walter Pfeiffer (rower)* | Waldemar Herbert "Walter" Pfeiffer (15 May 1892 – 11 May 1950), listed by one source as William Pfeiffer, was a South Australian rower. He was a three-time national champion who represented Australia at the 1924 Summer Olympics in the men's eight.

Why (fill in): 

---

### BREAK | id 1319519 | sport

**Q:** What sport does 1990–91 British Basketball League season play?  
**Answers:** basketball, hoops, b-ball, basket ball, BB, Basketball  
**Gold page:** 1990–91 British Basketball League season | pop 87  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 5

- **Retriever top-1** [relevant] score 1.647: *2010–11 British Basketball League season* | The 2010–2011 season was the 24th campaign of the British Basketball League since the league's establishment in 1987. This season saw the league reduced to 12 teams with the withdrawal of London Capital during the summer and was the first campaign ever to not feature a club from the capital city Lon ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 6)** [not relevant] score 6.741: *1990–91 BHL season* | The 1990–91 BHL season was the ninth season of the British Hockey League, the top level of ice hockey in Great Britain. 10 teams participated in the league, and the Durham Wasps won the league title by finishing first in the regular season. They also won the playoff championship
- **First relevant under ms-marco-MiniLM-L-6-v2 (rank 5, retriever pos 5)** score 2.689: *2009–10 British Basketball League season* | The 2009–2010 season of the British Basketball League (BBL) was the 23rd season since the league's establishment in 1987. The regular season commenced on 25 September 2009, when Milton Keynes Lions claimed the first win of the season with a 94–81 victory in the opening game against Worcester Wolves. ...

Why (fill in): 

---

### BREAK | id 2748925 | sport

**Q:** What sport does Bob Priddy play?  
**Answers:** basketball, hoops, b-ball, basket ball, BB, Basketball  
**Gold page:** Bob Priddy (basketball) | pop 78  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 8.397: *Bob Priddy (basketball)* | Robert B. Priddy (born March 24, 1930) is an American former professional basketball player. Priddy was selected in the 1952 NBA draft by the Baltimore Bullets after a collegiate career at New Mexico A&M. He played for the Bullets in just 16 games during the 1952–53 season.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [not relevant] score 8.533: *Bob Priddy* | Robert Simpson Priddy (born December 10, 1939) is a retired American professional baseball player. He was a right-handed pitcher in Major League Baseball from 1962 to 1971, with the exception of the 1963 season. Priddy batted right-handed, stood 6 ft tall and weighed 200 lb. He was born in Pittsburg ...

Why (fill in): 

---

### BREAK | id 226762 | sport

**Q:** What sport does Willi Kirsei play?  
**Answers:** association football, football, soccer  
**Gold page:** Willi Kirsei | pop 44  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant] score 1.971: *Willi Koslowski* | Willi Koslowski (born 17 February 1937) is a former German football player. Striker Koslowski scored his only goal in his games for West Germany on the day of his debut, the third one of the West Germans in a 3–0 win over Uruguay in April 1962. He added two further appearances, one at the 1962 FIFA  ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [not relevant] score 4.647: *Willi Kirschner* | Wilhelm Kirschner, nicknamed Kiri, (9 December 1911 – 26 March 1994) was a Romanian male handball player. He was a member of the Romania men's national handball team. He was a part of the team at the 1936 Summer Olympics, playing 3 matches and scoring two goals. On club level he played for Hermannst ...
- **First relevant under ms-marco-MiniLM-L-6-v2 (rank 2, retriever pos 10)** score 2.516: *Tobias Willi* | Tobias Willi (born 14 December 1979 in Freiburg) is a German former professional football midfielder who played for SC Freiburg, Austria Salzburg, and MSV Duisburg.

Why (fill in): 

---

### BREAK | id 2025544 | sport

**Q:** What sport does Francis play?  
**Answers:** association football, football, soccer  
**Gold page:** Francis (footballer, born 1981) | pop 60  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant] score 6.166: *Shaun Francis* | Francis played three years of college soccer at Lindsey Wilson College between 2007 and 2009 entering as a Sophomore. As a Sophomore he appeared in 21 matches and scored his first collegiate goal on 29 October against Campbellsville University. His only goal of the season. As a Junior he appeared in ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 7)** [not relevant] score 6.905: *Torin Francis* | Francis played college basketball in the United States at the University of Notre Dame with the Notre Dame Fighting Irish.
- **First relevant under ms-marco-MiniLM-L-6-v2 (rank 2, retriever pos 9)** score 6.370: *Russ Francis* | Russell Ross Francis (born April 3, 1953), is a retired American football player, a tight end for thirteen seasons in the National Football League (NFL) with the New England Patriots and San Francisco 49ers. Francis finished his NFL career with 393 receptions for 5,262 yards and 40 touchdowns. He wa ...

Why (fill in): 

---

### BREAK | id 5035834 | sport

**Q:** What sport does Lukáš Bodeček play?  
**Answers:** association football, football, soccer  
**Gold page:** Lukáš Bodeček | pop 37  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 3

- **Retriever top-1** [relevant, gold page] score 6.286: *Lukáš Bodeček* | Lukáš Bodeček (born 25 April 1988) is a retired Czech footballer.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 4)** [not relevant] score 7.491: *Lukáš Bokroš* | Lukáš Bokroš (born September 9, 1982) is a Slovak former professional ice hockey left winger. Bokroš played six games for HC Zlín of the Czech Extraliga during the 2006–07 season. He also played in the Tipsport Liga for HK Dukla Trenčín, HKM Zvolen, MHC Martin and MHK Dubnica as well as in the Ligue ...
- **First relevant under ms-marco-MiniLM-L-6-v2 (rank 3, retriever pos 7)** score 6.858: *Lukáš Mareček* | Lukáš Mareček (born 17 April 1990) is a Czech footballer who plays for Teplice. He is member of the Czech under-21 team. He represented the team at the 2011 UEFA European Under-21 Football Championship.

Why (fill in): 

---

### BREAK | id 4339770 | sport

**Q:** What sport does Harry Clay play?  
**Answers:** association football, football, soccer  
**Gold page:** Harry Clay | pop 54  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant] score 0.571: *Thomas Clay* | In 1923 Thomas had been a trialist for Leicestershire County Cricket Club and between 1926 and 1929 during his time at Spurs he took up cricket coaching at Public Schools including Highgate, St Paul's and Berkhamsted. He coached Dutch football side HVV Den Haag between 1937 and 1939. After retiring  ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 6)** [not relevant] score 3.937: *Liz Clay* | Clay was a keen dancer when she was young. She became interested in athletics after watching her younger brother Harry compete, and joined Hornsby Little Athletics as an under-10. She made her junior international debut at the 2014 World Juniors in the 100m hurdles, but had to withdraw from the team ...
- **First relevant under ms-marco-MiniLM-L-6-v2 (rank 2, retriever pos 7)** score 3.110: *Thomas Clay* | Tommy Clay (19 November 1892 – 21 February 1949) was a professional footballer who played fullback for Leicester Fosse (the original name for Leicester City), Tottenham Hotspur and England during the 1910s and 1920s.

Why (fill in): 

---

### BREAK | id 3262149 | sport

**Q:** What sport does Albert Cox play?  
**Answers:** association football, football, soccer  
**Gold page:** Albert Cox | pop 71  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant] score 8.090: *Albert Cox (footballer)* | Albert Edward Harrison Cox (24 June 1917 in Treeton, Rotherham – April 2003) was a footballer who played as a left-back for Sheffield United and Halifax Town.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 6)** [not relevant] score 8.230: *Abbie Cox* | Albert Edward "Abbie" Cox (July 16, 1902 – May 10, 1985) was a Canadian professional ice hockey goaltender. Cox played a total of five games in the National Hockey League for the Montreal Maroons, New York Americans, Detroit Red Wings and Montreal Canadiens. He was born in London, Ontario. Cox playe ...

Why (fill in): 

---

### BREAK | id 5034677 | sport

**Q:** What sport does Luka Glavaš play?  
**Answers:** association football, football, soccer  
**Gold page:** Luka Glavas | pop 98  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 6.087: *Luka Glavas* | Luka Glavas (Luka Glavaš; born 20 January 1985) is a former Australian footballer.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [not relevant, gold page] score 7.098: *Luka Glavas* | Luka Glavas played for Hurstville Zagreb from 2003 to 2004, Melbourne Knights from 2004 to 2005 and Sydney United from 2005 to 2006. In the 2006 NSW Premier League Grand Final against Blacktown City Demons, Glavas scored all four goals in a 4–0 win for Sydney United. Glavas then joined Perth Glory i ...
- **First relevant under ms-marco-MiniLM-L-6-v2 (rank 2, retriever pos 9)** score 6.314: *Marin Glavaš* | Marin Glavaš (born 17 March 1992) is a Croatian professional footballer who plays as a winger, currently playing for Krško in the Slovenian Second League.

Why (fill in): 

---

### BREAK | id 1054383 | sport

**Q:** What sport does Michal Vacek play?  
**Answers:** bobsleigh, bobsledding, bobsled, bobsleighing, Bobsled  
**Gold page:** Michal Vacek | pop 36  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 6.336: *Michal Vacek* | Michal Vacek (born March 10, 1987 in Prague) is a Czech bobsledder. Vacek competed at the 2014 Winter Olympics for the Czech Republic. He teamed with driver Jan Vrba in the two-man event, finishing 24th, and with Vrba, Dominik Dvořák and Dominik Suchý in the four-man event, finishing 16th. As of Apr ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 4)** [not relevant] score 7.701: *Michal Ondráček* | Michal Ondráček (born 8 June 1973) is a retired Czech football player who played in the Czech First League for FC Baník Ostrava and SK České Budějovice. He later played for clubs including MFK Karviná and FC Hlučín.

Why (fill in): 

---

### BREAK | id 1114616 | author

**Q:** Who is the author of Saint?  
**Answers:** Lino Rulli  
**Gold page:** Saint (book) | pop 29  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 3

- **Retriever top-1** [relevant, gold page] score 6.437: *Saint (book)* | Saint: Why I Should Be Canonized Right Away is a book written by American Catholic radio host Lino Rulli. It was released on September 3, 2013 and is the sequel to Rulli's 2011 book, Sinner.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [not relevant] score 8.642: *Saint (novel)* | Saint is a 2006 mystery novel written by Ted Dekker. It is the second in the series of the 'Project Showdown' Books which are also called 'The Paradise Novels'.

Why (fill in): 

---

### BREAK | id 5317180 | author

**Q:** Who is the author of Nuclear Alert?  
**Answers:** Jean-Michel Charlier  
**Gold page:** Nuclear Alert (Buck Danny) | pop 64  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 6.741: *Nuclear Alert (Buck Danny)* | Nuclear Alert is the thirteenth story arc in Buck Danny, a Franco-Belgian comic book series by Jean-Michel Charlier and.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 9)** [not relevant, gold page] score 6.856: *Nuclear Alert (Buck Danny)* | Like the rest of "Buck Danny," Nuclear Alert was originally published in several (three) different novels before being made into a single album during the nineties. The three novels were Mission Apocalypse, Les Pilotes de l'Enfer (The Pilots from Hell), and Le Feu du Ciel (Fire From Heaven), in 1982 ...

Why (fill in): 

---

### BREAK | id 4124871 | author

**Q:** Who is the author of For a Living?  
**Answers:** Peter Oresick  
**Gold page:** For a Living | pop 37  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 3

- **Retriever top-1** [relevant, gold page] score 6.548: *For a Living* | edited by Nicholas Coles and Peter Oresick, both of the University of Pittsburgh. It is a companion volume to their critically acclaimed Working Classics: Poems on Industrial Life, an anthology of blue-collar work poetry. For a Living remains in print since its first publication in 1995 by the Unive ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 5)** [not relevant] score 8.046: *For Us, the Living* | For Us, The Living: A Comedy of Customs is a science fiction novel by American writer Robert A. Heinlein. It was written in 1938 and published for the first time in 2003. Heinlein admirer and science fiction author Spider Robinson titled his introductory essay "RAH DNA", as he believes this first, u ...

Why (fill in): 

---

### BREAK | id 4034856 | author

**Q:** Who is the author of Empire?  
**Answers:** H. Beam Piper, Henry Beam Piper, Horace Beam Piper, Herbert Beam Piper  
**Gold page:** Empire (H. Beam Piper book) | pop 82  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 8.848: *Empire (H. Beam Piper book)* | Empire is a collection of short stories by American writer H. Beam Piper, edited by John F. Carr. The book was published in 1981 by Ace Books, and again in 1986. Most of these stories take place in his Terro-Human Future History, with the sole exception being "The Return".
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 6)** [not relevant] score 9.036: *Empire (graphic novel)* | Empire is a 1978 graphic novel written by Samuel R. Delany and illustrated by Howard Chaykin.

Why (fill in): 

---

### BREAK | id 5332462 | author

**Q:** Who is the author of Old Money?  
**Answers:** Wendy Wasserstein  
**Gold page:** Old Money (play) | pop 86  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 8.173: *Old Money (play)* | Old Money is a play written by Wendy Wasserstein. The play is "a comedy of manners, one that examines the theme of materialism."
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 4)** [not relevant] score 9.215: *Nelson W. Aldrich Jr.* | Nelson W. Aldrich Jr. (born 1935) is an American editor and the author of Old Money: The Mythology of Wealth in America (Alfred A. Knopf, 1988; Allworth Press, 1996) and George, Being George (Random House, 2008), the story of author and socialite George Plimpton told via first hand accounts of many  ...

Why (fill in): 

---

### BREAK | id 3980147 | author

**Q:** Who is the author of Eclipse?  
**Answers:** James Swallow  
**Gold page:** Eclipse (Judge Dredd novel) | pop 69  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 4

- **Retriever top-1** [relevant, gold page] score 8.674: *Eclipse (Judge Dredd novel)* | Eclipse (2004) is an original novel written by James Swallow and based on the long-running British science fiction comic strip Judge Dredd. It is Swallow's first Judge Dredd novel.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [not relevant] score 9.301: *Eclipse of the Sun (novel)* | Eclipse of the Sun is the debut novel by English author Phil Whitaker. It won the John Llewellyn Rhys Prize in 1997, a Betty Trask Award in 1998, and was shortlisted for the 1997 Whitbread First Novel Award.

Why (fill in): 

---

### BREAK | id 5141442 | author

**Q:** Who is the author of Men and Women?  
**Answers:** David Belasco  
**Gold page:** Men and Women (play) | pop 91  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 8.232: *Men and Women (play)* | Men and Women is an American play written by David Belasco and Henry Churchill de Mille. It was featured on Broadway in 1890, opening at Proctor's Twenty-Third Street Theater on October 21, 1890. The cast included Maude Adams. It proved successful with audiences, and played for over 200 performances ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 8)** [not relevant] score 9.042: *Men and Women (poetry collection)* | Men and Women is a collection of fifty-one poems in two volumes by Robert Browning, first published in 1855. While now generally considered to contain some of the best of Browning's poetry, at the time it was not received well and sold poorly.

Why (fill in): 

---

### BREAK | id 3680896 | author

**Q:** Who is the author of Chaotic?  
**Answers:** Kelley Armstrong, Sarah  
**Gold page:** Chaotic (novella) | pop 55  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 7.963: *Chaotic (novella)* | Chaotic, part of the Women of the Otherworld series, is a novella written by Kelley Armstrong. It was published in an anthology of supernatural-themed novellas, called "Dates From Hell." This novella takes place between Haunted and Broken in the Women of the Otherworld series.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 3)** [not relevant] score 9.076: *James A. Yorke* | Together with Kathleen T. Alligood and Tim D. Sauer, he was the author of the book Chaos: An Introduction to Dynamical Systems.

Why (fill in): 

---

### BREAK | id 5347073 | author

**Q:** Who is the author of Opus?  
**Answers:** Michael Hollinger  
**Gold page:** Opus (play) | pop 92  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 2

- **Retriever top-1** [relevant, gold page] score 7.353: *Opus (play)* | Opus is a 2006 play written by Michael Hollinger.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [not relevant] score 7.610: *Opus 100* | Opus 100 is a collection by American writer and scientist Isaac Asimov. It was published by Houghton Mifflin on 16 October 1969. Asimov chose to celebrate the publication of his hundredth book by writing about his previous 99 books, including excerpts from short stories and novels, as well as nonfic ...

Why (fill in): 

---

### BREAK | id 2091805 | capital

**Q:** What is the capital of Sal?  
**Answers:** Espargos  
**Gold page:** Sal, Cape Verde (municipality) | pop 30  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 4

- **Retriever top-1** [relevant] score 0.821: *Rotselaar* | has 4 habitational centres: Espargos with the main urban and administrative centre and the international airport of Cape Verde, Santa Maria, where tourism and hotels are situated, Pedra de Lume, once the site of salt collection (hence the name of the island, "sal" is Portuguese for "salt"), and Palm ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 7)** [not relevant] score 6.857: *Principality of Salm* | The capital of Salm was Bocholt. Salm had an area of about 1,760 km2 and a population of 59,086. It covered approximately the same area as the present-day District of Borken.
- **First relevant under ms-marco-MiniLM-L-6-v2 (rank 4, retriever pos 6)** score 2.476: *Sal, Cape Verde* | Espargos (city) ; Murdeira ; Palmeira (town) ; Pedra de Lume ; Santa Maria (city) ; Terra Boa Administratively, the island of Sal is covered by one municipality, Concelho do Sal. This municipality consists of one freguesia (civil parish), Nossa Senhora das Dores, which also covers the whole island.  ...

Why (fill in): 

---

### BREAK | id 1688613 | capital

**Q:** What is the capital of Gmina Brzeszcze?  
**Answers:** Brzeszcze  
**Gold page:** Gmina Brzeszcze | pop 74  
**Ranks of first relevant passage:** retriever 1, ms-marco-MiniLM-L-6-v2 6

- **Retriever top-1** [relevant] score 4.474: *Brzeszcze* | Brzeszcze (German: Brisk) is a town in Oświęcim County, Lesser Poland Voivodeship in southern Poland, near Oświęcim. , Brzeszcze has about 12,000 citizens. The history of the town dates back to the 15th century, and it was probably founded by Flemish settlers. Brzeszcze lies along regional roads nr. ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 5)** [not relevant] score 7.077: *Brzeszczyny* | Brzeszczyny (Schwillgarben) is a village in the administrative district of Gmina Braniewo, within Braniewo County, Warmian-Masurian Voivodeship, in northern Poland, close to the border with the Kaliningrad Oblast of Russia. It lies approximately 8 km south-east of Braniewo and 72 km north-west of th ...

Why (fill in): 

---

## Fixes (sample)

### FIX | id 1111661 | sport

**Q:** What sport does Guyana women's national field hockey team play?  
**Answers:** field hockey, hockey  
**Gold page:** Guyana women's national field hockey team | pop 85  
**Ranks of first relevant passage:** retriever 4, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant, gold page] score 6.598: *Guyana women's national field hockey team* | 2010 – 5th place ; 2014 – 6th place ; 2018 – 7th place
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 4)** [relevant, gold page] score 8.474: *Guyana women's national field hockey team* | The Guyana women's national field hockey team represents Guyana in women's international field hockey competitions.

Why (fill in): 

---

### FIX | id 5346275 | author

**Q:** Who is the author of Operator?  
**Answers:** David Williamson, David Keith Williamson  
**Gold page:** Operator (play) | pop 70  
**Ranks of first relevant passage:** retriever 4, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant] score 3.672: *Operator (2016 film)* | Operator is a 2016 American comedy-drama film directed by Logan Kibens from a screenplay by Sharon Greene and Logan Kibens. It stars Martin Starr as Joe, a programmer and obsessive self-quantifier, and Mae Whitman as Emily, a budding comedy performer, who are a happily married couple until they deci ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 4)** [relevant, gold page] score 5.120: *Operator (play)* | Operator is a play by David Williamson. Williamson's son Rory played the lead role during its original production.

Why (fill in): 

---

### FIX | id 3046562 | place of birth

**Q:** In what city was Franghískos Papamanólis born?  
**Answers:** Ano Syros  
**Gold page:** Frangiskos Papamanolis | pop 57  
**Ranks of first relevant passage:** retriever 3, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant] score 0.132: *Manthos Papagiannis* | Papagiannis was born in Argyrocastro, Epirus region, Ottoman Empire (modern Gjirokastër, southern Albania) to a local Greek family. He was one of the representatives of the town's Greek community. Papagiannis was one of the most active merchants in his homeland as well as in the nearby Venetian poss ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 3)** [relevant, gold page] score 7.445: *Frangiskos Papamanolis* | Frangiskos Papamanolis (Φραγκίσκος Παπαμανώλης, born on December 5, 1936 in Ano Syros, Greece) is the Roman Catholic bishop emeritus of Syros and Milos, bishop emeritus of Santorini and Apostolic Administrator emeritus of Crete. In 1962 Papamanolis was ordained priest of the Order of Friars Minor Ca ...

Why (fill in): 

---

### FIX | id 4430730 | country

**Q:** In what country is Rizuiyeh?  
**Answers:** Iran, Islamic Republic of Iran, Persia, ir, Islamic Rep. Iran, 🇮🇷  
**Gold page:** Rizuiyeh | pop 25  
**Ranks of first relevant passage:** retriever 2, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant] score -4.597: *Riasanites* | Poland, USSR and Yemen
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 3)** [relevant] score 4.829: *Arzuiyeh* | Arzuiyeh (, also romanized as Arzū’īyeh, Arzoo’eyeh, Orzū’īyeh, ‘Orsū’īyeh, and Ozū’īyeh; also known as Ārzū) is a city and capital of Arzuiyeh County, in Kerman Province, Iran. At the 2006 census, its population was 5,668, in 1,286 families.

Why (fill in): 

---

### FIX | id 5908270 | genre

**Q:** What genre is The Angel?  
**Answers:** horror film, horror movie  
**Gold page:** The Angel (2007 film) | pop 75  
**Ranks of first relevant passage:** retriever 3, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant] score 3.525: *The Angel (1982 film)* | A CD album containing the soundtrack accompanying the film, composed by Michèle Bokanowski, the director's wife, was released during 2003 by the label trAace under the title L'Ange.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 3)** [relevant, gold page] score 7.015: *The Angel (2007 film)* | The Angel is a 2007 short sci-fi martial arts horror film directed by Paul Hough starring Eddie McGee, Celine Tien and Thomy Kessler. It was inspired by Eddie McGee, a disabled actor who was trained in wire-work. The short film received multiple film festival awards.

Why (fill in): 

---

### FIX | id 2612733 | place of birth

**Q:** In what city was David Granger born?  
**Answers:** New York City, NYC, New York, the five boroughs, Big Apple, City of New York  
**Gold page:** David Granger (bobsleigh) | pop 78  
**Ranks of first relevant passage:** retriever 4, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant] score -0.322: *David Arthur Granger* | 1) REDIRECT:David A. Granger
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 6)** [relevant] score 7.601: *David L. Grange* | Born on December 29, 1947, in Long Island, New York, Grange is the son of retired Lieutenant General David E. Grange, Jr.. He graduated from North Georgia College with a Bachelor of Science degree and was commissioned a second lieutenant in the infantry. Grange later earned a master's degree in publ ...

Why (fill in): 

---

### FIX | id 3333872 | sport

**Q:** What sport does Andrés Bottiglieri play?  
**Answers:** association football, football, soccer  
**Gold page:** Andrés Bottiglieri | pop 84  
**Ranks of first relevant passage:** retriever 2, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant, gold page] score 6.552: *Andrés Bottiglieri* | Born in Córdoba, Argentina, Bottiglieri was signed by Italian Serie D team Sporting Genzano in September 2008. In December 2008 he left for Valle d'Aosta and scored 2 goals. In August 2009, he was signed by fellow Serie D team Savona and won promotion to professional league as Group A champion.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 6)** [relevant] score 7.582: *Emilio Bottiglieri* | Emilio "Mel" Bottiglieri (born 13 April 1979 in Port Hardy) is a Canadian footballer. He played for seven years in the Scottish Football League as a left sided defender. He is of Italian ancestry.

Why (fill in): 

---

### FIX | id 2562576 | occupation

**Q:** What is Paul Caillaud's occupation?  
**Answers:** politician, political leader, political figure, polit., pol  
**Gold page:** Paul Caillaud | pop 35  
**Ranks of first relevant passage:** retriever 2, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant] score -8.089: *Christian Paul (politician)* | Deputy for Nièvre in the National Assembly, 3rd constituency from 1997 until its abolition in 2012, then the 2nd, which took over most of the 3rds territory from 2012 to 2017. He was defeated in the 2nd round of the 2017 election by REM's Patrice Perrot. ; President of the Parc Régional du Morvan in ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 6)** [relevant] score 4.745: *Paul Caica* | Paul Caica (born 1957) is an Australian politician, representing the South Australian Branch of the Australian Labor Party. He represented the South Australian House of Assembly seat of Colton from the 2002 election until his retirement in 2018. He served in the state ministry from 2006 to 2013 unde ...

Why (fill in): 

---

### FIX | id 5972970 | author

**Q:** Who is the author of This Is It?  
**Answers:** Joseph Connolly  
**Gold page:** This Is It (novel) | pop 56  
**Ranks of first relevant passage:** retriever 3, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant] score -5.326: *Is This It* | }
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 3)** [relevant, gold page] score 7.896: *This Is It (novel)* | Joseph Connolly: This Is It (Faber and Faber: London, 2006) (ISBN: 0571232620).

Why (fill in): 

---

### FIX | id 3199498 | author

**Q:** Who is the author of A Positive?  
**Answers:** Kaaron Warren  
**Gold page:** A Positive | pop 68  
**Ranks of first relevant passage:** retriever 2, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant] score 4.512: *Malcolm VandenBurg* | Positive Under Pressure jointly authored with Gael Lindenfield, published by Avenue Books (24 April 2006) ; Dilemmas and Solutions in Global Drug Development, published by Brookwood Medical Publications (January 2003) ; Good Clinical Practice for Investigators, ROSTRUM Publications (July 1990)
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 4)** [relevant, gold page] score 7.485: *A Positive* | "A Positive" is a 1998 horror short story by Kaaron Warren.

Why (fill in): 

---

### FIX | id 3740506 | country

**Q:** In what country is Ciepień?  
**Answers:** Poland, POL, Republic of Poland, PL, Polska  
**Gold page:** Ciepień | pop 50  
**Ranks of first relevant passage:** retriever 2, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant] score -10.631: *Alberta* | 🇰🇷 Gangwon-do, South Korea (1974) ; 🇯🇵 Hokkaido, Japan (1980) ; Heilongjiang, China (1981) ; 🇺🇸 Montana, United States (1985) ; 🇷🇺 Tyumen, Russia (1992) ; 🇷🇺 Khanty–Mansi, Russia (1995) ; 🇷🇺 Yamalo-Nenets, Russia (1997) ; 🇲🇽 Jalisco, Mexico (1999) ; 🇺🇸 Alaska, United States (2002) ; 🇩🇪 Saxony, Germa ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 3)** [relevant] score -3.343: *Tôn Thất Thiện* | get asylum. The husband of a sister of his wife who had settled in Canada happened to be in Paris at that time and urged him to move there. Fluent in both French and English, with a good educational background and a great deal of professional experience, he had no difficulty finding employment and s ...

Why (fill in): 

---

### FIX | id 3332240 | place of birth

**Q:** In what city was Andrian Mardiansyah born?  
**Answers:** Indonesia, Republic of Indonesia, id, ID, INA, IDN  
**Gold page:** Andrian Mardiansyah | pop 69  
**Ranks of first relevant passage:** retriever 2, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant, gold page] score 1.120: *Andrian Mardiansyah* | }
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [relevant, gold page] score 6.380: *Andrian Mardiansyah* | Andrian Mardiansyah (born November 14, 1978) is an Indonesian football player and manager who previously plays as midfielder for Persikota Tangerang, Persija Jakarta, Persib Bandung, Deltras Sidoarjo, PSIS Semarang, Persikabo Bogor, Persiba Balikpapan, Persidafon Dafonsoro and the Indonesia national ...

Why (fill in): 

---

### FIX | id 4384819 | place of birth

**Q:** In what city was Henry Soames born?  
**Answers:** Brighton, Brighthelmston, Brighthelmstone, Brighton, East Sussex, Brighton, England  
**Gold page:** Henry Soames | pop 68  
**Ranks of first relevant passage:** retriever 2, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant] score 6.617: *Arthur Granville Soames* | He was born on 12 October 1886 in Wingerworth, Derbyshire, England. He was the only son of Harold Soames (1855-1918), brewer, later of Gray Rigg, Lilliput, Dorset (whose brother founded the landed gentry Soames family of Sheffield Park) and his wife Katherine Mary (1851-1932), daughter of George Hil ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 3)** [relevant, gold page] score 7.218: *Henry Soames* | Henry Soames (18 January 1843&ndash; 30 August 1913) was an English cricketer. Soames' batting style is unknown. He was born at Brighton, Sussex, and was educated at Brighton College. His father, William Aldwin Soames, had founded the college in 1845. Soames made a single first-class appearance for  ...

Why (fill in): 

---

### FIX | id 778998 | composer

**Q:** Who was the composer of To the Sky?  
**Answers:** Darko Dimitrov  
**Gold page:** To the Sky (Tijana song) | pop 94  
**Ranks of first relevant passage:** retriever 3, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant] score 6.908: *To Shiver the Sky* | To Shiver the Sky is the third studio album by the American composer Christopher Tin. Released in 2020, it features texts about the history of flight ranging from Leonardo da Vinci's writings on flight to John F. Kennedy's "We choose to go to the Moon" speech. Creation of the album was funded by a K ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 3)** [relevant, gold page] score 8.605: *To the Sky (Tijana song)* | "To the Sky" is a song by Macedonian Serbian singer Tijana. It was composed by Darko Dimitrov and Lazar Cvetkovski, while the lyrics were written by Dimitrov and Elena Risteska Ivanovska. It was internally selected to represent Macedonia at the Eurovision Song Contest 2014 in Denmark. The song was r ...

Why (fill in): 

---

### FIX | id 309956 | director

**Q:** Who was the director of On the Run?  
**Answers:** Ernest Morris  
**Gold page:** On the Run (1958 film) | pop 75  
**Ranks of first relevant passage:** retriever 2, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant] score 4.462: *On the Run (1999 film)* | On the Run is Bruno de Almeida's 1998 feature film debut. It stars Michael Imperioli and John Ventimiglia (both of The Sopranos) and is written by Joe Minion (After Hours) based on a story by Bruno de Almeida and Jonathan Berman It won the award for best film at the 1999 Ourense Film Festival in Spa ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [relevant, gold page] score 9.345: *On the Run (1958 film)* | On the Run is a 1958 British drama film directed by Ernest Morris and starring Neil McCallum, Susan Beaumont and William Hartnell. The screenplay concerns a boxer who becomes romantically involved with a woman.

Why (fill in): 

---

### FIX | id 981484 | author

**Q:** Who is the author of Kid?  
**Answers:** Simon Armitage, Simon Robert Armitage  
**Gold page:** Kid (poetry collection) | pop 84  
**Ranks of first relevant passage:** retriever 10, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant] score 6.224: *The Kid (book)* | The Kid was first published by Dutton in 1999 as a hardcover edition. Plume publishing company released an e-book in 1999. A subsequent edition was published in 2000 in London by Fusion, and in the United States by Penguin Putnam Inc. A paperback edition was published by Plume in 2000. The book was  ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 10)** [relevant, gold page] score 7.575: *Kid (poetry collection)* | Kid is the second collection of poems by Simon Armitage, published in 1992. It was his first publication with Faber & Faber. The collection was described by Ruth Padel as being "Very Yorkshire; very Simon Armitage".

Why (fill in): 

---

### FIX | id 1076870 | place of birth

**Q:** In what city was Jean-Georges Lefranc de Pompignan born?  
**Answers:** Montauban, Rive-Civique  
**Gold page:** Jean Georges Lefranc de Pompignan | pop 68  
**Ranks of first relevant passage:** retriever 5, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant] score 5.428: *Jean-Jacques Lefranc, Marquis de Pompignan* | Jean-Jacques Lefranc (also Le Franc), Marquis de Pompignan (10 August 1709 – 1 November 1784) was a French man of letters and erudition, who published a considerable output of theatrical work, poems, literary criticism, and polemics; treatises on archeology, nature, travel and many other subjects; a ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 5)** [relevant, gold page] score 7.349: *Jean Georges Lefranc de Pompignan* | Jean Georges Lefranc de Pompignan (22 February 1715 in Montauban – 29 December 1790 in Paris) was a French clergyman, younger brother of Jean-Jacques Lefranc, Marquis de Pompignan. Pompignan was the archbishop of Vienne against whose defense of the faith Voltaire launched the good-natured mockery of ...

Why (fill in): 

---

### FIX | id 1238197 | sport

**Q:** What sport does Pablo Aguilar play?  
**Answers:** association football, football, soccer  
**Gold page:** Pablo Aguilar (footballer, born 1984) | pop 45  
**Ranks of first relevant passage:** retriever 3, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant] score 8.707: *Pablo Aguilar (basketball)* | Aguilar has also been a member of the senior men's Spain national team. He played at EuroBasket 2013, where he won a bronze medal, and at EuroBasket 2015, where he won a gold medal.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 3)** [relevant] score 9.188: *Pablo Aguilar (footballer, born 1987)* | Pablo César Aguilar Benítez (born 2 April 1987) is a Paraguayan professional footballer who plays as a centre-back for Liga MX club Cruz Azul. From March to July 2017, Aguilar served a ten-match suspension after head-butting a referee.

Why (fill in): 

---

### FIX | id 5604342 | occupation

**Q:** What is Robert Lewis's occupation?  
**Answers:** politician, political leader, political figure, polit., pol  
**Gold page:** Robert Lewis (MP) | pop 64  
**Ranks of first relevant passage:** retriever 2, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant] score 5.198: *Robert G. Lewis* | Robert Grier Lewis (born December 5, 1916 in Philadelphia, Pennsylvania, died January 6, 2011 in Ormond-by-the-Sea, Florida) was an American photographer, editor and author in the field of railways.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 4)** [relevant] score 5.225: *B. Robert Lewis* | Bert Robert Lewis, Sr. (November 11, 1931 &ndash; April 24, 1979) was an American veterinarian and politician. Lewis was born in Hutchinson, Kansas and was an African-American. He received his degrees in animal husbandry in 1953, biological science in 1958, and in veterinarian medicine in 1960 from  ...

Why (fill in): 

---

### FIX | id 6207928 | author

**Q:** Who is the author of Witt?  
**Answers:** Patti Smith, Patricia Lee Smith  
**Gold page:** Witt (poetry collection) | pop 78  
**Ranks of first relevant passage:** retriever 6, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant] score 8.013: *Wittus Witt* | Wittus Witt (born 1949) is a German magician, author and publisher.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 6)** [relevant, gold page] score 8.102: *Witt (poetry collection)* | Witt is a poetry collection by Patti Smith, published in 1973.

Why (fill in): 

---

### FIX | id 3869212 | occupation

**Q:** What is David M. Westcott's occupation?  
**Answers:** politician, political leader, political figure, polit., pol  
**Gold page:** David M. Westcott | pop 49  
**Ranks of first relevant passage:** retriever 2, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant, gold page] score 3.515: *David M. Westcott* | Westcott was likely born in Cornwall, New York in 1769. He was the son of Justice Westcott and his wife Mary.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [relevant, gold page] score 6.444: *David M. Westcott* | Col. David Mandeville Westcott (ca. 1769 – April 21, 1841) was an American politician and newspaper editor from New York.

Why (fill in): 

---

### FIX | id 1596354 | country

**Q:** In what country is Alu?  
**Answers:** Estonia, Republic of Estonia, Estland, Eesti, ee, EST  
**Gold page:** Alu, Pärnu County | pop 44  
**Ranks of first relevant passage:** retriever 2, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant] score 4.318: *Abraham Lincoln University* | Abraham Lincoln University (ALU) is a private, for-profit online university based in Glendale, California.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [relevant] score 7.170: *Alu, Estonia* | Alu is a small borough (alevik) in Rapla Parish, Rapla County, Estonia. It's located about 3 km northwest of the town of Rapla. Alu has a population of c. 950. Alu was first mentioned in 1241 as Alafæ village in the Danish Census Book.

Why (fill in): 

---

### FIX | id 5939255 | director

**Q:** Who was the director of The Loudwater Mystery?  
**Answers:** Walter West, Walter Alabaster West  
**Gold page:** The Loudwater Mystery (film) | pop 93  
**Ranks of first relevant passage:** retriever 2, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant, gold page] score 3.335: *The Loudwater Mystery (film)* | A detective investigating the death of an aristocrat eventually deduces he was murdered by his secretary.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 3)** [relevant, gold page] score 10.085: *The Loudwater Mystery (film)* | The Loudwater Mystery is a 1921 British silent crime film directed by Walter West and starring Gregory Scott, Pauline Peters and Clive Brook. It was based on the 1920 novel The Loudwater Mystery by Edgar Jepson.

Why (fill in): 

---

### FIX | id 5360441 | author

**Q:** Who is the author of Out of the Dark?  
**Answers:** Welwyn Wilton Katz  
**Gold page:** Out of the Dark (Wilton Katz novel) | pop 68  
**Ranks of first relevant passage:** retriever 2, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant] score 9.231: *Out of the Dark (Weber novel)* | Out of the Dark is an alien invasion science fiction novel by David Weber released by Tor Books on September 28, 2010. It is an extended version of the short story of the same name published in the 2010 anthology Warriors edited by Gardner Dozois and George R. R. Martin. A sequel, titled Into the Li ...
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [relevant, gold page] score 10.144: *Out of the Dark (Wilton Katz novel)* | Out of the Dark (1995) is a children's novel by Canadian author Welwyn Wilton Katz. It centres on a young boy who had recently lost his mother, and who has just moved with his remaining family to a small village near L'Anse aux Meadows in Newfoundland. The book deals with his attempts to come to gri ...

Why (fill in): 

---

### FIX | id 5330454 | country

**Q:** In what country is Okunakayama-Kōgen Station?  
**Answers:** Japan, State of Japan, Land of the Rising Sun, Nihon, Nippon, JP  
**Gold page:** Oku-nakayama kōgen Station | pop 56  
**Ranks of first relevant passage:** retriever 2, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant] score 0.556: *Kugenuma-Kaigan Station* | Kugenuma-Kaigan Station is served by the Odakyu Enoshima Line, with some through services to and from in Tokyo. It lies 58.2 km from the Shinjuku terminus.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 5)** [relevant] score 5.467: *Okunai Station* | Okunai Station (奥内駅) is a railway station on the East Japan Railway Company (JR East) Tsugaru Line located in the city of Aomori, Aomori Prefecture, Japan.

Why (fill in): 

---

### FIX | id 1318756 | sport

**Q:** What sport does Duncan Lambie play?  
**Answers:** association football, football, soccer  
**Gold page:** Duncan Lambie | pop 86  
**Ranks of first relevant passage:** retriever 3, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant] score 3.636: *Iain Lambie* | He played for Watsonians.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 3)** [relevant, gold page] score 8.882: *Duncan Lambie* | Duncan Lambie (20 April 1952 – December 2015) was a Scottish footballer, who played for Dundee, St Johnstone, SpVgg. Fürth, and Hibernian.

Why (fill in): 

---

### FIX | id 4901964 | genre

**Q:** What genre is The Song of the Suburbs?  
**Answers:** musical film, musical movie  
**Gold page:** The Song of the Suburbs | pop 75  
**Ranks of first relevant passage:** retriever 6, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant] score 5.797: *The Suburbs (band)* | The Suburbs are an alternative punk rock/funk/new wave band from Minneapolis, Minnesota that was popular in the late 1970s and 1980s. The band frequently headlined at Minneapolis's most influential music clubs, including Jay's Longhorn Bar and First Avenue.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 6)** [relevant, gold page] score 7.461: *The Song of the Suburbs* | The Song of the Suburbs (Spanish:La canción de los barrios) is a 1941 Argentine musical film directed by Luis César Amadori and starring Aída Alberti, Alicia Vignoli and Hugo del Carril.

Why (fill in): 

---

### FIX | id 5154467 | author

**Q:** Who is the author of Always?  
**Answers:** Karen Joy Fowler  
**Gold page:** Always (short story) | pop 83  
**Ranks of first relevant passage:** retriever 3, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant] score 5.993: *Bob Goff* | Robert Kendall Goff is a lawyer, speaker, and author of the New York Times best-selling books Love Does and Everybody, Always. Goff currently works with Love Does, formerly known as Restore International, a non-profit organization he founded.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 3)** [relevant, gold page] score 9.018: *Always (short story)* | "Always" is a science fiction short story by American writer Karen Joy Fowler. Originally published in Asimov's Science Fiction, it won the 2007 Nebula Award for Best Short Story.

Why (fill in): 

---

### FIX | id 3590116 | country

**Q:** In what country is Bud?  
**Answers:** United States of America, the United States of America, America, U.S.A., USA, U.S.  
**Gold page:** Bud, Wisconsin | pop 78  
**Ranks of first relevant passage:** retriever 2, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant] score -1.478: *Bud Bud* | .
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [relevant] score 5.431: *Bud Bud* | Bud Bud is a census town in Galsi I CD Block of Bardhaman Sadar North subdivision of Purba Bardhaman district in the Indian state of West Bengal.

Why (fill in): 

---

### FIX | id 4949006 | sport

**Q:** What sport does Leonardo Torres play?  
**Answers:** association football, football, soccer  
**Gold page:** Leonardo Torres | pop 57  
**Ranks of first relevant passage:** retriever 2, ms-marco-MiniLM-L-6-v2 1

- **Retriever top-1** [not relevant, gold page] score 6.895: *Leonardo Torres* | Torres began his career with Belgrano de Córdoba and has played for several clubs in Argentina including Racing Club de Avellaneda and Unión de Santa Fe. Torres also had a brief stint playing with Jeonbuk Hyundai Motors in South Korea.
- **ms-marco-MiniLM-L-6-v2 top-1 (retriever pos 2)** [relevant] score 7.752: *Leonardo Bedolla* | Leonardo Bedolla Torres (born July 31, 1993 in Ayutla, Jalisco), known as Leonardo Torres, is a professional Mexican football.

Why (fill in): 

---

