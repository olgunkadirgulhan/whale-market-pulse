"""Tiny Tales of History: open-sea stories (2026-12-22), directed shot by shot with story/sea.py. Facts checked against the linked sources."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sea import N, X

W = "https://en.wikipedia.org/wiki/"
SEA = [
 dict(key="essex-whale-1820", q="THE WHALE THAT SANK A SHIP", title="The Whale That Sank a Ship 🐋", tags=["essex", "moby dick", "whale", "shipwreck"], src=[W + "Essex_(whaleship)"],
  desc="On November 20, 1820, a sperm whale rammed the whaleship Essex twice and sank it. The story helped inspire Moby-Dick.", lines=[
  N("In 1820, a giant whale attacked a ship. And the ship lost.", X("chase"), ("and", X("sink", hole=1, y=-4)), mood="tense"),
  N("The Essex was a whaling ship from Nantucket. Twenty men, alone in the middle of the Pacific.", X("sail"), ("twenty", X("aerial")), emo="🗺️"),
  N("On November twentieth, they saw something strange. A sperm whale, almost as long as the ship, just floating there. Facing them.", X("deck", cast="sailor:3:nervous", rx=[("strange", "shock")]), ("sperm", X("whale")), ("facing", X("whaleface")), mood="calm", emo="👀", sfx=[("strange", "whoa")]),
  N("Then it dived, and came straight at them.", X("dive"), ("and", X("under")), mood="tense"),
  N("The first hit shook the ship so hard, the men almost fell on their faces.", X("ram"), ("men", X("deck", cast="sailor:4:shock|pained|shock|dazed")), mood="tense", emo="💥", sfx=[("fell", "oof")]),
  N("Then it turned around. And came back, twice as fast.", X("eye"), ("and", X("charge")), mood="tense"),
  N("The second hit smashed the front of the ship wide open.", X("smash"), ("wide", X("hole", hole=1)), mood="tense", emo="💥"),
  N("The whale swam away. The Essex was going down.", X("fluke", ship=1, hole=1), ("essex", X("sink", hole=1)), mood="sad", emo="🌊"),
  N("Twenty men got into three small boats, about two thousand miles from South America.", X("boats"), ("about", X("boatup", sail=0)), mood="sad", emo="🚣"),
  N("Three months later, only eight of them were still alive.", X("boat", light="golden"), ("only", X("boatfar", light="golden")), mood="sad", emo="💔"),
  N("Years later, a young sailor read their story. His name was Herman Melville. And he wrote Moby Dick.", X("deck", light="golden", cast="melville:1:neutral"), ("his", X("face", light="golden", cast="melville:1:smile")), ("and", X("breach", white=1)), mood="calm", emo="📖")]),

 dict(key="poon-lim-raft-1942", q="133 DAYS ALONE ON A RAFT", title="133 Days Alone on a Wooden Raft 🌊", tags=["poon lim", "survival", "world war 2", "ocean"], src=[W + "Poon_Lim"],
  desc="In November 1942 the sailor Poon Lim survived the sinking of his ship and lived alone on a small wooden raft in the South Atlantic for 133 days.", lines=[
  N("This man lived alone on a wooden raft for one hundred and thirty three days.", X("raft", sharks=2, cast="poon:1:nervous"), ("for", X("raftup", cast="poon:1:pained")), mood="tense"),
  N("His name was Poon Lim. In 1942, his ship was hit in the South Atlantic, and sank in about two minutes.", X("raft", cast="poon:1:neutral"), ("in", X("raftfar", light="storm", cast="poon:1:pained")), mood="sad", emo="🚢"),
  N("He swam for two hours. Then he found this raft, only eight feet wide.", X("raftfar", cast="poon:1:pained"), ("then", X("raft", cast="poon:1:relief")), emo="🛟"),
  N("It had some biscuits, chocolate, and a little water. After about two months, the food was gone.", X("raft", cast="poon:1:smile", rx=[("after", "pained")]), ("after", X("raft", m=-1, cast="poon:1:pained", light="golden")), mood="sad", emo="🍫"),
  N("So he took the spring out of his flashlight, and bent it into a fish hook.", X("raft", cast="poon:1:grin"), emo="🔦", sfx=[("spring", "clink")]),
  N("He caught fish and birds, and when it rained, he drank.", X("raft", cast="poon:1:laugh", m=-1), ("when", X("raft", light="storm", cast="poon:1:relief_open")), emo="🎣", sfx=[("rained", "splash")]),
  N("Even the sharks came close to his little raft.", X("raft", sharks=2, cast="poon:1:shock"), mood="tense", emo="🦈"),
  N("Finally, near Brazil, three fishermen picked him up. And he could still walk on his own.", X("raftfar", light="golden", cast="poon:1:pained"), ("and", X("raft", light="golden", mode="stand", cast="poon:1:smile", wave=1)), mood="triumph", emo="🇧🇷"),
  N("People told him it was a world record. He said, I hope no one will ever have to break it.", X("raft", cast="poon:1:neutral", light="golden"), ("he", X("raftup", light="golden", cast="poon:1:pained")), mood="calm")]),

 dict(key="columbus-eclipse-1504", q="HE USED THE MOON TO GET FOOD", title="Columbus Tricked an Island With the Moon 🌕", tags=["columbus", "lunar eclipse", "jamaica", "moon"], src=[W + "March_1504_lunar_eclipse"], ship=dict(flag="es", side="#6b4632", band="#8a5f3f", ports=False, name="CAPITANA"),
  desc="Stranded in Jamaica, Columbus used an astronomer's almanac to predict the lunar eclipse of February 29, 1504, and frightened the islanders into feeding his crew again.", lines=[
  N("In 1504, one man used the moon to trick a whole island.", X("moon", light="night", r0=.1, r1=1), mood="tense"),
  N("Christopher Columbus was stuck in Jamaica. His last ships were too damaged to sail.", X("island"), ("his", X("hole", hole=1)), mood="sad", emo="🏝️"),
  N("At first, the people there gave his crew food. But after six months, they had enough, and they stopped.", X("beach", cast="islander:3:smile"), ("but", X("beach", cast="islander:3:stern", m=-1)), emo="🥭"),
  N("Columbus was hungry. But he had a book, with tables about the sky.", X("deck", cast="admiral:1:nervous sailor:2:pained"), ("but", X("face", cast="admiral:1:whistle", rx=[("sky", "grin")])), emo="📖"),
  N("It said that on February twenty ninth, the moon would go dark.", X("moon", light="night", r1=.25), mood="tense", emo="🌘"),
  N("So he told the island leaders, my God is angry with you. Tonight, he will show it on the moon.", X("beach", cast="admiral:1:stern islander:2:nervous", light="golden"), mood="tense"),
  N("That night, the moon rose. And it slowly turned red.", X("moon", light="night"), ("and", X("moon", light="night", r0=.15, r1=1)), mood="tense", sfx=[("red", "rumble")]),
  N("People were terrified. They ran to the ships with food, and begged him to stop it.", X("beach", cast="islander:4:shock", light="night", red=1, jump=[]), ("they", X("beach", cast="islander:4:pained", light="night", red=1, m=-1)), mood="tense", emo="😱"),
  N("He waited until the eclipse was almost over. Then he said, you are forgiven. And the moon came back.", X("face", light="night", cast="admiral:1:whistle", red=1), ("then", X("face", light="night", cast="admiral:1:smile", red=.6)), ("and", X("moon", light="night", r0=.9, r1=0)), mood="calm", emo="🌕")]),

 dict(key="bounty-bligh-launch-1789", q="THROWN OFF HIS OWN SHIP", title="Thrown Off His Own Ship, He Crossed an Ocean 🚣", tags=["mutiny on the bounty", "captain bligh", "survival", "royal navy"], src=[W + "Mutiny_on_the_Bounty", W + "William_Bligh"], ship=dict(flag="uk", side="#2b3f66", band="#e0b04a", name="BOUNTY"),
  desc="In April 1789 mutineers put Captain William Bligh and 18 loyal men into an open boat. He sailed it 3,618 nautical miles to Timor.", lines=[
  N("In 1789, a crew threw their captain off his own ship, in the middle of the ocean.", X("adrift"), mood="tense"),
  N("The ship was the Bounty. Its strange job was to carry baby breadfruit trees across the world.", X("sail"), ("its", X("deck", cast="sailor:3:smile")), emo="🌱"),
  N("The captain, William Bligh, shouted at everyone. He even accused his officer of stealing coconuts.", X("face", cast="mate:1:stern"), ("he", X("deck", cast="mate:1:stern sailor:2:nervous")), emo="🥥"),
  N("One morning, that officer had enough. Armed men woke Bligh, and took the ship.", X("deck", light="golden", cast="sailor:4:stern"), ("armed", X("deck", light="golden", cast="mate:1:shock sailor:3:stern", m=-1)), mood="tense", emo="⚔️", sfx=[("took", "crowd")]),
  N("They put him in a small open boat, with eighteen loyal men, and very little food.", X("adrift"), mood="sad"),
  N("The nearest safe port was more than three thousand six hundred nautical miles away.", X("boatup"), mood="tense", emo="🧭"),
  N("So Bligh gave each man a tiny piece of bread a day, and sailed. Through storm after storm.", X("boat", cast="mate:1:stern sailor:3:pained"), ("through", X("boat", light="storm", cast="mate:1:stern sailor:3:shock")), mood="tense", emo="🍞"),
  N("After forty seven days, they reached Timor.", X("boatfar", light="golden", cast="mate:1:relief sailor:2:laugh"), mood="triumph", sfx=[("reached", "cheer")]),
  N("He lost only one man, on an island at the start. Bligh was a difficult boss. But what a sailor.", X("beach", light="golden", cast="mate:1:neutral sailor:2:smile"), ("but", X("boatup", light="golden")), mood="calm", emo="⛵")]),

 dict(key="ann-alexander-whale-1851", q="A WHALE SANK THIS SHIP TOO", title="It Happened Again: Another Whale Sank a Ship 🐋", tags=["ann alexander", "whale", "moby dick", "shipwreck"], src=[W + "Ann_Alexander_(ship)"], ship=dict(name="ANN ALEXANDER", side="#3c4a3a", band="#efe6d0"),
  desc="On August 20, 1851, a sperm whale destroyed two whaleboats and then sank the whaleship Ann Alexander, in the same year Moby-Dick was published.", lines=[
  N("A whale sank a ship in 1820. Nobody thought it could happen twice.", X("smash"), ("nobody", X("sail")), mood="tense"),
  N("Thirty one years later, the Ann Alexander was hunting whales in the same ocean.", X("bow"), ("in", X("aerial")), emo="🗺️"),
  N("One boat put a harpoon in a huge sperm whale. The whale turned, and crushed the boat in its jaws.", X("whale"), ("turned", X("boatsmash")), mood="tense", emo="💥"),
  N("The captain rescued the men, and tried again. So the whale broke the second boat, too.", X("deck", cast="mate:1:stern sailor:2:pained"), ("so", X("boatsmash", m=-1)), mood="tense"),
  N("Now it was one angry whale, against one ship.", X("eye"), mood="tense", emo="😠"),
  N("It came at them at about seventeen miles an hour. And hit them below the water.", X("charge"), ("and", X("smash")), mood="tense"),
  N("The crew had to leave the ship. Two days later, another ship found them, all alive.", X("boats"), ("two", X("far", light="golden")), mood="triumph", emo="🙌", sfx=[("alive", "cheer")]),
  N("Five months later, sailors caught a weak old whale. There were pieces of a ship stuck in its head.", X("whale", light="golden"), ("there", X("whaleface", light="golden")), mood="sad", emo="🪵"),
  N("And that same year, a new book came out. It was called Moby Dick.", X("deck", cast="melville:1:smile"), ("it", X("breach", white=1)), mood="calm", emo="📖")]),

 dict(key="endurance-shackleton-1915", q="THE ICE ATE THEIR SHIP", title="The Ice Crushed Their Ship. All 28 Came Home ❄️", tags=["shackleton", "endurance", "antarctica", "survival"], src=[W + "Endurance_(1912_ship)", W + "Voyage_of_the_James_Caird"], ship=dict(flag="uk", name="ENDURANCE", side="#2a2632", band="#3a3644", ports=False), set=dict(ice=True),
  desc="Ernest Shackleton's ship Endurance was crushed by Antarctic ice in 1915. After an open boat voyage to South Georgia, every man on board was rescued.", lines=[
  N("This ship was slowly crushed by ice, at the bottom of the world.", X("icecrush"), mood="tense"),
  N("In 1915, Ernest Shackleton was trying to cross Antarctica. But the sea froze around his ship.", X("floe", cast="fur:1:smile", roll=0), ("but", X("iceup")), emo="🧊"),
  N("The Endurance was stuck for months. The men played football on the ice, and waited.", X("ice"), ("men", X("floe", cast="fur:4:laugh|grin|smile|laugh", roll=0, jump=[])), emo="⚽", sfx=[("football", "cheer")]),
  N("Then the ice began to push. The wood screamed. And the ship broke.", X("ice", roll=5, light="storm"), ("wood", X("icecrush", light="storm")), mood="tense", emo="💥"),
  N("In November, it sank. Twenty eight men were alone on the ice. No radio. No help.", X("icesink"), ("twenty", X("floe", cast="fur:4:shock|pained|nervous|pained", ship=0)), mood="sad", emo="💔"),
  N("Months later, they reached a small, empty island in their boats. But nobody would ever look there.", X("floe", cast="fur:3:pained|dazed|nervous", ship=0, light="golden"), mood="sad", emo="🏔️"),
  N("So Shackleton took five men, and one small boat, across the wildest ocean on Earth.", X("boat", light="storm", cast="fur:4:stern|nervous|pained|stern"), ("across", X("boatfar", light="storm", cast="fur:3:shock")), mood="tense", emo="🌊"),
  N("He made it. And then he went back for the others.", X("boatfar", light="golden", cast="fur:3:relief"), mood="triumph", sfx=[("back", "cheer")]),
  N("Every one of the twenty eight men came home. And in 2022, the ship was found, almost perfect, three thousand meters down.", X("floe", cast="fur:4:laugh|smile|laugh|grin", ship=0, wave=1), ("and", X("icesink", light="night")), mood="calm", emo="🙌")]),

 dict(key="lind-scurvy-lemons-1747", q="THE LEMON THAT SAVED SAILORS", title="How Two Oranges and a Lemon Saved the Navy 🍋", tags=["james lind", "scurvy", "medicine", "royal navy"], src=[W + "James_Lind"], ship=dict(flag="uk", name="SALISBURY", side="#5a3b2a", band="#e0b04a"),
  desc="In May 1747 ship surgeon James Lind tested six treatments on twelve sailors with scurvy aboard HMS Salisbury. The pair who ate citrus recovered best.", lines=[
  N("For centuries, the biggest killer at sea was not storms, or pirates. It was no fruit.", X("sail", light="storm"), ("it", X("deck", cast="sick:3:pained|dazed|pained")), mood="tense"),
  N("After months of dry biscuits, sailors got weak. Their gums bled. Their teeth fell out.", X("deck", cast="sick:4:pained|dazed|pained|nervous", m=-1), mood="sad", emo="🦷"),
  N("It was called scurvy, and nobody could agree on the cure.", X("aerial"), mood="sad", emo="🤷"),
  N("In 1747, a ship's doctor, James Lind, had a simple idea. Test it.", X("face", cast="doctor:1:neutral", rx=[("test", "grin")]), emo="💡"),
  N("He took twelve sick sailors, and made six pairs. Every pair got the same food, plus one different cure.", X("deck", cast="doctor:1:smile sick:3:nervous"), ("every", X("deck", cast="sick:2:nervous", m=-1)), emo="🧪"),
  N("Cider. Acid. Vinegar. Even sea water.", X("deck", cast="sick:2:whistle"), ("vinegar", X("deck", cast="sick:2:shock", m=-1)), emo="🤢", sfx=[("acid", "oof")]),
  N("One lucky pair got two oranges and a lemon, every day.", X("deck", cast="sailor:2:grin", light="golden"), emo="🍋"),
  N("Within a week, those two were almost healthy. The others were still sick.", X("deck", cast="sailor:2:laugh", jump=[]), ("others", X("deck", cast="sick:4:pained|dazed|pained|dazed", m=-1)), mood="triumph", emo="💪", sfx=[("healthy", "cheer")]),
  N("The navy still needed more than forty years to give lemon juice to everyone. But the lemon had won.", X("far"), ("but", X("sail", light="golden", e="laugh")), mood="calm", emo="⚓")]),

 dict(key="mocha-dick-1838", q="THE REAL WHITE WHALE", title="Moby Dick Was Real. His Name Was Mocha Dick 🐋", tags=["mocha dick", "moby dick", "white whale", "whale"], src=[W + "Mocha_Dick"],
  desc="Mocha Dick was a white sperm whale near Mocha Island, Chile. He is said to have survived about 100 fights with whalers before he was killed in 1838.", lines=[
  N("Moby Dick was real. And his real name was even stranger.", X("breach", white=1), mood="tense"),
  N("Sailors called him Mocha Dick. A giant white whale, near the island of Mocha, in Chile.", X("deck", cast="old:1:neutral sailor:2:nervous"), ("a", X("whale", white=1)), emo="🇨🇱"),
  N("He was about seventy feet long, white as wool, with barnacles all over his head.", X("whaleface", white=1), emo="📏"),
  N("Most of the time, he was calm. He even swam next to ships.", X("whale", white=1, light="golden"), mood="calm", emo="😌"),
  N("But if you attacked him, he fought back.", X("eye", white=1), ("he", X("boatsmash", white=1)), mood="tense", emo="💥"),
  N("People say he survived a hundred fights with whalers.", X("charge", white=1), mood="tense", emo="💯"),
  N("In 1838, hunters attacked a mother whale and her calf. Mocha Dick came to help her.", X("boats", e="stern"), ("mocha", X("under", white=1, ship=0)), mood="sad", emo="💔"),
  N("It was his last fight. They found twenty old harpoons in his body.", X("fluke", white=1), ("they", X("deck", cast="sailor:3:shock|pained|neutral")), mood="sad"),
  N("A writer told his story in a magazine. Twelve years later, the world met Moby Dick.", X("face", cast="melville:1:smile", light="golden"), ("twelve", X("breach", white=1)), mood="calm", emo="📖")]),

 dict(key="blackbeard-medicine-1718", q="THE PIRATE WHO WANTED MEDICINE", title="Blackbeard's Strangest Ransom: A Box of Medicine 🏴‍☠️", tags=["blackbeard", "pirates", "charleston", "queen anne's revenge"], src=[W + "Blackbeard"], ship=dict(flag="pirate", name="QUEEN ANNE'S", side="#2a2230", band="#8f2f36"),
  desc="In May 1718 Blackbeard blockaded Charles Town, South Carolina, and took hostages. His demand was a chest of medicine.", lines=[
  N("The scariest pirate in the world once took a whole city hostage. He did not ask for gold.", X("bow", light="storm", e="stern"), ("he", X("face", light="storm", cast="blackbeard:1:stern")), mood="tense"),
  N("This is Blackbeard. In battle, he put burning ropes under his hat, so his face was full of smoke.", X("face", cast="blackbeard:1:grin"), emo="🔥", sfx=[("burning", "whoa")]),
  N("In May 1718, his ships blocked the harbor of Charles Town, in Carolina.", X("aerial"), emo="🏴‍☠️"),
  N("For days, every ship that tried to pass was stopped and robbed. About nine of them.", X("bow"), ("about", X("deck", cast="pirate:4:laugh|grin|laugh|grin")), mood="march", sfx=[("robbed", "clink")]),
  N("He took important people from the city, and sent a message. Give me what I want, or I will send you their heads.", X("deck", cast="blackbeard:1:stern tourist:2:shock"), ("give", X("face", cast="blackbeard:1:stern")), mood="tense", emo="✉️"),
  N("And what did he want? A box of medicine.", X("face", cast="blackbeard:1:neutral", rx=[("box", "whistle")]), emo="💊"),
  N("His crew was probably very sick. And pirates do not have a doctor on every corner.", X("deck", cast="sick:4:pained|dazed|pained|dazed"), emo="🤒"),
  N("Days went by. At last, the box arrived.", X("far", light="golden"), ("last", X("deck", light="golden", cast="blackbeard:1:laugh pirate:2:laugh")), mood="triumph", sfx=[("arrived", "cheer")]),
  N("Blackbeard let everyone go. But first, he took their fancy clothes.", X("deck", cast="tourist:3:relief"), ("but", X("sail", e="laugh")), mood="calm", emo="👔")]),

 dict(key="endeavour-reef-1770", q="THEY THREW THE CANNONS OVERBOARD", title="Captain Cook Hit the Great Barrier Reef 🪸", tags=["captain cook", "endeavour", "great barrier reef", "australia"], src=[W + "HMS_Endeavour"], ship=dict(flag="uk", name="ENDEAVOUR", side="#7a5230", band="#2f4a78", ports=False),
  desc="On June 11, 1770, HMS Endeavour struck the Great Barrier Reef. The crew threw 40 to 50 tons overboard and plugged the leak with an old sail.", lines=[
  N("In the middle of the night, this ship crashed into something nobody knew was there.", X("reef", light="night"), mood="tense"),
  N("It was June 1770. Captain James Cook was sailing along the coast of Australia.", X("sail"), ("captain", X("face", cast="mate:1:smile")), emo="🧭"),
  N("He had just found the Great Barrier Reef. With the bottom of his ship.", X("aerial"), ("with", X("hole", hole=1)), emo="🪸", sfx=[("bottom", "crack")]),
  N("The ship was stuck, water was coming in, and land was far away.", X("deck", cast="mate:1:nervous sailor:3:shock", roll=6), mood="tense", emo="💧"),
  N("So Cook gave a strange order. Throw everything overboard. Even the cannons.", X("face", cast="mate:1:stern"), ("throw", X("heave")), mood="tense"),
  N("About forty to fifty tons went into the sea. And still, the ship did not move.", X("heave", m=-1), ("and", X("deck", cast="sailor:4:pained|dazed|pained|nervous", roll=6)), mood="tense", emo="😩"),
  N("After almost a full day, a high tide lifted it free. But now the leak got worse.", X("far", light="night"), ("but", X("hole", hole=1, light="night")), mood="tense", emo="🌙"),
  N("They pulled an old sail, covered in wool, under the ship. The water pushed it into the hole, like a plug.", X("deck", cast="sailor:4:stern"), ("water", X("hole", hole=1)), emo="🧵"),
  N("It worked. And two hundred years later, divers found those cannons, still on the reef.", X("sail", light="golden", e="laugh"), mood="triumph", emo="🤿", sfx=[("worked", "cheer")])]),

 dict(key="magellan-eighteen-1522", q="270 LEFT. 18 CAME BACK.", title="270 Men Left. Only 18 Came Back 🌍", tags=["magellan", "elcano", "first circumnavigation", "victoria"], src=[W + "Magellan_expedition"], ship=dict(flag="es", name="VICTORIA", side="#6b4632", band="#a8743f", ports=False),
  desc="Magellan's fleet of five ships left Spain in 1519 with about 270 men. In 1522 one ship, the Victoria, came home with 18, after the first voyage around the world.", lines=[
  N("Two hundred and seventy men left. Eighteen came back. And they had gone around the whole world.", X("bow"), ("eighteen", X("deck", cast="sailor:3:dazed|pained|dazed")), ("they", X("aerial")), mood="tense"),
  N("In 1519, Ferdinand Magellan left Spain with five ships, to find a new way to the spice islands.", X("face", cast="admiral:1:neutral"), ("with", X("sail")), emo="🌶️"),
  N("He found a passage at the bottom of South America. Behind it was an ocean so calm, he named it the Pacific.", X("far", light="storm"), ("behind", X("far", light="golden")), mood="calm", emo="🌅"),
  N("But he thought it was small. It took more than three months to cross.", X("face", cast="admiral:1:grin", rx=[("took", "shock")]), ("took", X("aerial")), emo="📅"),
  N("The food was gone. They ate old biscuit dust, sawdust, and leather from the ship.", X("deck", cast="sick:4:pained|dazed|pained|dazed"), mood="sad", emo="🥾"),
  N("Then, in the Philippines, Magellan was killed in a battle.", X("island", light="golden"), mood="sad", emo="⚔️"),
  N("The men went on without him. They filled the ships with spices, and turned for home.", X("deck", cast="sailor:4:stern"), ("they", X("bow", light="golden")), mood="march", emo="📦"),
  N("In September 1522, one ship came back. Just one. The Victoria.", X("far"), ("just", X("sail", e="dazed")), mood="calm"),
  N("On board were eighteen thin men. The first people known to sail all the way around the Earth.", X("deck", cast="sick:4:relief|smile|relief|smile", light="golden"), ("the", X("aerial", light="golden")), mood="triumph", emo="🌍", sfx=[("first", "cheer")])]),
]
for t in SEA: t["kind"] = "sea"
