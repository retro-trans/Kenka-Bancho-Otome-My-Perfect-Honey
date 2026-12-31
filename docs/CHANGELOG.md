# Changelog

## 0.8.0 - 2026-12-31
- First public release. The 37 patched game files are identical to 0.1.57.
- Added tools/release.py, which packs the patches for Retro Trans, the movie pack, the name entry file and the release records.

## 0.1.57 - 2026-12-31
- Fixed long dialogue boxes going blank once all their text was shown. The game could only draw 100 characters per box, and about 1,040 English boxes are longer. The limit is now 200, and the build audit checks it.

## 0.1.56 - 2026-12-31
- Fixed the name entry without the Vita3K cheat file. The highlighted key stayed on the first one, so names could not be typed.
- Fixed wrong script types on 43 objects in the name entry, battle scenes 20 to 25 and 28, and the main resource file, including menu and Yes/No buttons. They came from saving scenes with UnityPy. The build restores the original types and the audit checks them.

## 0.1.55 - 2026-12-31
- Matched the name entry form to the first game's Vita patch: one English keyboard, names of up to 12 characters, Nakayama and Hinako on the form, and the prompt Use "name" as your name?
- The keyboard needs the Vita3K cheat file vita3k/PCSG01042.psv from the package. Without it, and on a Vita, the form keeps the four-letter entry with letter, number and symbol pages.
- With the cheat file, new saves show the English name and time of day. Older saves keep their stored text.
- Custom speaker labels show the given name alone.
- Shortened 12 dialogue lines so longer names fit.

## 0.1.54 - 2026-12-31
- Moved Rage and Skill clear of the cheek, matching Cool. Returned Mock to the width used by Laugh and Love.

## 0.1.53 - 2026-12-31
- Drew every credit line in the six ending rolls at one text size on a shared baseline. Lines had been scaled by the height of their own letters.

## 0.1.52 - 2026-12-31
- Narrowed the four taunt option boxes so the game wraps the text itself. This replaces the line breaks added to the options in 0.1.51, which would have appeared in the finished taunt.
- Moved the Cool label clear of the cheek and narrowed Guts, Rage and Mock a little more.
- Shortened four taunt options that were too wide for the narrower boxes.

## 0.1.51 - 2026-12-31
- Wrapped 208 taunt options and 69 reactions that were wider than their speech bubbles. Set the four option bubbles to the 0.6 line spacing used by the reply bubbles.
- Moved the Focus label clear of the hair and narrowed Guts, Rage and Mock.
- Reworded two taunt options that could not wrap.

## 0.1.50 - 2026-12-31
- Translated the 180 taunt target cards. Each card is drawn from the correct options in the taunt table.
- Added the missing spaces between the three parts of a completed taunt.
- Replaced six command glows that kept the outline of the original character. Moved the Spirit and Cool labels inside the visible area.

## 0.1.49 - 2026-12-31
- Restored the name confirmation and save strings after the 0.1.48 test. Marked the default name as Hinako on the enrollment form.
- Kept the English opening thumbnail and verified all 37 deltas, 44,864 scenario records, 2,340 battle records, 37 UI strings and nine movies.

## 0.1.48 - 2026-12-31
- Replaced the opening thumbnail with the localized title frame.
- Tested display-only name and date changes. The Vita runtime used the original prompt structure and the change failed in game. Superseded by 0.1.49.
- Rebuilt and verified 37 deltas, 44,864 scenario entries, 2,340 battle entries, 37 managed UI strings and nine movies.

## 0.1.47 - 2026-12-31
- Fixed 67 lines where the custom name begins the text. A zero-width space lets the game expand the token inline.
- Verified all 184 name tokens, 44,864 scenario records, 2,340 battle entries, 37 managed strings, nine movies and 37 deltas against the original base.
- Confirmed the custom-name line and following speaker label in Konparu's scene 21 in headless Vita3K.

## 0.1.46 - 2026-12-31
- Raised all 79 bonus episode captions by 79 pixels to clear the on-screen controls. A second encode preserved the original timing, audio packets and H.264 profile.
- Corrected the extractor's classification of lines starting with the protagonist name token. Re-applied the 37 deltas to the base and verified the package and English records.

## 0.1.45 - 2026-12-31
- Localized the bonus episode page, 79 spoken cues, character cards, title screens and credits. Translated the startup notice, opening and all six ending rolls.
- Refined the framed motto in the three room backgrounds. Added the final narration and video playback probes.
- Verified 37 deltas against the decrypted Japanese base. Re-extracted 44,864 scenario records and 2,340 battle entries and checked all 37 managed strings. All nine movies passed frame, timing, profile and audio hash verification.

