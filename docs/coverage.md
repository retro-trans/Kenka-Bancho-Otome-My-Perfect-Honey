# PCSG01042 English coverage

JP base game, APP_VER 01.00, VERSION 01.02. SHA-256 of supplied package matches the 0.1.0 record. The test profile has no update or DLC. Counts below describe the scenario extraction, including each separately stored variant. All dialogue rows have completed the three editorial passes.

| Route | Text rows | English | Speaker labels | Choices |
|---|---:|---:|---:|---:|
| Totomaru | 6,061 | 6,061 | 1,683 | 0 |
| Konparu | 5,856 | 5,856 | 1,493 | 0 |
| Kira | 5,409 | 5,409 | 1,612 | 0 |
| Mirako | 5,462 | 5,462 | 1,692 | 0 |
| Houoh | 5,655 | 5,655 | 1,749 | 0 |
| UFN | 5,798 | 5,798 | 2,200 | 39 |
| Shared battle ending | 4 | 4 | 0 | 0 |
| Scenario selection | 0 | 0 | 0 | 11 |
| Total | 34,245 | 34,245 | 10,429 | 50 |

The six replay lists have 140 English titles. The two SFO title fields and five title commands in both visual states have English versions. The 44,864 scenario entries include 10,429 reviewed speaker labels. The speaker label uses Hinako for the default name and the original dynamic player key for custom names. The custom first name has four input slots. The alternate branches keep the name token.

The opening and continuation scripts each reviewed 80 consecutive dialogue rows per scene. UFN keeps Hikaru's identity in the group conversation, including the kick in the gym. Totomaru's route uses the default and custom name variants in both the introduction and the confession. The first batch corrected a missed line about going to the arcade during summer break. The second ends mid-exchange in both scenes. Snake is the working nickname for Hebikawa. The rival group uses Uramishima Family. Minor names with provisional readings are marked in the glossary. The speaker group with a hidden identity uses ??? until the reveal.

The 209 non-volume TextAssets contain 189 scenarios, battle_bad, six replay lists and 13 other resources. The 7,780 .vol entries are voice-volume data. Remaining tables include tanka, tankareaction, battle, chara_info, _chara_info, macro, sysvoice_info, voice_info, info and four preload lists. The 2,160 taunt fragments and 180 reactions have completed accuracy, editorial and proofreading reviews. Of these, 2,012 were matched by ID and source hash to the prior project. All 2,340 retain their scoring flags and voice keys. Character and system tables contain engine keys, voice IDs and asset paths. The remaining Japanese strings in those tables identify costumes, expressions, control commands and debug labels. The Unity inventory covers 61 members, 3,912 textures, 4,480 sprites and 14,902 MonoBehaviours. The build includes English UI labels, name entry instructions, date cards, dialogue controls, save graphics, credits and movie text. The 11 MP4s include the opening, six endings, the bonus anime, two logos and a startup notice.

## Video, graphics and interface coverage

| Content | Localized text | Review |
|---|---|---|
| attention.mp4 | Startup notice and matching static texture | Notice checked against source and decoded sample |
| opening.mp4 | Title cards and song credits | Opening, middle and final title samples |
| ending_01_toto.mp4, ending_02_kon.mp4, ending_03_kira.mp4 | Cast and scrolling production credits | Each route decoded and sampled |
| ending_04_mira.mp4, ending_05_houo.mp4, ending_06_UFN.mp4 | Cast and scrolling production credits | Each route decoded and sampled |
| Movies/KBO_#01.mp4 | 79 speech cues, episode cards, signs, cast and staff roles | Two local speech recognition passes, timing review and decoded previews |
| logo.mp4, unity_logo.mp4 | Original company marks | Reviewed |
| Save thumbnails | Nine titles and save legends | Dimensions and image modes checked |
| Backgrounds | Nine signs across six locations | Source and translated crops checked |
| Battle | 36 hit captions, command labels, result cards and timer | Visual checks and timed input test |
| System prompts | 37 managed strings including save labels | Original string table offsets checked |

