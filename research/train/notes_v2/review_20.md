# Review sheet: 20 of the 200 notes written by Claude (items 10, 20, ... 200)

For each item: read the FACTS, then the NOTE. Mark it OK, FIX or BAD.

Questions: is each factor supported by the facts? Is the coach's read sensible League advice? Would you want the questions asked? Does it sound like every other note?


## Item 10 (top, DIAMOND, patch 16.20)

```
FIGHT: A fight whose first kill came at minute 26.8; you played Sion. By kills, the enemy got more kills.

FACTS:
  F1 [context]: Kills in this fight: 1 for your side and 4 for the enemy. Your kills, assists and deaths in it: 0, 0 and 1.
  F2 [context]: Kills in order: minute 26.8: Zac killed Wukong (your teammate); minute 26.9: Locke killed Rammus (your teammate); minute 26.9: Jhin killed Locke; minute 27.0: Pantheon killed Jhin (your teammate); minute 27.0: Zac killed Sion (you).
  F3 [may have worked against your side]: Your death at minute 27.0 came 3 seconds after Jhin (your teammate) was killed.
  F4 [may have worked against your side]: When you died at minute 27.0, no teammate was within 2,500 map units of you (your death position is exact; your teammates' positions are interpolated between minute snapshots, and a teammate killed in the last half minute is not counted).
  F5 [may have worked against your side]: At minute 27.0, Sion was level 16 and Zac was level 17 (exact, from level-up events).
  F6 [context]: Levels of the champions in this fight, your side: Sion 16, Wukong 15, Jhin 15, Rammus 13; the enemy side: Pantheon 16, Zac 17, Locke 16, Kai'Sa 13, Senna 12 (exact, from level-up events).
  F7 [may have worked against your side]: Estimated total gold at minute 27.0 (interpolated between minute snapshots): you about 9,184, Zac about 13,653.
  F8 [may have worked against your side]: Estimated gold of the champions in this fight (interpolated): your side's 4 champions averaged about 10,593, the enemy side's 5 about 11,380.
  F9 [may have worked against your side]: Completed items and boots owned at that moment (consumables left out): you (Sion): Unending Despair, Plated Steelcaps, Kaenic Rookern; Zac: Sunfire Aegis, Mercury's Treads, Liandry's Torment, Spirit Visage, Thornmail. Items worth about 8,450 gold for you and about 12,200 for Zac.
  F10 [may have worked against your side]: In the last seconds before your death at minute 27.0, Zac dealt 1,810 damage to you and you dealt 252 to Zac.
  F11 [context]: When the first kill happened, your side had 4 and the enemy side had 2 champions within 2,500 map units of where the fight took place (positions are interpolated between minute snapshots, so this is approximate).
  F12 [may have worked against your side]: The enemy team got the first kill of this fight, at minute 26.8.
  F13 [context]: Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that dealt no damage are not in the data): the ultimate of Locke dealt 689 damage to Rammus (your teammate) before the kill at minute 26.9; the ultimate of Senna dealt 341 damage to Jhin (your teammate) before the kill at minute 27.0; the ultimate of Zac dealt 186 damage to you before the kill at minute 27.0; the ultimate of Wukong dealt 181 damage to Locke in the last seconds before Wukong was killed at minute 26.8.

HINTS (what the rules think matters most, most important first; you may choose differently): F4, F7, F5
```

**Your side lost this fight 4 kills to 1, even though it had more champions near the fight when it began.**

- [F2, F11] Your side had 4 champions near the fight against 2 at the start, but Zac killed Wukong at minute 26.8 and the enemy kept winning the exchanges.
- [F3] Your death at minute 27.0 came 3 seconds after Jhin was killed.
- [F4] When you died, no teammate was within 2,500 map units of you.
- [F9, F10] Zac dealt 1,810 damage to you while you dealt 252 to Zac, and Zac's items were worth about 12,200 gold to your 8,450.

*Coach's read:* Starting with more champions nearby only helps if they stay together, so when the first teammates fell, backing off or regrouping could have kept the numbers on your side.

*Check in the clip:* Did your team start the fight, or did the enemy engage first? / Where were you when Jhin was killed, and could you have reached him?

**Your mark:** OK / FIX / BAD, comment: 


## Item 20 (support, PLATINUM, patch 16.17)

```
FIGHT: A fight whose first kill came at minute 4.2; you played Lulu. By kills, the enemy got more kills.

FACTS:
  F1 [context]: Kills in this fight: 0 for your side and 1 for the enemy. Your kills, assists and deaths in it: 0, 0 and 1.
  F2 [context]: Kills in order: minute 4.2: Caitlyn killed Lulu (you).
  F3 [may have worked against your side]: When you died at minute 4.2, no teammate was within 2,500 map units of you (your death position is exact; your teammates' positions are interpolated between minute snapshots, and a teammate killed in the last half minute is not counted).
  F4 [context]: At minute 4.2, Lulu was level 4 and Caitlyn was level 4 (exact, from level-up events).
  F5 [context]: Levels of the champions in this fight, your side: Lulu 4; the enemy side: Caitlyn 4, Blitzcrank 4 (exact, from level-up events).
  F6 [may have worked against your side]: Estimated total gold at minute 4.2 (interpolated between minute snapshots): you about 1,136, Caitlyn about 1,548.
  F7 [context]: Completed items and boots owned at that moment (consumables left out): you (Lulu): none; Caitlyn: none. Items worth about 0 gold for you and about 400 for Caitlyn.
  F8 [may have worked against your side]: In the last seconds before your death at minute 4.2, Caitlyn dealt 172 damage to you and you dealt 0 to Caitlyn.
  F9 [context]: When the first kill happened, your side had 1 and the enemy side had 2 champions within 2,500 map units of where the fight took place (positions are interpolated between minute snapshots, so this is approximate).
  F10 [may have worked against your side]: The enemy team got the first kill of this fight, at minute 4.2.

HINTS (what the rules think matters most, most important first; you may choose differently): F3, F8, F10
```

**You were killed by Caitlyn at minute 4.2 and your side lost this early fight.**

- [F8] In the last seconds Caitlyn dealt 172 damage to you and you dealt 0 to Caitlyn.
- [F3] When you died at minute 4.2, no teammate was within 2,500 map units of you.
- [F9, F5] At the first kill your side had 1 champion near the fight against 2, with Blitzcrank on the enemy side.
- [F6, F7] You had about 1,136 gold to Caitlyn's 1,548 and items worth about 0 to Caitlyn's 400.

*Coach's read:* A support caught alone against a marksman and a hook champion has little to fight with at level 4, so staying close to your carry could have kept you alive.

*Check in the clip:* Were you roaming or warding when Caitlyn caught you? / Where was your carry when you died?

**Your mark:** OK / FIX / BAD, comment: 


## Item 30 (bottom, IRON, patch 16.18)