## 0.1.44 - 2026-12-31
- Localized nine background signs and the custom-name speaker prefix. The two-character surname field uses N. for Nakayama.
- Verified 27 deltas, 63,516 Unity objects and the custom name A in the UFN opening.

## 0.1.43 - 2026-12-31
- Translated the timer, the nine save thumbnails and nine additional save metadata fields. Fixed two incorrect DATA labels and removed the white backing from active dialog choices.
- Verified 27 deltas. The Spirit taunt, countdown and response rendered in English in headless Vita3K.

## 0.1.42 - 2026-12-31
- Completed the battle dialogue reviews and translated all 36 hit captions and the static startup notice.
- Verified 17 deltas and tested the Spirit taunt, timed choices and Totomaru's response in Vita3K.

## 0.1.41 - 2026-12-31
- Completed the last 1,122 dialogue rows and reviewed all 34,245 lines through accuracy, editorial and proofreading passes. Corrected Mirako's scene alignment and the final Houoh branches.
- Added English default speaker labels with a conditional fallback for custom names.
- Verified 17 deltas, 44,864 scenario entries and the quick-save and quick-load sequence in muted headless Vita3K.

## 0.1.40 - 2026-12-31
- Added 1,059 rows across Totomaru, Mirako and Houoh. The patch covers 33,123 dialogue rows.
- Verified 17 deltas and 43,742 scenario entries. Added a temporary test of the protagonist's speaker alias.

## 0.1.39 - 2026-12-31
- Added 873 rows to Totomaru, Mirako and Houoh. The patch covers 32,064 dialogue rows.
- Verified 17 deltas, 42,683 scenario entries and the 680-pixel width limit. Added a quick-save and quick-load test.

## 0.1.38 - 2026-12-31
- Added 704 dialogue rows and completed Kira's route. The patch covers 31,191 dialogue rows.
- Translated the inactive menu labels. Verified 17 deltas and 41,810 scenario entries.

## 0.1.37 - 2026-12-31
- Added 649 rows across the four remaining routes. The patch covers 30,487 dialogue rows.
- Translated the controls reference, dialogue menu and skip indicators. Verified 17 deltas and 41,106 scenario entries.

## 0.1.36 - 2026-12-31
- Added 1,858 rows covering scenes twenty-two and twenty-three for the remaining four routes. The patch covers 29,838 dialogue rows.
- Adjusted the glow behind the punch command and added a dialogue controls test. Verified 17 deltas and 40,457 scenario entries.

## 0.1.35 - 2026-12-31
- Added 1,255 dialogue rows. Completed the Konparu and UFN scripts, including all four UFN closing variants. The patch covers 27,980 dialogue rows.
- Translated recovery choices and five battle scene text fields. Adjusted the punch effect. Verified 17 deltas and 38,599 scenario entries.

## 0.1.34 - 2026-12-31
- Added 1,205 rows for the five twentieth scenes and UFN scene nineteen. The patch covers 26,725 dialogue rows.
- Adjusted the face-off artwork and added English selection effects. Verified 17 deltas and 37,344 scenario entries.

## 0.1.33 - 2026-12-31
- Added 925 rows for the five nineteenth scenes and UFN scene eighteen. The patch covers 25,520 dialogue rows.
- Added 27 battle action and result sprites, a face-off button guide and movie playback controls. Verified 17 deltas and 36,139 scenario entries.

## 0.1.32 - 2026-12-31
- Added 1,171 rows for the five eighteenth scenes and UFN scene seventeen. The patch covers 24,595 dialogue rows.
- Verified 13 deltas and 35,214 scenario entries. Added a temporary battle probe for testing the opponent picker and opening face-off.

## 0.1.31 - 2026-12-31
- Added 1,424 rows for the five seventeenth scenes and UFN scene sixteen. The patch covers 23,424 dialogue rows.
- Included the history control labels in the date and history texture stream. Verified 13 deltas and 34,043 scenario entries.

## 0.1.30 - 2026-12-31
- Added 1,265 dialogue rows covering the five sixteenth scenes and UFN scene fifteen. The patch covers 22,000 lines.
- Verified all 13 deltas and 32,619 scenario records. The history control graphics are pending the next build.

## 0.1.29 - 2026-12-31
- Added 1,311 rows across the five fifteenth scenes and UFN scene fourteen, bringing the translation to 20,735 dialogue rows.
- Changed the spacing of all choice commands after the first-word truncation in Vita3K. Revised the longest options and added two managed labels for choices.
- Verified 13 deltas, 31,354 scenario entries and the 680-pixel limit.

