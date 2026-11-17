# Blinded comparison: which note is better?

For each fight read the FACTS, then NOTE A and NOTE B (in random order, no labels). Mark which one you would rather show a player, or TIE.
Think about: does it read this fight, not a generic one? Is each factor supported by the facts? Is the coach's read sensible, and is the advice something you could really do differently? Would you want the questions asked?


## Fight 1 (middle)

```
FIGHT: A fight whose only kill came at minute 12.5; you played Yasuo (mid laner). By kills, the enemy got more kills. It looks like a duel.

FACTS:
  F1 [context]: Kills in this fight: 0 for your side and 1 for the enemy. Your kills, assists and deaths in it: 0, 0 and 1.
  F2 [context]: Kills in order: minute 12.5: Zed killed Yasuo (you).
  F3 [may have worked against your side]: When you died at minute 12.5, no teammate was within 2,500 map units of you (your death position is exact; a teammate is placed by interpolating between minute snapshots, or at the exact spot of a kill that teammate died in or made within 10 seconds of your death; a teammate killed in the last half minute is not counted).
  F4 [context]: At minute 12.5, Yasuo was level 10 and Zed was level 10 (exact, from level-up events).
  F5 [context]: Levels of the champions in this fight, your side: Yasuo 10; the enemy side: Zed 10 (exact, from level-up events).
  F6 [may have worked against your side]: Estimated total gold at minute 12.5 (interpolated between minute snapshots): you about 3,752, Zed about 5,277.
  F7 [may have worked against your side]: Completed items and boots owned at that moment (consumables left out): you (Yasuo): none; Zed: Hubris, Boots. Items worth about 1,700 gold for you and about 3,800 for Zed.
  F8 [may have worked against your side]: In the last seconds before your death at minute 12.5, Zed dealt 1,570 damage to you and you dealt 288 to Zed.
  F9 [may have worked against your side]: The enemy team got the only kill of this fight, at minute 12.5.
  F10 [context]: Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that dealt no damage are not in the data): your own ultimate dealt 153 damage to Zed in the last seconds before your death at minute 12.5.
  F11 [context]: Champions that took part in this fight (a kill, an assist, or damage in a victim's last seconds): your side 1 (Yasuo); the enemy side 1 (Zed). So this looks like a 1 versus 1 duel.
  F12 [context]: Roles of all players in the match (the position the match data gives each player): your side: Darius (top laner), Zac (jungler), Yasuo (mid laner), Zeri (ADC, bottom lane), Zyra (support); the enemy side: Sett (top laner), Ekko (jungler), Zed (mid laner), Caitlyn (ADC, bottom lane), Xerath (support). Zed plays your own role, so Zed is your direct lane opponent.
  F13 [context]: You died at minute 12.5 in the river (the position of a kill is exact in the data; where wards, allies and enemies were is not part of this fact).
  F14 [context]: Summoner spells (the counts cover the whole match, not this fight; when each spell was cast, and whether it was ready in this fight, is not in the data): you (Yasuo): Flash (cast 5 times in the whole match) and Ignite (cast 5 times in the whole match); Zed: Flash (cast 3 times in the whole match) and Ignite (cast 6 times in the whole match).
  F15 [may have worked against your side]: Before the only kill, the champions that took part were, on average, level 10.0 and about 3,752 gold on your side (1 champion) and level 10.0 and about 5,277 gold on the enemy side (1) (interpolated). Judged on levels and gold alone, the enemy side had a slight edge.
  F16 [context]: Damage to enemy champions. Recorded in this fight's kill events (the data keeps only the last seconds before each death, so damage to champions that survived is mostly missing): you (Yasuo) 288, Zed (your lane opponent) 1,570. From the minute snapshots, between minute 12 and minute 13 (whole minutes, so this can include damage dealt outside this fight): you 288, Zed 1,653.
  F17 [context]: Champions that did not take part in this fight (positions are interpolated between minute snapshots), your side: Darius (top laner), no death in the 90 seconds before, about 8,800 map units from the fight; Zac (jungler), no death in the 90 seconds before, about 3,900 map units from the fight; Zeri (ADC, bottom lane), no death in the 90 seconds before, about 5,400 map units from the fight; Zyra (support), no death in the 90 seconds before, about 5,100 map units from the fight; the enemy side: Sett (top laner), last killed 67 seconds before the only kill (a champion stays dead for a while after dying, so this one may still have been dead); Ekko (jungler), no death in the 90 seconds before, about 3,000 map units from the fight; Caitlyn (ADC, bottom lane), no death in the 90 seconds before, about 5,600 map units from the fight; Xerath (support), last killed 15 seconds before the only kill (a champion stays dead for a while after dying, so this one may still have been dead).
  F18 [context]: Objectives taken close to this fight in time (the data does not say where the fight was relative to them): the enemy team took the Chemtech Dragon 43 seconds before the only kill.

HINTS (what the rules think matters most, most important first; you may choose differently): F3, F8, F15
```

### NOTE A

**Your side lost this duel, 0 kills to 1, and you died alone to Zed in the river.**

- [F1, F11] Your side got 0 kills against 1 in a 1 versus 1 duel, and you had 0 kills, 0 assists and 1 death.
- [F3, F13] No teammate was within 2,500 map units of you when you died in the river.
- [F8, F16] Zed dealt 1,570 damage to you and you dealt 288 to Zed, and in this fight's kill events you dealt 288 damage to enemy champions against 1,570 for Zed, your lane opponent.
- [F15] Before the only kill the enemy side had a slight edge, at level 10.0 and about 5,277 gold against level 10.0 and about 3,752.

*Verdict:* caught out of position

*Coach's read:* Meeting Zed in the river without help may mean you were caught moving through the area, and with fewer items than Zed, the duel may have been decided by the item lead.

*What you could have done differently:* You may have been out of position, and you could have stayed near your own side of the river instead of walking through it alone.

*Check in the clip:* Who engaged first, and on whom? / Was Flash ready when Zed reached you?

### NOTE B

**You lost a 1v1 duel to Zed, who had a slight gold and level edge and landed the final blow.**

- [F3, F15] You died alone, with no teammates near, and the enemy had a slight gold and level edge before the fight.
- [F8, F16] Zed landed 1,570 damage in the last seconds, while you only dealt 288, showing a clear damage advantage.

*Verdict:* caught out of position

*Coach's read:* You may have risked your life by engaging alone in the river. Zed's gold and damage advantage made this fight a bad trade, especially with no support nearby.

*What you could have done differently:* You could have stayed near your support or jungler instead of engaging alone in the river. You might have waited for a better moment or tried to bait Zed into a more favorable position.

*Check in the clip:* Who engaged first and on whom?  / Was Flash or Ignite ready when you died?  / Were there any wards or allies near the river at that time?

**Better: A / B / TIE**   comment:b


## Fight 2 (jungle)

```
FIGHT: A fight whose first kill came at minute 16.5; you played Vi (jungler). By kills, the enemy got more kills. It looks like a team fight.

FACTS:
  F1 [context]: Kills in this fight: 1 for your side and 3 for the enemy. Your kills, assists and deaths in it: 0, 0 and 1.
  F2 [context]: Kills in order: minute 16.5: Briar killed Nautilus (your teammate) (assisted by Akshan, Kai'Sa, Nami); minute 16.5: Akshan killed Vi (you) (assisted by Ambessa, Briar, Nami); minute 17.2: Briar killed Brand (your teammate) (assisted by Akshan); minute 17.2: Lux killed Briar (assisted by Brand).
  F3 [may have worked against your side]: Your death at minute 16.5 came 1 second after Nautilus (your teammate) was killed.
  F4 [may have worked against your side]: When you died at minute 16.5, no teammate was within 2,500 map units of you (your death position is exact; a teammate is placed by interpolating between minute snapshots, or at the exact spot of a kill that teammate died in or made within 10 seconds of your death; a teammate killed in the last half minute is not counted).
  F5 [context]: At minute 16.5, Vi was level 11 and Akshan was level 11 (exact, from level-up events).
  F6 [context]: Levels of the champions in this fight, your side: Vi 11, Brand 12, Lux 10, Nautilus 8; the enemy side: Ambessa 12, Briar 12, Akshan 11, Kai'Sa 10, Nami 9 (exact, from level-up events).
  F7 [may have helped your side]: Estimated total gold at minute 16.5 (interpolated between minute snapshots): you about 8,332, Akshan about 6,602.
  F8 [may have worked against your side]: Estimated gold of the champions in this fight (interpolated): your side's 4 champions averaged about 5,812, the enemy side's 5 about 6,846.
  F9 [may have helped your side]: Completed items and boots owned at that moment (consumables left out): you (Vi): Boots, Voltaic Cyclosword, Infinity Edge; Akshan: Boots, Kraken Slayer. Items worth about 7,400 gold for you and about 5,625 for Akshan.
  F10 [may have worked against your side]: In the last seconds before your death at minute 16.5, Akshan dealt 807 damage to you and you dealt 0 to Akshan.
  F11 [context]: When the first kill happened, your side had 2 and the enemy side had 5 champions within 2,500 map units of where the fight took place (positions are interpolated between minute snapshots, so this is approximate).
  F12 [may have worked against your side]: The enemy team got the first kill of this fight, at minute 16.5.
  F13 [context]: The enemy team took the Riftherald at minute 17.1.
  F14 [context]: Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that dealt no damage are not in the data): the ultimate of Akshan dealt 560 damage to you before the kill at minute 16.5; the ultimate of Lux dealt 333 damage to Briar before the kill at minute 17.2; the ultimate of Brand dealt 251 damage to Briar in the last seconds before Brand was killed at minute 17.2; the ultimate of Briar dealt 166 damage to you before the kill at minute 16.5; the ultimate of Briar dealt 162 damage to Nautilus (your teammate) before the kill at minute 16.5.
  F15 [context]: Champions that took part in this fight (a kill, an assist, or damage in a victim's last seconds): your side 4 (Brand, Vi, Lux, Nautilus); the enemy side 5 (Ambessa, Briar, Akshan, Kai'Sa, Nami). So this looks like a team fight, 4 against 5.
  F16 [context]: Roles of all players in the match (the position the match data gives each player): your side: Brand (top laner), Vi (jungler), Kog'Maw (mid laner), Lux (ADC, bottom lane), Nautilus (support); the enemy side: Ambessa (top laner), Briar (jungler), Akshan (mid laner), Kai'Sa (ADC, bottom lane), Nami (support). Briar plays your own role, so Briar is your direct lane opponent.
  F17 [context]: You died at minute 16.5 in the river (the position of a kill is exact in the data; where wards, allies and enemies were is not part of this fact).
  F18 [context]: Summoner spells (the counts cover the whole match, not this fight; when each spell was cast, and whether it was ready in this fight, is not in the data): you (Vi): Flash (cast 2 times in the whole match) and Smite (cast 12 times in the whole match); Akshan: Flash (cast 3 times in the whole match) and Ignite (cast 4 times in the whole match).
  F19 [context]: Before the first kill, the champions that took part were, on average, level 10.2 and about 5,808 gold on your side (4 champions) and level 10.6 and about 6,841 gold on the enemy side (5) (interpolated). Judged on levels and gold alone, the two sides were about even.
  F20 [context]: Damage to enemy champions. Recorded in this fight's kill events (the data keeps only the last seconds before each death, so damage to champions that survived is mostly missing): you (Vi) 1,115, Briar (your lane opponent) 2,201. From the minute snapshots, between minute 16 and minute 18 (whole minutes, so this can include damage dealt outside this fight): you 1,783, Briar 2,220.
  F21 [context]: Champions that did not take part in this fight (positions are interpolated between minute snapshots), your side: Kog'Maw (mid laner), no death in the 90 seconds before, about 3,300 map units from the fight.
  F22 [context]: Objectives taken close to this fight in time (the data does not say where the fight was relative to them): the enemy team took the Riftherald 33 seconds after the first kill; the enemy team took the tower 55 seconds after the first kill; the enemy team took the tower 89 seconds after the first kill.

HINTS (what the rules think matters most, most important first; you may choose differently): F4, F10, F3
```

### NOTE A

**Your side lost this team fight, 1 kill to 3, and you died alone in the river after Nautilus fell.**

- [F1, F15] Your side got 1 kill against 3 in a team fight of 4 against 5, and you had 0 kills, 0 assists and 1 death.
- [F3, F4] You died 1 second after Nautilus was killed, and no teammate was within 2,500 map units of you.
- [F10] In the last seconds before your death Akshan dealt 807 damage to you and you dealt 0 to Akshan.
- [F14] The ultimate of Akshan dealt 560 damage to you before the kill at minute 16.5.

*Verdict:* caught out of position

*Coach's read:* Being caught in the river after Nautilus fell may mean you were out of position, and with Akshan and Briar close, staying near Lux and Brand might have kept you alive.

*What you could have done differently:* You may have been out of position, and you could have stayed near Lux and Brand after Nautilus fell instead of moving into the river alone.

*Check in the clip:* Who engaged first, and on whom? / Was Flash ready when Akshan reached you?

### NOTE B

**Your side lost the fight, but you were out of position and isolated when you died.**

- [F4, F3] You died at minute 16.5 with no teammate within 2,500 map units, and your death came just 1 second after your teammate Nautilus was killed.
- [F10] Akshan dealt 807 damage to you in the last seconds before your death, while you dealt 0 damage to Akshan.
- [F11] Your side had 2 champions within 2,500 map units, while the enemy had 5, putting your team at a clear disadvantage.

*Verdict:* caught out of position

*Coach's read:* You may have taken a risky position in the river, leaving yourself isolated when the enemy team engaged. This could have let the enemy capitalize on your lack of support and forced a loss.

*What you could have done differently:* You could have stayed near your team or a ward in the river to avoid being isolated. You might have waited for a better moment to engage or avoided the fight if you felt outnumbered.

*Check in the clip:* Who engaged you first and on whom? / Were you aware of your teammates' positions before the fight started?

**Better: A / B / TIE**   comment:b


## Fight 3 (top)

```
FIGHT: A fight whose only kill came at minute 14.9; you played Dr. Mundo (top laner). By kills, your side got more kills. It looks like a duel.

FACTS:
  F1 [context]: Kills in this fight: 1 for your side and 0 for the enemy. Your kills, assists and deaths in it: 1, 0 and 0.
  F2 [context]: Kills in order: minute 14.9: you killed Yone.
  F3 [may have helped your side]: At minute 14.9, Dr. Mundo was level 12 and Yone was level 10 (exact, from level-up events).
  F4 [context]: Levels of the champions in this fight, your side: Dr. Mundo 12; the enemy side: Yone 10 (exact, from level-up events).
  F5 [may have helped your side]: Estimated total gold at minute 14.9 (interpolated between minute snapshots): you about 5,172, Yone about 4,545.
  F6 [context]: Completed items and boots owned at that moment (consumables left out): you (Dr. Mundo): Plated Steelcaps; Yone: Berserker's Greaves. Items worth about 3,750 gold for you and about 4,025 for Yone.
  F7 [context]: Damage you dealt in their last seconds to the champions you killed: Yone 1,692 (small numbers can mean a champion was already hurt, but health itself is not in the data).
  F8 [may have helped your side]: You took part in this fight and did not die.
  F9 [may have helped your side]: Your team got the only kill of this fight, at minute 14.9.
  F10 [context]: Champions that took part in this fight (a kill, an assist, or damage in a victim's last seconds): your side 1 (Dr. Mundo); the enemy side 1 (Yone). So this looks like a 1 versus 1 duel.
  F11 [context]: Roles of all players in the match (the position the match data gives each player): your side: Dr. Mundo (top laner), Qiyana (jungler), Zaahen (mid laner), Katarina (ADC, bottom lane), Karma (support); the enemy side: Yone (top laner), Viego (jungler), Malzahar (mid laner), Miss Fortune (ADC, bottom lane), Shaco (support). Yone plays your own role, so Yone is your direct lane opponent.
  F12 [context]: Help on the kills you got: Yone at minute 14.9: no teammate assisted (a solo kill).
  F13 [context]: Summoner spells (the counts cover the whole match, not this fight; when each spell was cast, and whether it was ready in this fight, is not in the data): you (Dr. Mundo): Flash (cast 3 times in the whole match) and Teleport (cast 3 times in the whole match); Yone: Ignite (cast 3 times in the whole match) and Flash (cast 3 times in the whole match).
  F14 [may have helped your side]: Before the only kill, the champions that took part were, on average, level 12.0 and about 5,172 gold on your side (1 champion) and level 10.0 and about 4,545 gold on the enemy side (1) (interpolated). Judged on levels and gold alone, your side had a slight edge.
  F15 [context]: Damage to enemy champions. Recorded in this fight's kill events (the data keeps only the last seconds before each death, so damage to champions that survived is mostly missing): you (Dr. Mundo) 1,692, Yone (your lane opponent) 3,273. From the minute snapshots, between minute 14 and minute 15 (whole minutes, so this can include damage dealt outside this fight): you 2,059, Yone 3,276.
  F16 [context]: Champions that did not take part in this fight (positions are interpolated between minute snapshots), your side: Qiyana (jungler), last killed 76 seconds before the only kill (a champion stays dead for a while after dying, so this one may still have been dead); Zaahen (mid laner), no death in the 90 seconds before, about 6,800 map units from the fight; Katarina (ADC, bottom lane), no death in the 90 seconds before, about 14,300 map units from the fight; Karma (support), no death in the 90 seconds before, about 3,300 map units from the fight; the enemy side: Viego (jungler), last killed 79 seconds before the only kill (a champion stays dead for a while after dying, so this one may still have been dead); Malzahar (mid laner), last killed 13 seconds before the only kill (a champion stays dead for a while after dying, so this one may still have been dead); Miss Fortune (ADC, bottom lane), no death in the 90 seconds before, about 13,900 map units from the fight; Shaco (support), last killed 41 seconds before the only kill (a champion stays dead for a while after dying, so this one may still have been dead).
  F17 [context]: Objectives taken close to this fight in time (the data does not say where the fight was relative to them): your team took the tower 18 seconds after the only kill; your team took the Riftherald 50 seconds after the only kill.

HINTS (what the rules think matters most, most important first; you may choose differently): F3, F8, F14
```

