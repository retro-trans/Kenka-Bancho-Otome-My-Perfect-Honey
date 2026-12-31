# PCSG01042 · 0.8.0

Run from the project root with Python 3.11 and Pillow. The local UnityPy 1.25.4 dependencies are under work/qa/python. Use the dedicated muted Vita3K headless profile in work/emulator/vita3k-headless. The original package and installed base are private inputs. The patch uses decrypted files from the JP 01.02 install.

```powershell
python -B tools/title.py --full
python -B tools/unity_assets.py --write
python -B tools/scenario.py extract --write
python -B tools/scenario.py baseline
python -B tools/scenario.py inspect kboTEXT_50ufn_01:30
python -B tools/batch.py kboTEXT_01toto_04
python -B tools/strip_jp.py work/translation/en/scenario.json
python -B tools/strip_jp.py work/translation/en/scenario.json --write
python -B tools/strip_jp.py work/translation/en/battle.json --write
python -B tools/menu.py --write
python -B tools/save_icons.py
python -B tools/bonus.py
python -B tools/extras.py --write
python -B tools/gallery.py --write
python -B tools/routes.py --write
python -B tools/name_entry.py --write
python -B tools/strip_jp.py work/translation/en/managed.json --write
python -B tools/managed.py --write
python -B tools/dialog.py
python -B tools/date_cards.py --write
python -B tools/options.py --write
python -B tools/battle_ui.py --write
python -B tools/review_script.py
python -B tools/scenario.py build --write
python -B tools/title.py --write
python -B tools/movies.py
python -B tools/movies.py --write
python -B tools/patch_game.py
python -B tools/audit_patch.py
python -B tools/smoke.py
```

The batch tool reads the first missing 80 rows plus adjacent context. Pass --input with a UTF-8 file containing one English line per source row. Check the dry run, then add --write. The opening and continuation scripts are historical seeds. Use the existing file for later edits. Compare the ID, original hash, speaker, branch, voice and tokens against work/source/scenario.json. The scenario build reads only the English export. Keep the original line count and command syntax. The visible speaker name follows the slash while the original key stays before it. The default speaker alias is Hinako. For a custom name the dynamic speaker uses N. for Nakayama. The name screen shows the Japanese default with an English reading. The custom first-name token occurs 184 times. In 67 lines it starts the English text. A zero-width space before the token prevents the interpreter from treating it as a separate command. The audit checks the prefix, then compares the visible text against the export.

The original PSARC is pinned by SHA-256. The rebuild serializes Unity TextAssets into new storage, regenerates the resource block lengths and relocates later PSARC members. Unmodified blocks are copied verbatim. The Unity baseline differs by 25 bytes in serialized object metadata. All 63,516 object payloads matched. The rebuilt archive is decoded again and every modified script compared in full. The patch tool applies all 37 deltas to the clean install and compares the resulting files byte for byte. D:/Games/xdelta.exe is the local encoder and decoder.

Use python -B tools/play_vita.py --launch for the base or add --preview for the patched clone. The base session uses the dedicated profile in place. Press quit to close. The controller uses SDL_JOYSTICK_DIRECTINPUT=0 to avoid a Windows haptic startup error. Audio volume is zero. The automated smoke test records each action, PNG and log in a timestamped directory. The original UFN route uses Cross to skip the movie, Start, Circle, Start, Left, Circle, Down, Circle, Left, Circle. Wait for each transition before sending input.

The base screenshots in work/ui/0.1.0-base-20261229T090947.864875Z show the title menu (0008), name entry (0010), route selection (0016), blank character area (0020), UFN date (0033), and the first two dialogue screens (0034 and 0036). The first line maps to kboTEXT_50ufn_01:30 and the second to :35. At 960 × 544 the dialogue starts around x=205, y=438. The nameplate spans approximately x=205–425, y=375–428. The 680 px dialogue check is a provisional limit based on the window and the advance icon. RodinPro-EB at 24 px measures 8 px for i and 23 px for W. Choice and replay widths still need live measurements.

The debug tools cover file inspection, control token checks, readback and screenshot replay. The smoke runner supports --gallery, --replay and --names. The --probe kboTEXT_50ufn_13_03 option loads a test-only UFN scene redirect in a disposable copy. Its archive is separate from the verified patch and the installed base. Use the normal game path for progression checks.