## 0.1.28 - 2026-12-31
- Added 678 lines across the remaining UFN barbecue paths, bringing the translation to 19,424 dialogue rows.
- Repositioned the unselected Replay captions and the Gallery tab. Added a temporary scene redirect to the headless smoke runner for choice testing.
- Verified all 13 deltas, 30,043 scenario entries and the 680-pixel limit.

## 0.1.27 - 2026-12-31
- Added 605 rows in Kira, Mirako and Houoh scene fourteen and UFN scene 13_01. The patch covers 18,746 dialogue rows.
- Adjusted the title spacing and unselected Gallery captions. Verified all 13 deltas and 29,365 scenario entries.

## 0.1.26 - 2026-12-31
- Added 613 dialogue rows for Totomaru and Konparu, bringing the total to 18,141.
- Added English title artwork and the Shishiku Academy caption on the Extras book. Narrowed the unselected Extras tabs.
- Translated Gallery tabs, character cards, school stamps and controls. Verified 13 deltas and 28,760 scenario entries.

## 0.1.25 - 2026-12-31
- Added 1,172 rows in the five thirteenth scenes and UFN scene twelve. The patch covers 17,528 dialogue rows.
- Verified all twelve deltas, 28,147 scenario entries and the 680-pixel limit. Added a replay menu test to the headless runner.

## 0.1.24 - 2026-12-31
- Added 836 dialogue rows, finishing the five twelfth scenes and UFN scene eleven. The build now covers 16,356 rows.
- Lowered the name-entry character set labels after testing Latin input. Verified all twelve deltas and 26,975 scenario entries.

## 0.1.23 - 2026-12-31
- Added 1,012 dialogue rows across the five character routes and UFN, bringing the total to 15,520.
- Restored the original kana grid after testing showed the letter labels opened Japanese pickers. Added English, Numbers and Symbols labels and moved the romanized name clear of the form heading.
- Verified all twelve deltas and the 680-pixel dialogue limit.

## 0.1.22 - 2026-12-29
- Added 1,561 dialogue rows to the five tenth scenes and UFN scene nine, bringing the total to 14,508. Changed the first keyboard grid to Latin letters, added the English school stamp and romanized the default name above the name fields.
- Verified all twelve changes and ran a fresh name-entry test.

## 0.1.21 - 2026-12-29
- Added 1,316 dialogue rows for the ninth character scenes and UFN's first training morning, bringing the translation to 12,947 rows.
- Translated the Movies heading and navigation legend. Adjusted the Extras tabs and verified all twelve deltas.

## 0.1.20 - 2026-12-29
- Added 1,518 dialogue rows in the five eighth scenes and UFN's seventh scene, including both late-night snack branches. The build has 11,631 translated dialogue rows.
- Updated 28 speaker labels to Tatesato. Translated Extras tabs, the Replay and Music legends and replay character tabs. Verified eleven deltas.

## 0.1.19 - 2026-12-29
- Added 1,452 dialogue rows in the five character routes and UFN's curry scene, including all three cooking choices. The build covers 10,113 dialogue rows.
- Translated 66 Options sprites and the controller legend. Verified nine xdelta files and all three Options pages in headless Vita3K.

## 0.1.18 - 2026-12-29
- Added 1,486 rows across all five character routes and UFN scene five, including all three kick-training choices. The build covers 8,661 dialogue rows.
- Corrected line alignment in Mirako's gate scene and Totomaru's birthday date. Standardized the outer dialogue punctuation to match the English opening scenes. Verified eight deltas.

## 0.1.17 - 2026-12-29
- Added the fifth scenes for Konparu, Kira, Mirako and Houoh, plus UFN's beach scene. The 1,314 new dialogue rows bring the build to 7,175.
- Enlarged the four time labels on the date cards. Rebuilt and verified all eight deltas.

## 0.1.16 - 2026-12-29
- Added 251 dialogue rows for Totomaru's birthday, bringing the total to 5,861. Preserved both name variants.
- Connected the new BC3 date atlas to its metadata and verified all eight deltas. Confirmed the numeric date and English time label in the UFN introduction.

## 0.1.15 - 2026-12-29
- Added 605 dialogue rows in Mirako and Houoh's fourth scenes and the remaining UFN scene three shopping choices. The build covers 5,610 rows.
- Verified the eight files and replayed the UFN introduction in headless Vita3K. This build contains the English date atlas extension but still points to the original Japanese texture. The next build updates its metadata.