```
FIGHT: A fight whose first kill came at minute 22.5; you played Xayah. By kills, your side got more kills.

FACTS:
  F1 [context]: Kills in this fight: 1 for your side and 0 for the enemy. Your kills, assists and deaths in it: 0, 1 and 0.
  F2 [context]: Kills in order: minute 22.5: Locke killed Nunu & Willump.
  F3 [context]: At minute 22.5, Xayah was level 12 and Nunu & Willump was level 12 (exact, from level-up events).
  F4 [context]: Levels of the champions in this fight, your side: Xayah 12, Locke 11, Akali 14, Yuumi 10; the enemy side: Nunu & Willump 12, Ahri 12, Vel'Koz 11 (exact, from level-up events).
  F5 [may have worked against your side]: Estimated total gold at minute 22.5 (interpolated between minute snapshots): you about 7,948, Nunu & Willump about 9,616.
  F6 [context]: Estimated gold of the champions in this fight (interpolated): your side's 4 champions averaged about 7,476, the enemy side's 3 about 7,703.
  F7 [may have worked against your side]: Completed items and boots owned at that moment (consumables left out): you (Xayah): Berserker's Greaves, The Collector; Nunu & Willump: Shadowflame, Sorcerer's Shoes, Stormsurge. Items worth about 6,975 gold for you and about 8,300 for Nunu & Willump.
  F8 [may have helped your side]: You took part in this fight and did not die.
  F9 [may have helped your side]: Your team got the first kill of this fight, at minute 22.5.
  F10 [context]: Your team took the Fire Dragon at minute 22.8.

HINTS (what the rules think matters most, most important first; you may choose differently): F8, F7, F5
```

**Your side won this fight 1 kill to 0 and then took the Fire Dragon at minute 22.8, with you assisting and not dying.**

- [F2, F1] Locke got the kill at minute 22.5, and you got 1 assist without dying.
- [F7, F2] Your items were worth about 6,975 gold against about 8,300 for the enemy champion Locke killed.
- [F10] Your team took the Fire Dragon at minute 22.8.

*Coach's read:* When a marksman is slightly behind in items but the team picks off a target, staying alive to keep dealing damage after the kill could have been what made the dragon safe to take.

*Check in the clip:* Were you hitting the target before Locke finished the kill? / How much health did you have when your team started the dragon?

*Encouragement:* Staying alive and helping secure an objective is exactly what a marksman should do.

**Your mark:** OK / FIX / BAD, comment: 


## Item 40 (support, SILVER, patch 16.18)

```
FIGHT: A fight whose first kill came at minute 7.5; you played Pyke. By kills, your side got more kills.

FACTS:
  F1 [context]: Kills in this fight: 2 for your side and 0 for the enemy. Your kills, assists and deaths in it: 1, 1 and 0.
  F2 [context]: Kills in order: minute 7.5: Master Yi killed Shyvana; minute 7.8: you killed Lux.
  F3 [context]: At minute 7.5, Pyke was level 5 and Lux was level 5 (exact, from level-up events).
  F4 [context]: Levels of the champions in this fight, your side: Pyke 5, Master Yi 6, Caitlyn 5; the enemy side: Shyvana 6, Lux 5 (exact, from level-up events).
  F5 [may have helped your side]: Estimated total gold at minute 7.5 (interpolated between minute snapshots): you about 2,761, Lux about 2,298.
  F6 [context]: Estimated gold of the champions in this fight (interpolated): your side's 3 champions averaged about 2,848, the enemy side's 2 about 2,654.
  F7 [context]: Completed items and boots owned at that moment (consumables left out): you (Pyke): none; Lux: none. Items worth about 1,350 gold for you and about 1,200 for Lux.
  F8 [context]: Damage you dealt in their last seconds to the champions you killed: Lux 690 (small numbers can mean a champion was already hurt, but health itself is not in the data).
  F9 [may have helped your side]: You took part in this fight and did not die.
  F10 [may have helped your side]: Your team got the first kill of this fight, at minute 7.5.
  F11 [may have helped your side]: In the 180 seconds before the first kill, wards placed: 9 by your team and 5 by the enemy team (counts only; where the wards were placed is not in the data).
  F12 [context]: Your team took the Air Dragon at minute 7.6.

HINTS (what the rules think matters most, most important first; you may choose differently): F9, F10, F5
```

**Your side won this early fight 2 kills to 0, with you taking a kill and an assist without dying, and then took the Air Dragon at minute 7.6.**

- [F2] Master Yi killed Shyvana at minute 7.5 and you killed Lux at minute 7.8.
- [F8] Lux took 690 damage from you before dying.
- [F3, F5] You and Lux were level 5, with about 2,761 gold for you to about 2,298 for Lux.
- [F12] Your team took the Air Dragon at minute 7.6.

*Coach's read:* A support who follows a jungler's pick with a quick kill keeps the enemy from re-engaging, and the ward lead could have helped you find Lux right after Shyvana fell.

*Check in the clip:* Did you hook or follow up after Master Yi's kill? / Were you the one who started the move to the dragon?

*Encouragement:* A kill, an assist and a dragon without dying is a good fight for a support.

**Your mark:** OK / FIX / BAD, comment: 


## Item 50 (top, BRONZE, patch 16.18)

```
FIGHT: A fight whose first kill came at minute 37.6; you played Teemo. By kills, the kill count was even.

FACTS:
  F1 [context]: Kills in this fight: 3 for your side and 3 for the enemy. Your kills, assists and deaths in it: 0, 2 and 1.
  F2 [context]: Kills in order: minute 37.6: Yasuo killed Teemo (you); minute 37.9: Graves killed Veigar (your teammate); minute 38.3: Graves killed Ekko (your teammate); minute 38.3: Sivir killed Graves; minute 38.3: Sivir killed Caitlyn; minute 38.5: Sivir killed Mordekaiser.
  F3 [may have worked against your side]: When you died at minute 37.6, no teammate was within 2,500 map units of you (your death position is exact; your teammates' positions are interpolated between minute snapshots, and a teammate killed in the last half minute is not counted).
  F4 [may have helped your side]: At minute 37.6, Teemo was level 19 and Yasuo was level 18 (exact, from level-up events).
  F5 [context]: Levels of the champions in this fight, your side: Teemo 19, Ekko 18, Veigar 18, Sivir 17, Pyke 15; the enemy side: Mordekaiser 20, Graves 18, Yasuo 18, Caitlyn 17 (exact, from level-up events).
  F6 [may have worked against your side]: Estimated total gold at minute 37.6 (interpolated between minute snapshots): you about 14,248, Yasuo about 15,524.
  F7 [may have worked against your side]: Estimated gold of the champions in this fight (interpolated): your side's 5 champions averaged about 14,166, the enemy side's 4 about 16,786.
  F8 [context]: Completed items and boots owned at that moment (consumables left out): you (Teemo): Statikk Shiv, Sorcerer's Shoes, Liandry's Torment, Malignance, Shadowflame; Yasuo: Stormrazor, Infinity Edge, Lord Dominik's Regards, Wit's End. Items worth about 13,000 gold for you and about 12,800 for Yasuo.
  F9 [may have worked against your side]: In the last seconds before your death at minute 37.6, Yasuo dealt 3,490 damage to you and you dealt 1,603 to Yasuo.
  F10 [context]: When the first kill happened, your side had 5 and the enemy side had 2 champions within 2,500 map units of where the fight took place (positions are interpolated between minute snapshots, so this is approximate).
  F11 [may have worked against your side]: The enemy team got the first kill of this fight, at minute 37.6.
  F12 [context]: Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that dealt no damage are not in the data): the ultimate of Yasuo dealt 573 damage to you before the kill at minute 37.6; your ultimate dealt 400 damage to Graves before the kill at minute 38.3; your ultimate dealt 254 damage to Mordekaiser before the kill at minute 38.5.

HINTS (what the rules think matters most, most important first; you may choose differently): F3, F4, F9
```

**This fight ended even on kills, 3 to 3, but you were the first to die, to Yasuo at minute 37.6.**

