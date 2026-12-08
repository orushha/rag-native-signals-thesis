# BGE breaks on PopQA, 20 candidates: check by hand

62 breaks. Automatic classes: label artefact 25, same page, other paragraph 6, similar-name page 25, unrelated page 6.

For each break, read both passages and write one of: label artefact (the retriever's passage is about another entity and contains the answer by chance), same page other paragraph, similar-name page, unrelated page. Note anything surprising.

---

### 1. id 4382392 | occupation

**Question:** What is Henry Feilden's occupation?  
**Accepted answers:** politician, political leader, political figure, polit., pol  
**Gold page:** Henry Feilden (Conservative politician)

- **Retriever's first passage** (has an answer string): *Henry Feilden (Conservative politician)* |  Henry Master Feilden (21 February 1818 – 5 September 1875) was an English Conservative Party politician.
- **BGE's first passage** (retriever rank 5, no answer string): *Henry Wemyss Feilden* |  Colonel Henry Wemyss Feilden, CB (6 October 1838 – 8 June 1921) was a British Army officer, Arctic explorer and naturalist.

**Automatic class:** similar-name page  
**Class by reading (fill in):** 

---

### 2. id 2062111 | occupation

**Question:** What is Kazuyoshi Sekine's occupation?  
**Accepted answers:** playwright, dramatist, playwrite, scriptwriter  
**Gold page:** Kazuyoshi Sekine

- **Retriever's first passage** (has an answer string): *Kazuyoshi Sekine* |  Kazuyoshi Sekine (関根和美 Sekine Kazuyoshi), also known as Kazumi Sekine, is a Japanese film director, a dramatist, and a movie producer and the president of Sekine Production production company (関根プロ). He mainly directs movies produced by independent film studios. He is married to the actress Izumi Aki, who has appeared in his films. Many of his films are urban love stories.
- **BGE's first passage** (retriever rank 8, no answer string): *Gen Sekine* |  in his twenties, Sekine started breeding dogs, for which he later earn celebrity status in the industry for popularizing the Alaskan Malamute breed in the country. Some claim sources claim that he was also responsible for the boom of Siberian Huskies. Sekine originally ran a pet shop and animal leasing business in his hometown, where he gained notoriety for his malicious business practices, often stealing dogs and selling them to customers, or killing the customer's dog and selling them an enti

**Automatic class:** similar-name page  
**Class by reading (fill in):** 

---

### 3. id 3930846 | occupation

**Question:** What is Domingo Eyzaguirre's occupation?  
**Accepted answers:** politician, political leader, political figure, polit., pol  
**Gold page:** Domingo Eyzaguirre

- **Retriever's first passage** (has an answer string): *Domingo Eyzaguirre* |  Domingo de Eyzaguirre y Arechavala (July 17, 1775 – April 22, 1854) was a Chilean politician and philanthropist. He was born in Santiago, Chile, the son of the Basque Domingo Eyzaguirre Escutasolo and of María Rosa de Arechavala y Alday. He studied in the seminary of his native City, and showed remarkable aptitude for mathematics and chemistry. When scarcely nineteen years old he was appointed as assayer of the royal mint of Santiago, but resigned the next year, and devoted himself entirely to 
- **BGE's first passage** (retriever rank 4, no answer string): *Domingo Eyzaguirre* |  classes than to his own pecuniary interest. He improved the yield of some of the poorest lands by his knowledge of chemistry, introduced modern agricultural implements, and, by giving his laborers better than the accustomed wages and caring for their moral and material welfare, soon assembled a colony of well to do and contented people. He also introduced looms, which, although imperfect, served to weave from native wool the coarse cloth worn by the peasantry. From the first years of his countr

**Automatic class:** same page, other paragraph  
**Class by reading (fill in):** 

---

### 4. id 2712125 | occupation

**Question:** What is Władysław Sławny's occupation?  
**Accepted answers:** photographer, photog, photographers  
**Gold page:** Władysław Sławny

- **Retriever's first passage** (has an answer string): *Władysław Sławny* |  Władysław Sławny (1907–1991) was a Polish photographer.
- **BGE's first passage** (retriever rank 19, no answer string): *Władysław Ważny* |   Władysław Ważny (3 February 1908 &ndash; 19 August 1944), also known as Wladyslaw Rozmus and Tiger, was a Polish Army officer and Special Operations Executive agent. He served during World War II. He searched for German V-1 flying bomb and V-2 launchers in occupied France and was an organizer of the French resistance movement.

**Automatic class:** similar-name page  
**Class by reading (fill in):** 

---

### 5. id 1136027 | occupation

**Question:** What is John Blake, Jr.'s occupation?  
**Accepted answers:** politician, political leader, political figure, polit., pol  
**Gold page:** John Blake Jr. (politician)

- **Retriever's first passage** (has an answer string): *John Blake Jr.* |  For the American politician, see John Blake Jr. (politician). John Edward Blake Jr. (July 3, 1947 – August 15, 2014) was an American jazz violinist from South Philadelphia, Pennsylvania, United States. He performed most prominently as a sideman in groups led by Grover Washington Jr. (in the late 1970s) and McCoy Tyner (in the early 1980s), as well as led his own groups. He died on August 15, 2014 from complications of multiple myeloma.
- **BGE's first passage** (retriever rank 13, no answer string): *John Blake (journalist)* |  Blake was one of four siblings born to a nurse and a soldier who fought in both world wars, ultimately becoming a major. His father suffered a significant financial setback by the time his son was ten. Blake left school at the age of 17 and gained employment at the Hackney Gazette. Further jobs at an evening newspaper in Luton and a news agency followed. Beginning as a pop columnist for the London Evening News in the early 1970s, his journalism developed into a column titled "Ad Lib", a gossip 

**Automatic class:** label artefact  
**Class by reading (fill in):** 

---

### 6. id 2827342 | occupation

**Question:** What is Guillem Ramon de Gironella's occupation?  
**Accepted answers:** troubadour  
**Gold page:** Guillem Ramon de Gironella

- **Retriever's first passage** (has an answer string): *Guillem Ramon de Gironella* | Cor es de bos aips complida ; deu esser enantida ; sa valors, s'ap si m'acueill; ; enquer n'er meils que d'Enida ; can Erecs l'ac enrequida, ; quar mais la tem e l'am meils. Guillem Ramon de Gironella was a late thirteenth-century Catalan troubadour. His poetry, while difficult, is highly original and praised for its beauty. Guillem Ramon was from Gironella in the Berguedà. There are many persons carrying the name "Ramon de Gironella" in twelfth- and thirteenth-century documents, but no others n
- **BGE's first passage** (retriever rank 2, no answer string): *Guillem Ramon de Gironella* |  (lord of Gironella), but Guillem Ramon was not the feudal lord of Gironella nor even a nobleman, but a cleric. Whether Cerverí was confused or Guillem Ramon only took up his clerical career late in life is not known. In two of his cansos&mdash;"Gen m'apareill" and "La clara lutz del bel jorn"&mdash;Guillem Ramon celebrates a person by the senhal (or nickname) Sobreluenh ("Over-a-distance"), but whether this is his lady or a friend, like the viscount of Cardona or Cabrera is debated. Ramon Guill

**Automatic class:** same page, other paragraph  
**Class by reading (fill in):** 

---

### 7. id 658003 | occupation

**Question:** What is Frances Josephy's occupation?  
**Accepted answers:** journalist, journo, journalists, politician, political leader, political figure, polit., pol  
**Gold page:** Frances Josephy

- **Retriever's first passage** (has an answer string): *Frances Currey* |  Frances Currey was born in Indianapolis, Indiana in 1925. She was raised on a farm in Jennings County, Indiana. In the mid-1960s, Currey was a school teacher, teaching third grade in Liberty, Indiana. She had earned her master's degree at Ball State University in Elementary Education. She also studied for her doctorate, studying Alzheimer's disease at Earlham College. She married and had three children.
- **BGE's first passage** (retriever rank 20, no answer string): *Josephy Center for Arts and Culture* |  The Center holds a variety of weekly classes, including painting workshops, clay classes for kids, and other kids' art programs. It also provides space for a variety of community events, such as yoga, meditation, and chess club. At least twice a month the Center hosts film screenings about a variety of topics, including DamNation, Finding Vivian Maier, and Jean-Michel Basquiat: The Radiant Child. 

**Automatic class:** label artefact  
**Class by reading (fill in):** 

---

### 8. id 3387429 | place of birth

**Question:** In what city was Arthur Thomson born?  
**Accepted answers:** Edinburgh, Edinburg, Edinburgh, Scotland, City of Edinburgh, Edina, Modern Athens  
**Gold page:** Arthur Thomson (footballer, born 1948)

- **Retriever's first passage** (has an answer string): *Arthur Thomson (footballer, born 1948)* |  Arthur Campbell Thomson (2 September 1948 – 7 March 2002) was a Scottish footballer, who played as a central defender in the Football League. He was born in Edinburgh.
- **BGE's first passage** (retriever rank 17, no answer string): *Arthur Saunders Thomson* |  Arthur Saunders Thomson (29 December 1816 &ndash; 4 November 1860) was a notable New Zealand military surgeon, medical scientist, writer and historian. He was born in Arbroath, Angus, Scotland in 1816. He joined the British Army in 1838 as an assistant surgeon and was stationed in India until 1847. There, he wrote about the epidemic of fever among his regiment during the monsoon season. Upon his return to England, he was appointed surgeon to the 58th Regiment of Foot and sent to New Zealand. In

**Automatic class:** similar-name page  
**Class by reading (fill in):** 

---

### 9. id 2415819 | place of birth

**Question:** In what city was Pierre-Yves Barré born?  
**Accepted answers:** Paris, City of Light, Paris, France  
**Gold page:** Pierre-Yves Barré

- **Retriever's first passage** (has an answer string): *François Poullain de la Barre* |  François Poullain de la Barre was born on July 1647 in Paris, France, to a family with judicial nobility. He added "de la Barre" to his name later in life. After graduating in 1663 with a master of arts, he spent three years at the College of Sorbonne where he studied theology. In 1679, he became an ordained Catholic priest. From 1679 to 1688, he led two modest parishes, Versigny and La Flamengrie, in Picardy in northern France. In 1688, Poullaine de la Barre left Picardy and the priesthood to 
- **BGE's first passage** (retriever rank 12, no answer string): *Pierre-Yves* | Pierre-Yves André (born 1974), retired French footballer ; Pierre-Yves Barré(1749–1832), French vaudevillist and songwriter ; Pierre-Yves Bény (born 1983), French gymnast ; Pierre-Yves Borgeaud, Swiss film director ; Pierre-Yves Bournazel (born 1977), French politician ; Pierre-Yves Cardinal, Canadian film and television actor ; Pierre Yves Clouin, video artist and filmmaker ; Pierre-Yves Collombat (born 1945), member of the Senate of France ; Pierre-Yves Corthals (born 1975), Belgian auto racin

**Automatic class:** label artefact  
**Class by reading (fill in):** 

---

### 10. id 2471916 | place of birth

**Question:** In what city was Louis Joseph Troost born?  
**Accepted answers:** Paris, City of Light, Paris, France  
**Gold page:** Louis Joseph Troost

- **Retriever's first passage** (has an answer string): *Gerard Troost* |  Troost was born in Den Bosch, Netherlands, to Anna Cornelia (Van Heeck) and Everardus Josephus Troost. He received the degree of Doctor of Medicine from the University of Leyden, and of Master in Pharmacy, in 1801, from the University of Amsterdam. After a brief practice at Amsterdam and the Hague, he was enlisted in the army as a private soldier, and then as an officer of the first class in the medical department. During these periods of service, he was wounded in the thigh and in the head. In
- **BGE's first passage** (retriever rank 2, no answer string): *Troost* | Axel Troost (born 1954), German politician ; Benoist Troost (1786–1859), Dutch-born physician, publisher and community leader in Kansas City, Missouri. ; Named after him: Troost Avenue, a major north-south street in Kansas City, Missouri ; Cornelis Troost (1697–1750), Dutch painter ; Gerard Troost (1776–1850), Dutch physician, naturalist and mineralogist who emigrated to the US in 1825. ; Named after him: Troost's moccasin, Troostite ; Gerdy Troost (1904–2003), German architect, wife of Paul ; J

**Automatic class:** label artefact  
**Class by reading (fill in):** 

---

### 11. id 6113871 | place of birth

**Question:** In what city was Vitaliy Sobko born?  
**Accepted answers:** Kharkiv, Kharkov, Chárkiv, Harkov, Khar'kov, Kharkoff  
**Gold page:** Vitaliy Sobko

- **Retriever's first passage** (has an answer string): *Vitaliy Sobko* |  Vitaliy Sobko began his football career in Metalist Youth in Kharkiv. He transferred to FC Kremin Kremenchuk during 2009 winter transfer window.
- **BGE's first passage** (retriever rank 2, no answer string): *Vitaliy Sobko* |  Vitaliy Ivanovych Sobko (Віталій Іванович Собко; born 27 July 1987) is a Ukrainian football midfielder.

**Automatic class:** same page, other paragraph  
**Class by reading (fill in):** 

---

### 12. id 1184585 | genre

**Question:** What genre is Unknown?  
**Accepted answers:** fantasy, fantasy fiction  
**Gold page:** Unknown (1988 anthology)

- **Retriever's first passage** (has an answer string): *Unknown (1988 anthology)* |  Unknown is an anthology of fantasy fiction short stories edited by Stanley Schmidt, the fifth of a number of anthologies drawing their contents from the classic magazine Unknown of the 1930s-1940s. It was first published in paperback by Baen Books in October 1988. The book collects nine tales by various authors, together with an introduction by the editor.
- **BGE's first passage** (retriever rank 16, no answer string): *Unknown (2011 film)* |  Unknown is a 2011 action-thriller film directed by Jaume Collet-Serra and starring Liam Neeson, Diane Kruger, January Jones, Aidan Quinn, Bruno Ganz, and Frank Langella. The film, produced by Joel Silver, Leonard Goldberg and Andrew Rona, is based on the 2003 French novel by Didier Van Cauwelaert published in English as Out of My Head which was adapted as the film's screenplay by Oliver Butcher and Stephen Cornwell. The narrative centers around a professor who wakes up from a four-day long coma

**Automatic class:** similar-name page  
**Class by reading (fill in):** 

---

### 13. id 3680895 | genre

**Question:** What genre is Chaotic?  
**Accepted answers:** novella  
**Gold page:** Chaotic (novella)

- **Retriever's first passage** (has an answer string): *Chaotic (novella)* |  Chaotic, part of the Women of the Otherworld series, is a novella written by Kelley Armstrong. It was published in an anthology of supernatural-themed novellas, called "Dates From Hell." This novella takes place between Haunted and Broken in the Women of the Otherworld series.
- **BGE's first passage** (retriever rank 2, no answer string): *Chaotic (TV series)* |  Chaotic is an animated science fantasy television series produced by 4Kids Entertainment. It was animated by Canadian studio Bardel Entertainment for season 1 and South Korean studio Dong Woo Animation for season 2 and 3. It is based on the Danish trading card game of the same name. Much of the plot is based on the original storyline of the Danish trading card game.

**Automatic class:** similar-name page  
**Class by reading (fill in):** 

---

### 14. id 6275770 | genre

**Question:** What genre is Bridge?  
**Accepted answers:** J-pop, Japanese pop, jpop  
**Gold page:** Bridge (Speed album)

- **Retriever's first passage** (has an answer string): *Bridge (Speed album)* |  Bridge is an album by J-pop girlband Speed, released on November 27, 2003. This album was released as part of the "Save the Children" charity project in 2003. It contains their new singles Be My Love and Walking In the Rain/Stars to Shine Again. The album is unique in that it is produced by different artists, not just their main producer: this leads some people to believe it doesn't sound like an album: however, not many people are aware it is produced by different top performers and producers.
- **BGE's first passage** (retriever rank 15, no answer string): *Hans Rosenfeldt* |  in 2013. The Bridge was an international success, and spawned five adaptations, including The Bridge, set on the American-Mexican border, and The Tunnel, set on the British-French border. Rosenfeldt and his friend Michael Hjorth have written a series of crime fiction novels which center around a forensic psychologist. Their first book, Det fördolda (The Secret), was released in 2010, while its sequel, Lärjungen (Disciple), was published in 2011. Together, they adapted the first two novels in th

**Automatic class:** unrelated page  
**Class by reading (fill in):** 

---

### 15. id 3525079 | country

**Question:** In what country is Blenheim?  
**Accepted answers:** United States of America, the United States of America, America, U.S.A., USA, U.S., US, the US  
**Gold page:** Blenheim, New Jersey

- **Retriever's first passage** (has an answer string): *Blenheim, New Zealand* |  Blenheim (Waiharakeke) is the most populous town in the region of Marlborough, in the north east of the South Island of New Zealand. It has an urban population of The surrounding Marlborough wine region is well known as the centre of the New Zealand wine industry. It enjoys one of New Zealand's sunniest climates, with warm, relatively dry summers and cool, crisp winters. Blenheim is named after the Battle of Blenheim (1704), where troops led by John Churchill, 1st Duke of Marlborough defeated a
- **BGE's first passage** (retriever rank 13, no answer string): *Blenheim, Oxfordshire* |  Blenheim is a civil parish in West Oxfordshire, England, about 7 mi north of Oxford. At its edge is Blenheim Palace, which is the birthplace of Sir Winston Churchill and the ancestral home of the Dukes of Marlborough.

**Automatic class:** label artefact  
**Class by reading (fill in):** 

---

### 16. id 4760063 | country

**Question:** In what country is Mary?  
**Accepted answers:** France, fr, FR, République française, La France, Republic of France, French Republic, FRA  
**Gold page:** Mary, Saône-et-Loire

- **Retriever's first passage** (has an answer string): *Mary, Crown Princess of Denmark* |  Maria Feodorovna in Denmark and Saint Petersburg. In November 2009 Mary made a surprise visit to Danish soldiers in Helmand Province, Afghanistan. One of Mary's stops was FOB Armadillo. In the context of immigrant issues in Denmark, Mary has visited the disadvantaged migrant areas of Vollsmose (2006), Gellerup (2007), and Viborg (2010), and has participated in integration projects including the teaching of the Danish language to refugees. As patron of the Danish Refugee Council, Mary visited Ug
- **BGE's first passage** (retriever rank 13, no answer string): *Mary, Crown Princess of Denmark* |  Mary is an active patron of Denmark's third-highest-earning export industry, the fashion industry, and is Patron of the Copenhagen Fashion Summit. She has been named one of the world's most fashionable people in Vanity Fair's annual International Best-Dressed List and has posed and given interviews for magazines including Vogue Australia (where she used pieces of foreign designers, such as Hugo Boss, Prada, Louis Vuitton or Gaultier, and Danish designers, like Malene Birger and Georg Jensen), D

**Automatic class:** label artefact  
**Class by reading (fill in):** 

---

### 17. id 3785558 | country

**Question:** In what country is Cora?  
**Accepted answers:** United States of America, the United States of America, America, U.S.A., USA, U.S., US, the US  
**Gold page:** Cora, West Virginia

- **Retriever's first passage** (has an answer string): *Committee for Relevant Art* |  Committee for Relevant Art (CORA) is a Nigerian not for profit platform of artists, art critics and aficionados, and a publisher. The members describe themselves as cultural landscapists, and focus on social involvement and debate of cultural issues. The organization was founded on June 2, 1991, by Toyin Akinosho, Yomi Layinka, Josey Ogbuanoh, Tunde Lanipekun and Chika Okeke-Agulu, and is involved in the organization of various events and activities which support cultural expression and contemp
- **BGE's first passage** (retriever rank 4, no answer string): *Cora (hypermarket)* |  Cora is a retail group of hypermarkets of Belgian origin located in France and elsewhere in Europe. Cora was founded in 1974 by the supermarket holding Louis Delhaize Group after taking over three Carrefour hypermarkets located in Belgium. These three were originally established around 1969 as a joint venture franchise between two other companies: the Carrefour Group and the Delhaize Group. The Louis Delhaize Group owns several supermarket and hypermarket chains internationally, including Cora,

**Automatic class:** label artefact  
**Class by reading (fill in):** 

---

### 18. id 428077 | country

**Question:** In what country is Rafael Erich's cabinet?  
**Accepted answers:** Finland, Republic of Finland, Finnia, Land of Thousand Lakes, fi, Suomi, Suomen tasavalta, Republiken Finland  
**Gold page:** Erich Cabinet

- **Retriever's first passage** (has an answer string): *Second presidency of Alan García* |  Pinilla to go to the Ministry of Women and another for Luis Alva Castro go to the Ministry of Defense of Peru, but also speculated that Mercedes Cabanillas take that position. However, on 19 December were announced ministerial changes and changes were 6, 2 rotations and four new ministers, who swore on 20 December 2007. In addition, the 13 May 2008, García created the Ministry of Environment, being its first holder, Antonio Brack Egg. Oath on 16 May of that year, during the V EU-LAC Summit. Aft
- **BGE's first passage** (retriever rank 13, no answer string): *List of foreign ministers in 2006* | Argentina - Jorge Taiana (2005-2010) ; Bolivia - ; Armando Loaiza (2005-2006) ; David Choquehuanca (2006–2017) ; Brazil - Celso Amorim (2003-2011) ; Chile - ; Ignacio Walker Prieto (2004-2006) ; Alejandro Foxley (2006-2009) ; Colombia - ; Carolina Barco (2002-2006) ; María Consuelo Araújo (2006-2007) ; Ecuador - Francisco Carrión (2005-2007) ; Guyana - Rudy Insanally (2001-2008) ; Paraguay - ; Leila Rachid de Cowles (2003-2006) ; Rubén Ramírez Lezcano (2006-2008) ; Peru - ; Óscar Maúrtua de Roma

**Automatic class:** label artefact  
**Class by reading (fill in):** 

---

### 19. id 425031 | country

**Question:** In what country is El Carmen Rivero Tórrez?  
**Accepted answers:** Bolivia, Plurinational State of Bolivia, bo, bol, 🇧🇴, Republic of Bolivia, BOL, Bolivia (Plurinational State of)  
**Gold page:** El Carmen Rivero Tórrez

- **Retriever's first passage** (has an answer string): *El Carmen Airport* |  El Carmen Airport is an airport serving the Bobonaza River village of Montalvo in Pastaza Province, Ecuador. The runway is within a bend of the river, and approaches to either end will cross the water. The Montalvo-El Carmen non-directional beacon (ident: MTL) is located near the runway.
- **BGE's first passage** (retriever rank 14, no answer string): *El Carmen, Norte de Santander* |  El Carmen is a Colombian municipality located in the department of North Santander.

**Automatic class:** label artefact  
**Class by reading (fill in):** 

---

### 20. id 1949764 | country

**Question:** In what country is Tegher?  
**Accepted answers:** Armenia, Republic of Armenia, 🇦🇲, ARM, AM  
**Gold page:** Tegher, Armenia

- **Retriever's first passage** (has an answer string): *Tegher Monastery* |  Tegher Monastery (Տեղեր or Տեղերի Վանք; also Tegheri Vank) is an early 13th-century Armenian monastery and church located on the southeastern slopes of Mount Aragats near the modern village of Tegher, and across the gorge from the village of Byurakan in the Aragatsotn Province of Armenia. It was built for Princess Khatun (also known as Mamakhatun), the wife of Prince Vache I Vachutian who had purchased the district of Aragatzotn from the Zakarian brothers. The architect Vardapet Aghbayrik desig
- **BGE's first passage** (retriever rank 10, no answer string): *Direction Generale de L'Hydraulique et de l'Electrification Rurales* |  Direction Generale de L'Hydraulique et del'Electrification Rurales (DGHER) is a hydraulic and electricity scheme in Burundi. Also known as Direction Generale de l'Hydraulique et des Energies Rurales, the World Bank has been involved with the funding.

**Automatic class:** label artefact  
**Class by reading (fill in):** 

---

### 21. id 5875403 | country

**Question:** In what country is Taia River?  
**Accepted answers:** Romania, Roumania, Rumania, România, ro, 🇷🇴  
**Gold page:** Taia (river)

- **Retriever's first passage** (has an answer string): *Taia (river)* |  The Taia is a right tributary of the river Jiul de Est in Romania. It discharges into the Jiul de Est in the town Petrila. Its length is 21 km and its basin size is 88 km2.
- **BGE's first passage** (retriever rank 13, no answer string): *Taipa River* |  The Taipa River is a river of the northern Northland Region of New Zealand's North Island. It flows west then north, reaching the south of Doubtless Bay at the township of Taipa.

**Automatic class:** unrelated page  
**Class by reading (fill in):** 

---

### 22. id 1918483 | country

**Question:** In what country is New York State Route 157?  
**Accepted answers:** United States of America, the United States of America, America, U.S.A., USA, U.S., US, the US  
**Gold page:** New York State Route 157

- **Retriever's first passage** (has an answer string): *New York State Route 155* |  New York State Route 155 (NY 155) is a 16.85 mi state highway located entirely within Albany County in the Capital District of New York. The western terminus of the route is at NY 85A in Voorheesville. The eastern terminus is at NY 32 in Watervliet. NY 155 mainly serves as a connection to the Albany International Airport from the major roads it connects to.
- **BGE's first passage** (retriever rank 10, no answer string): *List of highways numbered 157* |  Ellipse sign 157.svg New Jersey Route 157 ; New Mexico 157.svg New Mexico State Road 157 ; NY-157.svg New York State Route 157 ; NY-157A.svg New York State Route 157A ; NC 157.svg North Carolina Highway 157 ; PA-157.svg Pennsylvania Route 157 ; South Carolina 157.svg South Carolina Highway 157 ; Secondary Tennessee 157.svg Tennessee State Route 157 ; Texas 157.svg Texas State Highway 157 (former) ; Texas Loop 157.svg Texas State Highway Loop 157 ; Utah SR 157.svg Utah State Route 157 ; Virginia

**Automatic class:** label artefact  
**Class by reading (fill in):** 

---

### 23. id 4558262 | country

**Question:** In what country is Landresse?  
**Accepted answers:** France, fr, FR, République française, La France, Republic of France, French Republic, FRA  
**Gold page:** Landresse

- **Retriever's first passage** (has an answer string): *Angresse* |  Angresse (Angressa) is a commune of the Landes department in Nouvelle-Aquitaine in southwestern France.
- **BGE's first passage** (retriever rank 12, no answer string): *Lande, Østfold* |  Lande is a borough in Østfold county, Norway, located close to the lake Tunevannet and east of E6, which is the national highway going through Sarpsborg.

**Automatic class:** label artefact  
**Class by reading (fill in):** 

---

### 24. id 5614172 | country

**Question:** In what country is Robinson?  
**Accepted answers:** United States of America, the United States of America, America, U.S.A., USA, U.S., US, the US  
**Gold page:** Robinson, Minnesota

- **Retriever's first passage** (has an answer string): *Expeditie Robinson* |  Expeditie Robinson is a popular reality television program in the Netherlands and Flanders (Belgium) that debuted in 2000. It was the second production worldwide of a format first shown in Swedish TV in 1997. The format, most notable under the title Survivor, has since then also been produced in many other countries. The name of the show alludes to Robinson Crusoe, a story featuring people marooned by shipwreck. The fifteenth season in 2013 was the first season without contestants from Belgium,
- **BGE's first passage** (retriever rank 6, no answer string): *Sozhasingarayer Robinson* |  Sozhasingarayer Robinson , also widely known as simply  S. Robinson  (born 23 June 1980 in Pondicherry, India) is a professional Indian basketball player. He currently plays for the Tamil Nadu Basketball Team which competes in the India National Cup.

**Automatic class:** label artefact  
**Class by reading (fill in):** 

---

### 25. id 2100090 | country

**Question:** In what country is Donji Matejevac?  
**Accepted answers:** Serbia, 🇷🇸, Republic of Serbia, Republika Srbija, rs, Srbija, SRB, RS  
**Gold page:** Donji Matejevac

- **Retriever's first passage** (has an answer string): *Donji Milanovac* |  Donji Milanovac is a town in eastern Serbia. It is situated in the Majdanpek municipality, in the Bor District. It is located on the right bank of Lake Đerdap on the Danube. The population of the town is 2,410 people (2011 census). Its name means "Lower Milanovac" (there is an Upper Milanovac, as well). The management office of Đerdap national park is located in the town. It has been nicknamed a "town of 100,000 roses".
- **BGE's first passage** (retriever rank 9, no answer string): *Donji Meljani* |  Donji Meljani  is a village in Croatia. It is connected by the D2 highway.

**Automatic class:** label artefact  
**Class by reading (fill in):** 

---

### 26. id 2025404 | country

**Question:** In what country is Rozsochatec?  
**Accepted answers:** Czech Republic, CZR, cz, Česko, Česká republika, ČR, cze, CZE  
**Gold page:** Rozsochatec

- **Retriever's first passage** (has an answer string): *David Rozgonyi* |  Rozgonyi has visited over fifty countries, including most recently India, Cambodia, Thailand, Myanmar, Hungary, The Czech Republic, Slovakia, Croatia, Montenegro, Bosnia and Herzegovina, and Germany (2006–2007); and Russia, Ukraine, Albania, Macedonia, Serbia (2008), Romania, Bulgaria, Cyprus, Greece, Kosovo (2009). He prefers backpacking, walking, motorcycling, or his vintage Volkswagen bus for transport, and has lived locally among the residents of many countries during his visits.
- **BGE's first passage** (retriever rank 5, no answer string): *Rožnov pod Radhoštěm* | 🇩🇪 Bergen, Germany ; 🇭🇺 Körmend, Hungary ; 🇸🇰 Považská Bystrica, Slovakia ; 🇵🇱 Śrem, Poland Rožnov pod Radhoštěm is twinned with:

**Automatic class:** label artefact  
**Class by reading (fill in):** 

---

### 27. id 4904058 | director

**Question:** Who was the director of La cruz?  
**Accepted answers:** Alejandro Agresti  
**Gold page:** La cruz (film)

- **Retriever's first passage** (has an answer string): *La cruz (film)* |  La cruz is a 1997 Argentine drama film directed by Alejandro Agresti. It was screened in the Un Certain Regard section at the 1997 Cannes Film Festival.
- **BGE's first passage** (retriever rank 9, no answer string): *La cruz y la espada* |  In December 1933 it was revealed that Miguel de Zárraga, Paul Schofield, and William DuBois were writing the original screenplay for the film. Also announced was that Ernesto Lecuona, José Mojica, and Troy Sanders would be composing music for the film. The picture was the first of several scheduled by Fox Pictures, after a renewed interest in producing Spanish language films for the Latin American market, rather than simply releasing English language films with subtitle.

**Automatic class:** similar-name page  
**Class by reading (fill in):** 

---

### 28. id 311014 | director

**Question:** Who was the director of Vanity?  
**Accepted answers:** Adrian Brunel, Adrian Hope Brunel  
**Gold page:** Vanity (1935 film)

- **Retriever's first passage** (has an answer string): *Vanity (1935 film)* |  Vanity is a 1935 British comedy film directed by Adrian Brunel and starring Jane Cain, Percy Marmont and John Counsell. The plot concerns a conceited actress, convinced of the general adoration in which she is held, faking her own death in order to gratify herself by observing the depth of grief caused by her demise. However the actual reactions to the "news" prove to be far from what she had expected.
- **BGE's first passage** (retriever rank 12, no answer string): *Vanity (1935 film)* |  The film was a quota quickie production, made at Nettlefold Studios in Walton-on-Thames for distribution by Columbia Pictures. It was based on a play by Ernest Denny. It is now considered to be a lost film. The film is the only known screen credit of Cain, who went on to achieve a degree of immortality in British culture after being chosen as "the girl with the golden voice", becoming the original voice of the speaking clock in the United Kingdom between 1936 and 1963.

**Automatic class:** same page, other paragraph  
**Class by reading (fill in):** 

---

### 29. id 2187704 | capital of

**Question:** What is Kluczewsko the capital of?  
**Accepted answers:** Gmina Kluczewsko  
**Gold page:** Kluczewsko

- **Retriever's first passage** (has an answer string): *Kluczewsko* |  Kluczewsko is a village in Włoszczowa County, Świętokrzyskie Voivodeship, in south-central Poland. It is the seat of the gmina (administrative district) called Gmina Kluczewsko. It lies approximately 9 km north of Włoszczowa and 50 km west of the regional capital Kielce. The village has a population of 806.
- **BGE's first passage** (retriever rank 3, no answer string): *Kluczewko* |  Kluczewko is a part of the Szczecin City, Poland situated on the right bank of Oder river, south-east of the Szczecin Old Town, and south-west of Szczecin-Dąbie.

**Automatic class:** similar-name page  
**Class by reading (fill in):** 

---

### 30. id 5386404 | screenwriter

**Question:** Who was the screenwriter for Party?  
**Accepted answers:** Jay Woelfel  
**Gold page:** Party (1994 film)

- **Retriever's first passage** (has an answer string): *Party (1994 film)* |  Party is a 1994 short film starring Gary Coleman, Floyd Harden, DeAnna Hawkins, Ron Litman and Greg Nassief. The film was directed by Eric Swelstad and produced by Johnnie J. Young of J&E Studio Productions, from a script by Jay Woelfel based on a story by Nathaniel Hawthorne. The film was shot in 1994 on location in Lucerne Valley in the Mojave Desert in California.
- **BGE's first passage** (retriever rank 9, no answer string): *Francis Hsueh and Steven Hahn* |  In fall 2005, Hsueh and Hahn completed their first film, Party, a feature-length documentary about New York's Asian nightlife. They shot, directed, edited, scored, produced and financed it themselves. The film features intersecting stories of several party promoters and partygoers, as well as a voiceover narration provided by Prof. Gary Okihiro of Columbia University. Party appeared at the 2007 Rotterdam Asiascope Overseas Asian Film Festival and was chosen for distribution by Pathfinder Pictur

**Automatic class:** unrelated page  
**Class by reading (fill in):** 

---

### 31. id 5907057 | screenwriter

**Question:** Who was the screenwriter for The Accused?  
**Accepted answers:** Mario Soffici, Marco Denevi, Marco Denev  
**Gold page:** The Accused (1960 film)

- **Retriever's first passage** (has an answer string): *The Accused (1960 film)* |  The Accused (Los Acusados) is a 1960 Argentine crime drama directed and written by Antonio Cunill Jr.. The film was based on a screen play by Marco Denevi. The film starred Mario Soffici and Silvia Legrand.
- **BGE's first passage** (retriever rank 7, no answer string): *Accused (2010 TV series)* |  be here. We see the crime and we see the punishment. Nothing else. No police procedure, thanks very much, no coppers striding along corridors with coats flapping. Just crime and punishment – the two things that matter most in any crime drama." McGovern was the lead writer for the series, with co-writers Alice Nutter, Danny Brocklehurst and Esther Wilson for episodes three, four and five respectively. The series was directed by David Blair (episodes 1, 2, 5 and 6) and Richard Laxton (episodes 3 

**Automatic class:** similar-name page  
**Class by reading (fill in):** 

---

### 32. id 5907058 | screenwriter

**Question:** Who was the screenwriter for The Accused?  
**Accepted answers:** Mario Soffici, Marco Denevi, Marco Denev  
**Gold page:** The Accused (1960 film)

- **Retriever's first passage** (has an answer string): *The Accused (1960 film)* |  The Accused (Los Acusados) is a 1960 Argentine crime drama directed and written by Antonio Cunill Jr.. The film was based on a screen play by Marco Denevi. The film starred Mario Soffici and Silvia Legrand.
- **BGE's first passage** (retriever rank 7, no answer string): *Accused (2010 TV series)* |  be here. We see the crime and we see the punishment. Nothing else. No police procedure, thanks very much, no coppers striding along corridors with coats flapping. Just crime and punishment – the two things that matter most in any crime drama." McGovern was the lead writer for the series, with co-writers Alice Nutter, Danny Brocklehurst and Esther Wilson for episodes three, four and five respectively. The series was directed by David Blair (episodes 1, 2, 5 and 6) and Richard Laxton (episodes 3 

**Automatic class:** similar-name page  
**Class by reading (fill in):** 

---

### 33. id 1108231 | composer

**Question:** Who was the composer of Miss You?  
**Accepted answers:** Charles Tobias, Harry Tobias  
**Gold page:** Miss You (1929 song)

- **Retriever's first passage** (has an answer string): *Miss You (1929 song)* |  "Miss You" is a 1929 song by the Tobias brothers: Charles Tobias, Harry Tobias and Henry Tobias. It was the three brothers' first published song, and their first hit, but one of the few songs where all three collaborated. The song was revived for the 1942 film Strictly in the Groove when it was sung by The Dinning Sisters and played by Ozzie Nelson and Orchestra.
- **BGE's first passage** (retriever rank 2, no answer string): *Miss You (Rolling Stones song)* |  "Miss You" is a song by the English rock band the Rolling Stones, released on Rolling Stones Records in May 1978. It was released as the first single one month in advance of their album Some Girls. "Miss You" was written by Mick Jagger and Keith Richards. It peaked at number one on the Billboard Hot 100 and number three on the UK Singles Chart. An extended version, called the "Special Disco Version", was released as the band's first dance remix on a 12-inch single.

**Automatic class:** similar-name page  
**Class by reading (fill in):** 

---

### 34. id 1108230 | composer

**Question:** Who was the composer of Miss You?  
**Accepted answers:** Charles Tobias, Harry Tobias  
**Gold page:** Miss You (1929 song)

- **Retriever's first passage** (has an answer string): *Miss You (1929 song)* |  "Miss You" is a 1929 song by the Tobias brothers: Charles Tobias, Harry Tobias and Henry Tobias. It was the three brothers' first published song, and their first hit, but one of the few songs where all three collaborated. The song was revived for the 1942 film Strictly in the Groove when it was sung by The Dinning Sisters and played by Ozzie Nelson and Orchestra.
- **BGE's first passage** (retriever rank 2, no answer string): *Miss You (Rolling Stones song)* |  "Miss You" is a song by the English rock band the Rolling Stones, released on Rolling Stones Records in May 1978. It was released as the first single one month in advance of their album Some Girls. "Miss You" was written by Mick Jagger and Keith Richards. It peaked at number one on the Billboard Hot 100 and number three on the UK Singles Chart. An extended version, called the "Special Disco Version", was released as the band's first dance remix on a 12-inch single.

**Automatic class:** similar-name page  
**Class by reading (fill in):** 

---

### 35. id 1189879 | sport

**Question:** What sport does 2006 Korea Open Badminton Championships play?  
**Accepted answers:** badminton  
**Gold page:** 2006 Korea Open

- **Retriever's first passage** (has an answer string): *2006 Korea Open* |  The 2006 Korea Open in badminton was held in Seoul, from August 21 to August 27, 2006. The prize money was US$300,000.
- **BGE's first passage** (retriever rank 20, no answer string): *Badminton at the 2006 Asian Games – Men's team* | update=complete ; source= Official website ; for_against_style=matches ; use_goal_diff=no ; ranking_style=wins ; team1=INA |team2=JPN |team3=THA ; win_INA=2 |loss_INA=0 |gf_INA=8 |ga_INA=2 ; win_JPN=1 |loss_JPN=1 |gf_JPN=3 |ga_JPN=5 ; win_THA=0 |loss_THA=2 |gf_THA=2 |ga_THA=6 name_THA= ; name_JPN= ; name_INA= ; result1=A ; col_A=#ccffcc {{#invoke:Sports table|main|style=WL }}

**Automatic class:** unrelated page  
**Class by reading (fill in):** 

---

### 36. id 632979 | sport

**Question:** What sport does Sol Ky-Ong play?  
**Accepted answers:** judo  
**Gold page:** Sol Kyong

- **Retriever's first passage** (has an answer string): *Sol Kyong* |  Sol Kyong ( or ; born June 8, 1990) is a North Korean judoka. She represents the sports team of the Pyongyang University of Mechanical Engineering.
- **BGE's first passage** (retriever rank 11, no answer string): *Silverado High School (Las Vegas)* | Men's Baseball ; Mike Meyers played shortstop for the school baseball team.  In 2010, he was voted First Team All Southeast League. In 2011, he was voted First Team Class 4-A All-Southern Nevada.  In 2012, he was voted to the 2012 Louisville Slugger Pre-Season High School First Team All-America team, and was voted 2012 First Team Nevada All-State. He holds the high school's career (192) and single-season (59) records for runs scored, and its career records in doubles (50), triples (18), and stea

**Automatic class:** unrelated page  
**Class by reading (fill in):** 

---

### 37. id 957958 | sport

**Question:** What sport does Francisco Javier Lloret Martínez play?  
**Accepted answers:** association football, football, soccer  
**Gold page:** Javi Salero

- **Retriever's first passage** (has an answer string): *José Martínez Morote* |  José Martínez Morote (born 5 February 1984 in Hellín, Albacete) is a Paralympic athlete from Spain competing mainly in category T20 track and field events. He has an intellectual disability, attended school in Cruz de Mayo and serves as a mentor to local track and field athletes. While he originally started sport playing football, he switched to athletics by the age of 16 at the suggestion of a teacher who noticed his speed with the ball. He has gone on to compete at the 2007 World Games, the 2
- **BGE's first passage** (retriever rank 6, no answer string): *Joan Lino Martínez* |  Martínez was born to a Cuban father and Spanish mother. After his switch from Cuba to Spain, he did not compete internationally until 2004, when he won the bronze medal in the Olympic Games. In 2005, he became European indoor champion, and in the 2005 World Championships, he finished fourth with 8.24, one centimetre short of the bronze medal.

**Automatic class:** label artefact  
**Class by reading (fill in):** 

---

### 38. id 580143 | sport

**Question:** What sport does Imbi Hoop play?  
**Accepted answers:** association football, football, soccer  
**Gold page:** Imbi Hoop

- **Retriever's first passage** (has an answer string): *Winis Imbi* |  Winis Imbi (born 26 April 1979 in Papua New Guinea) is an Australian rules footballer. He is 172cm in height. Imbi was named in the 1997 TAC Cup team of the year before training with Essendon in 1998. In 1999, Imbi was promoted to the Essendon rookie list and played some promising games in the Bomber's Ansett Cup finals campaign. That year he won the Essendon Football Club reserves best and fairest. At the end of the season, he was delisted and added to the Kangaroos Football Club's rookie list
- **BGE's first passage** (retriever rank 12, no answer string): *Basketball* |  Variations of basketball are activities based on the game of basketball, using common basketball skills and equipment (primarily the ball and basket). Some variations only have superficial rule changes, while others are distinct games with varying degrees of influence from basketball. Other variations include children's games, contests or activities meant to help players reinforce skills. An earlier version of basketball, played primarily by women and girls, was Six-on-six basketball. Horseball

**Automatic class:** label artefact  
**Class by reading (fill in):** 

---

### 39. id 331490 | sport

**Question:** What sport does Walter Pfeiffer play?  
**Accepted answers:** association football, football, soccer  
**Gold page:** Walter Pfeiffer (footballer)

- **Retriever's first passage** (has an answer string): *Siegfried Pfeiffer* |  Dr Siegfried Pfeiffer (19 October 188315 February 1959) was a Swiss international footballer. He played mainly as striker, but also as midfielder. Between the years 1899 und 1908 Pfeiffer played a total of 72 games for FC Basel scoring a total of 28 goals. He was also member of the FC Basel board of directors. He presided the club's board during the 1907–08 season. He also played for the Swiss national team. On 5 April 1908 Pfeiffer scored two goals in the legendary 5–3 victory over Germany at 
- **BGE's first passage** (retriever rank 3, no answer string): *Walter Pfeiffer (rower)* |  Waldemar Herbert "Walter" Pfeiffer (15 May 1892 – 11 May 1950), listed by one source as William Pfeiffer, was a South Australian rower. He was a three-time national champion who represented Australia at the 1924 Summer Olympics in the men's eight.

**Automatic class:** label artefact  
**Class by reading (fill in):** 

---

### 40. id 1319519 | sport

**Question:** What sport does 1990–91 British Basketball League season play?  
**Accepted answers:** basketball, hoops, b-ball, basket ball, BB, Basketball  
**Gold page:** 1990–91 British Basketball League season

- **Retriever's first passage** (has an answer string): *2010–11 British Basketball League season* |  The 2010–2011 season was the 24th campaign of the British Basketball League since the league's establishment in 1987. This season saw the league reduced to 12 teams with the withdrawal of London Capital during the summer and was the first campaign ever to not feature a club from the capital city London. Unlike previous seasons the Trophy schedule usually played in January/February was brought forward, with the reintroduced group stage being played before the start of the regular season. The cam
- **BGE's first passage** (retriever rank 7, no answer string): *1993–94 British Basketball League season* |  (1) Thames Valley Tigers vs. (8) Derby Bucks (2) Worthing Bears vs. (7) Leicester City Riders (3) Manchester Giants vs. (6) Birmingham Bullets (4) Guildford Kings vs. (5) London Towers

**Automatic class:** label artefact  
**Class by reading (fill in):** 

---

### 41. id 2252492 | sport

**Question:** What sport does WTA South Orange play?  
**Accepted answers:** tennis, lawn tennis, lawntennis  
**Gold page:** Eastern Grass Court Championships

- **Retriever's first passage** (has an answer string): *South Orange Open* |  The South Orange Open, formerly known as the Eastern Grass Court Championships, is a defunct Grand Prix affiliated tennis tournament played from 1970 to 1983. It was held in South Orange, New Jersey in the United States and played on outdoor grass courts from 1970-1974, and then played on outdoor clay courts from 1975 to 1983. There were men's and women's singles tournaments, as well as men's, women's, and mixed doubles. Ilie Năstase was the most successful player at the tournament, winning the
- **BGE's first passage** (retriever rank 7, no answer string): *Melanie South* |  Open where she lost in the first round to Alisa Kleybanova. She entered the main draw of the Wimbledon Championships courtesy of another wildcard and gave No. 28 seed Alona Bondarenko a battle in round one. South was eventually defeated in three sets. After Wimbledon, South attempted to qualify for the Tier-II tournament in Los Angeles but fell in the final round of qualifying. However, No. 2 seed Serena Williams withdrew from the tournament before her first round match resulting in South getti

**Automatic class:** label artefact  
**Class by reading (fill in):** 

---

### 42. id 5175436 | sport

**Question:** What sport does Mikhail Petrusyov play?  
**Accepted answers:** association football, football, soccer  
**Gold page:** Mikhail Petrusyov

- **Retriever's first passage** (has an answer string): *Mikhail Petrusyov* |  Mikhail Vitalyevich Petrusyov (Михаил Витальевич Петрусёв; born 21 November 1994) is a Russian football player who plays for FC SKA Rostov-on-Don.
- **BGE's first passage** (retriever rank 17, no answer string): *Mikhail Mitrofanov* |  As a child he played ice hockey, later switched to rugby union. Known for his performances for Strela Kazan [4]. Five-times champion of Russia, runner-up at the European Rugby League among students as part of the national team of Tatarstan (2001), three times participant in international tournaments within the Rugby League World Cup. In 2000 he played for the Russian national rugby league team at the World Cup in England, having played three matches. In the match against Fiji, he scored a try, 

**Automatic class:** similar-name page  
**Class by reading (fill in):** 

---

### 43. id 5168782 | sport

**Question:** What sport does FIBT World Championships 1939 play?  
**Accepted answers:** bobsleigh, bobsledding, bobsled, bobsleighing, Bobsled  
**Gold page:** FIBT World Championships 1939

- **Retriever's first passage** (has an answer string): *FIL European Luge Championships 1939* |  The FIL European Luge Championships 1939 took place in Reichenberg, Czechoslovakia (then under control of Nazi Germany, now Liberec, Czech Republic) for the second time under the auspices of the Fédération Internationale de Bobsleigh et de Tobogganing (FIBT - International Bobsleigh and Tobogganing Federation in ) under their "Section de Luge", a trend that would continue until the International Luge Federation (FIL) was formed in 1957. Reichenberg hosted the first European championships in 191
- **BGE's first passage** (retriever rank 10, no answer string): *1939 in sports* | World Figure Skating Championships: ; Men's champion – Graham Sharp, Great Britain ; Ladies' champion – Megan Taylor, Great Britain ; Pair skating champion – Maxi Herber & Ernst Baier, Germany 

**Automatic class:** label artefact  
**Class by reading (fill in):** 

---

### 44. id 6020866 | sport

**Question:** What sport does Tony Wagstaff play?  
**Accepted answers:** association football, football, soccer  
**Gold page:** Tony Wagstaff

- **Retriever's first passage** (has an answer string): *Tony Wagstaff* |  Anthony (Tony) Wagstaff (born 19 February 1944 in Wombwell) was an English footballer who played for Reading and Sheffield United in the position of Midfielder. Wagstaff became an apprentice at Bramall Lane in June 1960, turning professional in March 1961. Following promotion to Division One in April 1961, he debuted in a 4–1 home win against Middlesbrough at Bramall Lane on 29 April 1961, in the final match of 1960-61 season. Wagstaff was not a regular in the Sheffield United first team until 
- **BGE's first passage** (retriever rank 2, no answer string): *Tony Wagstaff* |  matches, which was the best scoring spell of his career. Many believed that his apparent lack of pace and power reduced the effectiveness of such a skilled player. When his brother Barry made the Blades first team, the pair were often in and out of the side. By the time United were relegated to Division Two in 1968, Tony's appearances had become very limited and the Wagstaffs were sold to Reading for a combined fee of £17,500. Tony had played 157 competitive games (138 league games) for Sheffie

**Automatic class:** same page, other paragraph  
**Class by reading (fill in):** 

---

### 45. id 6045815 | sport

**Question:** What sport does Turkish Seniors Open play?  
**Accepted answers:** golf, Golf  
**Gold page:** Turkish Seniors Open

- **Retriever's first passage** (has an answer string): *Tunisian Seniors Open* |  The Tunisian Seniors Open was a senior (over 50s) men's professional match play golf tournament played on the European Seniors Tour. It was played in late 1992 and then from 2001 to 2003. It was held at Port El Kantaoui Golf Club, Port El Kantaoui, Tunisia which had previously hosted the Tunisian Open from 1982 to 1985.
- **BGE's first passage** (retriever rank 9, no answer string): *Turkey* |  2017–18 CEV Women's Champions League for the fourth time in their history. The traditional national sport of Turkey has been yağlı güreş (oil wrestling) since Ottoman times. Edirne Province has hosted the annual Kırkpınar oil wrestling tournament since 1361, making it the oldest continuously held sporting competition in the world. In the 19th and early 20th centuries, Ottoman Turkish oil wrestling champions such as Koca Yusuf, Nurullah Hasan and Kızılcıklı Mahmut acquired international fame in 

**Automatic class:** label artefact  
**Class by reading (fill in):** 

---

### 46. id 4729881 | sport

**Question:** What sport does John Parsons play?  
**Accepted answers:** association football, football, soccer  
**Gold page:** John Parsons (footballer)

- **Retriever's first passage** (has an answer string): *John Anthony Parsons* |  John was born the son of Les Parsons and his wife Marion in Oxford on 20 February 1938. His father had been president of the Lawn Tennis Association for the Oxford area. As a schoolboy at Magdalen College School, Parsons was a member of the tennis team. At the age of 14, he began writing football match reports for the Oxford Mail. After leaving school in 1956, he took a job as a reporter on general topics at the paper. In 1964 he moved to the Daily Mail. In January 1981, Parsons came to the Dai
- **BGE's first passage** (retriever rank 14, no answer string): *John Anthony Parsons* |  full-time work but continued to cover major events for the paper. Beside his journalistic work, he published numerous books including The Ultimate Encyclopedia of Tennis (1998) and the Official Wimbledon Annual every year. Parsons was born with only one functioning kidney. He received a kidney transplant in 1982 after his only kidney had been injured by a soldier during a military coup in Nigeria in 1975. While reporting from the NASDAQ-100 Open at Miami in March 2004, he suffered an acute kidn

**Automatic class:** label artefact  
**Class by reading (fill in):** 

---

### 47. id 5188636 | sport

**Question:** What sport does Miroslav Milutinović play?  
**Accepted answers:** association football, football, soccer  
**Gold page:** Miroslav Milutinović

- **Retriever's first passage** (has an answer string): *Miroslav Milutinović* |  Miroslav Milutinović (Serbian Cyrillic: Mиpocлaв Mилутинoвић; born February 1, 1985 in Zvornik, SR Bosnia and Herzegovina, SFR Yugoslavia) is a Bosnian-Herzegovinian retired football defender who last played for Kolubara Lazarevac.
- **BGE's first passage** (retriever rank 5, no answer string): *Miloš Milutinović* |  During his club career, Milutinović played for FK Bor, FK Partizan, OFK Beograd, FC Bayern Munich, RCF Paris, and Stade Français Paris. In the 1955–56 season, he scored two goals in the first ever European Champion Clubs' Cup match, a 3–3 draw between FK Partizan and Sporting Clube de Portugal, then scored four goals in the return leg which Partizan won 5–2 in Belgrade. In the quarter-finals second leg, he scored two goals in a 3–0 win over eventual champions Real Madrid, but that was not enoug

**Automatic class:** similar-name page  
**Class by reading (fill in):** 

---

### 48. id 6120764 | sport

**Question:** What sport does Juan Carlos Stauskas play?  
**Accepted answers:** association football, football, soccer  
**Gold page:** Juan Carlos Stauskas

- **Retriever's first passage** (has an answer string): *Juan Carlos (footballer, born 1990)* |  Juan Carlos Pérez López (born 30 March 1990), known as Juan Carlos or Juankar, is a Spanish professional footballer who plays for Greek club Panathinaikos F.C. mainly as a left winger but also as a left back. He was known as El Galgo de Boadilla (Greyhound of Boadilla) for his runs and speed.
- **BGE's first passage** (retriever rank 16, no answer string): *Nik Stauskas* |  a game-high 24 points on November 21 against Long Beach State in the first round of the Puerto Rico Tip-Off, surpassing his career high set two games before and giving him three consecutive 20-point performances for the first time in his career. Stauskas established another career high the next day against Florida State as he scored 26 points including 7 of the team's 13 points in overtime, despite scoring only 3 points in the first half. In the game, he set a career high with 9 made free throw

**Automatic class:** label artefact  
**Class by reading (fill in):** 

---

### 49. id 2266361 | sport

**Question:** What sport does Maltese Women's Cup play?  
**Accepted answers:** association football, football, soccer  
**Gold page:** Maltese Women's Cup

- **Retriever's first passage** (has an answer string): *Maltese Women's Cup* |  The Maltese Women's Knock-Out is the annual cup competition for women's football teams in Malta. Established in 1995–96, the competition is organised by the Malta Football Association.
- **BGE's first passage** (retriever rank 15, no answer string): *Malta women's national football team* | *Draws include knockout matches decided on penalty kicks. 

**Automatic class:** similar-name page  
**Class by reading (fill in):** 

---

### 50. id 4109854 | author

**Question:** Who is the author of Fire?  
**Accepted answers:** Alan Rodgers  
**Gold page:** Fire (Rodgers novel)

- **Retriever's first passage** (has an answer string): *Fire (Rodgers novel)* |  Fire is an apocalyptic science fiction/horror novel by Alan Rodgers, published in 1990 as an original paperback from Bantam Books. It was reprinted by specialty publisher Wildside Press in 2000.
- **BGE's first passage** (retriever rank 5, no answer string): *Fire (Cashore novel)* |  Fire is a fantasy novel by Kristin Cashore, a companion book to her debut novel, Graceling. It tells the story of a young monster in the shape of a human who is hated because of her difference and supernatural abilities. The novel debuted at number four on The New York Times Best Seller list and won several awards.

**Automatic class:** similar-name page  
**Class by reading (fill in):** 

---

### 51. id 668466 | author

**Question:** Who is the author of Carnival of Souls?  
**Accepted answers:** Melissa Marr, M. A. Marr, Melissa A Marr  
**Gold page:** Untamed City: Carnival of Secrets

- **Retriever's first passage** (has an answer string): *Untamed City: Carnival of Secrets* |  Untamed City: Carnival of Secrets, formerly published as Carnival of Souls is a young adult fantasy novel by author Melissa Marr. It was published by HarperTeen, a division of HarperCollins, in September 2012. Marr has stated that there will be at least one sequel to the book.
- **BGE's first passage** (retriever rank 6, no answer string): *Carnival of Souls* |  named as a precursor to the works of various filmmakers, including David Lynch, George A. Romero, Lucrecia Martel and James Wan. The film was used for a RiffTrax Live event in October 2016, where former Mystery Science Theater 3000 cast members Bill Corbett, Kevin Murphy and Michael J. Nelson riffed the film for a live audience and broadcast to other theaters through NCM Fathom. Rifftrax's website offers the video downloads of the live performance as well as a studio-recorded riff of the film. 

**Automatic class:** similar-name page  
**Class by reading (fill in):** 

---

### 52. id 1114616 | author

**Question:** Who is the author of Saint?  
**Accepted answers:** Lino Rulli  
**Gold page:** Saint (book)

- **Retriever's first passage** (has an answer string): *Saint (book)* |  Saint: Why I Should Be Canonized Right Away is a book written by American Catholic radio host Lino Rulli. It was released on September 3, 2013 and is the sequel to Rulli's 2011 book, Sinner.
- **BGE's first passage** (retriever rank 2, no answer string): *Saint (novel)* |  Saint is a 2006 mystery novel written by Ted Dekker. It is the second in the series of the 'Project Showdown' Books which are also called 'The Paradise Novels'.

**Automatic class:** similar-name page  
**Class by reading (fill in):** 

---

### 53. id 6213518 | author

**Question:** Who is the author of World of Wonder?  
**Accepted answers:** Fletcher Pratt, Irvin Lester, George U. Fletcher, Murray Fletcher Pratt  
**Gold page:** World of Wonder (anthology)

- **Retriever's first passage** (has an answer string): *World of Wonder (anthology)* |  World of Wonder is an anthology of science fiction and fantasy stories edited by Fletcher Pratt, published in hardcover by Twayne in 1951. No subsequent editions were issued.
- **BGE's first passage** (retriever rank 2, no answer string): *Worlds of Wonder (collection)* |  Worlds of Wonder is a collection of three science fiction works by Olaf Stapledon: a short novel, a novella and a short story. It was published in 1949 by Fantasy Publishing Company, Inc. in an edition of 500 copies. All of the stories had originally been published in the United Kingdom.

**Automatic class:** similar-name page  
**Class by reading (fill in):** 

---

### 54. id 4124871 | author

**Question:** Who is the author of For a Living?  
**Accepted answers:** Peter Oresick  
**Gold page:** For a Living

- **Retriever's first passage** (has an answer string): *For a Living* |  edited by Nicholas Coles and Peter Oresick, both of the University of Pittsburgh. It is a companion volume to their critically acclaimed Working Classics: Poems on Industrial Life, an anthology of blue-collar work poetry. For a Living remains in print since its first publication in 1995 by the University of Illinois Press. ""[This] new anthology. . . challenges the view that work is a less provocative subject than nature, spirituality or even love. . . . For a Living liberates the voices of tho
- **BGE's first passage** (retriever rank 2, no answer string): *For a Living* |  Ai · Maggie Anderson · John Ashbery · Dorothy Barresi · Jan Beatty · Wanda Coleman · Jim Daniels · Toi Derricotte · Cornelius Eady · Martín Espada · Alice Fulton · Tess Gallagher · Dana Gioia · Albert Goldbarth · Judy Grahn · Edward Hirsch · David Ignatow · Denis Johnson · Lawrence Joseph · Maxine Hong Kingston · Susan Kinsolving · Ted Kooser · Brad Leithauser · Philip Levine · Thomas Lynch · Campbell McGrath · Joyce Carol Oates · Ed Ochester · Sharon Olds · Alicia Ostriker · Louis Simpson · Mi

**Automatic class:** same page, other paragraph  
**Class by reading (fill in):** 

---

### 55. id 4034856 | author

**Question:** Who is the author of Empire?  
**Accepted answers:** H. Beam Piper, Henry Beam Piper, Horace Beam Piper, Herbert Beam Piper  
**Gold page:** Empire (H. Beam Piper book)

- **Retriever's first passage** (has an answer string): *Empire (H. Beam Piper book)* |  Empire is a collection of short stories by American writer H. Beam Piper, edited by John F. Carr. The book was published in 1981 by Ace Books, and again in 1986. Most of these stories take place in his Terro-Human Future History, with the sole exception being "The Return".
- **BGE's first passage** (retriever rank 6, no answer string): *Empire (graphic novel)* |  Empire is a 1978 graphic novel written by Samuel R. Delany and illustrated by Howard Chaykin.

**Automatic class:** similar-name page  
**Class by reading (fill in):** 

---

### 56. id 5332462 | author

**Question:** Who is the author of Old Money?  
**Accepted answers:** Wendy Wasserstein  
**Gold page:** Old Money (play)

- **Retriever's first passage** (has an answer string): *Old Money (play)* |  Old Money is a play written by Wendy Wasserstein. The play is "a comedy of manners, one that examines the theme of materialism."
- **BGE's first passage** (retriever rank 4, no answer string): *Nelson W. Aldrich Jr.* |  Nelson W. Aldrich Jr. (born 1935) is an American editor and the author of Old Money: The Mythology of Wealth in America (Alfred A. Knopf, 1988; Allworth Press, 1996) and George, Being George (Random House, 2008), the story of author and socialite George Plimpton told via first hand accounts of many who knew him. Aldrich attended the Fay School, St. Paul's School (New Hampshire), and Harvard College. Aldrich was at one time the Paris editor of The Paris Review and is a frequent contributor to pu

**Automatic class:** unrelated page  
**Class by reading (fill in):** 

---

### 57. id 3980147 | author

**Question:** Who is the author of Eclipse?  
**Accepted answers:** James Swallow  
**Gold page:** Eclipse (Judge Dredd novel)

- **Retriever's first passage** (has an answer string): *Eclipse (Judge Dredd novel)* |  Eclipse (2004) is an original novel written by James Swallow and based on the long-running British science fiction comic strip Judge Dredd. It is Swallow's first Judge Dredd novel.
- **BGE's first passage** (retriever rank 7, no answer string): *Eclipse (Bedford novel)* |  Eclipse is a 2005 science fiction novel by K. A. Bedford. It follows the story of James Dunne, an officer of the Royal Interstellar Service Academy whose first assignment becomes a nightmare when he is drafted into the First Contact Team.

**Automatic class:** similar-name page  
**Class by reading (fill in):** 

---

### 58. id 5141442 | author

**Question:** Who is the author of Men and Women?  
**Accepted answers:** David Belasco  
**Gold page:** Men and Women (play)

- **Retriever's first passage** (has an answer string): *Men and Women (play)* |  Men and Women is an American play written by David Belasco and Henry Churchill de Mille. It was featured on Broadway in 1890, opening at Proctor's Twenty-Third Street Theater on October 21, 1890. The cast included Maude Adams. It proved successful with audiences, and played for over 200 performances. It was adapted to a silent film of the same name in 1914.
- **BGE's first passage** (retriever rank 8, no answer string): *Men and Women (poetry collection)* |  Men and Women is a collection of fifty-one poems in two volumes by Robert Browning, first published in 1855. While now generally considered to contain some of the best of Browning's poetry, at the time it was not received well and sold poorly.

**Automatic class:** similar-name page  
**Class by reading (fill in):** 

---

### 59. id 4089904 | author

**Question:** Who is the author of Falling?  
**Accepted answers:** Anne Provoost  
**Gold page:** Falling (Provoost novel)

- **Retriever's first passage** (has an answer string): *Falling (Provoost novel)* |  Falling (1994) (orig. Dutch Vallen) is a novel by the Flemish author Anne Provoost.
- **BGE's first passage** (retriever rank 3, no answer string): *Falling (Howard novel)* |  Falling (ISBN: 0-330-36889-3) is a 1999 novel by British writer Elizabeth Jane Howard. It was later filmed as a drama for ITV.

**Automatic class:** similar-name page  
**Class by reading (fill in):** 

---

### 60. id 5347073 | author

**Question:** Who is the author of Opus?  
**Accepted answers:** Michael Hollinger  
**Gold page:** Opus (play)

- **Retriever's first passage** (has an answer string): *Opus (play)* |  Opus is a 2006 play written by Michael Hollinger.
- **BGE's first passage** (retriever rank 4, no answer string): *Opus (manga)* |  Opus is a Japanese seinen manga series written and illustrated by Satoshi Kon. The story is about a manga artist who is pulled into the world of the manga he is concluding and forced to confront his characters. The manga was serialized in the manga magazine Comic Guys from October 1995 until the magazine's cancellation in June 1996. It was collected into two volumes by Tokuma Shoten on December 13, 2010 and included a missing ending found after Kon's death. Dark Horse Comics licensed the manga 

**Automatic class:** similar-name page  
**Class by reading (fill in):** 

---

### 61. id 1688613 | capital

**Question:** What is the capital of Gmina Brzeszcze?  
**Accepted answers:** Brzeszcze  
**Gold page:** Gmina Brzeszcze

- **Retriever's first passage** (has an answer string): *Brzeszcze* |  Brzeszcze (German: Brisk) is a town in Oświęcim County, Lesser Poland Voivodeship in southern Poland, near Oświęcim. , Brzeszcze has about 12,000 citizens. The history of the town dates back to the 15th century, and it was probably founded by Flemish settlers. Brzeszcze lies along regional roads nr. 933 and nr. 949, and its name comes from the brzost (Ulmus glabra) trees, which once were abundant in the Sola river valley. In the past the town was spelled Brzescie, Breszcze, Brescze, Brzeszce, a
- **BGE's first passage** (retriever rank 12, no answer string): *Gmina Brzeżno* |  Gmina Brzeżno is a rural gmina (administrative district) in Świdwin County, West Pomeranian Voivodeship, in north-western Poland. Its seat is the village of Brzeżno, which lies approximately 12 km south of Świdwin and 80 km north-east of the regional capital Szczecin. The gmina covers an area of 110.84 km2, and as of 2006 its total population is 2,856.

**Automatic class:** label artefact  
**Class by reading (fill in):** 

---

### 62. id 5702088 | capital

**Question:** What is the capital of canton of Gordes?  
**Accepted answers:** Gordes  
**Gold page:** Canton of Gordes

- **Retriever's first passage** (has an answer string): *Canton of Gordes* |  The canton of Gordes is a French former administrative division in the department of Vaucluse and region Provence-Alpes-Côte d'Azur. It was disbanded following the French canton reorganisation which came into effect in March 2015. It consisted of 8 communes, which joined the canton of Apt in 2015.
- **BGE's first passage** (retriever rank 10, no answer string): *Gordes* |  Neighboring villages are Venasque and Murs to the north, Joucas and Roussillon to the east, Goult, Saint-Pantaléon, Beaumettes and Oppède to the south and Cabrières-d'Avignon and Saumane-de-Vaucluse to the west.

**Automatic class:** similar-name page  
**Class by reading (fill in):** 

---
