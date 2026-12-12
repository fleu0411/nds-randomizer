NDS True Random Randomizer v0.4.4
=================================
Black 2 / White 2 are the supported, tested games. Everything marked
EXPERIMENTAL below works in my code checks but has not been fully play-tested yet: keep a backup
of your ROM and save files, and please report anything odd.

Game support
  Black 2 / White 2 (US) + hacks built on them (Boundless Black 2 v1.0.9 tested)   SUPPORTED
    wild true random, starters, trainers, moves, shops, abilities, Pokemon data, QoL options
  Black / White                                                                     EXPERIMENTAL
    wild true random, starters, trainers, moves, shops, abilities, Pokemon data
    (fastest text not available yet)
  HeartGold / SoulSilver                                                            EXPERIMENTAL
    wild true random, random starters, trainers + difficulty, Pokemon data QoL (EXP/catch/eggs)
  Platinum, Diamond / Pearl                                                         EXPERIMENTAL
    wild true random, random starters [untested in game], trainers + difficulty, Pokemon data QoL
  Options that a game doesn't support yet are skipped with a note in the log.

What it does
  * Wild encounters: true random by default. Every wild battle rolls a uniform 1-in-N pick over every
    valid species at the moment of the encounter (no shuffle deck, repeats allowed), levels from the
    original tables. Turn it off with the "Universal true-random wild encounters" checkbox on the
    Wild tab, or --no-wild / --set wild=false on the command line, to keep the original tables.
    Optional filters (off by default, and only while the hook is on): exclude legendaries, limit generations.
  * Trainers: random teams (fully random / similar strength / same type, keep or strip movesets,
    legendaries on/off, generation limit, rival follows your starter, remove items, level change %
    from -50% to +100%, "random trainer classes" = any trainer may use any species).
  * Difficulty tab (off / Normal by default):
      Easy    trainers -10% levels, IVs 0, no trainer items
      Hard    +10% levels; gym leaders / Elite Four / Champion get 6 Pokemon, perfect IVs, held
              items, smarter AI
      Brutal  +20% levels, perfect IVs and smarter AI for everyone, bosses also get 2 Full Restores
              (and good natures in Gen 4; Gen 5 natures can't be set per trainer Pokemon)
      Boss rush (bosses at Brutal, everyone else at Easy), gym type lock (random gym teams keep the
      leader's type), rival scaling (rival team grows by one each battle up to 6), boss natures (Gen 4).
  * Starters: 3 random species (filters) or pick your own; starter screen picture/name/cry/caption
    updated. Hidden in the result unless you tick "Show the starters".
  * Moves tab (off by default): random level-up moves, random TM moves, 4 moves from Lv 1, a good
    damaging move for starters (power setting), same-type bias %. Game-breaking moves can be banned.
  * Pokemon tab (off by default): trade evolutions without trading, every Pokemon learns every TM/HM,
    random abilities.
  * Shops (off by default): random mart items; Poke Balls/healing marts kept, Master Ball and key
    items banned.
  * QoL tab (off by default): fastest text (Black 2/White 2), always run (no Running Shoes needed),
    EXP multiplier, catch-rate multiplier, very fast egg hatching, Rare Candy + evolution stones in
    marts (Black 2/White 2), shiny chance multiplier (up to x32, about 1 in 257) [untested],
    starting money for a new game (Gen 4) [untested], spoiler log.
    In Gen 4 the EXP multiplier is capped by the game's 1-byte EXP field (255), so strong Pokemon
    gain less than the full multiplier there; the log says how many species were capped.
  * Seed + presets: same input ROM + seed + settings = same output. Save preset... / Load preset...
    store every setting in a .json (bundled presets in the presets folder).
  * Items tab (off by default): item finder randomizer - shuffles what item balls on the ground give
    (TMs/HMs, key items, mail and the Master Ball stay put). B2W2, BW, Platinum, D/P. [untested in game]
  * Static encounters (Items tab, off by default): fixed wild battles (legendaries, Volcarona, Musharna,
    Drifloon...) get a new species - legendary -> random legendary, others -> similar strength. Story
    legendaries are kept unless you tick the extra box. The overworld sprite stays the original.
    B2W2, BW, Platinum, D/P. Listed in the spoiler log. [untested in game]
  * Stats/Types tab (off by default): base stats shuffled or randomized +/- % (totals kept), random
    types (single stays single), random evolutions (same method/level, similar strength), random TM
    compatibility (same count, HMs kept), random wild held items. [untested in game]
    Full TM compatibility now also works on Gen 4.
  * Gen 4 options (checked on Platinum): new saves start with battle animations OFF; Nuzlocke
    "battle style always Set".
  * Spoiler log is now readable text: game, seed, settings code, everything changed, evolutions,
    then the full settings as JSON.
  * Settings code: "Copy settings code" puts every setting + the seed in one short NDSR1-... string
    (with a checksum) you can paste in chat; "Paste code" loads it. CLI: --code NDSR1-...

Not play-tested yet (marked [untested] / EXPERIMENTAL; code-checked only)
  * Platinum / Diamond / Pearl starters, shiny multiplier, starting money,
    all Gen 4 trainer/difficulty options, Black/White difficulty options, always run in game,
    Rare Candy/stones in marts, EXP/catch/egg multipliers in game, the Black/White Pokedex
    scene after picking a starter. Tested in game: B2W2 + Boundless wild/starters/trainers/fastest
    text, Black/White starters + rival battle, HeartGold wild + starters.
  * Drag a .nds onto NDSRandomizer.exe to open it directly.

Not changed: DexNav, Hidden Grottos, gift Pokemon, roaming Pokemon, HG/SS static encounters.

Not offered (and why)
  * Skip intro: the intro is where you pick your name and look; skipping it would leave them unset.
  * Starting items, Nuzlocke dupes clause and badge level caps: these need new game code inside the
    battle/bag systems; not safe enough without in-game testing on every game.

How to use
  1. Double-click NDSRandomizer.exe (Windows may warn about an unknown publisher: More info -> Run anyway).
  2. Browse for your .nds (or drag it onto the exe), choose options, click Randomize!
  3. Start a NEW game with the new .nds (old saves keep the old starter).
  The tool refuses a ROM that was already randomized: always use the original ROM as input.

Command line
  ndsrandomizer-cli.exe -i "C:\path\black2.nds" -o out.nds --seed 1234
  ndsrandomizer-cli.exe -i in.nds --info                 (detect the game only)
  ndsrandomizer-cli.exe -i in.nds -o out.nds --preset mypreset.json
  ndsrandomizer-cli.exe -i in.nds -o out.nds --difficulty hard --rival-scaling --exp 2 --catch 2
  ndsrandomizer-cli.exe -i in.nds -o out.nds --shiny 8 --money 20000
  ndsrandomizer-cli.exe -i in.nds -o out.nds --code NDSR1-...
  ndsrandomizer-cli.exe -i in.nds -o out.nds --no-wild   (original wild tables; other options still apply)
  ndsrandomizer-cli.exe --help                           (all options; --set key=value sets any preset key, including wild=false)

Notes
  * Online/co-op tools that check the ROM's SHA1 will see a modified ROM (same seed+settings = same SHA1).
  * No game files (ROMs or ROM data) are included in this tool. The icon and banner are drawn in code.

v0.4.0 - basics check (seed 5 test builds)
  Platinum: starters, rival, wilds verified in game. Briefcase now shows the random starters + their types.
  Diamond: starters + wilds verified in game; trainers/rival checked in the ROM data. Pearl: same code as Diamond.
  Black 2 / White 2 / Boundless: wilds, starters, trainers verified in game (earlier versions).
  Black: starters + rival verified in game. White: same code as Black (still marked UNTESTED).
  HeartGold: wild roll tested on the emulated CPU, starter screen checked; SoulSilver same code (still marked UNTESTED).

v0.4.1
  Starter draft (off by default; Platinum, Diamond, Pearl): 6 starters. Hold L while the briefcase opens to see the
    other 3; the prompt text names both. Rival teams follow only the normal 3 (a draft pick gives the rival's default team).
  Perfect starter IVs (off by default; Platinum, Diamond, Pearl): all 31. Also applies to other gift Pokemon from scripts.
  EXP multiplier: in Gen 4 base EXP is one byte, so big multipliers are capped at 255 for many species.
  CLI: --set starter_draft=true --set starter_perfect_ivs=true

v0.4.2
  Perfect starter IVs now also in Black, White, Black 2, White 2 and Boundless (other gift Pokemon from scripts too).
  Not available in HeartGold/SoulSilver.

v0.4.3 - shiny crash check
  Shiny boost tested in the emulator: White 2 (x32 build, 30 wild battles forced shiny, incl. the sparkle
  animation and running away), Platinum and Boundless: no crash caused by the shiny boost was found.
  One Boundless battle (vs a shiny Centiskorch) froze once in a long run but did not repeat with the same
  species shiny or normal, so it looks like a rare Boundless-side issue. Save often in Boundless.
  If a crash happens again, note the game, the Pokemon and what you pressed, and keep the save.

v0.4.4
  The universal true-random wild hook can be turned off. It is on by default, so older presets and
  settings codes behave as before. Off skips only that hook: starters, trainers, moves, shops, and
  QoL options still apply. The Windows zip published as v0.4.3 does not include this switch; a new
  release build is required before the downloadable exe matches this file.