### NOTE A

**You won a 1v1 duel against Yone, capitalizing on your level and gold advantage.**

- [F3, F14] You were level 12 with about 5,172 gold, while Yone was level 10 with about 4,545 gold.
- [F5, F14] Your side had a slight edge in gold and level, giving you an advantage in the duel.
- [F15] You dealt 1,692 damage to Yone, while Yone dealt 3,273 damage to you, showing a close fight.

*Verdict:* good fight

*Coach's read:* You may have taken a calculated risk by engaging Yone, but the gold and level advantage made it worth it. This could have pressured the enemy team and forced them to play more defensively.

*Check in the clip:* Who engaged first and on whom? / Was Flash or Ignite ready at the start of the fight?

*Encouragement:* You showed great skill in a one-on-one fight.

### NOTE B

**Your side won this duel, 1 kill to 0, and you killed Yone alone without dying.**

- [F1, F10] Your side got 1 kill against 0 in a 1 versus 1 duel, and you had 1 kill, 0 assists and 0 deaths.
- [F3, F6] Dr. Mundo was level 12 and Yone was level 10, with items worth about 3,750 gold against about 4,025.
- [F14] Before the only kill your side averaged level 12.0 and about 5,172 gold against level 10.0 and about 4,545.
- [F15] In this fight's kill events you dealt 1,692 damage to enemy champions while Yone, your lane opponent, dealt 3,273.

*Verdict:* good fight

*Coach's read:* Winning a duel with a slight lead in level and gold may be a clean result, and taking the tower right after might mean the kill was used to push the lane.

*What you could have done differently:* You could repeat this by taking the duel when your level is ahead of the enemy top laner.

*Check in the clip:* Who engaged first, and on whom? / Was Flash ready when Yone started the fight?

*Encouragement:* You won the duel alone and did not die, great work.

**Better: A / B / TIE**   comment:b


## Fight 4 (jungle)

```
FIGHT: A fight whose only kill came at minute 9.3; you played Graves (jungler). By kills, your side got more kills. It looks like a small fight.

FACTS:
  F1 [context]: Kills in this fight: 1 for your side and 0 for the enemy. Your kills, assists and deaths in it: 1, 0 and 0.
  F2 [context]: Kills in order: minute 9.3: you killed Sylas (assisted by Malphite).
  F3 [context]: At minute 9.3, Graves was level 8 and Sylas was level 8 (exact, from level-up events).
  F4 [context]: Levels of the champions in this fight, your side: Graves 8, Malphite 8; the enemy side: Sylas 8 (exact, from level-up events).
  F5 [context]: Estimated total gold at minute 9.3 (interpolated between minute snapshots): you about 3,809, Sylas about 3,523.
  F6 [context]: Completed items and boots owned at that moment (consumables left out): you (Graves): none; Sylas: Boots. Items worth about 2,500 gold for you and about 2,600 for Sylas.
  F7 [context]: Damage you dealt in their last seconds to the champions you killed: Sylas 688 (small numbers can mean a champion was already hurt, but health itself is not in the data).
  F8 [context]: When the only kill happened, your side had 2 and the enemy side had 1 champions within 2,500 map units of where the fight took place (positions are interpolated between minute snapshots, so this is approximate).
  F9 [may have helped your side]: You took part in this fight and did not die.
  F10 [may have helped your side]: Your team got the only kill of this fight, at minute 9.3.
  F11 [context]: Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that dealt no damage are not in the data): your ultimate dealt 160 damage to Sylas before the kill at minute 9.3; the ultimate of Malphite dealt 160 damage to Sylas before the kill at minute 9.3; the ultimate of Sylas dealt 151 damage to Malphite in the last seconds before Sylas was killed at minute 9.3.
  F12 [context]: Champions that took part in this fight (a kill, an assist, or damage in a victim's last seconds): your side 2 (Malphite, Graves); the enemy side 1 (Sylas). So this looks like a small fight, 2 against 1.
  F13 [context]: Roles of all players in the match (the position the match data gives each player): your side: Malphite (top laner), Graves (jungler), Akshan (mid laner), Jhin (ADC, bottom lane), Thresh (support); the enemy side: Sylas (top laner), Qiyana (jungler), Ahri (mid laner), Caitlyn (ADC, bottom lane), Braum (support). Qiyana plays your own role, so Qiyana is your direct lane opponent.
  F14 [context]: Help on the kills you got: Sylas at minute 9.3: assisted by Malphite.
  F15 [context]: Summoner spells (the counts cover the whole match, not this fight; when each spell was cast, and whether it was ready in this fight, is not in the data): you (Graves): Flash (cast 4 times in the whole match) and Smite (cast 11 times in the whole match); Sylas: Flash (cast 3 times in the whole match) and Ignite (cast 6 times in the whole match).
  F16 [context]: Before the only kill, the champions that took part were, on average, level 8.0 and about 3,378 gold on your side (2 champions) and level 8.0 and about 3,523 gold on the enemy side (1) (interpolated). Judged on levels and gold alone, the two sides were about even.
  F17 [context]: Damage to enemy champions. Recorded in this fight's kill events (the data keeps only the last seconds before each death, so damage to champions that survived is mostly missing): you (Graves) 688, Qiyana (your lane opponent, who took no part in this fight) 0. From the minute snapshots, between minute 9 and minute 10 (whole minutes, so this can include damage dealt outside this fight): you 772, Qiyana 524.
  F18 [context]: Champions that did not take part in this fight (positions are interpolated between minute snapshots), your side: Akshan (mid laner), no death in the 90 seconds before, about 9,400 map units from the fight; Jhin (ADC, bottom lane), last killed 40 seconds before the only kill (a champion stays dead for a while after dying, so this one may still have been dead); Thresh (support), no death in the 90 seconds before, about 9,200 map units from the fight; the enemy side: Qiyana (jungler), no death in the 90 seconds before, about 11,500 map units from the fight; Ahri (mid laner), no death in the 90 seconds before, about 9,200 map units from the fight; Caitlyn (ADC, bottom lane), no death in the 90 seconds before, about 14,700 map units from the fight; Braum (support), no death in the 90 seconds before, about 12,500 map units from the fight.
  F19 [context]: Objectives taken close to this fight in time (the data does not say where the fight was relative to them): your team took the Horde 36 seconds before the only kill; your team took the Horde 42 seconds before the only kill; your team took the Horde 50 seconds before the only kill.

HINTS (what the rules think matters most, most important first; you may choose differently): F9, F10
```

### NOTE A

**Your side won the fight, securing the only kill with your contribution.**

- [F10, F9] Your team got the only kill of this fight, at minute 9.3, and you took part in it without dying.
- [F16] Both sides were about even in levels and gold before the fight, making the outcome more impactful.
- [F12] This was a small fight, with your side having 2 champions and the enemy having 1.

*Verdict:* good fight

*Coach's read:* You could have taken this fight as a good opportunity to gain an advantage, especially with the enemy having fewer champions. It may have helped your team push for objectives or control the map.

*Check in the clip:* Who engaged first and on whom? / Were any summoner spells ready at the start of the fight?

*Encouragement:* Great job securing the kill and contributing to your team's win!

### NOTE B

**Your side won this small fight, 1 kill to 0, and you killed Sylas without dying.**

- [F2, F12] You killed Sylas with an assist from Malphite in a small fight of 2 against 1.
- [F3, F4] Graves and Malphite were level 8 against level 8 for Sylas.
- [F11] Your ultimate dealt 160 damage to Sylas, and the ultimate of Malphite dealt 160 damage to Sylas before the kill.
- [F17] In this fight's kill events you dealt 688 damage to enemy champions, while Qiyana, your lane opponent, dealt 0 and took no part.

*Verdict:* good fight

*Coach's read:* Killing Sylas with Malphite may be a clean pick, and since Qiyana was far away, the enemy jungler may have been too far to help.

*What you could have done differently:* You could repeat this by taking the enemy top laner when the enemy jungler is far away.

*Check in the clip:* Who engaged first, and on whom? / Where was Qiyana when you killed Sylas?

*Encouragement:* You killed Sylas and did not die, great work.

**Better: A / B / TIE**   comment:a


## Fight 5 (middle)

```
FIGHT: A fight whose first kill came at minute 0.8; you played Ziggs (mid laner). By kills, the kill count was even. It looks like a small fight.

FACTS:
  F1 [context]: Kills in this fight: 1 for your side and 1 for the enemy. Your kills, assists and deaths in it: 0, 1 and 1.
  F2 [context]: Kills in order: minute 0.8: Bel'Veth killed Ziggs (you) (assisted by Malzahar); minute 0.9: Graves killed Bel'Veth (assisted by you).
  F3 [context]: At minute 0.8, Ziggs was level 1 and Bel'Veth was level 1 (exact, from level-up events).
  F4 [context]: Levels of the champions in this fight, your side: Ziggs 1, Graves 1; the enemy side: Bel'Veth 1, Malzahar 1 (exact, from level-up events).
  F5 [context]: Estimated total gold at minute 0.8 (interpolated between minute snapshots): you about 561, Bel'Veth about 842.
  F6 [context]: Estimated gold of the champions in this fight (interpolated): your side's 2 champions averaged about 694, the enemy side's 2 about 712.
  F7 [context]: Completed items and boots owned at that moment (consumables left out): you (Ziggs): none; Bel'Veth: none. Items worth about 400 gold for you and about 450 for Bel'Veth.
  F8 [context]: In the last seconds before your death at minute 0.8, Bel'Veth dealt 596 damage to you and you dealt 322 to Bel'Veth.
  F9 [may have worked against your side]: The enemy team got the first kill of this fight, at minute 0.8.
  F10 [context]: Champions that took part in this fight (a kill, an assist, or damage in a victim's last seconds): your side 2 (Graves, Ziggs); the enemy side 2 (Bel'Veth, Malzahar). So this looks like a small fight, 2 against 2.
  F11 [context]: Roles of all players in the match (the position the match data gives each player): your side: Sylas (top laner), Graves (jungler), Ziggs (mid laner), Swain (ADC, bottom lane), Rakan (support); the enemy side: Garen (top laner), Bel'Veth (jungler), Malzahar (mid laner), Xayah (ADC, bottom lane), Thresh (support). Malzahar plays your own role, so Malzahar is your direct lane opponent.
  F12 [context]: You died at minute 0.8 in the jungle near the river (the position of a kill is exact in the data; where wards, allies and enemies were is not part of this fact).
  F13 [context]: Summoner spells (the counts cover the whole match, not this fight; when each spell was cast, and whether it was ready in this fight, is not in the data): you (Ziggs): Teleport (cast 5 times in the whole match) and Flash (cast 4 times in the whole match); Bel'Veth: Smite (cast 23 times in the whole match) and Flash (cast 5 times in the whole match).
  F14 [context]: Before the first kill, the champions that took part were, on average, level 1.0 and about 694 gold on your side (2 champions) and level 1.0 and about 712 gold on the enemy side (2) (interpolated). Judged on levels and gold alone, the two sides were about even.
  F15 [context]: Damage to enemy champions. Recorded in this fight's kill events (the data keeps only the last seconds before each death, so damage to champions that survived is mostly missing): you (Ziggs) 322, Malzahar (your lane opponent) 185. From the minute snapshots, between minute 0 and minute 1 (whole minutes, so this can include damage dealt outside this fight): you 326, Malzahar 231.
  F16 [context]: Champions that did not take part in this fight (positions are interpolated between minute snapshots), your side: Sylas (top laner), no death in the 90 seconds before, about 3,300 map units from the fight; Swain (ADC, bottom lane), no death in the 90 seconds before, about 8,900 map units from the fight; Rakan (support), no death in the 90 seconds before, about 8,300 map units from the fight; the enemy side: Garen (top laner), no death in the 90 seconds before, about 5,500 map units from the fight; Xayah (ADC, bottom lane), no death in the 90 seconds before, about 9,600 map units from the fight; Thresh (support), no death in the 90 seconds before, about 9,800 map units from the fight.

HINTS (what the rules think matters most, most important first; you may choose differently): F9
```

### NOTE A

**Your side took the fight but lost the trade; you died in a 2v2 with even levels and gold.**

- [F9, F14] The enemy got the first kill, and both sides were about even in levels and gold before the fight.
- [F1, F2] You had 0 kills, 1 assist, and 1 death in the fight, with the enemy also having 1 kill and 1 death.
- [F5, F6] You had about 561 gold, and your side's champions averaged 694 gold, while Bel'Veth had about 842 gold and the enemy side averaged 712 gold.

*Verdict:* even trade

*Coach's read:* You may have taken a neutral trade, but the enemy's first kill could have shifted momentum. Your side might have gained a small advantage, but the fight's outcome was close and balanced.

*What you could have done differently:* You might have stayed near Graves to help with the fight, as he was the one who secured the second kill. You could have used Flash to escape or engage if needed, especially since you had it available.

*Check in the clip:* Who engaged first and on whom?  / Was Flash ready when you died? 

### NOTE B

**The kill count was even in this small fight, 1 kill each, and you died first to Bel'Veth.**

- [F1, F10] Each side got 1 kill in a small fight of 2 against 2, and you had 0 kills, 1 assist and 1 death.
- [F2] Bel'Veth killed you with help from Malzahar, then Graves killed Bel'Veth with your assist.
- [F8] Before your death Bel'Veth dealt 596 damage to you and you dealt 322 to Bel'Veth.
- [F14] Before the first kill the sides were about even, at level 1.0 and about 694 gold on your side against level 1.0 and about 712 on the enemy side.

*Verdict:* even trade

*Coach's read:* Trading a mid laner for a jungler may be even, but the damage Bel'Veth dealt before the kill suggests the jungler was ahead of you, and Graves killing Bel'Veth right after may mean the follow-up was good.

*What you could have done differently:* You could have stayed closer to Graves and Swain instead of moving into the river with Malzahar.

*Check in the clip:* Who engaged first, and on whom? / Was Flash ready when Bel'Veth reached you?

*Encouragement:* You helped kill Bel'Veth after the first exchange.

**Better: A / B / TIE**   comment:a


## Fight 6 (middle)