The names of credited staff with uncertain readings retain their original spelling. The subtitle timing review used local speech recognition and the Japanese dialogue in the supplied video. The first line appears at 1.64 seconds and the last ends at 413.82 seconds. The two theme songs retain the source performance. The episode has English song titles and credits. The ending credit rolls retain the Japanese spellings of individual contributors where a reading is uncertain. The anime cast follows the [official character profiles](https://kbo-anime.com/character/) and [production credits](https://kbo-anime.com/staff-cast/).

The original Japanese kana keyboard, school graffiti, ornamental writing in illustrations and company marks remain part of the artwork. The name form provides an English reading for Nakayama Hinako, and the English key opens the game's original Latin keyboard. Custom names are limited to four characters. The two-character family prefix is N. for custom speakers. Native trophy metadata and LiveArea assets belong to the Vita system.
## Playtesting

0.1.0 reached the original UFN opening. After Love Story showed an empty right-hand character list with Vulkan. Cross returned to route selection. 0.1.1 reached the first seven English lines. 0.1.2 reached the first 14 lines with a three-line exchange visible in frame 32 of work/ui/0.1.2-ufn-20261229T092720Z. No clipping was visible on those lines. The original renderer uses proportional spacing. The other routes, alternate names, live choices, battle, save/load, endings and physical Vita compatibility remain unverified.


 
0.1.12 verified the title, name entry, route and character screens and the two English confirmation prompts. See work/ui/0.1.12-after-20261229T102240Z, frames 08, 10, 12, 16 and 18. The selected Yes/No buttons have a visible double edge. The 25 managed prompts use their original heap addresses, and the Japanese name remains dynamic. The 0.1.12 archive contains 3,633 dialogue rows. The Kira third scene is in the working export for the next build.


0.1.14 reached the opening of Totomaru's route. Frames 22 and 28 in work/ui/0.1.14-after-20261229T103751Z show two English lines each with the original default name. The working export also includes 323 rows of Mirako scene four for the next build.

Reviewed all 662 new rows in 0.1.14 and all 323 in Mirako scene four for accuracy, voice and proofreading. Konparu's magazine passage keeps the unfinished kiss thought. Kira's lunch scene uses “our place” to show Nozomi's growing attachment. Mirako's teasing preserves the reference to “at least” across the earlier exchange. Corrected shifted exchanges in 04mira_04 at lines 83–99, 881–885, 923–925, 941–947 and 1011. The first-years' threat and Hikaru's insult retain their force. The magazine advice, teasing syllables and interrupted thoughts are deliberate fragments.

0.1.15 covers the rest of UFN scene three. The 140 Houoh and 142 UFN rows were checked in source order, followed by voice review and proofreading. Houoh calls Hikaru his big brother deliberately. The UFN sportswear branch keeps the joke about choosing an outfit before learning a sport. The protein game is rendered as mystery protein roulette. Corrected 05houo_04 lines 184–185 and 190–191 to distinguish Hikaru's complaint from Hinako's reply.

0.1.16 shows 7 / 20 and Noon in work/ui/0.1.16-ufn-20261229T104737Z frame 21. The date uses numeric month/day order. The time label fits within the original 48 px sprite. The background school sign still has Japanese lettering. Checked 251/251 Totomaru birthday lines and 296/296 Konparu cooking lines with the three review passes. The latter are only in the working export. Kept the alternate name variants, the interruption before the kiss, the repeated line for the recorder and the original quantities in the marinade. “Lifeguard” refers to the drink.

0.1.17 reviewed all 1,314 new rows. Kira's scene uses “big brother” for the childhood bond and Nozomi's present role. Mirako's class visit uses a Rube Goldberg machine for the PythagoraSwitch reference. Corrected the direction of Mirako's complaint at 04mira_05 lines 487–488. Houoh's visit to Suzukaze keeps the director's hesitation. The UFN scene preserves the fictional castle spelling Himejii and the mock battle name Shishikugahara. The English form of Uramishima Family follows the earlier project.

Working export after 0.1.17 includes the 274 lines of Totomaru scene six. Reviewed the two charms, the exam condition, the interrupted questions and the name alternatives. The reading Tatsuo is provisional, following the first game's glossary.

0.1.17 frame 21 in work/ui/0.1.17-ufn-20261229T105722Z confirms the larger time label. In 0.1.18 all 1,486 new lines received accuracy, voice and proofreading passes. The continued thought in Konparu's training scene is deliberately unfinished. Kira's park scene distinguishes the raid from a routine pickup. Mirako's producer uses the fawn nickname. Houoh and the boss discuss the marriage in private. The captain's exaggerated description of sepak takraw is meant to persuade the group to practice. The script uses regu, scissor kick and the original speed in km/h.

Review corrections at 04mira_04 lines 43, 50 and 1156, 01toto_05 lines 602 and 857–878, 03kira_05 line 637, 50ufn_04 lines 308 and 1373 and 02kon_06 line 277 restore the speaker boundaries and thought markers. The 2,153 punctuation edits are recorded by row ID in work/qa/speech-marks.json. The working export also includes 200/200 rows of Totomaru scene seven, with the scholarship discussion and the grade comparison between the two schools.

0.1.18 confirmed English dialogue and the Sakaguchi nameplate in Totomaru's opening. See work/ui/0.1.18-after-20261229T110656Z frame 26. The 0.1.19 sound, voice and system pages are visible in frames 12, 14 and 16 in work/ui/0.1.19-options-20261229T111725Z. The selected rows show the English descriptions. The other option states need testing.

0.1.19 reviewed 1,452/1,452 new dialogue rows for meaning, voice and spelling. Kept the original variant name tokens for the family trip, the interruption in Kira's plans, the exchanges about the picnic and the joke about wabi-sabi and wasabi. The speaking labels in the working file now cover 10,429/10,429 entries. The last 2,487 were reviewed after this build. The next build will include 28 changes from Tatsusato to Tatesato, following the provisional reading in the first game. The speaker ID list is in work/qa/speaker-edits.json.

0.1.20 reviewed all 1,518 added lines for accuracy, character voice and proofreading. The university names are fictional and the readings Haseda, Tohkyo and Yotsubashi are provisional. The promise about the mock exam and the repetitions during the hug are retained. Konparu's children play a mix of soccer, catch and house. Kira's new outfit scene keeps Hikaru's teasing. The ambiguous room assignment in Houoh's route remains ambiguous. The UFN branches use the same food references as the dinner scene. The 230 lines of Totomaru scene nine are in the working file for the next build, including the arcade exchange and the extra name variant.

0.1.20 and 0.1.21 reached Extras and Movies in Vita3K. The English page title and controls appear in work/ui/0.1.21-extras-20261229T113711Z frame 14. The selected tab is readable. The book partially covers the others, including the revised labels in frame 12. The school crest and title art still contain Japanese. Replay and Music pages await a live test.

Reviewed 1,316/1,316 new dialogue rows in order. Konparu's scene changes narrators at the interrupted kiss. Kira's proposal preserves the distinction between the couple and a world with only the two of them. Houoh's room assignment question keeps both variants. The UFN film title is rendered as Scream, Cockatrice. The working export includes 81/81 Totomaru and 325/325 Konparu lines in scene ten. The latter preserves the dream and waking perspectives, and the repeated grammar lesson.

0.1.22 reviewed all 1,561 added rows for accuracy, voice and spelling. Kira's scene repeats the earlier beach conversation verbatim. Mirako's scene keeps the threat and his joke about the gift. Houoh's scene uses furisode for the formal kimono and retains both photo variants. UFN practice keeps the captain's terminology and Houoh's exaggerated attack names. The name entry grid uses 59 additional managed literals, with page switch keys and the four-character limit. The underlying default Japanese name still controls the voice variants. The working export includes 229/229 lines of Totomaru scene eleven, including the return to Shishiku and the first-year challenge.

0.1.23 covers 1,012 new rows. Reviewed all 1,012 in scene order for accuracy, character voice and proofreading. The Konparu exchange uses cold turkey for the wordplay on quitting and friends. Kira's brother refers to their shared home and the two year groups. Mirako's date keeps both name variants and the birthday request. Houoh's album scene preserves the father's perspective on the twins. UFN repeats training camp rule three. Totomaru's first 80 rows of scene twelve cover the visit to the used bookstore. The rest of that scene is in the working file.

Fit edits in 02kon_11 lines 181, 316 and 327, 03kira_11 line 185, 04mira_11 lines 53, 127, 779, 822 and 1044, 05houo_11 lines 46, 190, 396 and 558 and 01toto_12 lines 23, 69, 77 and 90 keep the longest line at 680 pixels with the embedded font. All 34,043 scenario records passed the build checks. The earlier name tests showed the grid labels changed independently of the input choices. This build restores the original kana and labels the three character sets in English.

Vita3K 0.1.23 name input test in work/ui/0.1.23-names-20261231T021837Z. Frame 30 selects the English key, frame 32 shows all 52 Latin letters and frame 36 confirms the fourth slot accepted A. The English label slightly overlaps the school stamp. The next build moves the labels down. The name above the fields is a static reference for the default name.

0.1.24 reviewed 836/836 additional lines for meaning, voice and proofreading. Totomaru's film titles are fictional. The light sparring turns into a real match. Konparu's cafe scene retains the repeated refusal, the TV show reference and the chant. Kira's scene distinguishes Nozomi's class rivals from the third-year bosses. Mirako's manager discusses the July concert. Houoh describes a sworn brother of equal rank. The UFN training scene keeps the different roles and the mahjong rounds.

Fit edits in 01toto_12 line 344, 02kon_12 lines 64, 276, 439, 464 and 512, 03kira_12 lines 203 and 545, 04mira_12 lines 54, 107, 157 and 308 and 05houo_12 lines 67, 95 and 122. Maximum width 680 pixels. The working file also includes Totomaru scene thirteen, 239/239 rows.

0.1.24 headless Vita3K completed the Totomaru opening test. In work/ui/0.1.24-after-20261231T022444Z frame 06 the new labels clear the stamp. Frame 26 shows the English Sakaguchi nameplate and dialogue.

0.1.25 reviewed all 1,172 new dialogue rows for accuracy, voice and proofreading. Totomaru's exam wager keeps the top 100 condition. The Konparu children distinguish their brother from the visiting big bro. Nozomi's birthday is the 17th. Mirako asks Hinako to let him spoil her, and the extra five minutes extend the hug to ten. Houoh's route retains the distinction between Mother's Day and Father's Day gifts. The UFN barbecue keeps the two identities and Haruo Sakaguchi's promise.

Adjusted 01toto_13 lines 148 and 707, 03kira_13 lines 105, 214 and 664, 04mira_13 line 703 and 05houo_13 lines 198, 377 and 383 for the 680-pixel limit. The working file adds Totomaru scene fourteen, 211/211 rows, including the karaoke excuse and the study group.

0.1.26 reviewed 613/613 new rows for accuracy, editorial voice and proofing. Totomaru's scene keeps the distinction between what the friends know about the crush and what they think of Shishiku. Konparu's narration switches to his perspective on the roof. The repeated apology retains both names. Fit changes in 01toto_14 line 458 and 02kon_14 line 833. The maximum width is 680 pixels. The working script also includes the 169 Kira and 99 Mirako rows in scene fourteen.

The first Extras test selected Gallery by default. Six tabs and their character cards appeared in work/ui/0.1.25-replay-20261231T023333Z frames 12 through 22. The 0.1.26 build adds translated gallery labels and a replacement English title logo. It retains the Japanese school crest as part of the artwork. The English stamp overlays the original mark. The Gallery viewer controls need a test with unlocked art.

The 0.1.26 test in work/ui/0.1.26-gallery-20261231T024116Z shows the title (04), the book and four readable tabs (10), and each of the six Gallery pages (12 through 22). The name cards and selected tabs fit. The other tabs overlap, so their captions are smaller and aligned right in the next build.

0.1.27 reviewed 605/605 additional dialogue rows for accuracy, editorial voice and proofreading. Kira and Mirako use the same Death Parade terminology as Konparu. Houoh keeps the name variants and the distinction between a temporary switch and telling friends the truth. The UFN barbecue exchange retains the slip from senpai to kun and the yellow card. Fit edits in 03kira_14 line 194 and 04mira_14 lines 26, 211, 332 and 437. The working file also covers the two first barbecue branches and the fried egg scene, 266 additional rows.

The 0.1.27 test reached Replay in work/ui/0.1.27-replay-20261231T024653Z, frames 18 through 28. The selected captions are legible. Unselected captions and the Gallery tab in Extras need the same right alignment as the revised gallery tabs. The list is locked in a fresh profile. The available titles still need a live fit check.

0.1.28 reviewed all 678 new UFN lines for accuracy, voice and proofreading, including the alternate cleanup choices and test of courage setup. The two brothers and the twins are distinct in the barbecue exchanges. Sakaguchi uses young master and young lady according to the switch. The fried egg scene retains the UFO interruption and the final red card. The fit edit at 50ufn_13_01b line 60 keeps the clothing shoot in summer. The working file includes Totomaru scene fifteen, 113/113 rows, and the beginning of Konparu scene fifteen.

0.1.29 reviewed all 1,311 new rows in source order for accuracy, voice and proofreading. The sports festival and Death Parade terminology matches the other routes. The two meanings of Hikaru are distinguished in Totomaru's scene. Konparu's cavalry battle preserves the interrupted confession and fall. Kira's brother remembers the children's home. Mirako's video scene keeps the solo debut and reunion distinct. Houoh's breakfast scene keeps Sakaguchi's slurred reply. The UFN pairs follow the game dialogue even where the year groups are inconsistent.

Fit edits in 02kon_15 lines 324, 1087 and 1224, 03kira_15 lines 463, 696, 830, 966, 1077, 1082 and 1140, 04mira_15 lines 315, 324, 331 and 399, and 05houo_15 line 133. Corrected the speaker and thought boundaries in 50ufn_14 lines 311–336. The new script passes the 680-pixel limit and all thought checks. The working file adds Totomaru scene sixteen, 160/160 rows.

The 0.1.28 probe in work/ui/0.1.28-probe-20261231T025737Z frame 67 displayed only the first word of each choice. Frame 75 showed the same truncation in history. All 50 commands now use an en space in place of an ASCII space inside the quoted argument. The English working files retain normal spaces. Shortened the longest options and added Opt and Jump to the managed UI. The history navigation graphics still need translation.

0.1.29 in work/ui/0.1.29-probe-20261231T030648Z frame 67 confirms all three cleanup options fit. Frame 73 confirms the history text and the Opt label. The first option opened the griddle scene. The next run tests movement to the third option and the history controls.

0.1.30 reviewed 1,265/1,265 added lines for meaning, character voice and proofreading. Totomaru keeps the exam deadline. Konparu and Houoh use the same gears metaphor throughout the hospital scene. Kira keeps Nozomi's distinction between the two groups. Mirako's rehearsal shifts viewpoint to him. Hayama and Mikasa are provisional readings in Houoh's scene. The UFN night walk preserves the nicknames, the LED badge reveal and the three friends holding hands. Fit changes in 01toto_16 line 295, 03kira_16 lines 261 and 453 and 50ufn_15 line 688. The working file includes 92/92 lines from Totomaru scene seventeen.

A check of the resulting sharedassets7 stream showed the history renderer was defined but not called in this build. The script now invokes it and checks the new texture offset and size. The next build will include the controls.

0.1.31 reviewed all 1,424 additional lines for accuracy, voice and proofreading. Totomaru's new phone problem retains both name versions. Konparu's Hoshiva scene keeps his public use of Hikaru and the private narration. The tire grab and cavalry battle are distinct in Kira's scene. Mirako's rehearsal distinguishes staging from choreography. The Kotobuki conversation keeps the distinction between a boyfriend and a husband. The UFN beach scene uses friend and junior for Kira's description of Hikaru. Fit and thought changes at 02kon_17 line 1097, 03kira_17 lines 393 and 843, 04mira_17 lines 114, 136 and 598 and 05houo_17 lines 357 and 661. The working script includes 209/209 Totomaru scene eighteen lines.

The history sprite is now in the sharedassets7 stream. The original date texture and new history texture have separate validated offsets and the metadata readback confirms BC3 for both. The 0.1.30 probe selected the griddle again. The 0.1.31 probe uses one fewer advance before moving through the choices.

The 0.1.31 headless probe in work/ui/0.1.31-probe-20261231T032810Z frame 69 confirms the English history controls. Timing varied between runs, so the runner now waits for the first selected option marker before moving down twice.

The 0.1.31 third-choice probe in work/ui/0.1.31-probe-20261231T033122Z frames 65, 67 and 69 confirms the trash branch and its history entry.

0.1.32 reviewed 1,171 additional lines for meaning, voice and proofreading. The eighteenth scenes include both name variants where present. The UFN night beach scene keeps Sakaguchi's distinction between the young master he serves today and the original Hikaru. Adjusted the narration at 05houo_18 line 444 to fit the 680-pixel limit. The 0.1.32 probe in work/ui/0.1.32-probe-20261231T034001Z reached the first-year and Totomaru options, then the face-off. Frame 27 shows the original Japanese action labels and button guide. The test copy starts at the opponent picker with the beach background. The distributed scenario retains its full introduction.

0.1.33 reviewed 925 lines for accuracy, character voice and proofreading. Totomaru's ice cream scene keeps the distinction between friends and a boyfriend. Konparu's tournament keeps the reference to his right hand. Kira's scene uses the same wording for default and custom name variants. The UFN beach scene preserves the first family trip and the two shouted secrets. Revised 01toto_19 line 62 and 03kira_19 line 176. The working script adds Totomaru, Konparu and Kira scene twenty.

The 0.1.33 probe in work/ui/0.1.33-probe-20261231T034845Z reached the rhythm fight against Totomaru. Frames 26–29 show the English action panels and guide. The outer edges of the side labels and the inner edges of the upper and right labels are obscured. The central selection effect uses a separate atlas. Frame 34 shows the live button prompts. The next pass needs to adjust the panel text and central selection effect.

0.1.34 reviewed 1,205 rows for meaning, voice and proofreading. Totomaru apologizes for the distance between them. Konparu's dream and apology keep his own responsibility explicit. Kira's two fights remain distinct. Mirako's dialogue uses Tatesato and From blue To green, and Kira's scene uses Shirokumart. Houoh's scene distinguishes the three-month dating advice from the actual marriage. The UFN ending preserves the fireworks joke and the club's disqualification. Fit edits in 01toto_20 line 182 and 05houo_20 lines 47 and 60. The working script also includes the complete UFN closing scenes, Totomaru scene twenty-one and Konparu's final date.

0.1.34 frames 26 and 28 show the second face-off layout and translated central action. The glow still showed the old character shape. Frame 48 shows the LOSE card and three Japanese recovery choices. These are serialized scene labels in Media/level28.

0.1.35 reviewed the next 1,255 rows for accuracy, voice and proofreading. Totomaru's mock exam scene uses the digits of the square root of two for the Japanese mnemonic. Konparu's last date includes both name readings and the lip balm callback. Kira's challenge keeps the conditions of the fight. Mirako's scavenger race distinguishes the borrowed person from the runner. Houoh's shopping scene preserves the brothers' chosen gifts. UFN closing variants match their shared scenes by source text and speaker. Fit changes at 01toto_21 lines 210 and 361 and 05houo_21 lines 109 and 428. The working file adds Totomaru, Kira and Mirako scene twenty-two.

0.1.35 frames 46 and 50 of work/ui/0.1.35-probe-20261231T040828Z confirm the recovery choices and the retry. The selected action text is English. A faint original character shape in the glow was addressed in 0.1.36.

0.1.36 reviewed 1,858 lines for meaning, character voice and proofreading. Totomaru's exam scene distinguishes the first-year leader from the two runners-up. Kira's fight preserves the boxing and grappling sequence. Mirako's scene preserves the maid costume, the two possible identities and the tabloid headlines. Houoh's scenes distinguish the family home from Suzukaze and keep the Scream, Cockatrice title. Fit changes in 01toto_22 line 381 and 04mira_22 line 780. The working file adds Totomaru, Kira and Mirako scene twenty-four.

0.1.36 frame 23 in work/ui/0.1.36-ufn-20261231T041941Z identified the control guide. 0.1.37 adds translated resources 7, 8 and 1563 after the existing dialogue atlas. The build verifies the appended bytes and the modified Unity objects.

0.1.37 reviewed 649 lines for accuracy, voice and proofreading. Totomaru's scene preserves the friendship before romance. Kira's birthday scene keeps the brothers' reconciliation. Mirako's scene retains the photographer's threat and the twin sister explanation. Corrected the two thought boundaries at 04mira_24 lines 295 and 298. Houoh's scene preserves the sibling cover story. The working script adds the end of Kira's route and Totomaru scene twenty-five.

The 0.1.37 test in work/ui/0.1.37-ufn-20261231T042429Z confirms the controls guide in frame 23. Frame 27 shows English Save and the original inactive labels. The 0.1.38 build adds the five inactive sprites. The native save screen showed only its background in the headless capture.

0.1.38 reviewed 704 additional rows for meaning, voice and proofreading. Totomaru's scene keeps the shared friendship and fighting partnership. Kira's proposal retains both name forms and the timing of his promise. Mirako's scene preserves the fans' call and response and the discussion with Hikaru. Houoh's announcement keeps the two identities and the adoption disclosure. Shortened 04mira_25 line 240. The working file includes Totomaru scene twenty-six.

The 0.1.38 test in work/ui/0.1.38-ufn-20261231T042909Z confirms the English dialogue menu in frames 23, 25 and 27 and the quick-save prompt in frame 31. The prompt defaulted to No.

0.1.39 reviewed 873 rows for accuracy, voice and proofreading. Totomaru's riverbank scene uses Ushimata, the provisional name from the original game project. Mirako's concert keeps the twin pun in Starlight☆Twin-kle Stars. Houoh's account distinguishes expulsion from permanent exclusion and uses the provisional reading Ugami Association. Fit change at 04mira_26 line 224. The working script includes Totomaru and Mirako scene twenty-seven.

The 0.1.39 test in work/ui/0.1.39-ufn-20261231T043428Z saved the first line, advanced to the protagonist's reply and loaded the first line again. Frames 25, 27, 29, 31 and 35 confirm the prompts and restored dialogue.

0.1.40 reviewed 1,059 rows for accuracy, voice and proofreading. Totomaru's scene distinguishes the friends' reaction from the protagonist's fears. Mirako's scene uses the same call and response as the concert. Houoh's scene retains the two visits to Suzukaze, the teacup and the formal request. Corrected thought boundaries at 01toto_28 lines 225, 226 and 229 and shortened line 323. The working script adds Totomaru scene twenty-nine and Mirako's ending.

0.1.41 completed the six routes, including all alternate names and endings. The default speaker label reads Hinako in dialogue and history. The quick-load test returned to the saved scene.

0.1.42 displayed the English taunt fragments and reaction in Vita3K. The timer still showed Japanese labels, prompting a separate edit to the memo texture.

0.1.43 checked the English countdown in an actual taunt. The save title uses KBO: Perfect Honey and the short route names Toto and Kon fit the original string slots. The native save overlay requires hardware testing.

0.1.44 confirmed the Shishiku Academy sign and Latin custom speaker label in headless Vita3K. The original name-entry grid still accepts kana and Latin letters and the English caption gives the default name.

0.1.45 re-extracted all reviewed dialogue, speaker labels, choices, replay titles and battle text from the verified deltas. The audit found no mismatches. The 37-delta package SHA-256 is 9847547ebf31041ccae52b541e7a15634ed97a84bb7c18802392c11de9c54eba.

The 0.1.45 bonus test opened Bonus Videos from the title menu, played the episode with English captions, paused, resumed, advanced 30 seconds and returned to the menu. The control strip covered part of the subtitles. The 0.1.46 build moves the subtitles up 79 pixels.

The 0.1.45 Totomaru ending test used a disposable scene redirect to the last narration. The clip played through the cast credits and Cross returned to the final illustration. See work/ui/0.1.45-probe-20261231T054440Z frames 21, 25, 28 and 30. The bonus test is in work/ui/0.1.45-ufn-20261231T054134Z.

0.1.46 verified 44,864 scenario entries, 2,340 battle entries, 37 managed strings and nine localized movies against the reviewed data. The 0.1.46 package SHA-256 is ca8136edba9352c33b35ab6a109afcb24504342963cc311eb2752dde3d326e5f.

The 0.1.46 bonus playback test kept both subtitle lines clear of the controller strip. Frames 10 and 22 in work/ui/0.1.46-ufn-20261231T054926Z show the opening line and the cue after seeking forward 30 seconds. Frame 24 shows the English bonus page after exiting.

The Konparu scene 21 custom-name test in 0.1.46 revealed that a leading name token rendered as the Japanese command name. The diagnostic run in work/ui/0.1.46-probe-20261231T055535Z compared five placements. Frame 54 confirms inline substitution and frame 57 confirms substitution with a zero-width space at the start of a line.

0.1.47 passed the complete readback audit. All 67 leading name tokens use the inline prefix. The 117 other name tokens retain their existing placement. The local package SHA-256 is bfe3c0e8399ede2fa397e52ea86d000de119882cf0c57c86f22cbf8a212a0f01.

The 0.1.47 test used a fresh muted Vita3K profile and an isolated redirect to Konparu's scene 21. The name A appeared in dialogue at record kboTEXT_02kon_21:91 and the next speaker label read N. A. See work/ui/0.1.47-probe-20261231T060107Z frames 54 and 57. The default-name branch and custom-name branch preserve the original voice references.

Playtesting covered representative scenes and UI across multiple builds. It included the UFN and Totomaru openings, branching choices, face-off, timed taunts, loss and retry, quick save and load, Options, Gallery, Replay, the bonus video and the Totomaru ending. Full route playthroughs, unlock progression, physical Vita playback and native save overlays remain unverified.

0.1.48 verified the English opening thumbnail on both sides of movie playback in Vita3K. The managed changes use the existing string heap and method bodies for name and save labels. The patch SHA-256 is 7be786426ed95ac5bc5d35e3e43fa0013d6a5393b7f6df634787b4df32da2404. The playtest log is in work/playtests/PCSG01042-20261231-131808.

0.1.49 restored the original confirmation format and labeled the default name on the form. The save list still uses the original time glyph and default name. The 37-delta package SHA-256 is 9c0a3f4730b3390beb1fc2cb9728fd697abb00120a796dfb911b327e81e7e9f9.

0.1.54 closes the battle and credit defects found while continuing the playtest from 0.1.49. The test loaded saves from August 1, 2 and 6, fought Mirako and Totomaru, and played the common route through August 7 to its ending, the full staff roll and the title. Extras then listed the ending, 15 music tracks and the August scenes. The 37-delta package SHA-256 is 33f2811277f9442393ada875f8980e1fe28203e4f0280a6c73910c9b878d7197. Screens and bug results are in work/playtests/PCSG01042-20261231-continued. The five character routes, the native save overlay and a physical Vita remain untested with this build.

0.1.55 passed the package audit. In Vita3K with the cheat file, the name form, cursor stops, space rule, 12-letter limit, backspace, Reset, prompt, a custom speaker label and new save subtitles were checked. Still untested: the form without the cheat file, loading older saves in this build, voiced lines and default-name branches after typing Hinako, the 12 shortened lines in game, and a physical Vita.

0.1.57 passed the audit with new checks for script numbers and box length. SHA-256 965e3363e34a2a1ef8fe4601cfd401f833a92c3f13dc07635f68bd5d372c3c4d. The name entry works with and without the cheat file in Vita3K. An older save, one fight, the defeat choices and Totomaru's route to May 3 were played. The other four routes and a physical Vita remain untested.

0.8.0 has the same 37 game files as 0.1.57. The English PKG was built with Retro Trans 0.5.30 and installed in Vita3K with all 133 files matching. With the movie pack and name entry file added, the name form, first story lines, an older save, the start of a fight and the subtitled bonus episode were checked.
