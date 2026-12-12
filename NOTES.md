# NDS True Random Randomizer: state notes (updated 2026-12-05 ~10:45 AM EST)

## Layout
- ndsrand/romfs.py: in-place ROM editor (FAT/FNT, BLZ overlays, arm9 recompress, put_narc keeps same-size NARCs byte-exact, relocation to end if a file grows)
- ndsrand/gen5.py: B2W2 handler (signature scan of FieldEncounter_SetupFromData, hook builder, trainers, starters, captions/sprites, fastest text, evo/TM/ability tweaks)
- ndsrand/species.py + species_data.py: maps ROM species names -> National Dex (handles 10-char truncation), legendary flags (PokeAPI + Ultra Beasts)
- ndsrand/core.py: Options dataclass, detect(), randomize(); refuses inputs that already contain the hook
- ndsrand/cli.py, ndsrand/gui.py (tkinter tabs, presets), NDSRandomizer.py (GUI; CLI if args), ndsrandomizer_cli.py
- Windows build: wine prefix winbuild/prefix (Python 3.12.8 + PyInstaller 6.22.3). Build:
  WINEPREFIX=$PWD/winbuild/prefix wine 'C:\Python312\python.exe' -m PyInstaller --onefile --windowed --name NDSRandomizer --distpath pyi_out --workpath pyi_work --specpath pyi_work NDSRandomizer.py  (and --console ndsrandomizer_cli.py)
- release/NDSRandomizer-v0.2.0-windows.zip (17.5 MB): 2 exes + README + presets + source. No ROM data.
- Shell quirk: very long combined commands sometimes fail with "Command failed to spawn: Aborted" -> split them.

## Hook (B2W2)
- Signature SIG_SETUP (gen5.py), hook at fn+0x38 (48 bytes). RandomLC from bl at fn+0x24, PersonalGetParamSingle from bl at fn+0x42.
- Default: load N; bl RandomLC; +1; gap adds (Boundless: >649 -> +60); strh; strb form 0; pop. Vanilla default = byte-identical ov36 to black2_random.nds.
- Exclude-legendaries filter: marks personal flee-rate byte (0x1B) = 0xFF for excluded species, hook re-rolls while GetParam(sp,0,0x1D)==0xFF (rejection sampling, stays uniform). Flee rate is never read by B2 code (scan of arm9+overlays; tool re-checks at runtime). 44 bytes on Boundless.

## Tests (inputs: black2.nds SHA1 e51e6dfb8678a3d19dcd2a10691b96a569ca0abb; boundless.nds SHA1 991eeed0106c972e325f1da3c90b2760769712ff - clean, unrandomized)
- testrun/bd1.nds, bd2.nds, bd3.nds: all made from boundless.nds (clean). v1/v2/v3.nds from black2.nds (clean).
- bd2 (seed 7, defaults): fresh boot -> route replay -> manual to Lookout: starter screen Meltan(Steel)/Miraidon(Electric)/Latios(Dragon) correct art, names, captions (z1-z3.png); picked Meltan, nickname, Pokedex OK.
- bd3 (seed 11, all options): Hugh battle from original Boundless savestate rp/v4.dst: Hugh's Omanyte Lv6 (counter slot, +20% level), used Constrict (level-up move), battle finished, script continued to Pokemon Center, no crash (m3-m11.png).
- bd3 wild filter: 300 real GenWilds rolls (run_filter.py, hook bytes injected into RAM since state holds ov36): 0 legendaries, 256 distinct (expected 256.1), forms 0, levels 2-4.
- Fastest text: bd1 vs bd2 fresh boot (ts_cmp.png) and v3 vanilla boot: lines appear instantly.
- Vanilla v3: boots; starter sprites/captions statically verified (Omanyte Rock / Castform Normal / Murkrow Dark).
- Windows exe under wine: output SHA1 identical to Linux for same seed/options (vanilla 146b4a46..., Boundless all-options 9dd1f227...).
- Determinism: preset save/load reproduces identical SHA1.