```
FIGHT: A fight whose first kill came at minute 17.7; you played Irelia (mid laner). By kills, your side got more kills. It looks like a small fight.

FACTS:
  F1 [context]: Kills in this fight: 2 for your side and 0 for the enemy. Your kills, assists and deaths in it: 2, 0 and 0.
  F2 [context]: Kills in order: minute 17.7: you killed Ahri; minute 17.8: you killed Vi.
  F3 [context]: At minute 17.7, Irelia was level 12 and Ahri was level 12 (exact, from level-up events).
  F4 [context]: Levels of the champions in this fight, your side: Irelia 12; the enemy side: Ahri 12, Vi 9 (exact, from level-up events).
  F5 [may have helped your side]: Estimated total gold at minute 17.7 (interpolated between minute snapshots): you about 10,631, Ahri about 6,561.
  F6 [may have helped your side]: Completed items and boots owned at that moment (consumables left out): you (Irelia): Blade of The Ruined King, Gluttonous Greaves, Kraken Slayer; Ahri: Boots, Malignance. Items worth about 9,200 gold for you and about 4,850 for Ahri.
  F7 [context]: Damage you dealt in their last seconds to the champions you killed: Ahri 2,054, Vi 1,688 (small numbers can mean a champion was already hurt, but health itself is not in the data).
  F8 [may have helped your side]: You killed 2 champions within 0.7 seconds of each other (a double kill).
  F9 [context]: When the first kill happened, your side had 1 and the enemy side had 2 champions within 2,500 map units of where the fight took place (positions are interpolated between minute snapshots, so this is approximate).
  F10 [may have helped your side]: Your side got more kills while outnumbered near the fight.
  F11 [may have helped your side]: You took part in this fight and did not die.
  F12 [may have helped your side]: Your team got the first kill of this fight, at minute 17.7.
  F13 [may have helped your side]: In the 180 seconds before the first kill, wards placed: 7 by your team and 4 by the enemy team (counts only; where the wards were placed is not in the data).
  F14 [context]: Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that dealt no damage are not in the data): your ultimate dealt 151 damage to Ahri before the kill at minute 17.7.
  F15 [context]: Champions that took part in this fight (a kill, an assist, or damage in a victim's last seconds): your side 1 (Irelia); the enemy side 2 (Ahri, Vi). So this looks like a small fight, 1 against 2.
  F16 [context]: Roles of all players in the match (the position the match data gives each player): your side: Mordekaiser (top laner), Hecarim (jungler), Irelia (mid laner), Caitlyn (ADC, bottom lane), Lulu (support); the enemy side: Ahri (top laner), Vi (jungler), Locke (mid laner), Yunara (ADC, bottom lane), Milio (support). Locke plays your own role, so Locke is your direct lane opponent.
  F17 [context]: Help on the kills you got: Ahri at minute 17.7: no teammate assisted (a solo kill); Vi at minute 17.8: no teammate assisted (a solo kill).
  F18 [context]: Summoner spells (the counts cover the whole match, not this fight; when each spell was cast, and whether it was ready in this fight, is not in the data): you (Irelia): Flash (cast 3 times in the whole match) and Ignite (cast 5 times in the whole match); Ahri: Flash (cast 3 times in the whole match) and Ignite (cast 4 times in the whole match).
  F19 [may have helped your side]: Before the first kill, the champions that took part were, on average, level 12.0 and about 10,631 gold on your side (1 champion) and level 10.5 and about 6,320 gold on the enemy side (2) (interpolated). Judged on levels and gold alone, your side had a clear edge.
  F20 [context]: Damage to enemy champions. Recorded in this fight's kill events (the data keeps only the last seconds before each death, so damage to champions that survived is mostly missing): you (Irelia) 3,742, Locke (your lane opponent, who took no part in this fight) 0. From the minute snapshots, between minute 17 and minute 18 (whole minutes, so this can include damage dealt outside this fight): you 3,747, Locke 102.
  F21 [context]: Champions that did not take part in this fight (positions are interpolated between minute snapshots), your side: Mordekaiser (top laner), no death in the 90 seconds before, about 11,800 map units from the fight; Hecarim (jungler), no death in the 90 seconds before, about 6,000 map units from the fight; Caitlyn (ADC, bottom lane), last killed 80 seconds before the first kill (a champion stays dead for a while after dying, so this one may still have been dead); Lulu (support), no death in the 90 seconds before, about 9,600 map units from the fight; the enemy side: Locke (mid laner), no death in the 90 seconds before, about 5,600 map units from the fight; Yunara (ADC, bottom lane), last killed 10 seconds before the first kill (a champion stays dead for a while after dying, so this one may still have been dead); Milio (support), no death in the 90 seconds before, about 10,800 map units from the fight.
  F22 [context]: Objectives taken close to this fight in time (the data does not say where the fight was relative to them): your team took the tower 11 seconds after the first kill; your team took the Hextech Dragon 13 seconds before the first kill; the enemy team took the tower 15 seconds after the first kill.

HINTS (what the rules think matters most, most important first; you may choose differently): F8, F10, F5
```

### NOTE A

**Your side won this small fight, 2 kills to 0, and you got a double kill without dying.**

- [F1, F15] Your side got 2 kills against 0 in a small fight of 1 against 2, and you had 2 kills, 0 assists and 0 deaths.
- [F8, F10] You killed 2 champions within 0.7 seconds of each other, a double kill, and your side got more kills while outnumbered near the fight.
- [F19] Before the first kill your side had a clear edge, level 12.0 and about 10,631 gold against level 10.5 and about 6,320.
- [F20, F21] In this fight's kill events you dealt 3,742 damage to enemy champions, while Locke, your lane opponent, took no part and was about 5,600 map units from the fight.

*Verdict:* good fight

*Coach's read:* Killing Ahri and Vi with a clear item lead may have been a strong solo fight, and Locke being close but not joining may mean the enemy side was split.

*What you could have done differently:* You could repeat this by taking the fight on Ahri and Vi when your side has the item lead.

*Check in the clip:* Who engaged first, and on whom? / Where was Locke when you killed Ahri and Vi?

*Encouragement:* Great solo kills on Ahri and Vi, and you stayed alive.

### NOTE B

**You won this fight by securing two kills in a small fight against a 1v2 disadvantage.**

- [F8, F10, F19] You secured a double kill in a small fight where your side was outnumbered but had a clear edge in levels and gold.
- [F5, F19] Your side had a gold and level advantage, with you about 10,631 gold and level 12, while the enemy had about 6,561 gold and level 12.

*Verdict:* good fight

*Coach's read:* You could have taken this fight early, but it was worth it as it gave your side a strong advantage in a key moment. The enemy was outplayed and outmatched in this small fight.

*Check in the clip:* Who engaged first and on whom? / Were there any wards near the fight location?

*Encouragement:* You made a strong impact in this fight.

**Better: A / B / TIE**   comment:b


## Fight 7 (support)

```
FIGHT: A fight whose first kill came at minute 17.4; you played Milio (support). By kills, your side got more kills. It looks like a team fight.

FACTS:
  F1 [context]: Kills in this fight: 3 for your side and 1 for the enemy. Your kills, assists and deaths in it: 0, 3 and 0.
  F2 [context]: Kills in order: minute 17.4: Gwen killed Cho'Gath (your teammate) (assisted by Graves, Karma); minute 17.4: Caitlyn killed Gwen (assisted by Cho'Gath, Sylas, you); minute 17.5: Caitlyn killed Graves (assisted by Sylas, you); minute 17.6: Caitlyn killed Karma (assisted by Sylas, you).
  F3 [may have worked against your side]: At minute 17.4, Milio was level 9 and Gwen was level 14 (exact, from level-up events).
  F4 [context]: Levels of the champions in this fight, your side: Milio 9, Cho'Gath 13, Sylas 12, Caitlyn 9; the enemy side: Gwen 14, Graves 12, Karma 9 (exact, from level-up events).
  F5 [may have worked against your side]: Estimated total gold at minute 17.4 (interpolated between minute snapshots): you about 4,780, Gwen about 8,058.
  F6 [context]: Estimated gold of the champions in this fight (interpolated): your side's 4 champions averaged about 6,823, the enemy side's 3 about 7,226.
  F7 [may have worked against your side]: Completed items and boots owned at that moment (consumables left out): you (Milio): Echoes of Helia, Ionian Boots of Lucidity; Gwen: Dusk and Dawn, Sorcerer's Shoes. Items worth about 3,550 gold for you and about 6,900 for Gwen.
  F8 [context]: When the first kill happened, your side had 1 and the enemy side had 3 champions within 2,500 map units of where the fight took place (positions are interpolated between minute snapshots, so this is approximate).
  F9 [may have helped your side]: Your side got more kills while outnumbered near the fight.
  F10 [may have helped your side]: You took part in this fight and did not die.
  F11 [may have worked against your side]: The enemy team got the first kill of this fight, at minute 17.4.
  F12 [context]: Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that dealt no damage are not in the data): the ultimate of Karma dealt 426 damage to you in the last seconds before Karma was killed at minute 17.6; the ultimate of Graves dealt 372 damage to Sylas in the last seconds before Graves was killed at minute 17.5; the ultimate of Sylas dealt 337 damage to Karma before the kill at minute 17.6; the ultimate of Caitlyn dealt 310 damage to Karma before the kill at minute 17.6; the ultimate of Karma dealt 304 damage to Caitlyn in the last seconds before Karma was killed at minute 17.6.
  F13 [context]: Champions that took part in this fight (a kill, an assist, or damage in a victim's last seconds): your side 4 (Cho'Gath, Sylas, Caitlyn, Milio); the enemy side 3 (Gwen, Graves, Karma). So this looks like a team fight, 4 against 3.
  F14 [context]: Roles of all players in the match (the position the match data gives each player): your side: Cho'Gath (top laner), Sylas (jungler), Zed (mid laner), Caitlyn (ADC, bottom lane), Milio (support); the enemy side: Gwen (top laner), Graves (jungler), Lux (mid laner), Jinx (ADC, bottom lane), Karma (support). Karma plays your own role, so Karma is your direct lane opponent.
  F15 [context]: Summoner spells (the counts cover the whole match, not this fight; when each spell was cast, and whether it was ready in this fight, is not in the data): you (Milio): Flash (cast 4 times in the whole match) and Heal (cast 7 times in the whole match); Gwen: Flash (cast 5 times in the whole match) and Teleport (cast 4 times in the whole match).
  F16 [may have worked against your side]: Before the first kill, the champions that took part were, on average, level 10.0 and about 6,790 gold on your side (4 champions) and level 11.7 and about 7,207 gold on the enemy side (3) (interpolated). Judged on levels and gold alone, the enemy side had a slight edge.
  F17 [context]: Damage to enemy champions. Recorded in this fight's kill events (the data keeps only the last seconds before each death, so damage to champions that survived is mostly missing): you (Milio) 390, Karma (your lane opponent) 1,623. From the minute snapshots, between minute 17 and minute 18 (whole minutes, so this can include damage dealt outside this fight): you 273, Karma 1,632.
  F18 [context]: Champions that did not take part in this fight (positions are interpolated between minute snapshots), your side: Zed (mid laner), last killed 17 seconds before the first kill (a champion stays dead for a while after dying, so this one may still have been dead); the enemy side: Lux (mid laner), last killed 16 seconds before the first kill (a champion stays dead for a while after dying, so this one may still have been dead); Jinx (ADC, bottom lane), no death in the 90 seconds before, about 7,100 map units from the fight.
  F19 [context]: Objectives taken close to this fight in time (the data does not say where the fight was relative to them): your team took the tower 32 seconds after the first kill; your team took the tower 69 seconds after the first kill; your team took the Riftherald 70 seconds after the first kill.

HINTS (what the rules think matters most, most important first; you may choose differently): F3, F9, F10
```

### NOTE A

**Your side won the fight, with you contributing assists and surviving.**

- [F1, F2, F9] Your side got more kills while outnumbered, with you assisting in multiple kills.
- [F10] You took part in the fight and did not die, helping your team secure the victory.

*Verdict:* good fight

*Coach's read:* You could have taken this fight as it provided a key advantage, but it may have risked your position. The enemy had a slight edge in levels and gold, but your team's outnumbered advantage and your survival made it worth engaging.

*Check in the clip:* Who engaged first and on whom? / Were you positioned near allies during the fight?

*Encouragement:* Great job surviving and contributing to the team's victory!

### NOTE B

**Your side won this team fight, 3 kills to 1, and you helped with 3 assists without dying.**

- [F1, F13] Your side got 3 kills against 1 in a team fight of 4 against 3, and you had 0 kills, 3 assists and 0 deaths.
- [F8, F9] When the first kill happened, your side had 1 champion within 2,500 map units and the enemy side had 3, and your side still got more kills.
- [F17] In this fight's kill events you dealt 390 damage to enemy champions against 1,623 for Karma, your lane opponent.
- [F19] Your team took the tower 32 seconds and 69 seconds after the first kill, and the Riftherald 70 seconds after it.

*Verdict:* good fight

*Coach's read:* Winning a fight while outnumbered near the start may be a sign of good positioning, and the towers and Riftherald that followed suggest the fight was used to push the map.

*What you could have done differently:* You could repeat this by joining the fight when your side has the numbers, as you did here.

*Check in the clip:* Who engaged first, and on whom? / Where was Zed when the fight started?

*Encouragement:* You helped win the fight without dying, great work.

**Better: A / B / TIE**   comment:a


## Fight 8 (middle)

```
FIGHT: A fight whose only kill came at minute 33.0; you played Teemo (mid laner). By kills, your side got more kills. It looks like a small fight.

FACTS:
  F1 [context]: Kills in this fight: 1 for your side and 0 for the enemy. Your kills, assists and deaths in it: 1, 0 and 0.
  F2 [context]: Kills in order: minute 33.0: you killed Soraka (assisted by Veigar).
  F3 [may have helped your side]: At minute 33.0, Teemo was level 18 and Soraka was level 15 (exact, from level-up events).
  F4 [context]: Levels of the champions in this fight, your side: Teemo 18, Cho'Gath 18, Veigar 17; the enemy side: Yasuo 16, Caitlyn 14, Soraka 15 (exact, from level-up events).
  F5 [may have helped your side]: Estimated total gold at minute 33.0 (interpolated between minute snapshots): you about 14,016, Soraka about 8,439.
  F6 [may have helped your side]: Estimated gold of the champions in this fight (interpolated): your side's 3 champions averaged about 13,624, the enemy side's 3 about 10,296.
  F7 [may have helped your side]: Completed items and boots owned at that moment (consumables left out): you (Teemo): Statikk Shiv, Sorcerer's Shoes, Liandry's Torment, Malignance, Shadowflame; Soraka: Ionian Boots of Lucidity, Redemption, Ardent Censer. Items worth about 13,000 gold for you and about 7,250 for Soraka.
  F8 [context]: Damage you dealt in their last seconds to the champions you killed: Soraka 1,184 (small numbers can mean a champion was already hurt, but health itself is not in the data).
  F9 [may have helped your side]: You took part in this fight and did not die.
  F10 [may have helped your side]: Your team got the only kill of this fight, at minute 33.0.
  F11 [may have worked against your side]: In the 180 seconds before the kill, wards placed: 7 by your team and 10 by the enemy team (counts only; where the wards were placed is not in the data).
  F12 [context]: Champions that took part in this fight (a kill, an assist, or damage in a victim's last seconds): your side 2 (Teemo, Veigar); the enemy side 1 (Soraka). So this looks like a small fight, 2 against 1.
  F13 [context]: Roles of all players in the match (the position the match data gives each player): your side: Cho'Gath (top laner), Viego (jungler), Teemo (mid laner), Veigar (ADC, bottom lane), Rengar (support); the enemy side: Mordekaiser (top laner), Shyvana (jungler), Yasuo (mid laner), Caitlyn (ADC, bottom lane), Soraka (support). Yasuo plays your own role, so Yasuo is your direct lane opponent.
  F14 [context]: Help on the kills you got: Soraka at minute 33.0: assisted by Veigar.
  F15 [context]: Summoner spells (the counts cover the whole match, not this fight; when each spell was cast, and whether it was ready in this fight, is not in the data): you (Teemo): Ignite (cast 6 times in the whole match) and Flash (cast 5 times in the whole match); Soraka: Flash (cast 2 times in the whole match) and Ignite (cast 0 times in the whole match).
  F16 [may have helped your side]: Before the only kill, the champions that took part were, on average, level 17.5 and about 15,395 gold on your side (2 champions) and level 15.0 and about 8,439 gold on the enemy side (1) (interpolated). Judged on levels and gold alone, your side had a clear edge.
  F17 [context]: Damage to enemy champions. Recorded in this fight's kill events (the data keeps only the last seconds before each death, so damage to champions that survived is mostly missing): you (Teemo) 1,184, Yasuo (your lane opponent, who took no part in this fight) 0. From the minute snapshots, between minute 33 and minute 34 (whole minutes, so this can include damage dealt outside this fight): you 2,711, Yasuo 394.
  F18 [context]: Champions that did not take part in this fight (positions are interpolated between minute snapshots), your side: Cho'Gath (top laner), no death in the 90 seconds before, about 1,300 map units from the fight; Viego (jungler), no death in the 90 seconds before, about 4,500 map units from the fight; Rengar (support), last killed 52 seconds before the only kill (a champion stays dead for a while after dying, so this one may still have been dead); the enemy side: Mordekaiser (top laner), no death in the 90 seconds before, about 8,000 map units from the fight; Shyvana (jungler), no death in the 90 seconds before, about 2,600 map units from the fight; Yasuo (mid laner), no death in the 90 seconds before, about 500 map units from the fight; Caitlyn (ADC, bottom lane), last killed 71 seconds before the only kill (a champion stays dead for a while after dying, so this one may still have been dead).
  F19 [context]: Objectives taken close to this fight in time (the data does not say where the fight was relative to them): your team took the tower 31 seconds after the only kill; your team took the inhibitor 36 seconds after the only kill; your team took the tower 44 seconds after the only kill.

HINTS (what the rules think matters most, most important first; you may choose differently): F3, F5, F9
```

### NOTE A

**Your side won this small fight, 1 kill to 0, and you killed Soraka without dying.**

- [F1, F12] Your side got 1 kill against 0 in a small fight of 2 against 1, and you had 1 kill, 0 assists and 0 deaths.
- [F3, F5, F7] Teemo was level 18 and Soraka was level 15, with about 14,016 gold against about 8,439, and items worth about 13,000 gold for you against about 7,250.
- [F16] Before the only kill the champions that took part averaged level 17.5 and about 15,395 gold on your side against level 15.0 and about 8,439 on the enemy side, a clear edge.
- [F17, F18] In this fight's kill events you dealt 1,184 damage to enemy champions, Yasuo, your lane opponent, took no part and was about 500 map units from the fight, while Shyvana and Mordekaiser were about 2,600 and 8,000 map units from it.

*Verdict:* good fight