- [F2] Yasuo killed you at minute 37.6, then Graves killed Veigar and Ekko, before Sivir killed Graves, Caitlyn and Mordekaiser by minute 38.5.
- [F9, F12] In the last seconds Yasuo dealt 3,490 damage to you while you dealt 1,603 to Yasuo, with the ultimate of Yasuo dealing 573 damage to you before the kill at minute 37.6.
- [F3] When you died at minute 37.6, no teammate was within 2,500 map units of you.
- [F7] Your side's 5 champions averaged about 14,166 gold against about 16,786 for the enemy's 4.

*Coach's read:* Dying first and alone in a fight your team then turned around could mean you were the split target, and a champion like Teemo has little to fight with against a duelist like Yasuo unless a teammate is close.

*Check in the clip:* Were you splitting a lane when Yasuo found you? / Did your team start the fight to save you, or after you died?

**Your mark:** OK / FIX / BAD, comment: 


## Item 60 (jungle, GOLD, patch 16.20)

```
FIGHT: A fight whose first kill came at minute 29.6; you played Qiyana. By kills, the kill count was even.

FACTS:
  F1 [context]: Kills in this fight: 3 for your side and 3 for the enemy. Your kills, assists and deaths in it: 1, 1 and 0.
  F2 [context]: Kills in order: minute 29.6: Yasuo killed Morgana; minute 30.0: Mordekaiser killed Kai'Sa; minute 30.1: FiddleSticks killed Seraphine (your teammate); minute 30.1: FiddleSticks killed Mordekaiser (your teammate); minute 30.2: Dr. Mundo killed Yasuo (your teammate); minute 30.2: you killed FiddleSticks.
  F3 [context]: At minute 29.6, Qiyana was level 16 and FiddleSticks was level 16 (exact, from level-up events).
  F4 [context]: Levels of the champions in this fight, your side: Qiyana 16, Mordekaiser 17, Yasuo 16, Seraphine 16; the enemy side: Dr. Mundo 18, FiddleSticks 16, Kai'Sa 16, Morgana 13 (exact, from level-up events).
  F5 [may have worked against your side]: Estimated total gold at minute 29.6 (interpolated between minute snapshots): you about 10,954, FiddleSticks about 13,909.
  F6 [may have worked against your side]: Estimated gold of the champions in this fight (interpolated): your side's 4 champions averaged about 12,202, the enemy side's 4 about 12,865.
  F7 [may have worked against your side]: Completed items and boots owned at that moment (consumables left out): you (Qiyana): Voltaic Cyclosword, Ionian Boots of Lucidity, Bastionbreaker, Edge of Night; FiddleSticks: Sorcerer's Shoes, Liandry's Torment, Shadowflame, Rabadon's Deathcap. Items worth about 9,900 gold for you and about 12,400 for FiddleSticks.
  F8 [context]: Damage you dealt in their last seconds to the champions you killed: FiddleSticks 1,686 (small numbers can mean a champion was already hurt, but health itself is not in the data).
  F9 [context]: When the first kill happened, your side had 1 and the enemy side had 2 champions within 2,500 map units of where the fight took place (positions are interpolated between minute snapshots, so this is approximate).
  F10 [may have helped your side]: Your team got the first kill of this fight, at minute 29.6.
  F11 [may have helped your side]: In the 180 seconds before the first kill, wards placed: 7 by your team and 4 by the enemy team (counts only; where the wards were placed is not in the data).
  F12 [context]: Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that dealt no damage are not in the data): the ultimate of FiddleSticks dealt 926 damage to Mordekaiser (your teammate) before the kill at minute 30.1; the ultimate of FiddleSticks dealt 921 damage to Seraphine (your teammate) before the kill at minute 30.1; the ultimate of Morgana dealt 564 damage to you in the last seconds before Morgana was killed at minute 29.6; your ultimate dealt 421 damage to Morgana before the kill at minute 29.6; the ultimate of FiddleSticks dealt 399 damage to Yasuo (your teammate) before the kill at minute 30.2.

HINTS (what the rules think matters most, most important first; you may choose differently): F5, F7, F10
```

**This big fight ended even on kills, 3 to 3, and you finished it by killing FiddleSticks without dying.**

- [F2] Yasuo killed Morgana at minute 29.6 and Mordekaiser killed Kai'Sa at minute 30.0, before FiddleSticks killed Seraphine and Mordekaiser at minute 30.1, Dr. Mundo killed Yasuo and you killed FiddleSticks at minute 30.2.
- [F8, F12] FiddleSticks took 1,686 damage from you before dying, and the ultimate of FiddleSticks had dealt 926 damage to Mordekaiser (your teammate) and 921 to Seraphine (your teammate) before their kills at minute 30.1.
- [F3, F5, F7] You and FiddleSticks were level 16, but FiddleSticks had about 13,909 gold to your 10,954 and items worth about 12,400 to your 9,900.

*Coach's read:* Ending a long fight by killing the enemy's rich damage dealer is often how a jungler turns a close fight, and waiting for FiddleSticks to use his ultimate before diving could have made it possible.

*Check in the clip:* Did you wait for FiddleSticks to use his ultimate before you jumped in? / Was Dr. Mundo already on Yasuo when you decided to dive?

*Encouragement:* Finishing a close fight with a kill and without dying is a good effort.

**Your mark:** OK / FIX / BAD, comment: 


## Item 70 (jungle, IRON, patch 16.17)

```
FIGHT: A fight whose first kill came at minute 7.6; you played Volibear. By kills, your side got more kills.

FACTS:
  F1 [context]: Kills in this fight: 1 for your side and 0 for the enemy. Your kills, assists and deaths in it: 1, 0 and 0.
  F2 [context]: Kills in order: minute 7.6: you killed Amumu.
  F3 [may have helped your side]: At minute 7.6, Volibear was level 6 and Amumu was level 5 (exact, from level-up events).
  F4 [context]: Levels of the champions in this fight, your side: Volibear 6, Miss Fortune 6, Seraphine 6; the enemy side: Amumu 5 (exact, from level-up events).
  F5 [may have helped your side]: Estimated total gold at minute 7.6 (interpolated between minute snapshots): you about 3,237, Amumu about 2,192.
  F6 [may have helped your side]: Completed items and boots owned at that moment (consumables left out): you (Volibear): none; Amumu: Boots. Items worth about 2,550 gold for you and about 1,050 for Amumu.
  F7 [context]: Damage you dealt in their last seconds to the champions you killed: Amumu 655 (small numbers can mean a champion was already hurt, but health itself is not in the data).
  F8 [context]: When the first kill happened, your side had 2 and the enemy side had 0 champions within 2,500 map units of where the fight took place (positions are interpolated between minute snapshots, so this is approximate).
  F9 [may have helped your side]: You took part in this fight and did not die.
  F10 [may have helped your side]: Your team got the first kill of this fight, at minute 7.6.

HINTS (what the rules think matters most, most important first; you may choose differently): F3, F9, F5
```

**You won this early fight by killing Amumu at minute 7.6 without dying.**

- [F3, F5] You were level 6 against Amumu at level 5, with about 3,237 gold to about 2,192.
- [F6] Your items were worth about 2,550 gold to about 1,050 for Amumu.
- [F8] At the first kill your side had 2 champions near the fight against 0.
- [F7] Amumu took 655 damage from you before dying.

*Coach's read:* With a clear level, item and numbers edge, the fight was favourable from the start, and taking an objective or pushing a lane right after could turn the lead into more.

*Check in the clip:* Did Miss Fortune or Seraphine start the fight, or did you? / What did you take after the kill?

*Encouragement:* A clean early kill with a clear lead is a good way to snowball.

**Your mark:** OK / FIX / BAD, comment: 


## Item 80 (middle, PLATINUM, patch 16.15)