## 0.1.14 - 2026-12-29
- Added 662 rows in Totomaru, Konparu and Kira's fourth scenes. The 5,005 dialogue rows now include the picnic preparations and lunch with the Kira brothers.
- Verified all seven deltas against the built files. Reached Totomaru's opening in muted headless Vita3K. Hinako's default name still displays in Japanese.

## 0.1.13 - 2026-12-29
- Added 710 rows in Kira, Mirako and Houoh's third scenes and the first part of UFN scene three, including both shopping branches. The build has 4,343 dialogue rows.
- Adjusted the selected Yes and No button backing. Confirmed the story prompt in Vita3K.

## 0.1.12 - 2026-12-29
- Added the third Konparu scene, bringing the build to 3,633 text rows. Moved the dialogue atlas to an aligned extension of the resource stream. Converted the selected texture to native BC3, preserving unrelated compressed blocks.
- Both English confirmation choices displayed during name and story selection. The selected state overlaps the gold text underneath. The next build adjusts its backing.

## 0.1.11 - 2026-12-29
- Added the third Totomaru scene. Reworked the 25 managed prompts in place, keeping original string offsets and method references. Verified the name and route prompts in Vita3K.

## 0.1.10 - 2026-12-29
- Added the second UFN scene and both branches, the English name form and the first managed prompt pass. The form worked, but the relocated prompts still displayed Japanese.

## 0.1.9 - 2026-12-29
- Completed the second scenes for Kira, Mirako and Houoh. The five character routes now have both opening scenes translated. Cleaned the remaining characters at the edge of the character description sprites.

## 0.1.8 - 2026-12-29
- Added the second scenes for Totomaru and Konparu. Corrected the Konparu reaction offset and checked the surrounding dialogue.
- Corrected nameplate transparency, moved the controls to the proper atlas area and shortened the descriptions to fit the original sprite mesh. Verified the Totomaru selection screen and found one residual glyph at the edge of the description.

## 0.1.7 - 2026-12-29
- Added English route selection, character selection and control labels to the two loose Unity streams. The five-file patch retains the original stream sizes.

## 0.1.6 - 2026-12-29
- Completed the Konparu, Kira, Mirako and Houoh openings. Added 951 lines across their alternate name branches, narration and dialogue. The six first scenes and shared battle ending now total 1,599 English text rows.
- Verified the three-file patch and replayed the UFN entry route.

## 0.1.5 - 2026-12-29
- Finished the Totomaru and UFN opening scenes, adding 324 text rows. Added a repeatable 80-row scene import helper and checks for duplicate IDs and name tokens.

## 0.1.4 - 2026-12-29
- Added 2,160 taunt options and 180 reactions as drafts. Matched 2,012 entries to the prior project by ID and source hash and translated the other 328. Verified score flags, voice keys, line breaks and table readback.
- The battle interface and option widths still require in-game checks.

## 0.1.3 - 2026-12-29
- Localized all five title commands in both sprite states. Verified the menu and the first 14 UFN lines in headless Vita3K. The title logo remains Japanese.
- Added the title stream to the verified xdelta package.

## 0.1.2 - 2026-12-29
- Added the second 80-row slice for Totomaru and UFN and 2,487 draft speaker labels. The scenario archive contains 10,943 English entries.
- Verified the first 14 UFN dialogue lines including three-line layout. The dynamic player name still displays in Japanese.

## 0.1.1 - 2026-12-29
- Verified the JP package and installed version 01.02 in a dedicated muted headless Vita3K profile. Built Unity and PSARC inventory, extraction, validation and patch tools.
- Translated the first 80 rows of each of the Totomaru and UFN openings, the shared battle ending, all scripted choices, replay titles and primary speaker labels.
- Used My Perfect Honey from the title artwork for the SFO. Verified archive and SFO deltas against the clean copy. Tested seven opening lines in UFN.

## 0.1.0 - 2026-12-29
- Project initialized from retro-trans/Elminage-II guides: BASE_RULES.md, AGENTS.md, debug_tools_guide.md.
- Fetched via NoPayStation (cached PSV_GAMES.tsv): Kenka Bancho Otome ~Kanzen Muketsu no My Honey~ (romanized by NPS as Absolutely Invincible My Honey) [PCSG01042, JP, PS Vita]; third title in the Kenka Bancho Otome series.
- PKG from Sony CDN, expected 1,707,004,384 bytes; SHA256 to verify: 667e84fa2775075790e830cb0d752ae8cf9febb3e85640dfae4c1bcb1c35434a.
- License: zRIF decoded to work.bin (512-byte NoNpDrm RIF); CONTENT_ID JP0365-PCSG01042_00-0000000000000000 verified.
- Required FW: 3.65 (3.61+ variant).