*Coach's read:* Killing Soraka with a clear lead in level and gold may be a good result for a mid laner who stayed alive, and the inhibitor and towers your team took right after suggest the kill was used well.

*What you could have done differently:* You could repeat this by moving toward the enemy support when your side has the lead.

*Check in the clip:* Who engaged first, and on whom? / Where was Shyvana when Soraka was caught?

*Encouragement:* You killed Soraka and stayed alive, great work.

### NOTE B

**Your side won the fight, and you played a key role in securing the kill.**

- [F3, F5, F16] Teemo was level 18, with about 14,016 gold, while Soraka was level 15 with about 8,439 gold. Your side had a clear edge in levels and gold.
- [F9, F10] You took part in the fight and did not die, while your team secured the only kill of the fight.

*Verdict:* good fight

*Coach's read:* You may have taken a calculated risk by engaging in this fight, but the outcome was worth it. Your side gained a key advantage that could help in the late game.

*Check in the clip:* Who engaged first and on whom? / Were any summoner spells ready during the fight?

*Encouragement:* Great job securing the kill and contributing to your team's success!

**Better: A / B / TIE**   comment:a


## Fight 9 (support)

```
FIGHT: A fight whose first kill came at minute 10.9; you played Leona (support). By kills, the enemy got more kills. It looks like a team fight.

FACTS:
  F1 [context]: Kills in this fight: 2 for your side and 4 for the enemy. Your kills, assists and deaths in it: 0, 1 and 1.
  F2 [context]: Kills in order: minute 10.9: Malphite killed Locke (assisted by Katarina); minute 11.4: Poppy killed Katarina (your teammate) (assisted by Morgana); minute 11.6: Malphite killed Poppy (assisted by Tryndamere, you); minute 11.7: Locke killed Kai'Sa (your teammate) (assisted by Jhin); minute 11.8: Locke killed Leona (you) (assisted by Jhin, Morgana); minute 11.9: Locke killed Malphite (your teammate) (assisted by Darius, Jhin, Morgana).
  F3 [may have worked against your side]: Your death at minute 11.8 came 6 seconds after Kai'Sa (your teammate) was killed.
  F4 [may have worked against your side]: At minute 11.8, Leona was level 7 and Locke was level 9 (exact, from level-up events).
  F5 [context]: Levels of the champions in this fight, your side: Leona 7, Tryndamere 8, Malphite 9, Katarina 9, Kai'Sa 8; the enemy side: Darius 9, Poppy 9, Locke 9, Jhin 8, Morgana 7 (exact, from level-up events).
  F6 [may have worked against your side]: Estimated total gold at minute 11.8 (interpolated between minute snapshots): you about 3,478, Locke about 5,468.
  F7 [may have worked against your side]: Estimated gold of the champions in this fight (interpolated): your side's 5 champions averaged about 4,267, the enemy side's 5 about 4,828.
  F8 [may have worked against your side]: Completed items and boots owned at that moment (consumables left out): you (Leona): Plated Steelcaps; Locke: Lich Bane, Boots. Items worth about 2,400 gold for you and about 4,350 for Locke.
  F9 [may have worked against your side]: In the last seconds before your death at minute 11.8, Locke dealt 630 damage to you and you dealt 102 to Locke.
  F10 [context]: When the first kill happened, your side had 2 and the enemy side had 1 champions within 2,500 map units of where the fight took place (positions are interpolated between minute snapshots, so this is approximate).
  F11 [may have helped your side]: Your team got the first kill of this fight, at minute 10.9.
  F12 [may have helped your side]: In the 180 seconds before the first kill, wards placed: 8 by your team and 5 by the enemy team (counts only; where the wards were placed is not in the data).
  F13 [context]: Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that dealt no damage are not in the data): the ultimate of Locke dealt 271 damage to you before the kill at minute 11.8; the ultimate of Morgana dealt 217 damage to you before the kill at minute 11.8; the ultimate of Malphite dealt 179 damage to Locke before the kill at minute 10.9; the ultimate of Morgana dealt 179 damage to Katarina (your teammate) before the kill at minute 11.4; the ultimate of Katarina dealt 132 damage to Locke before the kill at minute 10.9.
  F14 [context]: Champions that took part in this fight (a kill, an assist, or damage in a victim's last seconds): your side 5 (Tryndamere, Malphite, Katarina, Kai'Sa, Leona); the enemy side 5 (Darius, Poppy, Locke, Jhin, Morgana). So this looks like a team fight, 5 against 5.
  F15 [context]: Roles of all players in the match (the position the match data gives each player): your side: Tryndamere (top laner), Malphite (jungler), Katarina (mid laner), Kai'Sa (ADC, bottom lane), Leona (support); the enemy side: Darius (top laner), Poppy (jungler), Locke (mid laner), Jhin (ADC, bottom lane), Morgana (support). Morgana plays your own role, so Morgana is your direct lane opponent.
  F16 [context]: You died at minute 11.8 in the river (the position of a kill is exact in the data; where wards, allies and enemies were is not part of this fact).
  F17 [context]: Summoner spells (the counts cover the whole match, not this fight; when each spell was cast, and whether it was ready in this fight, is not in the data): you (Leona): Ignite (cast 8 times in the whole match) and Flash (cast 5 times in the whole match); Locke: Ignite (cast 7 times in the whole match) and Flash (cast 4 times in the whole match).
  F18 [context]: Before the first kill, the champions that took part were, on average, level 7.4 and about 3,885 gold on your side (5 champions) and level 8.0 and about 4,251 gold on the enemy side (5) (interpolated). Judged on levels and gold alone, the two sides were about even.
  F19 [context]: Damage to enemy champions. Recorded in this fight's kill events (the data keeps only the last seconds before each death, so damage to champions that survived is mostly missing): you (Leona) 523, Morgana (your lane opponent) 1,569. From the minute snapshots, between minute 10 and minute 12 (whole minutes, so this can include damage dealt outside this fight): you 819, Morgana 1,609.

HINTS (what the rules think matters most, most important first; you may choose differently): F4, F9, F3
```

### NOTE A

**You lost the fight, but your side was not out of position. The enemy had better positioning and damage output.**

- [F4, F9] Leona was level 7 and Locke was level 9 at the time of your death. Locke dealt 630 damage to you in the last seconds, while you dealt only 102 to Locke.
- [F3] Your death came 6 seconds after Kai'Sa (your teammate) was killed, suggesting your team was already losing ground.
- [F7] Your side's 5 champions averaged about 4,267 gold, while the enemy's 5 averaged about 4,828 gold.

*Verdict:* even trade

*Coach's read:* The fight may have been worth taking, but your side was outmatched in both gold and level. The enemy's positioning and damage output likely played a key role in the outcome.

*What you could have done differently:* You could have stayed closer to your team to avoid being isolated. You could have focused on protecting your ADC, Kai'Sa, to prevent early losses.

*Check in the clip:* Who engaged first and on whom? / Were any summoner spells ready when the fight started?

### NOTE B

**Your side lost this team fight, 2 kills to 4, and you died in the river after Kai'Sa fell.**

- [F1, F14] Your side got 2 kills against 4 in a team fight of 5 against 5, and you had 0 kills, 1 assist and 1 death.
- [F3, F16] You died 6 seconds after Kai'Sa was killed, in the river.
- [F4, F8] Leona was level 7 and Locke was level 9, and Locke had about 4,350 gold against about 2,400 for you.
- [F9] Locke dealt 630 damage to you and you dealt 102 to Locke in the last seconds before your death.

*Verdict:* should have skipped

*Coach's read:* Staying in the river after Kai'Sa fell may have left you exposed to Locke and Morgana, and a support with fewer items than the enemy mid laner may have needed to retreat.

*What you could have done differently:* You could have stayed with Tryndamere and Malphite after Kai'Sa fell and avoided the river until the enemy mid laner was caught.

*Check in the clip:* Who engaged first, and on whom? / Was Flash ready when Locke reached you?

*Encouragement:* You helped kill Katarina and Malphite.

**Better: A / B / TIE**   comment:b


## Fight 10 (top)

```
FIGHT: A fight whose only kill came at minute 25.9; you played Yone (top laner). By kills, your side got more kills. It looks like a team fight.

FACTS:
  F1 [context]: Kills in this fight: 1 for your side and 0 for the enemy. Your kills, assists and deaths in it: 1, 0 and 0.
  F2 [context]: Kills in order: minute 25.9: you killed Azir (assisted by Malzahar, Janna).
  F3 [may have worked against your side]: At minute 25.9, Yone was level 15 and Azir was level 16 (exact, from level-up events).
  F4 [context]: Levels of the champions in this fight, your side: Yone 15, Malzahar 15, Janna 13; the enemy side: Azir 16 (exact, from level-up events).
  F5 [may have worked against your side]: Estimated total gold at minute 25.9 (interpolated between minute snapshots): you about 8,037, Azir about 12,803.
  F6 [may have worked against your side]: Completed items and boots owned at that moment (consumables left out): you (Yone): Berserker's Greaves, Blade of The Ruined King; Azir: Nashor's Tooth, Liandry's Torment, Zhonya's Hourglass. Items worth about 6,500 gold for you and about 10,350 for Azir.
  F7 [context]: Damage you dealt in their last seconds to the champions you killed: Azir 1,011 (small numbers can mean a champion was already hurt, but health itself is not in the data).
  F8 [context]: When the only kill happened, your side had 3 and the enemy side had 1 champions within 2,500 map units of where the fight took place (positions are interpolated between minute snapshots, so this is approximate).
  F9 [may have helped your side]: You took part in this fight and did not die.
  F10 [may have helped your side]: Your team got the only kill of this fight, at minute 25.9.
  F11 [context]: Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that dealt no damage are not in the data): the ultimate of Azir dealt 838 damage to Janna in the last seconds before Azir was killed at minute 25.9; the ultimate of Azir dealt 783 damage to Vi in the last seconds before Azir was killed at minute 25.9; the ultimate of Malzahar dealt 702 damage to Azir before the kill at minute 25.9; your ultimate dealt 264 damage to Azir before the kill at minute 25.9.
  F12 [context]: Champions that took part in this fight (a kill, an assist, or damage in a victim's last seconds): your side 4 (Yone, Vi, Malzahar, Janna); the enemy side 1 (Azir). So this looks like a team fight, 4 against 1.
  F13 [context]: Roles of all players in the match (the position the match data gives each player): your side: Yone (top laner), Vi (jungler), Malzahar (mid laner), Smolder (ADC, bottom lane), Janna (support); the enemy side: Kled (top laner), Sylas (jungler), Azir (mid laner), Miss Fortune (ADC, bottom lane), Leona (support). Kled plays your own role, so Kled is your direct lane opponent.
  F14 [context]: Help on the kills you got: Azir at minute 25.9: assisted by Malzahar, Janna.
  F15 [context]: Summoner spells (the counts cover the whole match, not this fight; when each spell was cast, and whether it was ready in this fight, is not in the data): you (Yone): Flash (cast 5 times in the whole match) and Teleport (cast 4 times in the whole match); Azir: Ignite (cast 4 times in the whole match) and Flash (cast 5 times in the whole match).
  F16 [may have worked against your side]: Before the only kill, the champions that took part were, on average, level 14.0 and about 9,333 gold on your side (4 champions) and level 16.0 and about 12,803 gold on the enemy side (1) (interpolated). Judged on levels and gold alone, the enemy side had a clear edge.
  F17 [context]: Damage to enemy champions. Recorded in this fight's kill events (the data keeps only the last seconds before each death, so damage to champions that survived is mostly missing): you (Yone) 1,011, Kled (your lane opponent, who took no part in this fight) 0. From the minute snapshots, between minute 25 and minute 26 (whole minutes, so this can include damage dealt outside this fight): you 1,013, Kled 0.
  F18 [context]: Champions that did not take part in this fight (positions are interpolated between minute snapshots), your side: Smolder (ADC, bottom lane), no death in the 90 seconds before, about 4,200 map units from the fight; the enemy side: Kled (top laner), no death in the 90 seconds before, about 4,400 map units from the fight; Sylas (jungler), no death in the 90 seconds before, about 10,500 map units from the fight; Miss Fortune (ADC, bottom lane), no death in the 90 seconds before, about 4,300 map units from the fight; Leona (support), no death in the 90 seconds before, about 4,400 map units from the fight.
  F19 [context]: Objectives taken close to this fight in time (the data does not say where the fight was relative to them): the enemy team took the tower 14 seconds after the only kill; the enemy team took the Baron Nashor 64 seconds before the only kill.

HINTS (what the rules think matters most, most important first; you may choose differently): F5, F3, F9
```

### NOTE A

**Your side won this team fight, 1 kill to 0, and you killed Azir without dying.**

- [F1, F12] Your side got 1 kill against 0 in a team fight of 4 against 1, and you had 1 kill, 0 assists and 0 deaths.
- [F8] When the only kill happened, your side had 3 and the enemy side had 1 champions within 2,500 map units.
- [F16] Before the only kill the enemy side had a clear edge, at level 16.0 and about 12,803 gold against level 14.0 and about 9,333 on your side.
- [F17] In this fight's kill events you dealt 1,011 damage to enemy champions, while Kled, your lane opponent, dealt 0 and took no part.

*Verdict:* good fight

*Coach's read:* Winning against a lone Azir with Malzahar and Janna may be a good result for a team that otherwise had a clear edge, and the enemy taking the tower right after may show the kill was used to push.

*What you could have done differently:* You could repeat this by joining a team fight when the enemy side is split.

*Check in the clip:* Who engaged first, and on whom? / Where was Sylas when Azir was killed?

*Encouragement:* You killed Azir and stayed alive, great work.

### NOTE B

**Your side won the fight, but the enemy had a clear edge in levels and gold.**

- [F3, F5, F16] Your side had Yone level 15 and Azir level 16, with your team about 8,037 gold and the enemy about 12,803 gold.
- [F12, F8] Your side had 4 champions in the fight, while the enemy had 1, and your side was outnumbered.

*Verdict:* good fight

*Coach's read:* You may have taken a risky fight, but the kill could have shifted momentum. However, the enemy had a clear advantage in levels and gold, so the trade may not have been worth the risk.

*Check in the clip:* Who engaged first and on whom? / Was Flash or Ignite ready at the start of the fight?

*Encouragement:* You played well in a tough fight and helped secure a key kill.

**Better: A / B / TIE**   comment:a


## Fight 11 (middle)

```
FIGHT: A fight whose first kill came at minute 14.0; you played Zoe (mid laner). By kills, the kill count was even. It looks like a small fight.

FACTS:
  F1 [context]: Kills in this fight: 1 for your side and 1 for the enemy. Your kills, assists and deaths in it: 1, 0 and 0.
  F2 [context]: Kills in order: minute 14.0: Olaf killed Mordekaiser (your teammate); minute 14.0: you killed Olaf (assisted by Mordekaiser).
  F3 [may have worked against your side]: At minute 14.0, Zoe was level 11 and Olaf was level 12 (exact, from level-up events).
  F4 [context]: Levels of the champions in this fight, your side: Zoe 11, Mordekaiser 10; the enemy side: Olaf 12 (exact, from level-up events).
  F5 [may have worked against your side]: Estimated total gold at minute 14.0 (interpolated between minute snapshots): you about 6,237, Olaf about 7,070.
  F6 [context]: Completed items and boots owned at that moment (consumables left out): you (Zoe): Luden's Echo, Mercury's Treads; Olaf: Stridebreaker, Plated Steelcaps. Items worth about 5,150 gold for you and about 5,600 for Olaf.
  F7 [context]: Damage you dealt in their last seconds to the champions you killed: Olaf 593 (small numbers can mean a champion was already hurt, but health itself is not in the data).
  F8 [context]: When the first kill happened, your side had 2 and the enemy side had 1 champions within 2,500 map units of where the fight took place (positions are interpolated between minute snapshots, so this is approximate).
  F9 [may have worked against your side]: The enemy team got the first kill of this fight, at minute 14.0.
  F10 [may have helped your side]: In the 180 seconds before the first kill, wards placed: 11 by your team and 4 by the enemy team (counts only; where the wards were placed is not in the data).
  F11 [context]: Champions that took part in this fight (a kill, an assist, or damage in a victim's last seconds): your side 2 (Mordekaiser, Zoe); the enemy side 1 (Olaf). So this looks like a small fight, 2 against 1.
  F12 [context]: Roles of all players in the match (the position the match data gives each player): your side: Mordekaiser (top laner), Lee Sin (jungler), Zoe (mid laner), Ashe (ADC, bottom lane), Nami (support); the enemy side: Olaf (top laner), Wukong (jungler), Twisted Fate (mid laner), Jinx (ADC, bottom lane), Thresh (support). Twisted Fate plays your own role, so Twisted Fate is your direct lane opponent.
  F13 [context]: Help on the kills you got: Olaf at minute 14.0: assisted by Mordekaiser.
  F14 [context]: Summoner spells (the counts cover the whole match, not this fight; when each spell was cast, and whether it was ready in this fight, is not in the data): you (Zoe): Flash (cast 5 times in the whole match) and Ignite (cast 9 times in the whole match); Olaf: Flash (cast 5 times in the whole match) and Ghost (cast 7 times in the whole match).
  F15 [may have worked against your side]: Before the first kill, the champions that took part were, on average, level 9.5 and about 5,246 gold on your side (2 champions) and level 12.0 and about 7,053 gold on the enemy side (1) (interpolated). Judged on levels and gold alone, the enemy side had a clear edge.
  F16 [context]: Damage to enemy champions. Recorded in this fight's kill events (the data keeps only the last seconds before each death, so damage to champions that survived is mostly missing): you (Zoe) 593, Twisted Fate (your lane opponent, who took no part in this fight) 0. From the minute snapshots, between minute 13 and minute 14 (whole minutes, so this can include damage dealt outside this fight): you 687, Twisted Fate 828.
  F17 [context]: Champions that did not take part in this fight (positions are interpolated between minute snapshots), your side: Lee Sin (jungler), last killed 10 seconds before the first kill (a champion stays dead for a while after dying, so this one may still have been dead); Ashe (ADC, bottom lane), no death in the 90 seconds before, about 6,800 map units from the fight; Nami (support), no death in the 90 seconds before, about 6,900 map units from the fight; the enemy side: Wukong (jungler), last killed 19 seconds before the first kill (a champion stays dead for a while after dying, so this one may still have been dead); Twisted Fate (mid laner), last killed 57 seconds before the first kill (a champion stays dead for a while after dying, so this one may still have been dead); Jinx (ADC, bottom lane), last killed 33 seconds before the first kill (a champion stays dead for a while after dying, so this one may still have been dead); Thresh (support), last killed 48 seconds before the first kill (a champion stays dead for a while after dying, so this one may still have been dead).
  F18 [context]: Objectives taken close to this fight in time (the data does not say where the fight was relative to them): your team took the tower 12 seconds before the first kill; the enemy team took the tower 50 seconds before the first kill.

HINTS (what the rules think matters most, most important first; you may choose differently): F3, F15, F9
```

