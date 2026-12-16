"""Tiny Tales of History: hand-written true stories (2026-12-17). One Short = one story, one per day, played in this order.

Only events that the engine's four sets (tower, balloon, ship in harbour, bridge) can really show.
L(text, cam, cast, **opts): cast = "who:n:place:expr" (space separated); opts: sfx=[(word, kind)], react={cast index: [(word, expr)]},
light, mood, side, emo = emoji sticker, plus set keys (alt, roll, ...) = value reached at that line.
"""


def L(text, cam="wide", cast="", **o):
    return dict(text=text, cam=cam, cast=cast, **o)


TALES = [
 dict(key="galloping-gertie-1940", kind="bridge", q="THE BRIDGE THAT DANCED ITSELF TO DEATH", title="The Bridge That Danced Until It Fell 🌉",
  tags=["tacoma narrows", "bridge collapse", "engineering", "history"], src=["https://en.wikipedia.org/wiki/Tacoma_Narrows_Bridge_(1940)"],
  desc="The Tacoma Narrows Bridge opened in July 1940 and collapsed in the wind four months later. Engineers still study the film today.", lines=[
  L("This bridge danced in the wind, and one day it danced itself to death.", "wide", "tourist:3:near:shock", bounce=.25, mood="tense", sfx=[("danced", "creak")], emo="🌬️"),
  L("The Tacoma Narrows Bridge opened in July 1940, in Washington State.", "ground_group", "official:2:near:grin", bounce=.12, sfx=[("opened", "cheer")]),
  L("Workers had already noticed something odd. The road moved up and down.", "top_close", "builder:2:on_tower:nervous", bounce=.25, sfx=[("odd", "whoa")]),
  L("People nicknamed it Galloping Gertie, and drove there just for the ride.", "ground_group", "tourist:3:near:laugh", bounce=.3, sfx=[("ride", "cheer")], emo="🎢"),
  L("Then, on November 7, the wind hit about forty miles per hour.", "wide", "engineer:2:near:nervous", bounce=.45, mood="tense", sfx=[("wind", "rumble")], emo="💨"),
  L("The deck began to twist. One driver had to crawl to safety on his hands and knees.", "top_close", "tourist:1:on_tower:shock", bounce=.6, mood="tense", sfx=[("twist", "creak"), ("crawl", "crack")]),
  L("Minutes later, the middle of the bridge fell into the water.", "wide", "official:2:near:shock", bounce=.6, drop=1, mood="tense", sfx=[("fell", "crash"), ("water", "splash")]),
  L("No person died that day. The only victim was a dog named Tubby, left in a car.", "ground_group", "old:2:near:pained", bounce=0, drop=1, mood="sad", light="golden", emo="🐶"),
  L("Every big bridge since then is tested against the wind, because of Gertie.", "low_hero", "engineer:2:near:smile", drop=1, mood="calm", light="golden")]),

 dict(key="strelzyk-wetzel-balloon-1979", kind="balloon", q="THEY SEWED A BALLOON TO ESCAPE A COUNTRY", title="Two Families Sewed a Balloon to Escape a Country 🎈",
  tags=["east germany", "balloon escape", "cold war", "true story"], src=["https://en.wikipedia.org/wiki/East_Germany_balloon_escape"],
  desc="In September 1979 the Strelzyk and Wetzel families flew from East to West Germany at night in a hot air balloon they had made at home.", lines=[
  L("In 1979, two families escaped a country in a balloon they sewed at home.", "wide", "tourist:2:near:nervous", alt=0, inflate=1, mood="tense", light="golden", emo="🧵"),
  L("They lived in East Germany. The border had fences, guards and mines.", "ground_group", "official:3:near:stern", mood="tense", light="golden", sfx=[("guards", "march")]),
  L("None of them had ever built a balloon. So they read books and tested fabric.", "ground_group", "builder:2:near:neutral", prop="hammer", sfx=[("built", "hammer")], emo="📚"),
  L("Their first flight failed, just before the border. The police started searching.", "ground_low", "official:3:near:stern", inflate=.35, mood="tense", sfx=[("failed", "crash")], emo="🚨"),
  L("So they bought cloth in small pieces, in many towns, and sewed a bigger one.", "ground_group", "tourist:3:near:nervous", inflate=.7, emo="🪡"),
  L("On September 16, at about two in the morning, eight people climbed in.", "top_close", "tourist:3:on_tower:nervous", inflate=1, light="golden", mood="tense", fire=True),
  L("They flew through the dark for around twenty five minutes. Then the balloon sank.", "tele_top", "tourist:3:on_tower:shock", alt=70, drift=30, light="golden", mood="tense", fire=True, sfx=[("sank", "whoa")]),
  L("They landed hard in a field, and did not know which country they were in.", "ground_group", "tourist:2:near:dazed", alt=0, drift=30, light="golden", mood="tense", sfx=[("landed", "crash")], emo="❓"),
  L("Two policemen came. Are we in the West? Yes. All eight were free.", "ground_group", "official:2:near:smile tourist:2:right:laugh", light="golden", mood="triumph", sfx=[("Yes", "cheer")], emo="🎉")]),

 dict(key="gotheborg-1745", kind="ship", q="IT SAILED 30 MONTHS AND SANK AT HOME", title="It Sailed for 30 Months and Sank Right at Home ⚓",
  tags=["gotheborg", "shipwreck", "east india company", "history"], src=["https://en.wikipedia.org/wiki/G%C3%B6theborg_(ship)"],
  desc="In September 1745 the Swedish East Indiaman Götheborg came home from China after about 30 months, and sank at the entrance to its own harbour.", lines=[
  L("This ship survived a trip to China, and then sank in front of its own home.", "wide", "tourist:3:near:shock", roll=0, sink=0, sails=1, emo="🤦"),
  L("The Swedish ship Gotheborg had been away for about thirty months.", "top_close", "builder:3:on_tower:grin", sails=1),
  L("It carried tea, silk and porcelain, worth a fortune.", "top_tight", "official:2:on_tower:smile", sfx=[("porcelain", "clink")], emo="🍵"),
  L("On September 12, 1745, the harbor was finally in sight.", "ground_group", "old:3:near:smile", wave=True, sfx=[("sight", "cheer")], mood="triumph"),
  L("Families were waiting. A local pilot was on board to guide the ship in.", "top_close", "official:1:on_tower:neutral builder:2:on_tower:grin", sfx=[("waiting", "crowd")]),
  L("Then came a terrible crunch. They had hit a rock that everyone knew about.", "wide", "tourist:3:near:shock", roll=14, sink=1, mood="tense", sfx=[("crunch", "crash"), ("rock", "crack")], emo="🪨"),
  L("The ship went down so close to land that boats could reach it quickly.", "wide", "tourist:3:near:pained", roll=24, sink=6, sails=.4, mood="tense", sfx=[("down", "splash")], side=-1),
  L("Here is the good part. Every single sailor survived.", "ground_group", "builder:3:near:relief_open", roll=24, sink=7, sails=.2, mood="triumph", sfx=[("survived", "cheer")], emo="🙌"),
  L("How did they miss a rock they all knew? To this day, nobody can say for sure.", "ground_group", "old:2:near:nervous", roll=24, sink=7, sails=.2, mood="calm", light="golden", emo="🤔")]),

 dict(key="eilmer-flying-monk", kind="tower", q="THE MONK WHO JUMPED OFF A TOWER TO FLY", title="The Monk Who Tried to Fly 1,000 Years Ago 🪽",
  tags=["eilmer", "flying monk", "medieval", "history"], src=["https://en.wikipedia.org/wiki/Eilmer_of_Malmesbury"],
  desc="Early in the 11th century, the English monk Eilmer of Malmesbury made wings and glided from his abbey tower. William of Malmesbury wrote the story down.", lines=[
  L("About a thousand years ago, a monk jumped off a tower. And he flew.", "top_close", "old:1:on_tower:grin", levels=5, emo="🪽"),
  L("His name was Eilmer, and he lived in Malmesbury, in England.", "ground_group", "old:1:near:smile", sfx=[("England", "birds")]),
  L("He had read the old Greek story of a man with wings, and thought: why not?", "ground_group", "old:2:near:whistle", emo="📖"),
  L("So he tied wings to his hands and feet, and climbed the abbey tower.", "top_close", "old:1:on_tower:stern", mood="tense", sfx=[("climbed", "creak")]),
  L("He waited for the wind. Then he jumped.", "top_tight", "old:1:on_tower:shock", mood="tense", sfx=[("jumped", "whoa")], emo="💨"),
  L("It worked! The story says he glided more than two hundred yards.", "ground_group", "tourist:3:near:shock", mood="triumph", sfx=[("worked", "cheer")], emo="😮"),
  L("Then the wind shook him, he panicked, and he crashed. He broke both legs.", "ground_low", "tourist:3:near:pained", mood="tense", sfx=[("crashed", "crash"), ("legs", "oof")]),
  L("Eilmer knew exactly what went wrong. He said: I forgot to make a tail.", "ground_group", "old:1:near:relief", mood="calm", light="golden", emo="💡"),
  L("He was right. Nine hundred years later, real gliders had tails.", "low_hero", "engineer:2:near:grin", mood="triumph", light="golden", emo="✈️")]),

 dict(key="boston-tea-party-1773", kind="ship", q="THE POLITEST RIOT IN HISTORY", title="The Politest Riot in American History 🍵",
  tags=["boston tea party", "american history", "1773", "revolution"], src=["https://www.nps.gov/articles/000/boston-tea-party-in-real-time.htm", "https://www.history.com/articles/boston-tea-party-surprising-facts"],
  desc="On December 16, 1773, protesters threw 342 chests of tea into Boston Harbor, and reportedly swept the decks before they left.", lines=[
  L("They destroyed a fortune in tea, and then they swept the floor.", "top_close", "builder:3:on_tower:whistle", sails=.15, emo="🧹"),
  L("It was December 16, 1773. Three ships full of tea sat in Boston Harbor.", "wide", "tourist:3:near:neutral", light="golden", sails=.15),
  L("The colonists were furious about a tax on tea that they never voted for.", "ground_group", "old:3:near:stern", light="golden", mood="tense", sfx=[("furious", "crowd")], emo="😡"),
  L("That night, dozens of men in disguise marched to the docks.", "ground_low", "builder:4:near:stern", light="golden", mood="march", sfx=[("marched", "march")], emo="🎭"),
  L("They climbed on board and broke open 342 chests.", "top_close", "builder:3:on_tower:stern", prop="hammer", light="golden", mood="tense", sfx=[("broke", "crack"), ("chests", "hammer")]),
  L("For about three hours, they threw all the tea into the water.", "wide", "tourist:3:near:shock", light="golden", mood="tense", sfx=[("water", "splash")], emo="🌊"),
  L("But they were strangely polite. They did not harm the crew or the ships.", "top_tight", "builder:2:on_tower:smile", light="golden", mood="calm"),
  L("One man hid tea in his coat. The others caught him and threw him out.", "ground_group", "builder:3:near:stern", light="golden", sfx=[("caught", "whoa")], emo="🧥"),
  L("Before leaving, they swept the decks. Less than two years later, America was at war.", "low_hero", "official:2:near:nervous", mood="tense", light="golden", sfx=[("war", "rumble")])]),

 dict(key="gonesse-balloon-monster-1783", kind="balloon", q="THE VILLAGE THAT KILLED A BALLOON", title="The Village That Attacked a Balloon With Pitchforks 🎈",
  tags=["first balloon", "gonesse", "1783", "history"], src=["https://en.wikipedia.org/wiki/Jacques_Charles"],
  desc="In August 1783 the first hydrogen balloon flew from Paris to the village of Gonesse, where frightened locals attacked it.", lines=[
  L("In 1783, a French village fought a monster from the sky. It was a balloon.", "ground_group", "builder:3:near:shock", alt=14, mood="tense", emo="👹"),
  L("A scientist named Jacques Charles had filled a balloon with hydrogen gas in Paris.", "wide", "engineer:2:near:grin", alt=0, emo="🧪"),
  L("Nobody was on board. It was only a test, and a huge crowd came to watch.", "crowd_wide", "tourist:5:near:smile", alt=0, sfx=[("crowd", "crowd")]),
  L("It shot up into the clouds, and disappeared.", "ground_group", "tourist:4:near:shock", alt=90, sfx=[("shot", "whoa"), ("disappeared", "cheer")], emo="☁️"),
  L("About forty five minutes later, it came down near the village of Gonesse.", "wide", "old:2:near:nervous", alt=10, drift=8, mood="tense", sfx=[("down", "creak")]),
  L("No one there had ever seen a balloon. It hissed, it moved, and it smelled awful.", "ground_group", "old:3:near:shock", alt=2, drift=8, mood="tense", emo="🤢"),
  L("So the villagers attacked it with pitchforks and knives.", "ground_low", "builder:4:near:stern", alt=0, drift=8, inflate=.6, mood="march", sfx=[("attacked", "hammer"), ("knives", "clink")], emo="🔱"),
  L("Then they tied what was left to a horse, and dragged it through the mud.", "ground_group", "builder:3:near:laugh", inflate=.1, drift=8, mood="triumph", sfx=[("dragged", "march")], emo="🐎"),
  L("After that, the government had to tell people: balloons are not dangerous.", "ground_group", "official:2:near:stern", inflate=.1, drift=8, light="golden", mood="calm", emo="📜")]),

 dict(key="homan-walsh-kite-1848", kind="bridge", q="THE BRIDGE THAT STARTED WITH A KITE", title="A 16-Year-Old's Kite Started This Giant Bridge 🪁",
  tags=["niagara", "kite", "bridge", "true story"], src=["https://history.nebraska.gov/publications/homan-j-walsh-and-kite-helped-build-bridge", "https://www.discoverniagara.org/homan-walsh-and-his-kite"],
  desc="In 1848 Homan Walsh flew a kite across the Niagara Gorge. Its string was the first line of the first Niagara suspension bridge.", lines=[
  L("This giant bridge began with a boy and his kite.", "wide", "engineer:2:near:smile", emo="🪁"),
  L("In 1848, engineers wanted to cross the deep gorge near Niagara Falls.", "ground_group", "engineer:3:near:neutral", sfx=[("Falls", "rumble")]),
  L("But how do you get the first rope across? No boat could do it.", "ground_group", "engineer:2:near:nervous", mood="tense", emo="🤔"),
  L("Someone had an idea. A kite contest, with a cash prize.", "ground_group", "official:2:near:grin", sfx=[("idea", "clink")], emo="💵"),
  L("Homan Walsh was sixteen. His kite flew across, but then the string snapped.", "ground_group", "tourist:1:near:shock", mood="tense", sfx=[("snapped", "crack")]),
  L("Worse, ice stopped the ferry, and he was stuck on the other side for days.", "ground_low", "tourist:1:near:nervous", mood="sad", emo="🧊"),
  L("He got home, repaired the kite, and tried again. This time, it worked.", "ground_group", "tourist:3:near:laugh", mood="triumph", sfx=[("worked", "cheer")], emo="🏆"),
  L("The string pulled a stronger string. Then a rope. Then a steel cable.", "top_close", "builder:3:on_tower:grin", prop="hammer", mood="march", sfx=[("rope", "creak"), ("cable", "hammer")]),
  L("That summer, people walked high above the river, thanks to one kite.", "low_hero", "tourist:3:on_tower:smile", mood="triumph", light="golden", sfx=[("walked", "birds")])]),

 dict(key="big-ben-crack", kind="tower", q="BIG BEN IS BROKEN. LISTEN CLOSELY", title="Big Ben Has Been Cracked Since 1859 🔔",
  tags=["big ben", "london", "bell", "history"], src=["https://en.wikipedia.org/wiki/Big_Ben", "https://www.parliament.uk/bigben"],
  desc="The great bell we call Big Ben cracked in 1859, only months after it began to strike. The crack is still there.", lines=[
  L("The most famous bell in the world is broken. And they never fixed it.", "wide", "tourist:3:near:shock", levels=8, emo="🔔"),
  L("Big Ben is not the tower. It is the giant bell inside, in London.", "top_close", "engineer:2:on_tower:grin", sfx=[("bell", "clink")]),
  L("The first bell cracked while it was being tested. So they melted it down.", "ground_group", "builder:3:near:pained", prop="hammer", mood="tense", sfx=[("cracked", "crack"), ("melted", "hammer")]),
  L("The second one weighed over thirteen tons. Lifting it up took many hours.", "low_hero", "builder:4:near:stern", mood="march", sfx=[("Lifting", "creak")], emo="💪"),
  L("In July 1859, it rang over London for the first time.", "ground_group", "tourist:4:near:laugh", mood="triumph", sfx=[("rang", "clink"), ("time", "cheer")]),
  L("Two months later, it cracked too. The hammer was too heavy.", "top_tight", "engineer:2:on_tower:shock", mood="tense", sfx=[("cracked", "crack")], emo="😱"),
  L("The bell was silent for about four years, while people argued.", "ground_group", "official:3:near:stern", mood="sad", sfx=[("argued", "crowd")], emo="🤫"),
  L("Then came a simple trick. Turn the bell a little, and use a lighter hammer.", "top_close", "engineer:2:on_tower:smile", mood="calm", emo="💡"),
  L("The crack is still there today. That is part of the sound you hear.", "wide", "tourist:3:near:smile", light="golden", mood="triumph", sfx=[("sound", "clink")])]),

 dict(key="darwin-nose-beagle-1831", kind="ship", q="HIS NOSE ALMOST STOPPED SCIENCE", title="Darwin Almost Lost His Trip Because of His Nose 👃",
  tags=["charles darwin", "hms beagle", "science history", "evolution"], src=["https://en.wikipedia.org/wiki/Second_voyage_of_HMS_Beagle"],
  desc="Charles Darwin wrote that Captain FitzRoy nearly rejected him for HMS Beagle because of the shape of his nose.", lines=[
  L("The most important trip in science almost never happened, because of a nose.", "ground_group", "tourist:1:near:nervous official:1:right:stern", sails=.3, emo="👃"),
  L("In 1831, Charles Darwin was twenty two, and had no real job.", "ground_group", "tourist:1:near:whistle", emo="🪲"),
  L("A ship called the Beagle was about to sail around the world.", "wide", "builder:3:near:grin", sails=.4, sfx=[("sail", "creak")]),
  L("The captain, Robert FitzRoy, wanted an educated companion on board.", "top_close", "official:1:on_tower:stern", sails=.4),
  L("But FitzRoy believed he could read a person's character from their face.", "ground_group", "official:2:near:stern", mood="tense", emo="🧐"),
  L("He thought Darwin's nose meant no energy, and no determination.", "ground_group", "tourist:1:near:shock", mood="tense", sfx=[("nose", "whoa")]),
  L("In the end, he liked him anyway. The ship left two days after Christmas.", "wide", "old:3:near:smile", wave=True, sails=1, mood="triumph", sfx=[("left", "cheer")], emo="🎄"),
  L("The trip was planned for two years. It took almost five.", "top_close", "tourist:1:on_tower:dazed builder:2:on_tower:neutral", sails=1, roll=8, sfx=[("five", "splash")], emo="🤮"),
  L("What Darwin saw on that trip changed how we understand all life on Earth.", "low_hero", "tourist:2:near:smile", sails=1, roll=0, mood="triumph", light="golden", emo="🐢")]),

 dict(key="ville-dorleans-norway-1870", kind="balloon", q="THEY LEFT PARIS AND LANDED IN NORWAY", title="They Left Paris by Balloon and Landed in Norway 🇳🇴",
  tags=["siege of paris", "balloon", "norway", "history"], src=["https://www.tekniskmuseum.no/en/news/la-ville-dorleans-airmail", "https://www.smithsonianmag.com/air-space-magazine/youve-got-balloon-mail-145532947/"],
  desc="During the siege of Paris in 1870, mail left the city by balloon. One of them, La Ville d'Orléans, was blown all the way to Norway.", lines=[
  L("Two men left Paris by balloon, and landed in Norway by mistake.", "wide", "tourist:3:near:shock", alt=20, emo="😲"),
  L("It was 1870. An enemy army had surrounded Paris. Nothing could get out.", "ground_group", "warrior:4:near:stern", alt=0, mood="tense", sfx=[("army", "march")]),
  L("Nothing on the ground, anyway. So Paris sent its mail by balloon.", "ground_group", "official:3:near:grin", mood="bright", emo="✉️"),
  L("More than sixty balloons flew out, with around two million letters.", "wide", "tourist:4:near:smile", alt=25, mood="triumph", sfx=[("flew", "cheer")], emo="📬"),
  L("One November night, two men took off with the mail, in the dark.", "top_close", "engineer:2:on_tower:stern", alt=45, light="golden", mood="tense"),
  L("In the morning, they heard waves. They were over the open sea.", "top_tight", "engineer:2:on_tower:shock", alt=80, light="golden", mood="tense", sfx=[("waves", "splash"), ("sea", "whoa")], emo="🌊"),
  L("They threw out a mail bag to stay in the air, and the wind pushed them on.", "tele_top", "engineer:2:on_tower:nervous", alt=110, light="golden", mood="tense", sfx=[("threw", "oof")]),
  L("They came down in deep snow, on a mountain. They had no idea where they were.", "ground_group", "engineer:2:near:dazed", alt=0, mood="sad", sfx=[("down", "crash")], emo="❄️"),
  L("It was Norway, around eight hundred miles from home. And most of the mail was saved.", "ground_group", "engineer:2:near:laugh old:2:right:smile", mood="triumph", light="golden", sfx=[("saved", "cheer")])]),

 dict(key="barnum-elephants-brooklyn-1884", kind="bridge", q="21 ELEPHANTS TESTED THIS BRIDGE", title="Why 21 Elephants Walked Across the Brooklyn Bridge 🐘",
  tags=["brooklyn bridge", "elephants", "barnum", "new york history"], src=["https://en.wikipedia.org/wiki/Brooklyn_Bridge"],
  desc="In May 1884, P. T. Barnum walked 21 elephants over the Brooklyn Bridge. A year earlier a panic on the bridge had killed twelve people.", lines=[
  L("Why did twenty one elephants walk across the Brooklyn Bridge?", "wide", "tourist:3:near:shock", emo="🐘"),
  L("When it opened in 1883, it was the longest suspension bridge in the world.", "low_hero", "official:3:near:grin", mood="triumph", sfx=[("opened", "cheer")]),
  L("But many people were scared. Could it really hold them all?", "ground_group", "tourist:3:near:nervous", mood="tense", sfx=[("scared", "creak")]),
  L("Six days later, someone screamed. The crowd thought the bridge was falling.", "top_close", "tourist:3:on_tower:shock", mood="tense", sfx=[("screamed", "whoa"), ("falling", "rumble")], emo="😱"),
  L("It was not falling. But twelve people died in the panic.", "ground_group", "old:2:near:pained", mood="sad", light="golden"),
  L("The city needed people to trust the bridge again.", "ground_group", "official:2:near:nervous", mood="calm"),
  L("So the circus man Barnum offered to help. He sent in his elephants.", "ground_group", "official:1:near:grin", mood="march", sfx=[("elephants", "march")], emo="🎪"),
  L("On May 17, 1884, twenty one elephants and seventeen camels crossed it.", "wide", "tourist:4:near:laugh", bounce=.04, mood="march", sfx=[("crossed", "march"), ("camels", "rumble")], emo="🐘🐪"),
  L("The bridge did not move. And Barnum got the best advertising in New York.", "low_hero", "official:2:near:laugh", bounce=0, mood="triumph", light="golden", sfx=[("best", "cheer")], emo="🤑")]),

 dict(key="quarantine-forty-days", kind="ship", q="WHY WE SAY QUARANTINE", title="Where Does the Word Quarantine Come From? ⚓",
  tags=["quarantine", "venice", "word origin", "history"], src=["https://en.wikipedia.org/wiki/Quarantine"],
  desc="In 1377 the port of Ragusa made ships from plague areas wait 30 days. Later it became 40, in Italian quaranta, and that gave us quarantine.", lines=[
  L("You have used this word. It is really just the number forty.", "ground_group", "official:2:near:grin", sails=.2, emo="🗣️"),
  L("In the 1300s, a terrible plague was killing people all over Europe.", "ground_group", "old:3:near:pained", mood="sad", light="golden"),
  L("It often arrived by ship. Nobody knew why.", "wide", "tourist:3:near:nervous", sails=1, mood="tense", sfx=[("ship", "creak")], emo="🐀"),
  L("In 1377, the port of Ragusa, now Dubrovnik, made a new rule.", "ground_group", "official:3:near:stern", mood="tense", sails=.2, emo="📜"),
  L("Ships from sick places had to wait. Nobody could come to the city for thirty days.", "top_close", "builder:3:on_tower:nervous", sails=.1, mood="tense"),
  L("If the sailors stayed healthy, they could finally come in.", "top_tight", "builder:2:on_tower:relief", mood="calm", sfx=[("healthy", "birds")], emo="✅"),
  L("Later, the wait grew to forty days. Venice used it too.", "wide", "official:2:near:neutral", light="golden", mood="calm", emo="⏳"),
  L("Forty days in Italian is quaranta giorni. Say it quickly.", "ground_group", "old:2:near:whistle", mood="bright"),
  L("Quaranta. Quarantine. More than six hundred years later, we still use the word.", "low_hero", "tourist:3:near:smile", mood="triumph", light="golden", sfx=[("word", "clink")], emo="💡")]),

 dict(key="beauvais-tower-1573", kind="tower", q="EVERYONE LEFT. THEN THE TOWER FELL", title="Everyone Walked Out. Then the Giant Tower Fell 😳",
  tags=["beauvais cathedral", "tower collapse", "medieval", "history"], src=["https://en.wikipedia.org/wiki/Beauvais_Cathedral"],
  desc="Beauvais Cathedral's huge tower fell on Ascension Day, 30 April 1573, minutes after the crowd had left the building.", lines=[
  L("The crowd walked out of the church. Minutes later, the giant tower fell.", "wide", "tourist:4:near:shock", levels=8, mood="tense", sfx=[("fell", "rumble")]),
  L("The town of Beauvais, in France, wanted the tallest church in the world.", "ground_group", "official:3:near:grin", levels=5, emo="🏆"),
  L("In 1569 they finished a tower that was about five hundred feet high.", "low_hero", "builder:3:near:laugh", prop="hammer", levels=8, mood="triumph", sfx=[("finished", "hammer"), ("high", "cheer")]),
  L("But there was a problem. Part of the church behind it was never built.", "ground_group", "engineer:2:near:nervous", mood="tense", emo="😬"),
  L("So on one side, nothing was holding the tower up. Slowly, it started to lean.", "wide", "engineer:2:near:shock", lean=3, mood="tense", sfx=[("lean", "creak")]),
  L("Experts warned them. Add walls, quickly. But people kept arguing.", "ground_group", "official:2:near:stern engineer:2:right:pained", lean=3.5, mood="tense", sfx=[("arguing", "crowd")]),
  L("On April 30, 1573, everyone left the church in a holiday procession.", "ground_low", "old:4:near:smile", lean=4, mood="march", sfx=[("procession", "march")]),
  L("And then the tower came crashing down, behind them.", "wide", "tourist:4:near:shock", levels=3, lean=0, mood="tense", sfx=[("crashing", "crash")], emo="💥"),
  L("Nobody was killed. They fixed the church, but never built that tower again.", "ground_group", "old:3:near:relief", levels=3, mood="calm", light="golden")]),

 dict(key="first-air-passengers-1783", kind="balloon", q="THE FIRST FLYERS WERE A SHEEP, A DUCK AND A ROOSTER", title="The First Air Passengers Were a Sheep, a Duck and a Rooster 🐑",
  tags=["montgolfier", "first flight", "versailles", "history"], src=["https://en.wikipedia.org/wiki/Montgolfier_brothers"],
  desc="On 19 September 1783 a sheep, a duck and a rooster flew in a Montgolfier balloon at Versailles, in front of the French king.", lines=[
  L("The first passengers to fly in a balloon were a sheep, a duck and a rooster.", "wide", "tourist:3:near:laugh", alt=8, emo="🐑🦆🐓"),
  L("In 1783, the Montgolfier brothers had a big paper and cloth balloon.", "ground_group", "engineer:2:near:grin", alt=0, emo="🎈"),
  L("But nobody knew if a living thing could breathe up there.", "ground_group", "engineer:2:near:nervous", mood="tense", emo="🫁"),
  L("So they chose three animals. The duck already knew how to fly.", "ground_group", "builder:2:near:whistle", emo="🦆"),
  L("On September 19, the king and queen of France came to watch.", "crowd_wide", "official:5:near:smile", mood="triumph", sfx=[("queen", "crowd")], emo="👑"),
  L("The balloon rose over the palace of Versailles, to around fifteen hundred feet.", "wide", "tourist:4:near:shock", alt=60, mood="triumph", sfx=[("rose", "cheer")]),
  L("It flew for about eight minutes, and came down in a forest.", "ground_group", "old:2:near:shock", alt=4, drift=10, mood="tense", sfx=[("down", "creak")], emo="🌳"),
  L("The animals were fine. People found the sheep calmly eating grass.", "ground_group", "official:2:near:laugh", alt=0, drift=10, mood="triumph", sfx=[("fine", "cheer")], emo="🐑🌿"),
  L("Two months later, it was finally safe enough for humans.", "low_hero", "engineer:2:near:grin", alt=0, drift=10, mood="triumph", light="golden")]),

 dict(key="emily-roebling-1883", kind="bridge", q="SHE SAVED THE BROOKLYN BRIDGE", title="The Woman Who Kept the Brooklyn Bridge Alive 🌉",
  tags=["emily roebling", "brooklyn bridge", "women in history", "engineering"], src=["https://en.wikipedia.org/wiki/Emily_Warren_Roebling"],
  desc="When chief engineer Washington Roebling fell ill, his wife Emily carried the Brooklyn Bridge project for over a decade.", lines=[
  L("The boss of the Brooklyn Bridge could not leave his bedroom. So his wife took over.", "wide", "engineer:2:near:shock", emo="🛏️"),
  L("The first chief engineer, John Roebling, died before the work really began.", "ground_group", "old:2:near:pained", mood="sad", light="golden"),
  L("His son Washington took the job. Then he got sick, from working deep under the river.", "ground_group", "engineer:1:near:dazed", mood="tense", sfx=[("sick", "oof")], emo="🤒"),
  L("He could only watch the bridge through a window, with a telescope.", "wide", "builder:3:near:nervous", mood="sad", emo="🔭"),
  L("So Emily Roebling studied engineering, and carried his orders to the workers.", "ground_group", "tourist:1:near:stern builder:2:right:neutral", mood="march", emo="📐"),
  L("She did this for more than ten years. Many thought she was the real designer.", "top_close", "tourist:1:on_tower:smile builder:2:on_tower:grin", mood="march", sfx=[("years", "hammer")]),
  L("In 1883, the bridge was ready. Emily was one of the first to ride across.", "top_tight", "tourist:1:on_tower:grin", mood="triumph", sfx=[("across", "cheer")]),
  L("In her lap sat a live rooster, as a sign of victory.", "ground_group", "tourist:2:near:laugh", mood="triumph", emo="🐓"),
  L("Today, a sign on the bridge carries her name.", "low_hero", "tourist:3:near:smile", mood="calm", light="golden", emo="👏")]),
]