## Untested / caveats
- White 2: no ROM (needs Pokemon White 2 US, SHA1 b5d7490be7b415b8f1e672a53e978a9cc667e56a).
- Trade-evo conversion, full TM compat, random abilities: data verified only, not played in emulator.
- Vanilla wild filter hook: disassembly reviewed, not run in emulator (Boundless version was).
- Shiny rate, EXP multiplier, type tweaks, statics/gifts: not implemented.

## Next
1. Random shops (B2W2): find mart item tables (shop items in overlay; PokeMart data), options keep balls/healing, ban Master Ball/key items.
2. BW1 / HGSS / Pt / DP phases (need ROMs; static work from pret decomps for Gen 4).

## Update ~11:07 AM EST (Dec 5)
- Local ROM dumps are never packaged or redistributed. Integrity (regress/romcheck.py, pretcmp.py, pretcmp2.py):
  - W2 b5d7490b = No-Intro US. D/P/Pt: every arm9/arm7/overlay (+ Pt 340 fs files) byte-identical to pret; Pt = rev0 code. Whole-file SHA1 differs only because the header signature areas (0x33C-0x34F, 0x378-0x39F, 0xF80-0xFFF) are zeroed (dump-tool/source stripping), D/P header rev byte 0x0D.
  - HG/SS: arm7, 129/129 overlays (decompressed), 384/384 fs files match pret; ONLY arm9 (main.sbin) differs from pret, identically for both; header sig areas zeroed. Cause not yet found (not the known INITi_SecureAreaPatch dump patch).
  - B/W: no reference hashes besides whole-file (aletheia No-Intro 26ad0b99/bc696a0d); header CRC/logo OK, no dump-tool secure-area patch, modcrypt intact. Can't localize the difference yet.