### NOTE A

**Your side won the fight, but it was a close trade with high risk.**

- [F15, F3] The enemy had a level and gold edge, with Olaf at level 12 and about 7,053 gold, while you were level 11 with about 5,246 gold.
- [F9, F11] The enemy started the fight, and it was a small fight with your side having 2 champions and the enemy having 1.
- [F1, F2] Your side got 1 kill and the enemy got 1 kill, with you killing Olaf and Mordekaiser assisting.

*Verdict:* even trade

*Coach's read:* May have been a close trade, with both sides losing a key player. The enemy had an edge in levels and gold, but your side managed to secure a kill. It could have been a good fight if executed well, but the risk of losing a key player was high.

*What you could have done differently:* You could have stayed near Mordekaiser to help with the kill, as he assisted you. You might have waited for better positioning or vision before engaging, especially since the enemy had an advantage in levels and gold.

*Check in the clip:* Who engaged first and on whom? / Were there any wards near the fight that could have changed the outcome?

*Encouragement:* You showed good skill by securing the kill in a tough fight.

### NOTE B

**Your side traded 1 kill each in this small fight, and you killed Olaf without dying.**

- [F1, F11] Each side got 1 kill in a small fight of 2 against 1, and you had 1 kill, 0 assists and 0 deaths.
- [F2] Olaf killed Mordekaiser, then you killed Olaf with help from Mordekaiser.
- [F15] Before the first kill the enemy side had a clear edge, at level 12.0 and about 7,053 gold against level 9.5 and about 5,246 on your side of 2 champions.
- [F16] In this fight's kill events you dealt 593 damage to enemy champions, while Twisted Fate, your lane opponent, dealt 0 and took no part.

*Verdict:* even trade

*Coach's read:* Trading Mordekaiser for Olaf may have been a fair exchange, but the enemy side having a clear edge before the fight might mean the kill on Olaf was a good answer.

*What you could have done differently:* You could have stayed closer to Mordekaiser and waited for the enemy jungler to arrive before trading.

*Check in the clip:* Who engaged first, and on whom? / Was Flash ready when Olaf reached you?

*Encouragement:* You killed Olaf and did not die, nice work.

**Better: A / B / TIE**   comment:a


## Fight 12 (bottom)

```
FIGHT: A fight whose first kill came at minute 26.4; you played Draven (ADC, bottom lane). By kills, the kill count was even. It looks like a small fight.

FACTS:
  F1 [context]: Kills in this fight: 1 for your side and 1 for the enemy. Your kills, assists and deaths in it: 1, 0 and 1.
  F2 [context]: Kills in order: minute 26.4: you killed Rakan (assisted by Kayle); minute 26.4: Akshan killed Draven (you) (assisted by Rakan).
  F3 [may have worked against your side]: At minute 26.4, Draven was level 14 and Akshan was level 17 (exact, from level-up events).
  F4 [context]: Levels of the champions in this fight, your side: Draven 14, Kayle 16; the enemy side: Akshan 17, Annie 15, Rakan 13 (exact, from level-up events).
  F5 [context]: Estimated total gold at minute 26.4 (interpolated between minute snapshots): you about 14,897, Akshan about 14,848.
  F6 [context]: Estimated gold of the champions in this fight (interpolated): your side's 2 champions averaged about 11,791, the enemy side's 3 about 11,638.
  F7 [context]: Completed items and boots owned at that moment (consumables left out): you (Draven): Hubris, Berserker's Greaves, Hexoptics C44, Infinity Edge, Lord Dominik's Regards; Akshan: The Collector, Berserker's Greaves, Infinity Edge, Lord Dominik's Regards, Rapid Firecannon. Items worth about 13,850 gold for you and about 13,550 for Akshan.
  F8 [may have worked against your side]: In the last seconds before your death at minute 26.4, Akshan dealt 1,846 damage to you and you dealt 546 to Akshan.
  F9 [context]: Damage you dealt in their last seconds to the champions you killed: Rakan 2,176 (small numbers can mean a champion was already hurt, but health itself is not in the data).
  F10 [may have helped your side]: Your team got the first kill of this fight, at minute 26.4.
  F11 [may have worked against your side]: In the 180 seconds before the first kill, wards placed: 4 by your team and 7 by the enemy team (counts only; where the wards were placed is not in the data).
  F12 [context]: Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that dealt no damage are not in the data): the ultimate of Akshan dealt 251 damage to you before the kill at minute 26.4; the ultimate of Rakan dealt 176 damage to you in the last seconds before Rakan was killed at minute 26.4.
  F13 [context]: Champions that took part in this fight (a kill, an assist, or damage in a victim's last seconds): your side 2 (Kayle, Draven); the enemy side 2 (Akshan, Rakan). So this looks like a small fight, 2 against 2.
  F14 [context]: Roles of all players in the match (the position the match data gives each player): your side: Kayle (top laner), Cho'Gath (jungler), Qiyana (mid laner), Draven (ADC, bottom lane), Vi (support); the enemy side: Akshan (top laner), Master Yi (jungler), Annie (mid laner), Samira (ADC, bottom lane), Rakan (support). Samira plays your own role, so Samira is your direct lane opponent.
  F15 [context]: Help on the kills you got: Rakan at minute 26.4: assisted by Kayle.
  F16 [context]: You died at minute 26.4 in the mid lane, on your own side of the map (the position of a kill is exact in the data; where wards, allies and enemies were is not part of this fact).
  F17 [context]: Summoner spells (the counts cover the whole match, not this fight; when each spell was cast, and whether it was ready in this fight, is not in the data): you (Draven): Flash (cast 5 times in the whole match) and Barrier (cast 6 times in the whole match); Akshan: Ignite (cast 8 times in the whole match) and Flash (cast 4 times in the whole match).
  F18 [context]: Before the first kill, the champions that took part were, on average, level 15.0 and about 11,783 gold on your side (2 champions) and level 15.0 and about 11,795 gold on the enemy side (2) (interpolated). Judged on levels and gold alone, the two sides were about even.
  F19 [context]: Damage to enemy champions. Recorded in this fight's kill events (the data keeps only the last seconds before each death, so damage to champions that survived is mostly missing): you (Draven) 2,722, Samira (your lane opponent, who took no part in this fight) 0. From the minute snapshots, between minute 26 and minute 27 (whole minutes, so this can include damage dealt outside this fight): you 2,725, Samira 0.
  F20 [context]: Champions that did not take part in this fight (positions are interpolated between minute snapshots), your side: Cho'Gath (jungler), last killed 27 seconds before the first kill (a champion stays dead for a while after dying, so this one may still have been dead); Qiyana (mid laner), no death in the 90 seconds before, about 5,800 map units from the fight; Vi (support), last killed 37 seconds before the first kill (a champion stays dead for a while after dying, so this one may still have been dead); the enemy side: Master Yi (jungler), no death in the 90 seconds before, about 7,600 map units from the fight; Annie (mid laner), no death in the 90 seconds before, about 900 map units from the fight; Samira (ADC, bottom lane), no death in the 90 seconds before, about 2,900 map units from the fight.
  F21 [context]: Objectives taken close to this fight in time (the data does not say where the fight was relative to them): the enemy team took the tower 12 seconds before the first kill; the enemy team took the inhibitor 17 seconds after the first kill; the enemy team took the tower 26 seconds after the first kill.
  F22 [context]: This looks like a defence that could not reasonably be skipped: your team lost a tower 12 seconds before the first kill; your team lost an inhibitor 17 seconds after the first kill; your team lost a tower 26 seconds after the first kill.

HINTS (what the rules think matters most, most important first; you may choose differently): F3, F8, F10
```

### NOTE A

**Your side traded 1 kill each in this defence, and you killed Rakan before dying to Akshan.**

- [F1, F13] Each side got 1 kill in a small fight of 2 against 2, and you had 1 kill, 0 assists and 1 death.
- [F2, F15] You killed Rakan with help from Kayle, then Akshan killed you with help from Rakan.
- [F21] Your team lost a tower 12 seconds before the first kill, an inhibitor 17 seconds after it and a tower 26 seconds after it.
- [F22] This looks like a defence that could not reasonably be skipped.

*Verdict:* forced fight

*Coach's read:* Defending after losing a tower and an inhibitor may have left no choice, and the inhibitor falling right after may mean the enemy took the chance to push, so the trade may have been a necessary cost.

*What you could have done differently:* You could have stayed with Kayle after the kill on Rakan and let Akshan come to you, instead of walking into the mid lane alone.

*Check in the clip:* Who engaged first, and on whom? / Was Flash ready when Akshan reached you?

*Encouragement:* You killed Rakan and dealt strong damage in the fight.

### NOTE B

**Your side won the fight, but it was a close trade with both sides losing a key player.**

- [F3, F8] Akshan was level 17 and dealt 1,846 damage to you in the last seconds before your death, while you were level 14 and dealt 546 damage to Akshan.
- [F10, F13] Your team got the first kill of the fight, which was a 2v2 small fight with both sides having two champions involved.

*Verdict:* even trade

*Coach's read:* This fight may have been a close trade with both sides losing a key player. Your side took the first kill, but the enemy had the advantage in levels and damage dealt. It might have been worth taking, but the outcome was very close.

*What you could have done differently:* You might have stayed near Kayle to help with positioning and damage output. You could have focused on Akshan earlier to reduce the damage dealt to you.

*Check in the clip:* Who engaged first and on whom? / Was Flash or another summoner spell ready when you died?

*Encouragement:* You played well in a tough fight and helped your team secure a key kill.

**Better: A / B / TIE**   comment:a


## Fight 13 (top)

```
FIGHT: A fight whose only kill came at minute 20.5; you played Garen (top laner). By kills, the enemy got more kills. It looks like a duel.

FACTS:
  F1 [context]: Kills in this fight: 0 for your side and 1 for the enemy. Your kills, assists and deaths in it: 0, 0 and 1.
  F2 [context]: Kills in order: minute 20.5: Zaahen killed Garen (you).
  F3 [may have worked against your side]: When you died at minute 20.5, no teammate was within 2,500 map units of you (your death position is exact; a teammate is placed by interpolating between minute snapshots, or at the exact spot of a kill that teammate died in or made within 10 seconds of your death; a teammate killed in the last half minute is not counted).
  F4 [may have helped your side]: At minute 20.5, Garen was level 14 and Zaahen was level 13 (exact, from level-up events).
  F5 [context]: Levels of the champions in this fight, your side: Garen 14; the enemy side: Zaahen 13 (exact, from level-up events).
  F6 [may have worked against your side]: Estimated total gold at minute 20.5 (interpolated between minute snapshots): you about 8,460, Zaahen about 9,432.
  F7 [may have worked against your side]: Completed items and boots owned at that moment (consumables left out): you (Garen): Plated Steelcaps, Stridebreaker; Zaahen: Trinity Force, Boots, Stridebreaker. Items worth about 7,025 gold for you and about 8,208 for Zaahen.
  F8 [may have worked against your side]: In the last seconds before your death at minute 20.5, Zaahen dealt 2,291 damage to you and you dealt 508 to Zaahen.
  F9 [may have worked against your side]: The enemy team got the only kill of this fight, at minute 20.5.
  F10 [context]: Champions that took part in this fight (a kill, an assist, or damage in a victim's last seconds): your side 1 (Garen); the enemy side 1 (Zaahen). So this looks like a 1 versus 1 duel.
  F11 [context]: Roles of all players in the match (the position the match data gives each player): your side: Garen (top laner), FiddleSticks (jungler), Galio (mid laner), Aphelios (ADC, bottom lane), Nami (support); the enemy side: Renekton (top laner), Zaahen (jungler), Syndra (mid laner), Jinx (ADC, bottom lane), Leona (support). Renekton plays your own role, so Renekton is your direct lane opponent.
  F12 [context]: You died at minute 20.5 in the top lane (the position of a kill is exact in the data; where wards, allies and enemies were is not part of this fact).
  F13 [context]: Summoner spells (the counts cover the whole match, not this fight; when each spell was cast, and whether it was ready in this fight, is not in the data): you (Garen): Flash (cast 7 times in the whole match) and Ignite (cast 10 times in the whole match); Zaahen: Smite (cast 21 times in the whole match) and Flash (cast 4 times in the whole match).
  F14 [context]: Before the only kill, the champions that took part were, on average, level 14.0 and about 8,460 gold on your side (1 champion) and level 13.0 and about 9,432 gold on the enemy side (1) (interpolated). Judged on levels and gold alone, the two sides were about even.
  F15 [context]: Damage to enemy champions. Recorded in this fight's kill events (the data keeps only the last seconds before each death, so damage to champions that survived is mostly missing): you (Garen) 508, Renekton (your lane opponent, who took no part in this fight) 0. From the minute snapshots, between minute 20 and minute 21 (whole minutes, so this can include damage dealt outside this fight): you 509, Renekton 0.
  F16 [context]: Champions that did not take part in this fight (positions are interpolated between minute snapshots), your side: FiddleSticks (jungler), last killed 89 seconds before the only kill (a champion stays dead for a while after dying, so this one may still have been dead); Galio (mid laner), last killed 61 seconds before the only kill (a champion stays dead for a while after dying, so this one may still have been dead); Aphelios (ADC, bottom lane), last killed 82 seconds before the only kill (a champion stays dead for a while after dying, so this one may still have been dead); Nami (support), no death in the 90 seconds before, about 8,800 map units from the fight; the enemy side: Renekton (top laner), last killed 48 seconds before the only kill (a champion stays dead for a while after dying, so this one may still have been dead); Syndra (mid laner), no death in the 90 seconds before, about 13,200 map units from the fight; Jinx (ADC, bottom lane), no death in the 90 seconds before, about 8,400 map units from the fight; Leona (support), last killed 77 seconds before the only kill (a champion stays dead for a while after dying, so this one may still have been dead).
  F17 [context]: Objectives taken close to this fight in time (the data does not say where the fight was relative to them): your team took the tower 20 seconds before the only kill; the enemy team took the Baron Nashor 66 seconds after the only kill; your team took the tower 78 seconds after the only kill.

HINTS (what the rules think matters most, most important first; you may choose differently): F3, F4, F8
```

### NOTE A

**You lost this duel to Zaahen at minute 20.5, and no teammate was near.**

- [F1, F10] Your side got 0 kills against 1 in a 1 versus 1 duel, and you had 0 kills, 0 assists and 1 death.
- [F3, F12] No teammate was within 2,500 map units of you when you died in the top lane.
- [F4, F7] Garen was level 14 and Zaahen was level 13, and your items were worth about 7,025 gold against about 8,208.
- [F8, F15] Zaahen dealt 2,291 damage to you and you dealt 508 to Zaahen, and in this fight's kill events you dealt 508 damage to enemy champions while Renekton, your lane opponent, dealt 0 and took no part.

*Verdict:* caught out of position

*Coach's read:* Meeting Zaahen in the top lane with no teammate near may mean you were caught in the lane, and the lead in items may have made the duel a close one.

*What you could have done differently:* You may have been out of position, and you could have stayed closer to your own side before meeting Zaahen.

*Check in the clip:* Who engaged first, and on whom? / Was Flash ready when Zaahen reached you?

### NOTE B