```
FIGHT: A fight whose first kill came at minute 16.3; you played Morgana. By kills, the kill count was even.

FACTS:
  F1 [context]: Kills in this fight: 1 for your side and 1 for the enemy. Your kills, assists and deaths in it: 1, 0 and 1.
  F2 [context]: Kills in order: minute 16.3: you killed Veigar; minute 16.4: Sona killed Morgana (you).
  F3 [may have helped your side]: At minute 16.4, Morgana was level 12 and Sona was level 9 (exact, from level-up events).
  F4 [context]: Levels of the champions in this fight, your side: Morgana 12, Teemo 11, Xerath 9; the enemy side: Warwick 10, Veigar 12, Sona 9 (exact, from level-up events).
  F5 [may have helped your side]: Estimated total gold at minute 16.4 (interpolated between minute snapshots): you about 5,567, Sona about 4,828.
  F6 [may have helped your side]: Estimated gold of the champions in this fight (interpolated): your side's 3 champions averaged about 6,062, the enemy side's 3 about 5,550.
  F7 [context]: Completed items and boots owned at that moment (consumables left out): you (Morgana): Boots, Blackfire Torch; Sona: Echoes of Helia, Ionian Boots of Lucidity. Items worth about 3,500 gold for you and about 3,950 for Sona.
  F8 [may have helped your side]: In the last seconds before your death at minute 16.4, Sona dealt 360 damage to you and you dealt 727 to Sona.
  F9 [context]: Damage you dealt in their last seconds to the champions you killed: Veigar 616 (small numbers can mean a champion was already hurt, but health itself is not in the data).
  F10 [may have helped your side]: Your team got the first kill of this fight, at minute 16.3.
  F11 [context]: Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that dealt no damage are not in the data): your own ultimate dealt 275 damage to Sona in the last seconds before your death at minute 16.4; your ultimate dealt 264 damage to Veigar before the kill at minute 16.3.

HINTS (what the rules think matters most, most important first; you may choose differently): F3, F8, F10
```

**This fight ended even on kills, 1 to 1: you killed Veigar at minute 16.3 and Sona killed you at minute 16.4.**

- [F9] Veigar took 616 damage from you before dying.
- [F8] In the last seconds before your death Sona dealt 360 damage to you and you dealt 727 to Sona.
- [F3, F5] You were level 12 to Sona's 9, with about 5,567 gold to about 4,828.
- [F6] Your side's 3 champions averaged about 6,062 gold against about 5,550 for the enemy's 3.

*Coach's read:* Being ahead in level and gold and still trading a life for a life could mean the follow-up kill came from outside the listed damage, so checking what else hit you could show how you were caught.

*Check in the clip:* What else hit you besides Sona when you died? / Could you have backed off after killing Veigar?

*Encouragement:* Killing Veigar while ahead was a good play.

**Your mark:** OK / FIX / BAD, comment: 


## Item 90 (middle, EMERALD, patch 16.14)

```
FIGHT: A fight whose first kill came at minute 4.6; you played Katarina. By kills, your side got more kills.

FACTS:
  F1 [context]: Kills in this fight: 2 for your side and 0 for the enemy. Your kills, assists and deaths in it: 0, 2 and 0.
  F2 [context]: Kills in order: minute 4.6: Pantheon killed Poppy; minute 4.7: Pantheon killed Qiyana.
  F3 [context]: At minute 4.6, Katarina was level 5 and Qiyana was level 5 (exact, from level-up events).
  F4 [context]: Levels of the champions in this fight, your side: Katarina 5, Pantheon 4; the enemy side: Kindred 4, Qiyana 5, Poppy 3 (exact, from level-up events).
  F5 [may have worked against your side]: Estimated total gold at minute 4.6 (interpolated between minute snapshots): you about 1,624, Qiyana about 2,120.
  F6 [context]: Estimated gold of the champions in this fight (interpolated): your side's 2 champions averaged about 1,819, the enemy side's 3 about 1,632.
  F7 [may have worked against your side]: Completed items and boots owned at that moment (consumables left out): you (Katarina): none; Qiyana: none. Items worth about 850 gold for you and about 1,450 for Qiyana.
  F8 [may have helped your side]: You took part in this fight and did not die.
  F9 [may have helped your side]: Your team got the first kill of this fight, at minute 4.6.

HINTS (what the rules think matters most, most important first; you may choose differently): F8, F7, F9
```

**Your side won this early fight 2 kills to 0 at minute 4.6, with you contributing 2 assists without dying.**

- [F2] Pantheon killed Poppy at minute 4.6 and Qiyana at minute 4.7.
- [F5, F7] Qiyana had about 2,120 gold to your 1,624 and items worth about 1,450 to your 850.
- [F6] Your side's 2 champions averaged about 1,819 gold against about 1,632 for the enemy's 3.

*Coach's read:* Winning an early fight while behind the enemy mid laner in gold usually comes from your jungler or side lane joining, and your 2 assists could mean you used your burst on the same target as Pantheon.

*Check in the clip:* Did Pantheon arrive from a side lane or from the jungle? / Which of the enemies did you hit first?

*Encouragement:* Contributing to a clean early win without dying is a good result.

**Your mark:** OK / FIX / BAD, comment: 


## Item 100 (top, BRONZE, patch 16.16)

```
FIGHT: A fight whose first kill came at minute 19.1; you played Vayne. By kills, the kill count was even.

FACTS:
  F1 [context]: Kills in this fight: 1 for your side and 1 for the enemy. Your kills, assists and deaths in it: 1, 0 and 0.
  F2 [context]: Kills in order: minute 19.1: a non-champion source killed Pantheon (your teammate); minute 19.6: you killed Syndra.
  F3 [may have helped your side]: At minute 19.6, Vayne was level 14 and Syndra was level 10 (exact, from level-up events).
  F4 [context]: Levels of the champions in this fight, your side: Vayne 14, Pantheon 10; the enemy side: Syndra 10 (exact, from level-up events).
  F5 [may have helped your side]: Estimated total gold at minute 19.6 (interpolated between minute snapshots): you about 8,780, Syndra about 5,076.
  F6 [may have helped your side]: Completed items and boots owned at that moment (consumables left out): you (Vayne): Berserker's Greaves, Blade of The Ruined King, Experimental Hexplate; Syndra: Boots, Luden's Echo. Items worth about 7,300 gold for you and about 4,550 for Syndra.
  F7 [context]: Damage you dealt in their last seconds to the champions you killed: Syndra 1,697 (small numbers can mean a champion was already hurt, but health itself is not in the data).
  F8 [context]: When the first kill happened, your side had 2 and the enemy side had 0 champions within 2,500 map units of where the fight took place (positions are interpolated between minute snapshots, so this is approximate).
  F9 [may have worked against your side]: The enemy team got the first kill of this fight, at minute 19.1.

HINTS (what the rules think matters most, most important first; you may choose differently): F3, F5, F6
```

**This fight ended even on kills, 1 to 1: a non-champion source killed Pantheon at minute 19.1 and you killed Syndra at minute 19.6.**

- [F2] A non-champion source killed Pantheon at minute 19.1, and you killed Syndra at minute 19.6.
- [F3, F5] You were level 14 against Syndra at level 10, with about 8,780 gold to about 5,076.
- [F6] Your items were worth about 7,300 gold against about 4,550 for Syndra.
- [F7] Syndra took 1,697 damage from you before dying.

*Coach's read:* Losing Pantheon to a non-champion source gave the enemy the first kill without a fight, and a marksman with such a large lead could have made that loss matter less by finding Syndra sooner.

*Check in the clip:* What killed Pantheon, a monster or a minion wave? / Were you near Pantheon at that time?