Use --options, --after or --extras with tools/smoke.py to replay the tested paths. Each run uses a fresh temporary copy of the patched application. The options script reuses the existing BC3 texture geometry with an aligned append to the loose resource stream. The date card uses numeric month/day layout. English help labels and tab positions are in work/ui/options.json and work/ui/extras.json. For patch reproduction run menu.py before extras.py as both edit the same texture stream.

## Video and ending checks

Run the movie renderer after menu.py. It uses FFmpeg, FFprobe, OpenCV and the title artwork in the current build. The episode cue sheet is work/translation/en/episode.tsv. Times are in seconds from the audio start. Each vertical bar marks a line break. English credit roles and translated captions are keyed to source frames in tools/episode.py, tools/credits.py and tools/movies.py. The renderer verifies the original SHA-256 before use. Its cache is under work/qa/movie-cache. The --write pass checks and copies each movie into the build. Repeat the rendering pass after any cue or art edit.

The optional --reuse argument to patch_game.py accepts a build number while its verified files are available. Each reused delta is still applied to the original and checked against the current build. The audit reads the patched scenario and tables from the decoded deltas. It checks row identities, English text and tokens, compares the other tables with the base, verifies managed prompts, and checks that each packaged delta and result hash matches the build. Movie checks cover dimensions, frame count, frame rate, start time, track duration, H.264 profile and level, and the hash of the AAC packets.

Run tools/smoke.py with --custom for a Latin-letter name, --menu for quick save and load, --bonus for the bonus episode, or --opening for the extended opening playback. The --custom --probe kboTEXT_02kon_21 option checks a line starting with the custom first-name token. The --probe kboTEXT_01toto_31 option selects the final narration, illustration and credits in a disposable clone. The --probe kboTEXT_50ufn_09_01 option selects the UFN battle and Spirit taunt. The probes use the normal scene interpreter with a temporary entry point. Use the ordinary route to test progression.

## Hardware scope

The patch adds English text and artwork to the game data. The modified resource stream uses the original pixel dimensions and aligned offsets. The video replacements use 960 × 544 YUV420P with the original frame rates and audio. The H.264 encoder changes the bitrate and the final movie sizes. Test video playback, memory pressure, native save dialogs and title metadata on physical hardware before relying on the build there. The test profile uses the decrypted base with no update or DLC.

The taunt cards were crunch-compressed in the original. The patch stores the 180 cards as BC3 at the same pixel size, 512 KB each, so each card reads more data than before. The scene changes are limited to the text box width and line spacing in level20. None of this has been tested on a physical Vita.

## Taunt minigame

The taunt table has nine groups of 20 puzzles, each with three columns of four options. Score 1 marks the correct option. The target cards are textures T01_01 to T09_20 in resources.assets. Groups 0 to 8 use card sets 4, 5, 6, 2, 3, 1, 9, 7 and 8, in the same order within each set. tools/taunt_cards.py reads the correct options from the translated table during the scenario build and draws the cards as 1024 x 512 BC3 textures. The build saves a preview to work/qa/taunt-cards.png.

The game joins the chosen options without spaces, so tables.py adds a trailing space to the first two columns. The options wrap in the game. battle_ui.option_spacing narrows their text boxes in level20 from 300 to 172 units and sets the line spacing to 0.6. The build stops if an option has a word too wide for the box or needs more than two lines. Opponent reactions have no such box, so tables.py adds line breaks at the width listed in BUBBLES. The audit ignores these breaks and checks for the joining space.

To start a new build number, copy verified/Media, title-preview.sfo, logo.png, date.assets and options.assets from the last build folder, or run the full tool list above.

## Name entry patch

tools/name_patch.py --write builds PCSG01042.psv, a Vita3K cheat file with ARM writes at fixed emulator addresses (module base 0x82F00000). tools/name_entry.py holds the form art, scene layout and the strings the patch reads. Install the file in the profile's portable/cheats folder. Do not use it on a Vita: module addresses differ there. The four-letter entry without the file was tested in Vita3K on 0.1.56.

## Saving scenes

UnityPy can change script numbers when it saves a serialized file. Pass every saved file through tools/scene_types.py restore. The audit compares the numbers with the original.

Dialogue boxes hold up to 200 characters after tools/text_limit.py reorders two components in level7. The audit checks the longest box.

## Release

tools/release.py packs a public release from the current build. Run inventory once, then pack, test and finish. It needs a checkout of retro-trans-tools, the original PKG and its licence. Retro Trans accepts at most 64 MiB of Vita patches, so the six ending rolls and the bonus episode go into a separate movie pack. The test builds the English PKG, installs it in a separate Vita3K and compares every file.
