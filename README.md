# NDS Randomizer

A Windows randomizer for Pokémon Nintendo DS games. Wild encounters are **true-random by default**: at the moment of each encounter the game rolls a uniform 1-in-N pick over every valid species, instead of shuffling a fixed deck. Uncheck **Universal true-random wild encounters** on the Wild tab, or pass `--no-wild`, to leave the original encounter tables in place.

**Source version: v0.4.4.** The Windows zip you can download today is still **[v0.4.3](https://github.com/fleu0411/nds-randomizer/releases/latest/download/NDSRandomizer-v0.4.3-win64.zip)** ([all releases](https://github.com/fleu0411/nds-randomizer/releases)). That build always applies the wild hook. A new Windows `.exe` release is required before the download includes the toggle.

Project site: [https://fleu0411.github.io/nds-randomizer/](https://fleu0411.github.io/nds-randomizer/)

No ROMs or ROM data are included. You must supply your own legally dumped `.nds` file. This project is a fan-made tool and is not affiliated with Nintendo, Game Freak, or The Pokémon Company.

## Supported games

| Game | Notes |
| --- | --- |
| Pokémon Black / White | US dumps |
| Pokémon Black 2 / White 2 | US dumps |
| Pokémon Boundless (Black 2 hack, v1.0.9 tested) | Same family as Black 2 / White 2 |
| Pokémon HeartGold / SoulSilver | US dumps |
| Pokémon Platinum | US dumps |
| Pokémon Diamond / Pearl | US dumps |

## Headline features

- **True-random wild encounters** — on by default, rolled at encounter time (uniform 1/N, repeats allowed). Turn them off on the Wild tab or with `--no-wild` / `--set wild=false` to keep the original tables. Levels come from the original tables. Optional filters can exclude legendaries or limit generations, and they apply only while the hook is on (the legendary filter is not available in Platinum, Diamond, or Pearl; see known limits).
- **Random starters** — three random species, or pick your own. The starter screen art, name, cry, and caption are updated. Starters stay secret unless you tick “Show the starters.” Platinum, Diamond, and Pearl also have an optional **starter draft** (six choices; hold L as the briefcase opens to see the other three).
- **Random trainers** — fully random, similar strength (BST), or same type; keep or strip moves; legendaries on or off; rival can follow your starter; level slider from −50% to +100%.
- **Difficulty** — Easy, Normal, Hard, Brutal, plus a boss-rush mix. Optional gym type lock, rival scaling, and (in Gen 4) good natures for bosses.
- **Moves, abilities, and Pokémon data** — random level-up and TM moves (with a guaranteed good damaging starter move and a same-type bias), trade evolutions without trading, all TMs learnable, random abilities, plus optional stat/type/evolution tweaks.
- **Shops and field items** — random mart inventories (Poké Balls and healing stay in their marts; Master Ball and key items stay banned), Rare Candy and evolution stones in marts (Black 2 / White 2 / Boundless), and an item-ball shuffle (not HeartGold / SoulSilver).
- **Quality of life** — fastest text (Black 2 / White 2 / Boundless), always run, EXP and catch-rate multipliers, faster eggs, shiny-chance boost, perfect starter IVs (not HeartGold / SoulSilver), battle animations off and Set mode on new Gen 4 saves, a spoiler log, presets, and a copy/paste settings code.

## How to use

You must bring your own legally obtained `.nds` dump. This tool never ships game files.

1. Download the [latest Windows zip](https://github.com/fleu0411/nds-randomizer/releases/latest/download/NDSRandomizer-v0.4.3-win64.zip) and unzip it.
2. Double-click `NDSRandomizer.exe`. Windows may warn about an unknown publisher: choose **More info** → **Run anyway**.
3. Drag your `.nds` onto the window (or use Browse), choose options, and click **Randomize!**. True-random wilds stay on unless you turn them off on the Wild tab. The v0.4.3 Windows zip does not have that switch yet.
4. Start a **new game** on the randomized ROM. Old saves keep the old starter and other story state.

The tool refuses a ROM that was already randomized. Always use a clean original dump as input.

### Command line

The zip also includes `ndsrandomizer-cli.exe`:

```text
ndsrandomizer-cli.exe -i "C:\path\black2.nds" -o out.nds --seed 1234
ndsrandomizer-cli.exe -i in.nds --info
ndsrandomizer-cli.exe -i in.nds -o out.nds --preset presets\hard.json
ndsrandomizer-cli.exe -i in.nds -o out.nds --difficulty hard --rival-scaling --exp 2 --catch 2
ndsrandomizer-cli.exe -i in.nds -o out.nds --no-wild
ndsrandomizer-cli.exe -i in.nds -o out.nds --code NDSR1-...
ndsrandomizer-cli.exe --help
```

`--set key=value` can set any preset key, for example `--set starter_perfect_ivs=true` or `--set wild=false`. `--no-wild` turns the true-random wild hook off after a preset or `--set`.

### Running from source

Python 3.10+ with Tk (the standard `tkinter` package) is enough. There are no required third-party packages.

```text
python NDSRandomizer.py
python ndsrandomizer_cli.py -i in.nds -o out.nds --seed 1234
```

The Windows `.exe` files in the release are built with PyInstaller 6 under Python 3.12 (`--onefile`, windowed GUI and console CLI).

## Known limits

- In **Platinum, Diamond, and Pearl**, the wild-encounter hook does not have room for a legendary filter, so legendaries can appear in the wild while true-random wilds are on.
- **Perfect starter IVs** are not available in HeartGold or SoulSilver. On the games that support it, the same patch also gives perfect IVs to other story gift Pokémon.
- **Fastest text** is Black 2 / White 2 / Boundless only, not Black or White.
- **Field-item and static-encounter** randomizers are not available in HeartGold or SoulSilver.
- **Starter draft** (six choices) is Platinum, Diamond, and Pearl only.
- In Gen 4, the EXP multiplier is capped by the game’s 1-byte EXP field (255), so some strong species gain less than the full multiplier. The log reports how many were capped.
- In **Boundless**, one rare freeze was seen as a shiny battle started (a Centiskorch). It did not repeat with the same species, shiny or not, and may be a quirk of the hack rather than the shiny boost. Save often in Boundless.
- Not offered (and why): skip intro would leave your name and look unset; starting items, a Nuzlocke dupes clause, and badge level caps need battle/bag hooks that are not safe enough to ship yet.
- Online or co-op tools that check a ROM’s SHA-1 will see a modified file. The same input ROM, seed, and settings produce the same output.

## Disclaimer

This project includes **no ROMs, no ROM data, and no Nintendo artwork**. You must use a dump you are legally allowed to have. NDS Randomizer is an unofficial fan project and is not affiliated with, endorsed by, or associated with Nintendo, Game Freak, or The Pokémon Company. Pokémon and all related names and marks are trademarks of their respective owners.

Licensed under the [MIT License](LICENSE).

## Version history

**v0.4.4** — The universal true-random wild hook can be turned off. It stays on unless you uncheck it (Wild tab) or pass `--no-wild`. Starters, trainers, moves, shops, and QoL still run. Older presets and settings codes that do not mention `wild` stay on.

**v0.4.3** — Shiny-boost check in the emulator (White 2, Platinum, Boundless). No crash clearly caused by the shiny boost was found. One rare Boundless freeze is documented above.

**v0.4.2** — Perfect starter IVs on Black, White, Black 2, White 2, and Boundless (also other story gift Pokémon). Still not available in HeartGold / SoulSilver.

**v0.4.1** — Starter draft and perfect starter IVs on Platinum, Diamond, and Pearl. Gen 4 EXP-multiplier cap documented.

**v0.4.0** — Basics check across the supported games: random wilds, starters, and trainers in working shape, including in-game checks on Platinum, Diamond, Black 2 / White 2 / Boundless, Black (starters and rival), and HeartGold (wild roll and starter screen).