**You lost a 1v1 duel to Zaahen, who had slightly better stats and landed the final blow.**

- [F3, F4, F8] You died alone, with no teammate near, while Zaahen was level 13 and you were level 14. Zaahen dealt 2,291 damage to you, while you only dealt 508 to him.
- [F6, F7] You had about 8,460 gold and items worth 7,025, while Zaahen had 9,432 gold and items worth 8,208. Zaahen had a slight gold and item advantage.

*Verdict:* caught out of position

*Coach's read:* You may have been out of position and isolated, allowing Zaahen to secure the kill. This could have risked your lane presence and allowed the enemy to gain an early advantage.

*What you could have done differently:* You could have stayed near your team or a ward to avoid being isolated. You could have waited for a better moment to engage or focused on last-hitting minions to stay safe.

*Check in the clip:* Who engaged first and on whom? / Were you aware of Zaahen's position before the fight? / Did you have Flash or Ignite ready when the fight started?

**Better: A / B / TIE**   comment:tie


## Fight 14 (top)

```
FIGHT: A fight whose first kill came at minute 19.1; you played Olaf (top laner). By kills, the enemy got more kills. It looks like a team fight.

FACTS:
  F1 [context]: Kills in this fight: 2 for your side and 3 for the enemy. Your kills, assists and deaths in it: 0, 1 and 1.
  F2 [context]: Kills in order: minute 19.1: Kai'Sa killed Olaf (you) (assisted by Sett, Yasuo, Seraphine); minute 19.2: Ezreal killed Yasuo (assisted by you, Ryze, Rell); minute 19.3: Kai'Sa killed Ezreal (your teammate) (assisted by Seraphine); minute 19.4: Seraphine killed Rell (your teammate) (assisted by Sett, Kai'Sa); minute 19.4: Ryze killed Kai'Sa (assisted by Ezreal, Rell).
  F3 [may have helped your side]: At minute 19.1, Olaf was level 13 and Kai'Sa was level 11 (exact, from level-up events).
  F4 [context]: Levels of the champions in this fight, your side: Olaf 13, Ryze 11, Ezreal 11, Rell 10; the enemy side: Sett 14, Yasuo 12, Kai'Sa 11, Seraphine 9 (exact, from level-up events).
  F5 [context]: Estimated total gold at minute 19.1 (interpolated between minute snapshots): you about 8,213, Kai'Sa about 7,937.
  F6 [context]: Estimated gold of the champions in this fight (interpolated): your side's 4 champions averaged about 7,270, the enemy side's 4 about 7,370.
  F7 [may have worked against your side]: Completed items and boots owned at that moment (consumables left out): you (Olaf): Stridebreaker, Plated Steelcaps; Kai'Sa: Kraken Slayer, Guinsoo's Rageblade. Items worth about 7,375 gold for you and about 6,650 for Kai'Sa.
  F8 [may have worked against your side]: In the last seconds before your death at minute 19.1, Kai'Sa dealt 586 damage to you and you dealt 0 to Kai'Sa.
  F9 [context]: When the first kill happened, your side had 3 and the enemy side had 4 champions within 2,500 map units of where the fight took place (positions are interpolated between minute snapshots, so this is approximate).
  F10 [may have worked against your side]: The enemy team got the first kill of this fight, at minute 19.1.
  F11 [context]: Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that dealt no damage are not in the data): the ultimate of Yasuo dealt 242 damage to you before the kill at minute 19.1.
  F12 [context]: Champions that took part in this fight (a kill, an assist, or damage in a victim's last seconds): your side 4 (Olaf, Ryze, Ezreal, Rell); the enemy side 5 (Sett, Lee Sin, Yasuo, Kai'Sa, Seraphine). So this looks like a team fight, 4 against 5.
  F13 [context]: Roles of all players in the match (the position the match data gives each player): your side: Olaf (top laner), Briar (jungler), Ryze (mid laner), Ezreal (ADC, bottom lane), Rell (support); the enemy side: Sett (top laner), Lee Sin (jungler), Yasuo (mid laner), Kai'Sa (ADC, bottom lane), Seraphine (support). Sett plays your own role, so Sett is your direct lane opponent.
  F14 [context]: You died at minute 19.1 in the river (the position of a kill is exact in the data; where wards, allies and enemies were is not part of this fact).
  F15 [context]: Summoner spells (the counts cover the whole match, not this fight; when each spell was cast, and whether it was ready in this fight, is not in the data): you (Olaf): Flash (cast 4 times in the whole match) and Ghost (cast 7 times in the whole match); Kai'Sa: Barrier (cast 7 times in the whole match) and Flash (cast 5 times in the whole match).
  F16 [context]: Before the first kill, the champions that took part were, on average, level 11.2 and about 7,270 gold on your side (4 champions) and level 11.4 and about 7,475 gold on the enemy side (5) (interpolated). Judged on levels and gold alone, the two sides were about even.
  F17 [context]: Damage to enemy champions. Recorded in this fight's kill events (the data keeps only the last seconds before each death, so damage to champions that survived is mostly missing): you (Olaf) 1,398, Sett (your lane opponent) 624. From the minute snapshots, between minute 19 and minute 20 (whole minutes, so this can include damage dealt outside this fight): you 1,444, Sett 1,156.
  F18 [context]: Champions that did not take part in this fight (positions are interpolated between minute snapshots), your side: Briar (jungler), last killed 43 seconds before the first kill (a champion stays dead for a while after dying, so this one may still have been dead).
  F19 [context]: Objectives taken close to this fight in time (the data does not say where the fight was relative to them): the enemy team took the tower 52 seconds after the first kill.

HINTS (what the rules think matters most, most important first; you may choose differently): F3, F8, F7
```

### NOTE A

**Your side lost the fight, but it was a close trade with both sides losing key players.**

- [F8, F10] Kai'Sa killed you with 586 damage while you dealt 0 to Kai'Sa, and the enemy got the first kill of the fight.
- [F7, F6] Kai'Sa had 6,650 gold and you had 7,375 gold, but your side's average gold was slightly lower than the enemy's.

*Verdict:* even trade

*Coach's read:* May have been a close trade where both sides lost key players. The enemy's early kill could have shifted momentum, but your side's damage output and gold were comparable.

*What you could have done differently:* Could have stayed near your team to avoid being isolated when the enemy engaged. Could have focused on positioning to avoid being caught out of position in the river.

*Check in the clip:* Who engaged first and on whom? / Were you aware of the enemy's numbers before the fight started?

### NOTE B

**Your side lost this team fight, 2 kills to 3, and you died first in the river.**

- [F1, F12] Your side got 2 kills against 3 in a team fight of 4 against 5, and you had 0 kills, 1 assist and 1 death.
- [F8, F14] You died in the river after dealing 0 damage to Kai'Sa, who dealt 586 damage to you.
- [F17] In this fight's kill events you dealt 1,398 damage to enemy champions against 624 for Sett, your lane opponent.
- [F18] Briar, your jungler, was last killed 43 seconds before the first kill and may still have been dead.

*Verdict:* should have skipped

*Coach's read:* Starting in the river with Kai'Sa, Sett and Yasuo close by may mean the fight was not worth taking, and Briar possibly dead might have left your side without a jungler.

*What you could have done differently:* You could have stayed in lane with Briar and Rell instead of moving into the river alone against Kai'Sa, Sett and Yasuo.

*Check in the clip:* Who engaged first, and on whom? / Was Flash ready when Kai'Sa reached you?

*Encouragement:* You helped kill Yasuo and dealt strong damage in the fight.

**Better: A / B / TIE**   comment:b


## Fight 15 (middle)

```
FIGHT: A fight whose first kill came at minute 15.9; you played Sylas (mid laner). By kills, your side got more kills. It looks like a small fight.

FACTS:
  F1 [context]: Kills in this fight: 2 for your side and 0 for the enemy. Your kills, assists and deaths in it: 0, 2 and 0.
  F2 [context]: Kills in order: minute 15.9: Rengar killed Kennen (assisted by Dr. Mundo, you); minute 16.1: Rengar killed FiddleSticks (assisted by Dr. Mundo, you).
  F3 [may have worked against your side]: At minute 15.9, Sylas was level 11 and FiddleSticks was level 12 (exact, from level-up events).
  F4 [context]: Levels of the champions in this fight, your side: Sylas 11, Dr. Mundo 11, Rengar 10; the enemy side: FiddleSticks 12, Kennen 12 (exact, from level-up events).
  F5 [may have worked against your side]: Estimated total gold at minute 15.9 (interpolated between minute snapshots): you about 6,017, FiddleSticks about 7,681.
  F6 [may have worked against your side]: Estimated gold of the champions in this fight (interpolated): your side's 3 champions averaged about 5,982, the enemy side's 2 about 7,348.
  F7 [may have worked against your side]: Completed items and boots owned at that moment (consumables left out): you (Sylas): Hextech Rocketbelt, Boots; FiddleSticks: Boots, Malignance, Zhonya's Hourglass. Items worth about 4,850 gold for you and about 7,050 for FiddleSticks.
  F8 [context]: When the first kill happened, your side had 3 and the enemy side had 2 champions within 2,500 map units of where the fight took place (positions are interpolated between minute snapshots, so this is approximate).
  F9 [may have helped your side]: You took part in this fight and did not die.
  F10 [may have helped your side]: Your team got the first kill of this fight, at minute 15.9.
  F11 [context]: Your team took the Riftherald at minute 15.7.
  F12 [context]: Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that dealt no damage are not in the data): the ultimate of FiddleSticks dealt 1,080 damage to Dr. Mundo in the last seconds before FiddleSticks was killed at minute 16.1; the ultimate of Kennen dealt 578 damage to you in the last seconds before Kennen was killed at minute 15.9; your ultimate dealt 446 damage to FiddleSticks before the kill at minute 16.1; the ultimate of Kennen dealt 413 damage to Rengar in the last seconds before Kennen was killed at minute 15.9; the ultimate of Kennen dealt 381 damage to Dr. Mundo in the last seconds before Kennen was killed at minute 15.9.
  F13 [context]: Champions that took part in this fight (a kill, an assist, or damage in a victim's last seconds): your side 3 (Dr. Mundo, Rengar, Sylas); the enemy side 2 (FiddleSticks, Kennen). So this looks like a small fight, 3 against 2.
  F14 [context]: Roles of all players in the match (the position the match data gives each player): your side: Dr. Mundo (top laner), Rengar (jungler), Sylas (mid laner), Ashe (ADC, bottom lane), Zyra (support); the enemy side: FiddleSticks (top laner), Hecarim (jungler), Kennen (mid laner), Aphelios (ADC, bottom lane), Milio (support). Kennen plays your own role, so Kennen is your direct lane opponent.
  F15 [context]: Summoner spells (the counts cover the whole match, not this fight; when each spell was cast, and whether it was ready in this fight, is not in the data): you (Sylas): Ignite (cast 8 times in the whole match) and Flash (cast 6 times in the whole match); FiddleSticks: Ignite (cast 7 times in the whole match) and Flash (cast 6 times in the whole match).
  F16 [may have worked against your side]: Before the first kill, the champions that took part were, on average, level 10.7 and about 5,982 gold on your side (3 champions) and level 12.0 and about 7,348 gold on the enemy side (2) (interpolated). Judged on levels and gold alone, the enemy side had a slight edge.
  F17 [context]: Damage to enemy champions. Recorded in this fight's kill events (the data keeps only the last seconds before each death, so damage to champions that survived is mostly missing): you (Sylas) 1,889, Kennen (your lane opponent) 3,041. From the minute snapshots, between minute 15 and minute 17 (whole minutes, so this can include damage dealt outside this fight): you 2,060, Kennen 3,242.
  F18 [context]: Champions that did not take part in this fight (positions are interpolated between minute snapshots), your side: Ashe (ADC, bottom lane), last killed 37 seconds before the first kill (a champion stays dead for a while after dying, so this one may still have been dead); Zyra (support), no death in the 90 seconds before, about 7,500 map units from the fight; the enemy side: Hecarim (jungler), no death in the 90 seconds before, about 8,700 map units from the fight; Aphelios (ADC, bottom lane), no death in the 90 seconds before, about 9,000 map units from the fight; Milio (support), no death in the 90 seconds before, about 8,300 map units from the fight.
  F19 [context]: Objectives taken close to this fight in time (the data does not say where the fight was relative to them): the enemy team took the Fire Dragon 9 seconds before the first kill; your team took the Riftherald 13 seconds before the first kill; your team took the tower 36 seconds after the first kill.

HINTS (what the rules think matters most, most important first; you may choose differently): F3, F9, F16
```

### NOTE A

**Your side won this small fight, 2 kills to 0, and you helped on every kill without dying.**

- [F1, F13] Your side got 2 kills against 0 in a small fight of 3 against 2, and you had 0 kills, 2 assists and 0 deaths.
- [F16] Before the first kill the enemy side averaged level 12.0 and about 7,348 gold against level 10.7 and about 5,982 on your side, a slight edge.
- [F17] In this fight's kill events you dealt 1,889 damage to enemy champions against 3,041 for Kennen, your lane opponent.
- [F19] Your team took the Riftherald 13 seconds before the first kill and a tower 36 seconds after it.

*Verdict:* good fight

*Coach's read:* Winning a fight that started with a slight edge on the enemy side may have come from Rengar and Dr. Mundo trading well, and your damage may have helped finish the kills.

*What you could have done differently:* You could repeat this by joining the fight when Rengar and Dr. Mundo are trading, as you did here.

*Check in the clip:* Who engaged first, and on whom? / Where was Ashe when the fight began?

*Encouragement:* You helped on every kill and stayed alive, great work.

### NOTE B

**Your side won the fight, but the enemy had a slight edge in levels and gold.**

- [F10, F13] Your team got the first kill, and the fight involved 3 champions on your side and 2 on the enemy side.
- [F16] Before the fight, the enemy side had higher levels and more gold, giving them a slight advantage.
- [F9] You took part in the fight and did not die, contributing to your team's success.

*Verdict:* good fight

*Coach's read:* You could have taken this fight as a good opportunity to gain an early advantage, but the enemy's higher levels and gold may have made it risky. It could have helped your team's momentum, but the enemy's strength should have been considered.

*Check in the clip:* Who engaged first and on whom? / Were you positioned near allies or vision during the fight?

*Encouragement:* You played a key role in securing the first kill and survived the fight.

**Better: A / B / TIE**   comment:b


## Fight 16 (support)