*Encouragement:* Winning a duel with such a big lead without dying is a good result.

**Your mark:** OK / FIX / BAD, comment: 


## Item 110 (bottom, BRONZE, patch 16.17)

```
FIGHT: A fight whose first kill came at minute 20.2; you played Draven. By kills, the kill count was even.

FACTS:
  F1 [context]: Kills in this fight: 1 for your side and 1 for the enemy. Your kills, assists and deaths in it: 0, 1 and 0.
  F2 [context]: Kills in order: minute 20.2: Gwen killed Yone (your teammate); minute 20.4: Viego killed Vi.
  F3 [may have worked against your side]: At minute 20.4, Draven was level 12 and Gwen was level 14 (exact, from level-up events).
  F4 [context]: Levels of the champions in this fight, your side: Draven 12, Yone 13, Viego 13, Ahri 12; the enemy side: Gwen 14, Vi 12, Naafiri 10, Soraka 9 (exact, from level-up events).
  F5 [may have helped your side]: Estimated total gold at minute 20.4 (interpolated between minute snapshots): you about 10,404, Gwen about 7,444.
  F6 [may have helped your side]: Estimated gold of the champions in this fight (interpolated): your side's 4 champions averaged about 8,242, the enemy side's 4 about 6,764.
  F7 [may have helped your side]: Completed items and boots owned at that moment (consumables left out): you (Draven): Hubris, Hexoptics C44, Gluttonous Greaves; Gwen: Dusk and Dawn, Sorcerer's Shoes. Items worth about 8,800 gold for you and about 5,700 for Gwen.
  F8 [context]: When the first kill happened, your side had 3 and the enemy side had 0 champions within 2,500 map units of where the fight took place (positions are interpolated between minute snapshots, so this is approximate).
  F9 [may have worked against your side]: The enemy team got the first kill of this fight, at minute 20.2.
  F10 [may have helped your side]: In the 180 seconds before the first kill, wards placed: 10 by your team and 5 by the enemy team (counts only; where the wards were placed is not in the data).
  F11 [context]: Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that dealt no damage are not in the data): the ultimate of Naafiri dealt 263 damage to Yone (your teammate) before the kill at minute 20.2; the ultimate of Yone dealt 248 damage to Gwen in the last seconds before Yone was killed at minute 20.2.

HINTS (what the rules think matters most, most important first; you may choose differently): F3, F5, F7
```

**This fight ended even on kills, 1 to 1: Gwen killed Yone first and Viego answered by killing Vi at minute 20.4.**

- [F2] Gwen killed Yone at minute 20.2 and Viego killed Vi at minute 20.4.
- [F8] At the first kill your side had 3 champions near the fight against 0.
- [F3, F5, F7] Gwen was level 14 to your 12, but you had about 10,404 gold to about 7,444 and items worth about 8,800 to 5,700.
- [F10] In the 180 seconds before the first kill your team placed 10 wards to the enemy's 5.

*Coach's read:* With 3 champions near the fight against 0, losing Yone first could mean the enemy picked someone off at the edge of your group, and a marksman with this item lead might have punished Gwen more if you were in range.

*Check in the clip:* Was Yone ahead of your group when Gwen reached him? / Were you in range to hit Gwen before Viego killed Vi?

**Your mark:** OK / FIX / BAD, comment: 


## Item 120 (jungle, IRON, patch 16.20)

```
FIGHT: A fight whose first kill came at minute 25.2; you played Quinn. By kills, your side got more kills.

FACTS:
  F1 [context]: Kills in this fight: 2 for your side and 1 for the enemy. Your kills, assists and deaths in it: 0, 1 and 1.
  F2 [context]: Kills in order: minute 25.2: Volibear killed Smolder; minute 25.5: Nautilus killed Master Yi; minute 25.9: LeBlanc killed Quinn (you).
  F3 [may have helped your side]: At minute 25.9, Quinn was level 15 and LeBlanc was level 13 (exact, from level-up events).
  F4 [context]: Levels of the champions in this fight, your side: Quinn 15, Volibear 17, Samira 13, Nautilus 11; the enemy side: Morgana 16, Master Yi 14, LeBlanc 13, Smolder 12, Yuumi 12 (exact, from level-up events).
  F5 [may have helped your side]: Estimated total gold at minute 25.9 (interpolated between minute snapshots): you about 11,025, LeBlanc about 9,406.
  F6 [may have helped your side]: Estimated gold of the champions in this fight (interpolated): your side's 4 champions averaged about 9,734, the enemy side's 5 about 7,902.
  F7 [may have helped your side]: Completed items and boots owned at that moment (consumables left out): you (Quinn): Hubris, Boots of Swiftness, The Collector, Lord Dominik's Regards; LeBlanc: Luden's Echo, Sorcerer's Shoes, Stormsurge. Items worth about 10,100 gold for you and about 8,150 for LeBlanc.
  F8 [may have worked against your side]: In the last seconds before your death at minute 25.9, LeBlanc dealt 1,206 damage to you and you dealt 0 to LeBlanc.
  F9 [context]: When the first kill happened, your side had 1 and the enemy side had 2 champions within 2,500 map units of where the fight took place (positions are interpolated between minute snapshots, so this is approximate).
  F10 [may have helped your side]: Your side got more kills while outnumbered near the fight.
  F11 [may have helped your side]: Your team got the first kill of this fight, at minute 25.2.
  F12 [context]: Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that dealt no damage are not in the data): the ultimate of Volibear dealt 555 damage to Smolder before the kill at minute 25.2; the ultimate of LeBlanc dealt 245 damage to you before the kill at minute 25.9; the ultimate of Smolder dealt 230 damage to Volibear in the last seconds before Smolder was killed at minute 25.2; the ultimate of Nautilus dealt 173 damage to Master Yi before the kill at minute 25.5; the ultimate of Smolder dealt 170 damage to you in the last seconds before Smolder was killed at minute 25.2.

HINTS (what the rules think matters most, most important first; you may choose differently): F3, F10, F8
```

**Your side won this fight 2 kills to 1 while outnumbered, but you were the one who died, to LeBlanc at minute 25.9.**

- [F2] Volibear killed Smolder at minute 25.2 and Nautilus killed Master Yi at minute 25.5, then LeBlanc killed you at minute 25.9.
- [F8] In the last seconds LeBlanc dealt 1,206 damage to you and you dealt 0 to LeBlanc.
- [F3, F5, F7] You were level 15 to LeBlanc's 13, with about 11,025 gold to about 9,406 and items worth about 10,100 to 8,150.
- [F9, F10] At the first kill your side had 1 champion near the fight against 2, and still came out ahead.

*Coach's read:* A jungler who gets burst for 1,206 without hitting back could have been caught before reacting, so staying behind your tanks while LeBlanc looks for a target might have kept you alive.

*Check in the clip:* Did LeBlanc come from the fog when she killed you? / Were Volibear and Nautilus nearby to protect you?

**Your mark:** OK / FIX / BAD, comment: 


## Item 130 (top, SILVER, patch 16.14)