SET_LINE = ("lean", "levels", "sink", "alt", "drift", "inflate", "roll", "sails", "bounce", "drop")


def build(t):
    """tale -> the story dict make_story.py understands (same shape Gemini used to return, one part)."""
    shots, keys = [], {}
    for i, l in enumerate(t["lines"]):
        for k in SET_LINE:
            if k in l: keys.setdefault(k, []).append([i, l[k]])
        cast = []
        for c in l["cast"].split():
            who, n, place, expr = c.split(":")
            g = dict(who=who, n=int(n), place=place, expr=expr)
            if l.get("prop"): g["prop"] = l["prop"]
            if l.get("wave"): g["wave"] = True
            cast.append(g)
        shots.append(dict(line=i, light=l.get("light", "day"), mood=l.get("mood", "bright"), cam=l["cam"], side=l.get("side", 1 if i % 2 == 0 else -1),
                          cast=cast, sfx=[list(x) for x in l.get("sfx", [])]))
    if t["kind"] == "tower": keys["levels_start"] = next((l["levels"] for l in t["lines"] if "levels" in l), 8)
    fire = [[i, i] for i, l in enumerate(t["lines"]) if l.get("fire")]
    if fire: keys["fire"] = fire
    return dict(key=t["key"], kind=t["kind"], q=t["q"], title=t["title"], description=t["desc"], tags=t["tags"] + ["true story", "history shorts"],
                sources=t["src"], bank=None, emo=[l.get("emo") for l in t["lines"]],
                parts=[dict(lines=[l["text"] for l in t["lines"]], set=keys, shots=shots)])