```
FIGHT: A fight whose first kill came at minute 9.3; you played Cho'Gath (support). By kills, the enemy got more kills. It looks like a small fight.

FACTS:
  F1 [context]: Kills in this fight: 1 for your side and 3 for the enemy. Your kills, assists and deaths in it: 1, 0 and 1.
  F2 [context]: Kills in order: minute 9.3: Ornn killed Tryndamere (your teammate); minute 9.3: you killed Ornn (assisted by Tryndamere); minute 9.5: Yasuo killed Locke (your teammate) (assisted by Pantheon); minute 9.6: Pantheon killed Cho'Gath (you) (assisted by Yasuo).
  F3 [may have worked against your side]: Your death at minute 9.6 came 6 seconds after Locke (your teammate) was killed.
  F4 [may have worked against your side]: When you died at minute 9.6, no teammate was within 2,500 map units of you (your death position is exact; a teammate is placed by interpolating between minute snapshots, or at the exact spot of a kill that teammate died in or made within 10 seconds of your death; a teammate killed in the last half minute is not counted).
  F5 [context]: At minute 9.6, Cho'Gath was level 6 and Pantheon was level 6 (exact, from level-up events).
  F6 [context]: Levels of the champions in this fight, your side: Cho'Gath 6, Tryndamere 8, Locke 5; the enemy side: Ornn 8, Pantheon 6, Yasuo 8 (exact, from level-up events).
  F7 [context]: Estimated total gold at minute 9.6 (interpolated between minute snapshots): you about 3,621, Pantheon about 3,715.
  F8 [may have worked against your side]: Estimated gold of the champions in this fight (interpolated): your side's 3 champions averaged about 3,332, the enemy side's 3 about 3,877.
  F9 [may have worked against your side]: Completed items and boots owned at that moment (consumables left out): you (Cho'Gath): none; Pantheon: Youmuu's Ghostblade. Items worth about 2,600 gold for you and about 3,250 for Pantheon.
  F10 [may have worked against your side]: In the last seconds before your death at minute 9.6, Pantheon dealt 616 damage to you and you dealt 0 to Pantheon.
  F11 [context]: Damage you dealt in their last seconds to the champions you killed: Ornn 187 (small numbers can mean a champion was already hurt, but health itself is not in the data).
  F12 [may have worked against your side]: The enemy team got the first kill of this fight, at minute 9.3.
  F13 [context]: Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that dealt no damage are not in the data): the ultimate of Yasuo dealt 194 damage to you before the kill at minute 9.6; the ultimate of Pantheon dealt 108 damage to Locke (your teammate) before the kill at minute 9.5.
  F14 [context]: Champions that took part in this fight (a kill, an assist, or damage in a victim's last seconds): your side 3 (Tryndamere, Locke, Cho'Gath); the enemy side 3 (Ornn, Pantheon, Yasuo). So this looks like a small fight, 3 against 3.
  F15 [context]: Roles of all players in the match (the position the match data gives each player): your side: Tryndamere (top laner), Locke (jungler), Galio (mid laner), Caitlyn (ADC, bottom lane), Cho'Gath (support); the enemy side: Ornn (top laner), Pantheon (jungler), Yasuo (mid laner), Karthus (ADC, bottom lane), Blitzcrank (support). Blitzcrank plays your own role, so Blitzcrank is your direct lane opponent.
  F16 [context]: Help on the kills you got: Ornn at minute 9.3: assisted by Tryndamere.
  F17 [context]: You died at minute 9.6 in the top lane (the position of a kill is exact in the data; where wards, allies and enemies were is not part of this fact).
  F18 [context]: Summoner spells (the counts cover the whole match, not this fight; when each spell was cast, and whether it was ready in this fight, is not in the data): you (Cho'Gath): Exhaust (cast 4 times in the whole match) and Flash (cast 3 times in the whole match); Pantheon: Flash (cast 2 times in the whole match) and Smite (cast 12 times in the whole match).
  F19 [may have worked against your side]: Before the first kill, the champions that took part were, on average, level 6.0 and about 3,211 gold on your side (3 champions) and level 7.3 and about 3,668 gold on the enemy side (3) (interpolated). Judged on levels and gold alone, the enemy side had a slight edge.
  F20 [context]: Damage to enemy champions. Recorded in this fight's kill events (the data keeps only the last seconds before each death, so damage to champions that survived is mostly missing): you (Cho'Gath) 187, Blitzcrank (your lane opponent, who took no part in this fight) 0. From the minute snapshots, between minute 9 and minute 10 (whole minutes, so this can include damage dealt outside this fight): you 739, Blitzcrank 648.
  F21 [context]: Champions that did not take part in this fight (positions are interpolated between minute snapshots), your side: Galio (mid laner), last killed 85 seconds before the first kill (a champion stays dead for a while after dying, so this one may still have been dead); Caitlyn (ADC, bottom lane), no death in the 90 seconds before, about 13,400 map units from the fight; the enemy side: Karthus (ADC, bottom lane), last killed 89 seconds before the first kill (a champion stays dead for a while after dying, so this one may still have been dead); Blitzcrank (support), last killed 64 seconds before the first kill (a champion stays dead for a while after dying, so this one may still have been dead).
  F22 [context]: Objectives taken close to this fight in time (the data does not say where the fight was relative to them): the enemy team took the Hextech Dragon 33 seconds before the first kill; the enemy team took the Horde 37 seconds after the first kill; the enemy team took the Horde 47 seconds after the first kill.

HINTS (what the rules think matters most, most important first; you may choose differently): F4, F10, F3
```

### NOTE A

**Your side lost this small fight, 1 kill to 3, and you died alone in the top lane.**

- [F1, F14] Your side got 1 kill against 3 in a small fight of 3 against 3, and you had 1 kill, 0 assists and 1 death.
- [F3, F4] You died 6 seconds after Locke was killed, and no teammate was within 2,500 map units of you.
- [F10, F17] Pantheon dealt 616 damage to you and you dealt 0 to Pantheon, and you died in the top lane.
- [F19] Before the first kill the enemy side had a slight edge, at level 7.3 and about 3,668 gold against level 6.0 and about 3,211 on your side.

*Verdict:* caught out of position

*Coach's read:* Being caught by Pantheon and Yasuo after Locke fell may mean you were out of position, and with Tryndamere already dead, staying in the top lane with no one near may have left you exposed.

*What you could have done differently:* You may have been out of position, and you could have stayed near Tryndamere and Locke instead of moving into the top lane alone.

*Check in the clip:* Who engaged first, and on whom? / Was Flash ready when Pantheon reached you?

*Encouragement:* You killed Ornn and dealt damage to Pantheon, nice work.

### NOTE B

**Your side lost the fight, but you survived and helped secure a kill.**

- [F4, F3] You died alone, with no teammate near you, and your death came shortly after your teammate was killed.
- [F10] Pantheon focused on you in the final seconds, dealing significant damage while you dealt none.
- [F19] Before the fight, the enemy side had a slight edge in levels and gold.

*Verdict:* caught out of position

*Coach's read:* You may have been caught out of position, and the fight could have been avoided if you stayed near your team. The enemy's focus on you and your isolation likely made the fight harder to win.

*What you could have done differently:* You could have stayed near your team to avoid being isolated. You might have benefited from staying near Tryndamere or Locke to avoid being targeted.

*Check in the clip:* Who engaged you first and on whom? / Were you aware of your teammates' positions before the fight? / Did you have Flash or another summoner spell ready?

*Encouragement:* You survived a tough fight and helped secure a kill, which is a good sign.

**Better: A / B / TIE**   comment:b


## Fight 17 (jungle)

```
FIGHT: A fight whose first kill came at minute 20.4; you played Jarvan IV (jungler). By kills, the enemy got more kills. It looks like a team fight.

FACTS:
  F1 [context]: Kills in this fight: 1 for your side and 3 for the enemy. Your kills, assists and deaths in it: 1, 0 and 1.
  F2 [context]: Kills in order: minute 20.4: Bel'Veth killed Sona (your teammate) (assisted by Kai'Sa, Poppy); minute 20.5: Jhin killed Olaf (your teammate) (assisted by Bel'Veth, Kai'Sa); minute 21.0: you killed Jhin; minute 21.2: Poppy killed Jarvan IV (you) (assisted by Jhin, Bel'Veth).
  F3 [may have worked against your side]: When you died at minute 21.2, no teammate was within 2,500 map units of you (your death position is exact; a teammate is placed by interpolating between minute snapshots, or at the exact spot of a kill that teammate died in or made within 10 seconds of your death; a teammate killed in the last half minute is not counted).
  F4 [may have helped your side]: At minute 21.2, Jarvan IV was level 13 and Poppy was level 10 (exact, from level-up events).
  F5 [context]: Levels of the champions in this fight, your side: Jarvan IV 13, Olaf 13, Sona 9; the enemy side: Jhin 15, Bel'Veth 14, Kai'Sa 13, Poppy 10 (exact, from level-up events).
  F6 [may have helped your side]: Estimated total gold at minute 21.2 (interpolated between minute snapshots): you about 10,389, Poppy about 6,519.
  F7 [may have worked against your side]: Estimated gold of the champions in this fight (interpolated): your side's 3 champions averaged about 7,723, the enemy side's 4 about 9,166.
  F8 [may have helped your side]: Completed items and boots owned at that moment (consumables left out): you (Jarvan IV): Profane Hydra, Plated Steelcaps, Axiom Arc; Poppy: Boots of Swiftness, Locket of the Iron Solari. Items worth about 8,950 gold for you and about 5,100 for Poppy.
  F9 [may have worked against your side]: In the last seconds before your death at minute 21.2, Poppy dealt 226 damage to you and you dealt 0 to Poppy.
  F10 [context]: Damage you dealt in their last seconds to the champions you killed: Jhin 1,094 (small numbers can mean a champion was already hurt, but health itself is not in the data).
  F11 [context]: When the first kill happened, your side had 1 and the enemy side had 3 champions within 2,500 map units of where the fight took place (positions are interpolated between minute snapshots, so this is approximate).
  F12 [may have worked against your side]: The enemy team got the first kill of this fight, at minute 20.4.
  F13 [may have worked against your side]: In the 180 seconds before the first kill, wards placed: 4 by your team and 9 by the enemy team (counts only; where the wards were placed is not in the data).
  F14 [context]: Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that dealt no damage are not in the data): your ultimate dealt 442 damage to Jhin before the kill at minute 21.0.
  F15 [context]: Champions that took part in this fight (a kill, an assist, or damage in a victim's last seconds): your side 3 (Olaf, Jarvan IV, Sona); the enemy side 4 (Jhin, Bel'Veth, Kai'Sa, Poppy). So this looks like a team fight, 3 against 4.
  F16 [context]: Roles of all players in the match (the position the match data gives each player): your side: Olaf (top laner), Jarvan IV (jungler), Cassiopeia (mid laner), Vladimir (ADC, bottom lane), Sona (support); the enemy side: Jhin (top laner), Bel'Veth (jungler), Lux (mid laner), Kai'Sa (ADC, bottom lane), Poppy (support). Bel'Veth plays your own role, so Bel'Veth is your direct lane opponent.
  F17 [context]: Help on the kills you got: Jhin at minute 21.0: no teammate assisted (a solo kill).
  F18 [context]: You died at minute 21.2 in the top lane, on your own side of the map (the position of a kill is exact in the data; where wards, allies and enemies were is not part of this fact).
  F19 [context]: Summoner spells (the counts cover the whole match, not this fight; when each spell was cast, and whether it was ready in this fight, is not in the data): you (Jarvan IV): Flash (cast 5 times in the whole match) and Smite (cast 23 times in the whole match); Poppy: Exhaust (cast 8 times in the whole match) and Flash (cast 9 times in the whole match).
  F20 [may have worked against your side]: Before the first kill, the champions that took part were, on average, level 11.3 and about 7,516 gold on your side (3 champions) and level 12.2 and about 8,638 gold on the enemy side (4) (interpolated). Judged on levels and gold alone, the enemy side had a slight edge.
  F21 [context]: Damage to enemy champions. Recorded in this fight's kill events (the data keeps only the last seconds before each death, so damage to champions that survived is mostly missing): you (Jarvan IV) 1,396, Bel'Veth (your lane opponent) 2,750. From the minute snapshots, between minute 20 and minute 22 (whole minutes, so this can include damage dealt outside this fight): you 1,401, Bel'Veth 2,633.
  F22 [context]: Champions that did not take part in this fight (positions are interpolated between minute snapshots), your side: Cassiopeia (mid laner), last killed 59 seconds before the first kill (a champion stays dead for a while after dying, so this one may still have been dead); Vladimir (ADC, bottom lane), no death in the 90 seconds before, about 4,300 map units from the fight; the enemy side: Lux (mid laner), no death in the 90 seconds before, about 10,400 map units from the fight.
  F23 [context]: Objectives taken close to this fight in time (the data does not say where the fight was relative to them): the enemy team took the Baron Nashor 27 seconds after the first kill; your team took the tower 59 seconds after the first kill; the enemy team took the tower 65 seconds after the first kill.

HINTS (what the rules think matters most, most important first; you may choose differently): F4, F3, F9
```

### NOTE A

**Your side lost the fight, but you managed to secure a kill before dying.**

- [F3, F9] You died alone, with no teammate near you, and Poppy dealt 226 damage to you while you dealt 0 to her.
- [F4, F7] You were level 13 and Poppy was level 10, but your side's champions averaged less gold than the enemy's.

*Verdict:* caught out of position

*Coach's read:* You may have been out of position and vulnerable, giving the enemy an advantage. The fight could have been avoided if you had stayed safer, especially with your team out of range.

*What you could have done differently:* You could have stayed near your team or a ward to avoid being isolated. You might have engaged later or waited for better positioning.

*Check in the clip:* Who engaged first and on whom? / Were you aware of Poppy's position before the fight? / Did you have Flash or Smite ready when you died?

*Encouragement:* You showed determination by securing a kill despite the odds.

### NOTE B

**Your side lost this team fight, 1 kill to 3, and you died alone in the top lane.**

- [F1, F15] Your side got 1 kill against 3 in a team fight of 3 against 4, and you had 1 kill, 0 assists and 1 death.
- [F3, F18] No teammate was within 2,500 map units of you when you died in the top lane on your own side of the map.
- [F9, F10] Poppy dealt 226 damage to you and you dealt 0 to Poppy, and you dealt 1,094 damage to Jhin before killing him.
- [F21] In this fight's kill events you dealt 1,396 damage to enemy champions against 2,750 for Bel'Veth, your lane opponent.

*Verdict:* caught out of position

*Coach's read:* Killing Jhin alone may have been a good start, but with Poppy and Bel'Veth close, staying in the top lane without help may have left you exposed.

*What you could have done differently:* You may have been out of position, and you could have stayed near Vladimir or Cassiopeia instead of moving into the top lane alone.

*Check in the clip:* Who engaged first, and on whom? / Was Flash ready when Poppy reached you?

*Encouragement:* You killed Jhin alone, nice work.

**Better: A / B / TIE**   comment:b


## Fight 18 (top)

```
FIGHT: A fight whose first kill came at minute 14.8; you played Gragas (top laner). By kills, the kill count was even. It looks like a team fight.

FACTS:
  F1 [context]: Kills in this fight: 2 for your side and 2 for the enemy. Your kills, assists and deaths in it: 1, 0 and 1.
  F2 [context]: Kills in order: minute 14.8: Viktor killed Poppy (assisted by Wukong, Jhin); minute 15.5: you killed Urgot (assisted by Wukong, Alistar); minute 15.6: Udyr killed Alistar (your teammate) (assisted by Lucian); minute 15.7: Lucian killed Gragas (you) (assisted by Urgot, Udyr, Poppy).
  F3 [may have worked against your side]: Your death at minute 15.7 came 7 seconds after Alistar (your teammate) was killed.
  F4 [may have worked against your side]: When you died at minute 15.7, no teammate was within 2,500 map units of you (your death position is exact; a teammate is placed by interpolating between minute snapshots, or at the exact spot of a kill that teammate died in or made within 10 seconds of your death; a teammate killed in the last half minute is not counted).
  F5 [may have helped your side]: At minute 15.7, Gragas was level 12 and Lucian was level 10 (exact, from level-up events).
  F6 [context]: Levels of the champions in this fight, your side: Gragas 12, Wukong 10, Viktor 12, Jhin 9, Alistar 7; the enemy side: Urgot 12, Udyr 12, Lucian 10, Poppy 8 (exact, from level-up events).
  F7 [may have worked against your side]: Estimated total gold at minute 15.7 (interpolated between minute snapshots): you about 6,021, Lucian about 7,339.
  F8 [may have worked against your side]: Estimated gold of the champions in this fight (interpolated): your side's 5 champions averaged about 5,689, the enemy side's 4 about 6,351.
  F9 [may have worked against your side]: Completed items and boots owned at that moment (consumables left out): you (Gragas): Ionian Boots of Lucidity; Lucian: Essence Reaver. Items worth about 1,800 gold for you and about 5,200 for Lucian.
  F10 [may have worked against your side]: In the last seconds before your death at minute 15.7, Lucian dealt 599 damage to you and you dealt 299 to Lucian.
  F11 [context]: Damage you dealt in their last seconds to the champions you killed: Urgot 1,078 (small numbers can mean a champion was already hurt, but health itself is not in the data).
  F12 [context]: When the first kill happened, your side had 3 and the enemy side had 2 champions within 2,500 map units of where the fight took place (positions are interpolated between minute snapshots, so this is approximate).
  F13 [may have helped your side]: Your team got the first kill of this fight, at minute 14.8.
  F14 [context]: Your team took the Riftherald at minute 15.3.
  F15 [context]: Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that dealt no damage are not in the data): the ultimate of Lucian dealt 629 damage to Alistar (your teammate) before the kill at minute 15.6; your own ultimate dealt 299 damage to Lucian in the last seconds before your death at minute 15.7; the ultimate of Wukong dealt 292 damage to Poppy before the kill at minute 14.8; the ultimate of Urgot dealt 184 damage to you in the last seconds before Urgot was killed at minute 15.5; the ultimate of Udyr dealt 149 damage to Alistar (your teammate) before the kill at minute 15.6.
  F16 [context]: Champions that took part in this fight (a kill, an assist, or damage in a victim's last seconds): your side 5 (Gragas, Wukong, Viktor, Jhin, Alistar); the enemy side 4 (Urgot, Udyr, Lucian, Poppy). So this looks like a team fight, 5 against 4.
  F17 [context]: Roles of all players in the match (the position the match data gives each player): your side: Gragas (top laner), Wukong (jungler), Viktor (mid laner), Jhin (ADC, bottom lane), Alistar (support); the enemy side: Urgot (top laner), Udyr (jungler), Ahri (mid laner), Lucian (ADC, bottom lane), Poppy (support). Urgot plays your own role, so Urgot is your direct lane opponent.
  F18 [context]: Help on the kills you got: Urgot at minute 15.5: assisted by Wukong, Alistar.
  F19 [context]: You died at minute 15.7 in the top lane (the position of a kill is exact in the data; where wards, allies and enemies were is not part of this fact).
  F20 [context]: Summoner spells (the counts cover the whole match, not this fight; when each spell was cast, and whether it was ready in this fight, is not in the data): you (Gragas): Flash (cast 5 times in the whole match) and Teleport (cast 3 times in the whole match); Lucian: Barrier (cast 6 times in the whole match) and Flash (cast 3 times in the whole match).
  F21 [context]: Before the first kill, the champions that took part were, on average, level 9.8 and about 5,289 gold on your side (5 champions) and level 9.5 and about 5,874 gold on the enemy side (4) (interpolated). Judged on levels and gold alone, the two sides were about even.
  F22 [context]: Damage to enemy champions. Recorded in this fight's kill events (the data keeps only the last seconds before each death, so damage to champions that survived is mostly missing): you (Gragas) 1,901, Urgot (your lane opponent) 1,031. From the minute snapshots, between minute 14 and minute 16 (whole minutes, so this can include damage dealt outside this fight): you 1,934, Urgot 1,297.
  F23 [context]: Champions that did not take part in this fight (positions are interpolated between minute snapshots), the enemy side: Ahri (mid laner), no death in the 90 seconds before, about 10,100 map units from the fight.
  F24 [context]: Objectives taken close to this fight in time (the data does not say where the fight was relative to them): your team took the Riftherald 33 seconds after the first kill; the enemy team took the Fire Dragon 41 seconds before the first kill; the enemy team took the tower 82 seconds after the first kill.

HINTS (what the rules think matters most, most important first; you may choose differently): F5, F4, F10
```