```
FIGHT: A fight whose first kill came at minute 13.2; you played Yone. By kills, the enemy got more kills.

FACTS:
  F1 [context]: Kills in this fight: 0 for your side and 1 for the enemy. Your kills, assists and deaths in it: 0, 0 and 1.
  F2 [context]: Kills in order: minute 13.2: Pantheon killed Yone (you).
  F3 [may have worked against your side]: When you died at minute 13.2, no teammate was within 2,500 map units of you (your death position is exact; your teammates' positions are interpolated between minute snapshots, and a teammate killed in the last half minute is not counted).
  F4 [may have worked against your side]: At minute 13.2, Yone was level 9 and Pantheon was level 11 (exact, from level-up events).
  F5 [context]: Levels of the champions in this fight, your side: Yone 9; the enemy side: Pantheon 11 (exact, from level-up events).
  F6 [may have worked against your side]: Estimated total gold at minute 13.2 (interpolated between minute snapshots): you about 3,699, Pantheon about 4,752.
  F7 [may have worked against your side]: Completed items and boots owned at that moment (consumables left out): you (Yone): Boots; Pantheon: Plated Steelcaps, Eclipse. Items worth about 2,775 gold for you and about 4,100 for Pantheon.
  F8 [may have worked against your side]: In the last seconds before your death at minute 13.2, Pantheon dealt 1,645 damage to you and you dealt 356 to Pantheon.
  F9 [may have worked against your side]: The enemy team got the first kill of this fight, at minute 13.2.

HINTS (what the rules think matters most, most important first; you may choose differently): F4, F3, F8
```

**You were killed alone by Pantheon at minute 13.2 while behind in level, gold and items.**

- [F8] In the last seconds Pantheon dealt 1,645 damage to you and you dealt 356 to Pantheon.
- [F3] When you died at minute 13.2, no teammate was within 2,500 map units of you.
- [F4, F6, F7] Pantheon was level 11 to your 9, with about 4,752 gold to your 3,699 and items worth about 4,100 to your 2,775.

*Coach's read:* Fighting a stronger champion alone while behind in everything is risky, so keeping your distance and waiting for help could have kept you alive until you caught up.

*Check in the clip:* Did you try to fight Pantheon or did he find you? / Was your jungler nearby?

**Your mark:** OK / FIX / BAD, comment: 


## Item 140 (top, DIAMOND, patch 16.17)

```
FIGHT: A fight whose first kill came at minute 22.9; you played Tryndamere. By kills, your side got more kills.

FACTS:
  F1 [context]: Kills in this fight: 1 for your side and 0 for the enemy. Your kills, assists and deaths in it: 0, 1 and 0.
  F2 [context]: Kills in order: minute 22.9: Xerath killed LeBlanc.
  F3 [may have worked against your side]: At minute 22.9, Tryndamere was level 13 and LeBlanc was level 15 (exact, from level-up events).
  F4 [context]: Levels of the champions in this fight, your side: Tryndamere 13, Elise 12, Xerath 13, Nautilus 11; the enemy side: LeBlanc 15 (exact, from level-up events).
  F5 [may have worked against your side]: Estimated total gold at minute 22.9 (interpolated between minute snapshots): you about 7,202, LeBlanc about 10,537.
  F6 [may have worked against your side]: Completed items and boots owned at that moment (consumables left out): you (Tryndamere): Ravenous Hydra, Boots of Swiftness; LeBlanc: Ionian Boots of Lucidity, Blackfire Torch, Liandry's Torment. Items worth about 6,400 gold for you and about 8,550 for LeBlanc.
  F7 [context]: When the first kill happened, your side had 3 and the enemy side had 1 champions within 2,500 map units of where the fight took place (positions are interpolated between minute snapshots, so this is approximate).
  F8 [may have helped your side]: You took part in this fight and did not die.
  F9 [may have helped your side]: Your team got the first kill of this fight, at minute 22.9.

HINTS (what the rules think matters most, most important first; you may choose differently): F3, F8, F5
```

**Your side won this fight 1 kill to 0 at minute 22.9, with you assisting and not dying.**

- [F2] Xerath killed LeBlanc at minute 22.9.
- [F3, F5, F6] LeBlanc was level 15 to your 13, with about 10,537 gold to your 7,202 and items worth about 8,550 to 6,400.
- [F7] At the first kill your side had 3 champions near the fight against 1.

*Coach's read:* Killing a much richer mage while you are behind in level usually means your team caught her out of position, and a bruiser like Tryndamere who stays close could have kept her from escaping.

*Check in the clip:* Did you block LeBlanc's escape, or was Xerath alone on the kill? / Where were you standing when LeBlanc was caught?

*Encouragement:* Helping take down a richer enemy and staying alive is a good result.

**Your mark:** OK / FIX / BAD, comment: 


## Item 150 (support, MASTER_PLUS, patch 16.20)

```
FIGHT: A fight whose first kill came at minute 13.8; you played Janna. By kills, the enemy got more kills.

FACTS:
  F1 [context]: Kills in this fight: 2 for your side and 3 for the enemy. Your kills, assists and deaths in it: 0, 2 and 1.
  F2 [context]: Kills in order: minute 13.8: Zed killed Nautilus; minute 13.8: Zyra killed Janna (you); minute 14.0: Kai'Sa killed Aurelion Sol (your teammate); minute 14.1: Zed killed Kai'Sa; minute 14.1: Kai'Sa killed Zed (your teammate).
  F3 [may have worked against your side]: At minute 13.8, Janna was level 7 and Zyra was level 10 (exact, from level-up events).
  F4 [context]: Levels of the champions in this fight, your side: Janna 7, Zed 9, Aurelion Sol 9; the enemy side: Zyra 10, Kai'Sa 9, Nautilus 7 (exact, from level-up events).
  F5 [may have worked against your side]: Estimated total gold at minute 13.8 (interpolated between minute snapshots): you about 3,673, Zyra about 5,598.
  F6 [context]: Estimated gold of the champions in this fight (interpolated): your side's 3 champions averaged about 4,845, the enemy side's 3 about 5,209.
  F7 [may have worked against your side]: Completed items and boots owned at that moment (consumables left out): you (Janna): Boots of Swiftness; Zyra: Boots, Liandry's Torment. Items worth about 2,700 gold for you and about 4,100 for Zyra.
  F8 [may have worked against your side]: In the last seconds before your death at minute 13.8, Zyra dealt 629 damage to you and you dealt 0 to Zyra.
  F9 [context]: When the first kill happened, your side had 3 and the enemy side had 1 champions within 2,500 map units of where the fight took place (positions are interpolated between minute snapshots, so this is approximate).
  F10 [may have helped your side]: Your team got the first kill of this fight, at minute 13.8.
  F11 [context]: Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that dealt no damage are not in the data): the ultimate of Zed dealt 275 damage to Kai'Sa before the kill at minute 14.1; the ultimate of Zyra dealt 219 damage to Aurelion Sol (your teammate) before the kill at minute 14.0; the ultimate of Zyra dealt 212 damage to Zed (your teammate) before the kill at minute 14.1; the ultimate of Aurelion Sol dealt 181 damage to Zyra in the last seconds before Aurelion Sol was killed at minute 14.0; the ultimate of Zyra dealt 163 damage to you before the kill at minute 13.8.

HINTS (what the rules think matters most, most important first; you may choose differently): F3, F8, F7
```

**Your side lost this fight 3 kills to 2 after taking the first kill, with Zyra killing you at minute 13.8.**

- [F2] Zed killed Nautilus and Zyra killed you at minute 13.8, then Kai'Sa killed Aurelion Sol at minute 14.0, and at minute 14.1 Zed killed Kai'Sa while Kai'Sa killed Zed.
- [F8] In the last seconds Zyra dealt 629 damage to you and you dealt 0 to Zyra.
- [F3, F5, F7] Zyra was level 10 to your 7, with about 5,598 gold to your 3,673 and items worth about 4,100 to your 2,700.
- [F9] At the first kill your side had 3 champions near the fight against 1.

*Coach's read:* Dying at the very start of a fight with a 3 versus 1 edge could mean Zyra reached you before your engage, so staying behind Zed and Aurelion Sol might have kept your tools in the fight.