- BW1 handler: ndsrand/gen5bw1.py (structural scan of FIELD_ENCOUNT_RollSlotMon; finds 0x021A9B00 Black / 0x021A9B20 White; RNG 0x02005728 GFL_USE_GetRandomBelow; GetPersonalParam 0x02019C90 = decomp symbols). Starters via script refs (later replaced by own scans), Pokedex-scene fix, cry table, sprites, captions w/ name; shops ovl21 fixed offsets verified; fastest text NOT available for BW1 yet.
- Generic (structural) hook validated in emulator on Boundless (regress/gen_bd.nds, from clean boundless.nds): 200 real rolls, 0 legendary, 181 distinct (exp 180.7), form 0. NOTE run_filter.py injects HOOKHEX into RAM (state has vanilla ov36) -> must pass HOOKHEX of the build under test.
- Fresh-game bd4 (clean boundless input, seed 21): replay rp4 + manual (testrun/f4/*): starter screen Rufflet/Impidimp/Maushold, picked Rufflet, summary ability = Simple (ROM data: Simple/Vital Spirit/Rough Skin vs original Keen Eye/Sheer Force/Hustle). Path from rp4/t8: f4/b6 (stairs) -> b8 -> c1..c3 lookout -> c9 talk Bianca (UP + A) -> A through yes/no.
- W2: detect OK (ov36 0x021A131C); w2_def seed5, w2_all seed21 built; replay running tests_w2/rp.
- Black: b_all seed21 built; boots to new-game intro (tests_bw/boot1.png).
- core VERSION 0.3.0; release zip NOT rebuilt yet (still v0.2.0, pre-shops).

## 2026-12-05 late morning (EST)
- W2 wild verified with testrun/run_filter_g.py (DELTA=0x40, state tests_w2/m/e2.dst, hook already in RAM): 400 real GenWilds rolls, 294 distinct (292 expected for 601), 0 legendaries, form 0, Lv 2-4. Note: negative PC = BIOS (0xFFFF....), not a crash.
- Black: rival battle (Cheren's random Boldore Lv6) finished, free roam (tests_bw/m/b2).
- Savestate reuse across builds: testrun/stepfat.py rewrites the RAM-cached FAT (W2 at 0x021FD0C0) with the new ROM's FAT.
- W2 text-printer stall in DeSmuME: lines print very slowly at some points; use "hA:4 w450" presses or long waits.
- Gen 4 (ndsrand/gen4.py): wild hook for HGSS (ov2 0x02247D3A, 102 bytes, Lemire rejection on LCRandom u16; Unown re-rolled unless CanGenerateUnown), Pt (ov6 0x02241EDE) and D/P (ov6 0x0223CB86 / Pearl 0x0223CB92), 76 bytes, SWI 9 Div rejection (q<k) -> exact uniform. Located by tail signatures + LCRandom arm9 signature. Already-randomized guard works on all 5.
- HGSS hook run on the emulated CPU (testrun/hgcall.py, bedroom state tests_hg/m/a7.dst): 10000 rolls, 492 distinct (all but Unown, correctly re-rolled), chi2 515 / df 491.
- Gen 4 starters/trainers/moves/shops/QoL and the legendary filter: not yet (skipped with a note). Cave idea for HGSS: dead FieldSystem_GenerateDoubleEncounter (follower doubles never happen in HGSS).

## 2026-12-05 12:20 EST
- HG in-game: walked bedroom -> stairs (warp tile (3,4), then LEFT) -> Mom -> New Bark -> Elm's lab (warp 684,393).
  Starter screen with RAMPATCH starters: VIBRAVA sprite + "Ground-type" caption + Elm's "So, you like VIBRAVA" line all correct
  (tests_hg/m/t19.png, t21.png). Player coords RAM: 0x0227d484 (x u16), 0x0227d488 (z u16). Event NARC a/0/3/2.
- Built release/NDSRandomizer-v0.3.0-preview-windows.zip (17.6 MB, sha1 019d4971...). GUI shows EXPERIMENTAL for BW/Gen4.
  Windows CLI output SHA1 == Linux for HG and W2 seed 7.
- Next: Gen 4 trainers (formats: trdata 20B; trpoke DP 6B base, Pt/HGSS 8B base incl. ball seal u16; +2 item, +8 moves; pad 4),
  class name files HGSS 730 / Pt 619 / DP 560 / B2W2 383 / BW1 191 (bosses = 'Leader', 'Elite Four', 'Champion').
  Gen4 trainer PID = LCRNG seeded dv+level+species+trainerIdx, advanced class times, (r<<8)+0x88 (0x78 female class); IV = dv*31/255.
- QUEUED (after features, before full v0.3.0): GUI polish pass: modern ttk style, red/white/dark-gray palette, self-drawn
  Poke Ball-style icon, header banner, nicer tabs/spacing/fonts, status colors, progress bar while randomizing.
  Original art only. Check under Wine + Windows DPI scaling; screenshot (Xvfb not installed: apt install xvfb imagemagick?).
- QUEUED (after current priorities, before full release): feature review for Gen 4/5 (base stats shuffle/random
  keep-BST, types, evolutions, TM/tutor tweaks, static/trade/gift, wild held items, Pokemon limits, misc tweaks, log format).
  The plan at this point was to keep the wild hook always on. v0.4.4 later made it optional (see the note at the end of this file). License is MIT. Source stays in the release zip.

## 2026-12-05 12:40 EST  Gen 4 trainers + difficulty; CLEAN-ROOM pass started (no third-party randomizer code, tables, or credit; MIT license)
- ndsrand/trainers.py: shared engine (Gen 4 + Gen 5). Round-trip parse/build byte-identical on all 5 families.
  Options: difficulty easy/normal/hard/brutal, boss_rush, gym_type_lock, rival_scaling, trainer_any_species,
  trainer_boss_natures (Gen 4 only, PID formula from pret trainer_data.c; class gender table found in arm9 by own sig).
  Rival groups = same class + same levels + same starter slot (handles scattered HGSS rival entries): HG 8, Pt 15, D 12, W2 14, B 14.
  NOT yet: GUI/CLI widgets for the new options; in-game trainer battle test on Gen 4; boss "better movesets".
- Clean-room replacements DONE:
  * B2W2 fastest text: own patch (r4 = 255 glyphs/frame, per-glyph delay 0), different sites from the old one.
    Tested B2 + Boundless boot: full lines appear instantly (release/ft_own_b2.png, ft_own_boundless.png).
  * Always-run: own scan for the "has Running Shoes" flag-check function (literal flag < 0x1000), patched to
    movs r0,#1; bx lr. Found in B2, W2, Boundless, and Black (ov36/ov?) — not yet tested in-game.
- Clean-room TODO: gen5bw1 STARTER_OFFSETS + Pokedex-scene snippet + SHOP_OFFSETS/SIZES + docstring;
  B2W2/BW1/HGSS file-number constants -> own scans; gen4text.py/gen4chars.py rewrite from pret charmap/msgenc;
  HGSS STARTER_CRIES_PREFIX / rival magic origin check; delete leftover third-party reference sources; README/GUI mentions.

## 12:55 EST clean-room pass, round 2
- gen4text.py rewritten from pret msgenc format notes; gen4chars.py regenerated from pret pokeheartgold tools/msgenc/charmap.txt.
  Round-trip identical for all msg files except packed trainer-name banks; HG seed-7 output SHA1 unchanged (cf6c082e...).
- HGSS starters: arm9 table + selection overlay found by unique u32 152/155/158 scan; rival scripts by magic scan over all
  scripts; Elm text + species names by content scan. Output identical.
- B2W2/BW1: species names + starter captions by content scan; starter screen table by unique u16 495/498/501 scan;
  TM table by TM01-04 move ids (Hone Claws, Dragon Claw, Psyshock, Calm Mind).
- BW1: starter refs by own rule (SetVar 0x28 on var 0x80xx, op 0x57 species arg) in every script naming all 3 starters
  (36 refs / 6 scripts). The old Pokedex-scene patch is REMOVED (its effect unknown; test the Juniper Pokedex scene later).
  Shops: own pointer-table scan in the overlay with "scrcmd_shop.c" (Black matches old table; White now gets its own,
  8-byte-shifted offsets, the old fixed table was Black-only).
- Visible tests: testrun/live.py (SDL window on DISPLAY=:2, full speed by default, LIVE_SPEED=1 real time, OLDROM= FAT swap).
  Use testrun/scripts/ for helper scripts (testrun/tmp files kept disappearing).
- Black live test: box -> "chose Illumise!" -> rival battle Illumise vs Staravia (tests_bw/m/n3_chose.png, n4.png).

## v0.3.0 release (Dec 5, ~17:52 EST)
- release/NDSRandomizer-v0.3.0-win64.zip (17 MB): GUI + CLI exe, README, presets (default, balanced, easy_casual, hard, brutal, boss_rush, speedrun), source.
- New: Difficulty tab + CLI (--difficulty/--boss-rush/--gym-type-lock/--rival-scaling/--any-species/--boss-natures), QoL (--exp/--catch/--fast-eggs/--mart-candy-stones),
  settings code core.settings_code/options_from_code (NDSR1- + zlib json diff + crc16, --code), GUI theme ndsrand/theme.py (own drawn ball icon, assets/ball.ico from PIL).
- Fix: find_class_names handled tuple parse + Boundless (445 names) -> limit 1000.
- Exe output SHA1 == python output (W2, --code). Visible: Black brutal build -> Bianca rival battle loads (release/live_brutal_bw.png).
- Gen4 EXP multiplier capped by u8 base EXP (379/493 capped at x3). mart_candy_stones B2W2 only.
- Next: Pt/DP starters, shiny boost, Nuzlocke, item finder, starter kit, skip intro, battle anims, feature-ideas pass (own code).

## v0.3.1 preview (Dec 5)
- Pt/DP starters: overlay sig 002008bd + u32 387/390/393 + 0x20 (Pt ov78, DP ov64); scripts: 0xDE GetPlayerStarterSpecies var, then chain of 0x11 compare var,sp + 0x1C/0x1D jump (optional 0x29 copyvar) -> remapped (Pt 29 checks/11 scripts, DP 25/9). Not tested in game.
- Shiny: arm9 sig 58400c12... cmp r0,#8 (IsShiny) -> 8*N max 255. All families. Untested in game.
- Start money Gen4: literal 3000 after StartNewSave (pret game_start.c) in HG ov36 / Pt ov57 / DP ov52. Gen5 not found.
- Not done (need code RE): starting items, skip intro, battle-anim default, Nuzlocke code rules. Next: item finder randomizer.
- release/NDSRandomizer-v0.3.1-preview-win64.zip

## v0.3.2 preview (Dec 5)
- fielditems.py: item balls = script file with SetVar(0x800C|0x8008) item + SetVar(+1) qty pairs (W2 #1240 400, B #864 306, Pt #404 327, D #370 255). Shuffle movable items only (2-327 minus mail, Gen5 537-590). HGSS not found (different encoding).
- qol.pokemon_data: base stats shuffle/random +/-% (BST kept, Shedinja HP), random types, wild held items. Runs after trainers.
- live.py: touch now suppresses SDL process_input while touching (untested live). Pt touches need the prompt text fully printed first (~200 frames).
- Pt in-game check: progress state tests_pt/m/r8.dst (bedroom 2F, player name AAAAAAA, Dawn); could not find the stairs yet (UP from the tile below the top-right object is blocked). Next try: read warps from the zone event file.
- release/NDSRandomizer-v0.3.2-preview-win64.zip

## v0.3.3 preview (Dec 5)
- qol.tm_compat (Gen4 0x1C 92+8 bits, Gen5 0x28 95+6): full (Gen4 now too) / random (same count, HMs kept).
- qol.random_evolutions: evo narc (Gen5 a/0/1/9, HGSS a/0/3/4, DPPt poketool/personal/evo.narc) 7x6-byte entries; target -> similar BST +/-15%, no legendaries. Listed in spoiler log.
- Spoiler log rewritten as text + JSON (cli.run tee).
- Gen4 battle_options: Options_Init sig 2188402081432180 2188802081432180, +12 bics->orrs (scene OFF); style getter 00884006c00f7047 -> 01207047 (always Set). VERIFIED on Platinum new save (release/pt_options_anims_off_set.png). Gen5 not found.
- Pt intro full replay: see testrun step command in this session (boot -> bedroom state tests_pt/m/v1.dst for pt_v2.nds). Touch prompts need text fully printed.
- Pt walk (pt_v2.nds): RAM 0x0227f3a0 region = location records (map u32, warp, x, z). zone_event.narc: 393 = player 1F (stairs (10,3), door (6,10)), 394 = 2F (stairs mat (8,4): step on it then press RIGHT), 390 = Twinleaf (doors (105,875)->412, (116,885)->414, (116,875)->416, (106,885)->417).
  States: v5 bedroom after Barry, f_RIGHT -> 1F, v9/w2 outside Twinleaf (116,876). Route 201 north is blocked until the Barry event; houses 416 and the west house are NOT Barry's. Next: try door (116,885)/(106,885) or look up which header is Barry's house.

## v0.3.4 preview (Dec 5)
- Pt walkthrough DROPPED (Barry's house not found in 2 tries; Route 201 blocked). Pt/DP starters + shiny stay [untested].
- statics.py: WildBattle op B2W2 0x174, BW 0x178, DPPt 0x2BD (sp u16, lv u16). Legendary->legendary, else BST +/-15%; story legendaries kept unless static_story. HGSS op unknown. W2 25 battles, B 14, Pt 10, D 9, Boundless 117.
- Gifts: not found (W2 Zorua uses op 0x2EA var,sp,lv; Eevee path unclear) -> not offered.
- Skip intro / starting items / dupes clause / level caps: documented as not offered (README "Not offered (and why)").

## v0.4.0 basics matrix (2026-12-05)
- Pt/DP preview fix: MakePokemonSprites passes inline species (81 22 92 00 A8 18 29 1C 81 3A + bl, x3; Pt ov78 0x690, DP ov64 0x67c) -> replaced by loop calling getter (table-0x24). Briefcase text: Pt pl_msg #360 / DP msg #320 entries 1-3.
- RAM: Pt location 0x0227f3a0, DP 0x0226e740 (map,warp,x,z u32). Pt Barry coord events in RAM at 0x22a0da0 (poke val to 0x7777).
- Tools: testrun/tap.py (tX,Y wN KEY*N), wild.py (W:n setup varies encounters; RUN touch 128,176), nav.py, rampoke/ramfind/ramdump, regresstmp/trdiff.py (trainer party diff vanilla vs build + starter-line rows).
- Cross-game savestates (Diamond state on Pearl ROM) crash: green screen. Don't.
- Evidence: release/pt_*.png, dp_briefcase_random.png, dp_starter_battle_gabite.png, dp_wild_route201.png (24 encounters, 24 species).
- Pt/DP untested=False. HGSS + BW1 still untested=True (White/SS no in-game run; Black wild, HG trainers not in game).
- v0.4.1: starter draft (Pt/DP): getter+table rewritten in its 48 bytes (getter(i)=tbl[i+4*Lbit], latch reads KEYINPUT+1 once from the preview loop; state byte resets since the overlay reloads). Verified Pt (Munchlax via hold L) and Diamond.
- Perfect IVs: Pokemon_GiveMonFromScript movs r3,#0x20 -> #31 (sig 0090019002900390049a201c391c2023; Pt 0x020548E8, DP 0x0204A080). HGSS starter is NOT made there (tested: random IVs) -> disabled for HGSS.
- EXP x3 in game (Diamond, Starly Lv2): +16 vanilla vs +48. Gen4 base EXP is u8 -> capped. Catch: data-checked (Bulbasaur 45->180 at x4) all families.
- testrun/partyscan.py prints IVs + EXP; tmp/holdl.py holds L while pressing A.
- v0.4.2 Gen5 perfect IVs: gift builder (W2 ov12 fn 0x021572F0, Black ov10 fn 0x0215C40C) calls create(sp, lv, id, 0, [sp]=-1 IVs...). 20-byte rewrite puts 0x3FFFFFFF (mvns 0; lsrs #2) in [sp]. Found via write-watch on the party slot + stack return addresses (tmp/watch2.py). Verified W2 + Black by RAM-patching those exact bytes at function entry (tmp/ivtest.py): Illumise 31x6 (vanilla 2/5/8/25/5/12). The c8/a6 states already have the overlay resident, so the ROM build itself can't be loaded from them.
- v0.4.3 shiny crash report: patch = one byte (cmp r0,#8 -> #255) in IsShiny (W2 0x0201CE1C, B2/Boundless 0x0201CDF0, B 0x02017EF0, W 0x02017F0C, Pt 0x02075E50, DP 0x02068AC4, HGSS 0x02070080). Only shiny check in W2 arm9+all overlays (pattern scan). Callers in a W2 wild encounter: wild PID roll loop (ov36 0x021A0E4E, stops at first shiny) + PP_CheckRare.
- Tests (harness tmp/harn.py = b2patch/test/harness.py + EXTRA pokes + OLDROM FAT fix + SPECIES; W2 variant +0x40 ov36 addrs): W2 sh_w2 x32, forced shiny (bhs->nop), 30 wild battles + flee: OK (sparkle shown). Pt pt_v3 forced shiny double: OK. Boundless: 11 battles OK then one freeze at battle intro vs shiny Centiskorch (int 846); not reproduced alone (shiny/normal 846, vanilla ROM). Earlier "crash" was a test artifact: savestate FAT cache from another build -> overlay reload garbage (always use OLDROM/stepfat).
- v0.4.4: the universal true-random wild hook is optional (`Options.wild`, default True). Off skips `patch_wild` only; starters, trainers, moves, shops, and QoL still run. GUI: Wild tab checkbox. CLI: `--no-wild` or `--set wild=false`. An already-patched ROM is still refused.