### NOTE A

**Your side traded evenly in this team fight, but you died alone to Lucian in the top lane.**

- [F1, F16] Each side got 2 kills in a team fight of 5 against 4, and you had 1 kill, 0 assists and 1 death.
- [F2, F18] Viktor killed Poppy, you killed Urgot with help from Wukong and Alistar, Udyr killed Alistar, and Lucian killed you.
- [F3, F4] You died 7 seconds after Alistar was killed, and no teammate was within 2,500 map units of you.
- [F10, F11] Lucian dealt 599 damage to you and you dealt 299 to Lucian, and you dealt 1,078 damage to Urgot before Urgot died.

*Verdict:* caught out of position

*Coach's read:* Killing Urgot may have been a good trade, but with Alistar already dead and no teammate near, Lucian finishing you may mean you were caught in the top lane alone.

*What you could have done differently:* You may have been out of position, and you could have stayed near Wukong or Alistar instead of moving into the top lane alone.

*Check in the clip:* Who engaged first, and on whom? / Was Flash ready when Lucian reached you?

*Encouragement:* You killed Urgot and dealt strong damage, nice work.

### NOTE B

**You lost the fight but your side managed to get two kills and hold the advantage.**

- [F4, F3] Your death at minute 15.7 came 7 seconds after Alistar (your teammate) was killed, and no teammate was within 2,500 map units of you.
- [F10, F15] In the last seconds before your death, Lucian dealt 599 damage to you, while your ultimate only dealt 299 damage to Lucian.
- [F5, F6] You were level 12 and Lucian was level 10 when the fight started, but your side had lower gold and fewer items.

*Verdict:* caught out of position

*Coach's read:* You may have been caught out of position and isolated, which allowed the enemy to focus on you. This fight may have risked your survival and could have given the enemy an advantage in the late game.

*What you could have done differently:* You could have stayed closer to your teammates or avoided engaging when the enemy was already in position. You might have considered using Flash or Teleport to escape if you felt outnumbered.

*Check in the clip:* Who engaged you first and on whom? / Were you aware of the enemy's positioning before the fight started?

**Better: A / B / TIE**   comment:b


## Fight 19 (bottom)

```
FIGHT: A fight whose first kill came at minute 31.3; you played Jhin (ADC, bottom lane). By kills, the enemy got more kills. It looks like a small fight.

FACTS:
  F1 [context]: Kills in this fight: 1 for your side and 2 for the enemy. Your kills, assists and deaths in it: 0, 1 and 1.
  F2 [context]: Kills in order: minute 31.3: Rengar killed Jhin (you); minute 31.3: Gangplank killed Brand (assisted by you, Zyra); minute 31.4: Rengar killed Zyra (your teammate).
  F3 [may have worked against your side]: At minute 31.3, Jhin was level 17 and Rengar was level 18 (exact, from level-up events).
  F4 [context]: Levels of the champions in this fight, your side: Jhin 17, Gangplank 19, Zyra 15; the enemy side: Rengar 18, Brand 15 (exact, from level-up events).
  F5 [may have worked against your side]: Estimated total gold at minute 31.3 (interpolated between minute snapshots): you about 15,438, Rengar about 17,139.
  F6 [may have helped your side]: Estimated gold of the champions in this fight (interpolated): your side's 3 champions averaged about 14,875, the enemy side's 2 about 13,686.
  F7 [may have worked against your side]: Completed items and boots owned at that moment (consumables left out): you (Jhin): The Collector, Hubris, Boots of Swiftness, Infinity Edge, Lord Dominik's Regards; Rengar: Umbral Glaive, Edge of Night, Profane Hydra, Boots of Swiftness, Serpent's Fang, Axiom Arc. Items worth about 14,650 gold for you and about 14,900 for Rengar.
  F8 [may have worked against your side]: In the last seconds before your death at minute 31.3, Rengar dealt 2,815 damage to you and you dealt 0 to Rengar.
  F9 [may have worked against your side]: The enemy team got the first kill of this fight, at minute 31.3.
  F10 [context]: Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that dealt no damage are not in the data): the ultimate of Gangplank dealt 683 damage to Brand before the kill at minute 31.3; the ultimate of Rengar dealt 417 damage to you before the kill at minute 31.3; the ultimate of Zyra dealt 282 damage to Rengar in the last seconds before Zyra was killed at minute 31.4.
  F11 [context]: Champions that took part in this fight (a kill, an assist, or damage in a victim's last seconds): your side 3 (Gangplank, Jhin, Zyra); the enemy side 2 (Rengar, Brand). So this looks like a small fight, 3 against 2.
  F12 [context]: Roles of all players in the match (the position the match data gives each player): your side: Gangplank (top laner), Viego (jungler), Ekko (mid laner), Jhin (ADC, bottom lane), Zyra (support); the enemy side: Tryndamere (top laner), Rengar (jungler), Fizz (mid laner), Mel (ADC, bottom lane), Brand (support). Mel plays your own role, so Mel is your direct lane opponent.
  F13 [context]: You died at minute 31.3 in the enemy jungle (the position of a kill is exact in the data; where wards, allies and enemies were is not part of this fact).
  F14 [context]: Summoner spells (the counts cover the whole match, not this fight; when each spell was cast, and whether it was ready in this fight, is not in the data): you (Jhin): Barrier (cast 4 times in the whole match) and Flash (cast 6 times in the whole match); Rengar: Smite (cast 15 times in the whole match) and Flash (cast 4 times in the whole match).
  F15 [may have helped your side]: Before the first kill, the champions that took part were, on average, level 17.0 and about 14,875 gold on your side (3 champions) and level 16.5 and about 13,686 gold on the enemy side (2) (interpolated). Judged on levels and gold alone, your side had a slight edge.
  F16 [context]: Damage to enemy champions. Recorded in this fight's kill events (the data keeps only the last seconds before each death, so damage to champions that survived is mostly missing): you (Jhin) 382, Mel (your lane opponent, who took no part in this fight) 0. From the minute snapshots, between minute 31 and minute 32 (whole minutes, so this can include damage dealt outside this fight): you 383, Mel 0.
  F17 [context]: Champions that did not take part in this fight (positions are interpolated between minute snapshots), your side: Viego (jungler), last killed 74 seconds before the first kill (a champion stays dead for a while after dying, so this one may still have been dead); Ekko (mid laner), last killed 68 seconds before the first kill (a champion stays dead for a while after dying, so this one may still have been dead); the enemy side: Tryndamere (top laner), last killed 70 seconds before the first kill (a champion stays dead for a while after dying, so this one may still have been dead); Fizz (mid laner), no death in the 90 seconds before, about 5,500 map units from the fight; Mel (ADC, bottom lane), no death in the 90 seconds before, about 7,300 map units from the fight.
  F18 [context]: Objectives taken close to this fight in time (the data does not say where the fight was relative to them): the enemy team took the tower 8 seconds before the first kill; the enemy team took the tower 27 seconds before the first kill; your team took the inhibitor 85 seconds before the first kill.

HINTS (what the rules think matters most, most important first; you may choose differently): F3, F8, F15
```

### NOTE A

**Your side lost this small fight, 1 kill to 2, after you died in the enemy jungle.**

- [F1, F11] Your side got 1 kill against 2 in a small fight of 3 against 2, and you had 0 kills, 1 assist and 1 death.
- [F3, F5] Jhin was level 17 and Rengar was level 18, and you had about 15,438 gold against about 17,139.
- [F8, F13] Rengar dealt 2,815 damage to you and you dealt 0 to Rengar, and you died in the enemy jungle.
- [F15] Before the first kill your side averaged level 17.0 and about 14,875 gold against level 16.5 and about 13,686, a slight edge.

*Verdict:* even trade

*Coach's read:* Losing the first exchange may mean the enemy jungler reached you before Gangplank and Zyra could join, and the slight lead in levels and gold may have been wasted.

*What you could have done differently:* You could have stayed closer to Gangplank and Zyra and let Rengar come to you, instead of walking into the enemy jungle alone.

*Check in the clip:* Who engaged first, and on whom? / Was Flash ready when Rengar reached you?

*Encouragement:* You helped kill Brand and dealt damage in the fight.

### NOTE B

**You lost this fight, but it was a small trade with your side having a slight edge in levels and gold.**

- [F3, F8] You were level 17, Rengar was level 18. In the last seconds before your death, Rengar dealt 2,815 damage to you and you dealt 0 to Rengar.
- [F15] Before the first kill, your side had 3 champions averaging level 17.0 and 14,875 gold, while the enemy had 2 champions averaging level 16.5 and 13,686 gold.

*Verdict:* even trade

*Coach's read:* This fight may have been worth taking, but it was a close trade. Your side had a slight edge in levels and gold, but the enemy's higher level and damage output may have tipped the balance.

*What you could have done differently:* You could have stayed near your team or waited for better positioning before engaging. You could have focused on surviving the fight rather than taking risks.

*Check in the clip:* Who engaged first and on whom? / Was Flash ready when you died?

**Better: A / B / TIE**   comment:a


## Fight 20 (jungle)

```
FIGHT: A fight whose first kill came at minute 16.1; you played Wukong (jungler). By kills, the enemy got more kills. It looks like a small fight.

FACTS:
  F1 [context]: Kills in this fight: 0 for your side and 2 for the enemy. Your kills, assists and deaths in it: 0, 0 and 1.
  F2 [context]: Kills in order: minute 16.1: Aatrox killed Pantheon (your teammate) (assisted by Udyr, Rakan); minute 16.1: Aatrox killed Wukong (you) (assisted by Udyr, Rakan).
  F3 [may have worked against your side]: Your death at minute 16.1 came 2 seconds after Pantheon (your teammate) was killed.
  F4 [may have worked against your side]: When you died at minute 16.1, no teammate was within 2,500 map units of you (your death position is exact; a teammate is placed by interpolating between minute snapshots, or at the exact spot of a kill that teammate died in or made within 10 seconds of your death; a teammate killed in the last half minute is not counted).
  F5 [may have worked against your side]: At minute 16.1, Wukong was level 11 and Aatrox was level 12 (exact, from level-up events).
  F6 [context]: Levels of the champions in this fight, your side: Wukong 11, Pantheon 10; the enemy side: Udyr 12, Aatrox 12, Rakan 9 (exact, from level-up events).
  F7 [may have worked against your side]: Estimated total gold at minute 16.1 (interpolated between minute snapshots): you about 6,628, Aatrox about 8,313.
  F8 [may have worked against your side]: Estimated gold of the champions in this fight (interpolated): your side's 2 champions averaged about 5,386, the enemy side's 3 about 6,686.
  F9 [may have worked against your side]: Completed items and boots owned at that moment (consumables left out): you (Wukong): Trinity Force; Aatrox: Hubris, Spear of Shojin. Items worth about 5,558 gold for you and about 5,900 for Aatrox.
  F10 [may have worked against your side]: In the last seconds before your death at minute 16.1, Aatrox dealt 967 damage to you and you dealt 113 to Aatrox.
  F11 [context]: When the first kill happened, your side had 2 and the enemy side had 3 champions within 2,500 map units of where the fight took place (positions are interpolated between minute snapshots, so this is approximate).
  F12 [may have worked against your side]: The enemy team got the first kill of this fight, at minute 16.1.
  F13 [may have helped your side]: In the 180 seconds before the first kill, wards placed: 11 by your team and 7 by the enemy team (counts only; where the wards were placed is not in the data).
  F14 [context]: Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that dealt no damage are not in the data): the ultimate of Udyr dealt 571 damage to you before the kill at minute 16.1; your own ultimate dealt 180 damage to Udyr in the last seconds before your death at minute 16.1; the ultimate of Udyr dealt 169 damage to Pantheon (your teammate) before the kill at minute 16.1.
  F15 [context]: Champions that took part in this fight (a kill, an assist, or damage in a victim's last seconds): your side 2 (Pantheon, Wukong); the enemy side 3 (Udyr, Aatrox, Rakan). So this looks like a small fight, 2 against 3.
  F16 [context]: Roles of all players in the match (the position the match data gives each player): your side: Pantheon (top laner), Wukong (jungler), Vel'Koz (mid laner), Aphelios (ADC, bottom lane), Thresh (support); the enemy side: Udyr (top laner), Aatrox (jungler), Kassadin (mid laner), Smolder (ADC, bottom lane), Rakan (support). Aatrox plays your own role, so Aatrox is your direct lane opponent.
  F17 [context]: You died at minute 16.1 in the top lane (the position of a kill is exact in the data; where wards, allies and enemies were is not part of this fact).
  F18 [context]: Summoner spells (the counts cover the whole match, not this fight; when each spell was cast, and whether it was ready in this fight, is not in the data): you (Wukong): Flash (cast 5 times in the whole match) and Smite (cast 15 times in the whole match); Aatrox: Smite (cast 19 times in the whole match) and Flash (cast 5 times in the whole match).
  F19 [context]: Before the first kill, the champions that took part were, on average, level 10.5 and about 5,380 gold on your side (2 champions) and level 10.7 and about 6,662 gold on the enemy side (3) (interpolated). Judged on levels and gold alone, the two sides were about even.
  F20 [context]: Damage to enemy champions. Recorded in this fight's kill events (the data keeps only the last seconds before each death, so damage to champions that survived is mostly missing): you (Wukong) 1,446, Aatrox (your lane opponent) 1,466. From the minute snapshots, between minute 16 and minute 17 (whole minutes, so this can include damage dealt outside this fight): you 253, Aatrox 1,733.
  F21 [context]: Champions that did not take part in this fight (positions are interpolated between minute snapshots), your side: Vel'Koz (mid laner), no death in the 90 seconds before, about 11,900 map units from the fight; Aphelios (ADC, bottom lane), no death in the 90 seconds before, about 7,200 map units from the fight; Thresh (support), no death in the 90 seconds before, about 14,300 map units from the fight; the enemy side: Kassadin (mid laner), no death in the 90 seconds before, about 6,300 map units from the fight; Smolder (ADC, bottom lane), no death in the 90 seconds before, about 13,600 map units from the fight.
  F22 [context]: Objectives taken close to this fight in time (the data does not say where the fight was relative to them): the enemy team took the Riftherald 13 seconds before the first kill; the enemy team took the tower 29 seconds after the first kill; the enemy team took the tower 31 seconds after the first kill.

HINTS (what the rules think matters most, most important first; you may choose differently): F4, F5, F10
```

### NOTE A

**You lost the fight and died alone, but the enemy team was outnumbered.**

- [F4, F5] You died with no teammates nearby and were level 11, while Aatrox was level 12.
- [F10] Aatrox dealt 967 damage to you in the last seconds, while you dealt 113 to Aatrox.

*Verdict:* caught out of position

*Coach's read:* You may have been out of position and took unnecessary risk. The enemy had an advantage in numbers and levels, but your side was not completely outmatched. This fight may have cost your team momentum.

*What you could have done differently:* You could have stayed near your team or a ward to avoid being isolated. You could have waited for a better moment to engage or avoid the fight altogether.

*Check in the clip:* Who engaged first and on whom? / Were you aware of your teammates' positions before the fight? / Was Flash or Smite ready when the fight started?

### NOTE B

**Your side lost this small fight, 0 kills to 2, and you died alone to Aatrox and Udyr in the top lane.**

- [F1, F15] Your side got 0 kills against 2 in a small fight of 2 against 3, and you had 0 kills, 0 assists and 1 death.
- [F3, F4] You died 2 seconds after Pantheon was killed, and no teammate was within 2,500 map units of you.
- [F5, F7] Wukong was level 11 and Aatrox was level 12, and you had about 6,628 gold against about 8,313.
- [F10, F14] Aatrox dealt 967 damage to you and you dealt 113 to Aatrox, and the ultimate of Udyr dealt 571 damage to you before the kill.

*Verdict:* caught out of position

*Coach's read:* Meeting Aatrox and Udyr in the top lane with Pantheon already dead may mean you were caught after the lane was lost, and with no teammate near, the fight turned against you.

*What you could have done differently:* You may have been out of position, and you could have stayed near Pantheon and Aphelios instead of moving into the top lane alone.

*Check in the clip:* Who engaged first, and on whom? / Was Flash ready when Aatrox reached you?

**Better: A / B / TIE**   comment:b