*Check in the clip:* Did Zyra's plants or spells reach you from the fog? / Was your team already engaging when Zyra killed you?

**Your mark:** OK / FIX / BAD, comment: 


## Item 160 (support, EMERALD, patch 16.14)

```
FIGHT: A fight whose first kill came at minute 31.2; you played Pantheon. By kills, the enemy got more kills.

FACTS:
  F1 [context]: Kills in this fight: 1 for your side and 2 for the enemy. Your kills, assists and deaths in it: 0, 1 and 0.
  F2 [context]: Kills in order: minute 31.2: Zyra killed Qiyana (your teammate); minute 31.6: Lucian killed Akali (your teammate); minute 31.6: Caitlyn killed Olaf.
  F3 [may have worked against your side]: At minute 31.6, Pantheon was level 13 and Olaf was level 18 (exact, from level-up events).
  F4 [context]: Levels of the champions in this fight, your side: Pantheon 13, Akali 19, Xin Zhao 18, Qiyana 16, Caitlyn 16; the enemy side: Olaf 18, Zyra 17, Cassiopeia 18, Lucian 16, Pyke 14 (exact, from level-up events).
  F5 [may have worked against your side]: Estimated total gold at minute 31.6 (interpolated between minute snapshots): you about 9,643, Olaf about 12,577.
  F6 [context]: Estimated gold of the champions in this fight (interpolated): your side's 5 champions averaged about 13,009, the enemy side's 5 about 13,340.
  F7 [may have worked against your side]: Completed items and boots owned at that moment (consumables left out): you (Pantheon): Sundered Sky, Plated Steelcaps, Eclipse; Olaf: Plated Steelcaps, Ravenous Hydra, Death's Dance, Maw of Malmortius. Items worth about 8,000 gold for you and about 11,650 for Olaf.
  F8 [may have worked against your side]: The enemy team got the first kill of this fight, at minute 31.2.
  F9 [may have worked against your side]: In the 180 seconds before the first kill, wards placed: 4 by your team and 10 by the enemy team (counts only; where the wards were placed is not in the data).
  F10 [context]: Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that dealt no damage are not in the data): the ultimate of Zyra dealt 597 damage to Qiyana (your teammate) before the kill at minute 31.2; the ultimate of Cassiopeia dealt 379 damage to Akali (your teammate) before the kill at minute 31.6.

HINTS (what the rules think matters most, most important first; you may choose differently): F3, F5, F7
```

**Your side lost this fight 2 kills to 1, with Zyra and Lucian killing Qiyana and Akali before Caitlyn killed Olaf at minute 31.6.**

- [F2] Zyra killed Qiyana at minute 31.2 and Lucian killed Akali at minute 31.6, while Caitlyn killed Olaf at minute 31.6.
- [F3, F5, F7] Olaf was level 18 to your 13, with about 12,577 gold to your 9,643 and items worth about 11,650 to your 8,000.
- [F9] In the 180 seconds before the first kill the enemy placed 10 wards to your team's 4.
- [F6] Your side's 5 champions averaged about 13,009 gold against about 13,340 for the enemy's 5.

*Coach's read:* Losing a carry to the first pick and then trading back at an even rate could mean the enemy used the ward lead to find Qiyana, so more vision near your front line might have changed who got the first kill.

*Check in the clip:* Was Qiyana alone when Zyra reached her? / Where were you when Lucian killed Akali?

**Your mark:** OK / FIX / BAD, comment: 


## Item 170 (jungle, DIAMOND, patch 16.15)

```
FIGHT: A fight whose first kill came at minute 22.9; you played Sejuani. By kills, your side got more kills.

FACTS:
  F1 [context]: Kills in this fight: 3 for your side and 0 for the enemy. Your kills, assists and deaths in it: 0, 0 and 0.
  F2 [context]: Kills in order: minute 22.9: Sylas killed Rengar; minute 23.0: Sylas killed Nami; minute 23.6: Hwei killed Smolder.
  F3 [may have worked against your side]: At minute 22.9, Sejuani was level 12 and Kayle was level 14 (exact, from level-up events).
  F4 [context]: Levels of the champions in this fight, your side: Sejuani 12, Sylas 15, Hwei 13, Lulu 10; the enemy side: Kayle 14, Rengar 12, Smolder 12, Nami 11 (exact, from level-up events).
  F5 [may have helped your side]: Estimated total gold at minute 22.9 (interpolated between minute snapshots): you about 9,417, Kayle about 7,278.
  F6 [may have helped your side]: Estimated gold of the champions in this fight (interpolated): your side's 4 champions averaged about 9,615, the enemy side's 4 about 7,750.
  F7 [may have helped your side]: Completed items and boots owned at that moment (consumables left out): you (Sejuani): Plated Steelcaps, Zeke's Convergence, Protoplasm Harness; Kayle: Berserker's Greaves, Nashor's Tooth. Items worth about 7,900 gold for you and about 5,600 for Kayle.
  F8 [may have helped your side]: Your team got the first kill of this fight, at minute 22.9.
  F9 [may have worked against your side]: You were 6,636 map units from the centre of this fight when it began and took no part in it (interpolated position).
  F10 [context]: Your team took the Earth Dragon at minute 23.6.
  F11 [context]: Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that dealt no damage are not in the data): the ultimate of Hwei dealt 753 damage to Smolder before the kill at minute 23.6; the ultimate of Smolder dealt 249 damage to Hwei in the last seconds before Smolder was killed at minute 23.6.

HINTS (what the rules think matters most, most important first; you may choose differently): F3, F9, F5
```

**Your side won this fight 3 kills to 0 and took the Earth Dragon at minute 23.6, but you were 6,636 map units away and took no part.**

- [F2] Sylas killed Rengar at minute 22.9 and Nami at minute 23.0, and Hwei killed Smolder at minute 23.6.
- [F9] You were 6,636 map units from the centre of this fight when it began and took no part in it.
- [F6] Your side's 4 champions averaged about 9,615 gold against about 7,750 for the enemy's 4.
- [F10] Your team took the Earth Dragon at minute 23.6.

*Coach's read:* A tank jungler who is not at the fight gives up the chance to start it, so with your team winning 3 to 0 without you, being nearer the dragon could have let you add crowd control for the objective.

*Check in the clip:* Were you pushing a side lane or clearing a camp when Sylas started the fight? / Could you have reached the Earth Dragon in time to help?

**Your mark:** OK / FIX / BAD, comment: 


## Item 180 (middle, EMERALD, patch 16.14)

```
FIGHT: A fight whose first kill came at minute 5.5; you played Naafiri. By kills, the enemy got more kills.

FACTS:
  F1 [context]: Kills in this fight: 0 for your side and 1 for the enemy. Your kills, assists and deaths in it: 0, 0 and 1.
  F2 [context]: Kills in order: minute 5.5: Xerath killed Naafiri (you).
  F3 [may have worked against your side]: At minute 5.5, Naafiri was level 5 and Xerath was level 6 (exact, from level-up events).
  F4 [context]: Levels of the champions in this fight, your side: Naafiri 5, Nunu & Willump 5; the enemy side: Xerath 6 (exact, from level-up events).
  F5 [context]: Estimated total gold at minute 5.5 (interpolated between minute snapshots): you about 1,971, Xerath about 2,056.
  F6 [context]: Completed items and boots owned at that moment (consumables left out): you (Naafiri): Boots; Xerath: Boots. Items worth about 1,100 gold for you and about 1,100 for Xerath.
  F7 [may have worked against your side]: In the last seconds before your death at minute 5.5, Xerath dealt 1,049 damage to you and you dealt 0 to Xerath.
  F8 [context]: When the first kill happened, your side had 2 and the enemy side had 0 champions within 2,500 map units of where the fight took place (positions are interpolated between minute snapshots, so this is approximate).
  F9 [may have worked against your side]: The enemy team got the first kill of this fight, at minute 5.5.
  F10 [may have helped your side]: In the 180 seconds before the first kill, wards placed: 4 by your team and 1 by the enemy team (counts only; where the wards were placed is not in the data).
  F11 [context]: Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that dealt no damage are not in the data): the ultimate of Xerath dealt 309 damage to you before the kill at minute 5.5.

HINTS (what the rules think matters most, most important first; you may choose differently): F3, F7, F9
```

