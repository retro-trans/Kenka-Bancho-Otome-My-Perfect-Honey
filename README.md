# Kenka Bancho Otome: My Perfect Honey — translation project

An English translation of **Kenka Bancho Otome: Kanzen Muketsu no My Honey** (喧嘩番長 乙女 完全無欠のマイハニー, PlayStation Vita, Spike Chunsoft,
2017), and the tools it is built with. It supports the Japanese release, **PCSG01042**, version 01.02 (app version 01.00).

![Name entry, dialogue, taunt options and route selection in English](docs/screenshots/overview.png)

The other two games have their own projects: [Kenka Bancho Otome](https://github.com/retro-trans/Kenka-Bancho-Otome) and
[Kenka Bancho Otome 2nd Rumble!!](https://github.com/retro-trans/Kenka-Bancho-Otome-2nd-Rumble).

## Contribute

The whole script is in English, but no human has proofread it yet, and four of the five character routes have not been played in English.
To help with proofreading, playtesting or bug reports, on this project or the next one, please join the Discord:

**[discord.gg/nZBZfTDfCP](https://discord.gg/nZBZfTDfCP)**

A test on a real Vita would help most. See [Status](#status) for what still needs a player.

## Play it

**[Download v0.8.0](https://github.com/retro-trans/Kenka-Bancho-Otome-My-Perfect-Honey/releases/tag/v0.8.0)**, the first public release. It covers:

- All 34,245 lines of story text and 50 choices, including every route.
- Menus, settings, battle text, 180 taunt cards and the text in pictures.
- The opening movie, the credits of all six endings, and English subtitles for the bonus episode.
- In Vita3K, an English keyboard on the name screen, with names of up to 12 characters.

Voices, the manual and the trophies stay in Japanese.

The translation is made by machine and no human has proofread it yet. It has only been tested in the Vita3K emulator.

### Apply

You need the original Japanese PKG and its matching licence (`work.bin` or `.rif`) from your own copy.
[How to get work.bin](https://github.com/retro-trans/retro-trans-tools/blob/main/docs/VITA_WORK_BIN.md) (use the folder `PCSG01042`).

| Required input | Size | SHA-256 |
| --- | --- | --- |
| Japanese PKG, PCSG01042 v01.02 | 1,707,004,384 bytes | `667e84fa2775075790e830cb0d752ae8cf9febb3e85640dfae4c1bcb1c35434a` |

**Vita3K, with Retro Trans (Windows):**

1. Open [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest), choose **Automatic** and click **Refresh catalog**.
2. Select your PKG and licence, choose a new file name and click **Patch**. Keep 10 GB free.
3. In Vita3K, choose **File > Install .pkg** and select the English PKG and the same licence.
4. For the English keyboard and longer names, unzip `Kenka-Bancho-Otome-My-Perfect-Honey-English-v0.8.0-name-entry.zip` and copy
   `PCSG01042.psv` to the `cheats` folder in your Vita3K data folder. It needs a Vita3K build with the **Cheats** menu.
5. For English ending credits and bonus episode subtitles, unzip `Kenka-Bancho-Otome-My-Perfect-Honey-English-v0.8.0-movie-pack.zip` and follow its
   README. These seven movies are too large for Retro Trans.

**By hand:** select `Kenka-Bancho-Otome-My-Perfect-Honey-English-v0.8.0-Vita-PKG-patches.zip` under **Local patch** on the **Vita** tab of Retro
Trans. Or patch the 37 files of a decrypted copy with xdelta3 and `Kenka-Bancho-Otome-My-Perfect-Honey-English-v0.8.0-file-patches.zip`. Its README
lists the checksums, and it includes the name entry file.

**Real Vita:** never tested. Do not use the name entry file there, because its addresses only fit Vita3K. Without it, names have up to four
characters, and the default name and time of day in the save list stay in Japanese. See the [hardware notes](docs/debug_tools.md#hardware-scope).

**Saves:** keep a copy first. Saves from older English builds load, and keep the text they were saved with. Saves from the Japanese version
have not been tested.

## Translate it

The English is in [work/translation/en/](work/translation/en). To suggest a fix to the story, change the `en` text in `scenario.en.json` and
leave the other fields alone: they tell the build where the line goes. Keep `[主人公]` where it appears, because the game replaces it with the
player's name. The [glossary](work/glossary/kenka.json) lists the names and terms.

| File | Contents |
| --- | --- |
| `scenario.en.json` | story, choices, speaker names and scene titles |
| `battle.en.json` | taunts and the opponents' reactions |
| `managed.en.json` | prompts and other strings from the game's code |
| `title.en.json` | the name shown on the Vita home screen |
| `episode.tsv` | timed subtitles for the bonus episode |

The Japanese script is not in this repository. The tools read it from your own copy of the game, so a fresh clone cannot build the patch
without one.

## What is here

| Path | Contents |
| --- | --- |
| [docs/coverage.md](docs/coverage.md) | what is translated and what has been checked |
| [docs/debug_tools.md](docs/debug_tools.md) | how the build works, the test tools and the hardware notes |
| [docs/CHANGELOG.md](docs/CHANGELOG.md) | every version and what changed |
| [tools/](tools) | extraction, build, packaging and playtest tools |
| [work/translation/en/](work/translation/en) | the English translation |
| [work/glossary/](work/glossary) | names and terms |
| [work/ui/](work/ui) | coordinates and labels of the interface |
| [BASE_RULES.md](BASE_RULES.md) | general rules for a project like this |
| [LICENSE.md](LICENSE.md) | what you may do with the tools and the translation |

## Using these tools

The tools need Python 3.11 with Pillow, NumPy, OpenCV and UnityPy 1.25.4. The movies also need FFmpeg, and packaging needs xdelta3. They were
written for one Windows computer, so a few paths, such as the one to xdelta, have to be changed in the scripts.

They expect a decrypted copy of the game installed in a separate Vita3K folder. Most only report until you add `--write`:

```sh
python -B tools/scenario.py extract --write   # read the script from your copy
python -B tools/scenario.py build --write     # put the English in
python -B tools/patch_game.py                 # make the deltas and check them
python -B tools/audit_patch.py                # compare the result with the English files
```

[docs/debug_tools.md](docs/debug_tools.md) has the full order, including the picture and movie tools.

## Do not sell this

This translation is free. Do not sell it, and do not sell anything made with it: no pre-patched games, no loaded memory cards or consoles, no
paywalled downloads.

You are welcome to fork it, fix it, or translate it into another language, for noncommercial use and with credit. The English text and docs
are under [CC BY-NC 4.0](LICENSE-TEXT.txt), and the tools are under [PolyForm Noncommercial 1.0.0](LICENSE-TOOLS.md).
[LICENSE.md](LICENSE.md) says what each one covers.

It is an unofficial fan translation of a game owned by Spike Chunsoft. This repository has no game files and no Japanese script. You need your
own copy of the game.

## Credits

| Role | |
| --- | --- |
| Project lead | pow |

Translation, tools and reverse engineering were done with Claude (Anthropic), directed by pow. The translation is machine-produced and then
edited by machine passes.

Testing uses the [headless Vita3K fork](https://github.com/headless-emu/vita3k/tree/headless) of [Vita3K](https://github.com/Vita3K/Vita3K).
The game's scenes and pictures are read with [UnityPy](https://github.com/K0lb3/UnityPy). Thank you to their contributors.

## Status

| | |
| --- | --- |
| Translation | 34,245 of 34,245 lines of story text |
| Machine review | accuracy, editorial and proofreading passes on every line |
| Human proofreading | not started |
| Playtesting | partial, in Vita3K only |

**Played in English:** the common route to its ending and staff roll, several fights, and Totomaru's route from the start to May 3, mostly on
skip.

**Not played yet:** the rest of Totomaru's route, the routes of the other four characters, and anything on a real Vita.

**Known problems:**

- An earlier build hung once on the beach part of the common route. It has not happened again, and the cause is not known.
- A name made of 12 very wide letters may run past the edge in some lines.
- The original logo shows for a few frames in the opening movie.

[docs/CHANGELOG.md](docs/CHANGELOG.md) lists every version.