**You were killed by Xerath at minute 5.5 even though Nunu & Willump was near and no other enemy was.**

- [F7] In the last seconds Xerath dealt 1,049 damage to you and you dealt 0 to Xerath.
- [F3, F5] Xerath was level 6 to your 5, with about 2,056 gold to your 1,971.
- [F8, F10] At the first kill your side had 2 champions near the fight against 0, and your team placed 4 wards to the enemy's 1.

*Coach's read:* Xerath's long range spells can deal 1,049 damage before you close the distance, so keeping Nunu & Willump in front or stepping out of line could have drawn the spells away from you.

*Check in the clip:* Did Xerath hit you from outside your range? / Was Nunu & Willump in front of you when the spells landed?

**Your mark:** OK / FIX / BAD, comment: 


## Item 190 (bottom, DIAMOND, patch 16.15)

```
FIGHT: A fight whose first kill came at minute 24.8; you played Xayah. By kills, the enemy got more kills.

FACTS:
  F1 [context]: Kills in this fight: 2 for your side and 3 for the enemy. Your kills, assists and deaths in it: 1, 0 and 1.
  F2 [context]: Kills in order: minute 24.8: Graves killed Kha'Zix (your teammate); minute 24.9: you killed Ziggs; minute 25.0: Hecarim killed Bard; minute 25.3: Xerath killed Annie (your teammate); minute 25.4: Mordekaiser killed Xayah (you).
  F3 [may have worked against your side]: Your death at minute 25.4 came 6 seconds after Annie (your teammate) was killed.
  F4 [context]: At minute 25.4, Xayah was level 16 and Mordekaiser was level 16 (exact, from level-up events).
  F5 [context]: Levels of the champions in this fight, your side: Xayah 16, Hecarim 16, Kha'Zix 15, Annie 14, Zilean 13; the enemy side: Mordekaiser 16, Graves 15, Xerath 15, Ziggs 14, Bard 12 (exact, from level-up events).
  F6 [may have helped your side]: Estimated total gold at minute 25.4 (interpolated between minute snapshots): you about 13,378, Mordekaiser about 9,568.
  F7 [context]: Estimated gold of the champions in this fight (interpolated): your side's 5 champions averaged about 10,731, the enemy side's 5 about 11,056.
  F8 [may have helped your side]: Completed items and boots owned at that moment (consumables left out): you (Xayah): Essence Reaver, Boots of Swiftness, Navori Flickerblade, Infinity Edge; Mordekaiser: Riftmaker, Plated Steelcaps, Rylai's Crystal Scepter. Items worth about 11,900 gold for you and about 8,650 for Mordekaiser.
  F9 [may have helped your side]: In the last seconds before your death at minute 25.4, Mordekaiser dealt 1,347 damage to you and you dealt 2,699 to Mordekaiser.
  F10 [context]: Damage you dealt in their last seconds to the champions you killed: Ziggs 1,564 (small numbers can mean a champion was already hurt, but health itself is not in the data).
  F11 [may have worked against your side]: The enemy team got the first kill of this fight, at minute 24.8.
  F12 [context]: Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that dealt no damage are not in the data): your own ultimate dealt 231 damage to Mordekaiser in the last seconds before your death at minute 25.4.

HINTS (what the rules think matters most, most important first; you may choose differently): F9, F6, F3
```

**Your side lost this fight 3 kills to 2, with Mordekaiser killing you at minute 25.4 after you dealt far more damage to him than he dealt to you.**

- [F2, F3] You killed Ziggs at minute 24.9, and Mordekaiser killed you at minute 25.4, 6 seconds after Annie was killed.
- [F9] Mordekaiser dealt 1,347 damage to you and you dealt 2,699 to him.
- [F6, F8] You had about 13,378 gold to about 9,568 and items worth about 11,900 to 8,650.

*Coach's read:* Dealing nearly twice the damage you took and still dying means the duel was close, and a heal or shield from Zilean could have swung it.

*Check in the clip:* How much health did Mordekaiser have left? / Was Zilean in range to help you?

*Encouragement:* Dealing more damage than your killer in a hard fight shows strong output.

**Your mark:** OK / FIX / BAD, comment: 


## Item 200 (bottom, BRONZE, patch 16.14)

```
FIGHT: A fight whose first kill came at minute 11.6; you played Ezreal. By kills, your side got more kills.

FACTS:
  F1 [context]: Kills in this fight: 1 for your side and 0 for the enemy. Your kills, assists and deaths in it: 1, 0 and 0.
  F2 [context]: Kills in order: minute 11.6: you killed Caitlyn.
  F3 [may have helped your side]: At minute 11.6, Ezreal was level 8 and Caitlyn was level 7 (exact, from level-up events).
  F4 [context]: Levels of the champions in this fight, your side: Ezreal 8, Seraphine 7; the enemy side: Caitlyn 7 (exact, from level-up events).
  F5 [may have helped your side]: Estimated total gold at minute 11.6 (interpolated between minute snapshots): you about 6,035, Caitlyn about 3,148.
  F6 [may have helped your side]: Completed items and boots owned at that moment (consumables left out): you (Ezreal): Trinity Force; Caitlyn: none. Items worth about 4,783 gold for you and about 2,575 for Caitlyn.
  F7 [context]: Damage you dealt in their last seconds to the champions you killed: Caitlyn 621 (small numbers can mean a champion was already hurt, but health itself is not in the data).
  F8 [context]: When the first kill happened, your side had 1 and the enemy side had 0 champions within 2,500 map units of where the fight took place (positions are interpolated between minute snapshots, so this is approximate).
  F9 [may have helped your side]: You took part in this fight and did not die.
  F10 [may have helped your side]: Your team got the first kill of this fight, at minute 11.6.
  F11 [context]: Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that dealt no damage are not in the data): the ultimate of Seraphine dealt 122 damage to Caitlyn before the kill at minute 11.6.

HINTS (what the rules think matters most, most important first; you may choose differently): F3, F9, F5
```

**Your side won this fight 1 kill to 0, with you killing Caitlyn at minute 11.6 without dying.**

- [F2, F3] You killed Caitlyn at minute 11.6, with you at level 8 to her level 7.
- [F5, F6] You had about 6,035 gold to about 3,148 and items worth about 4,783 to about 2,575.
- [F7, F8] Caitlyn took 621 damage from you, and your side had 1 champion near the fight against 0.

*Coach's read:* An Ezreal with Trinity Force and a large gold lead can kill a lone Caitlyn quickly, and the 621 damage could mean Caitlyn was already low before the fight.

*Check in the clip:* Was Caitlyn already hurt when you reached her? / Did you use your spell on her before she could trade?

*Encouragement:* Turning a gold lead into a solo kill with no death is exactly how an Ezreal should play.

**Your mark:** OK / FIX / BAD, comment: 
