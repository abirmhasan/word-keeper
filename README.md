# Word keeper

**Open the app: https://abirmhasan.github.io/word-keeper/**

A free English dictionary (277,914 entries, with Bengali meanings for 35,600 of them) with quizzes on your own words and a Learn section. Plain HTML and JavaScript: no build step, server or API key.

## Put it on your iPhone, free, using only the phone
1. In the Files app, tap `word-keeper.zip` to unzip it.
2. In Safari, sign in at github.com and create a new **public** repository called `word-keeper`.
3. On the new repository's page tap "uploading an existing file", then "choose your files". Open the unzipped folder, select every file, and wait for the uploads to finish. Tap "Commit changes".
4. Open Settings, then Pages. Under Branch choose `main` and `/ (root)`, then Save. Wait about two minutes.
5. Open `https://YOUR-USERNAME.github.io/word-keeper/` in Safari. Tap Share, then Add to Home Screen.
6. Open it from the Home Screen once and leave it open for a few minutes on Wi-Fi. It saves the dictionary (about 67 MB) for offline use.

Your words stay on that phone unless you turn on Progress > Automatic online backup, which saves them to a private GitHub repository of yours. You can also save a backup file from the same screen.

## Run it on a computer
`python3 -m http.server` in this folder, then open http://localhost:8000

## Word Smart lessons
Learn > Word Smart has 1,216 words in 120 lessons. They load by themselves from `word-smart-pack.json` and work offline afterwards. The words follow the order of the book Word Smart, with page numbers for readers who own it. The meanings and sentences are not from the book: they were written for this app or come from the sources below. This app is not connected with the book's author or publisher.

## What is in this repository
| File | What it is |
|---|---|
| `index.html` | The whole app: design, quizzes, lessons and backup |
| `d0.json` to `d41.json`, `index.json`, `words.txt`, `add.json` | The dictionary |
| `course.json`, `exercises.json`, `pool.json` | Lessons, roots, confusing pairs and quiz choices |
| `bn.json` | Bengali meanings |
| `word-smart-pack.json` | The Word Smart lessons |
| `sw.js`, `manifest.json`, `icon.png` | Offline use and the Home Screen icon |
| `source/` | The lesson and exercise text and the scripts that build the dictionary and the Bengali meanings |

## Data and licences
- Open English WordNet 2025 and English WordNet 2022, CC BY 4.0, derived from Princeton WordNet (LICENSE-WordNet.txt)
- English Wiktionary (en.wiktionary.org) contributors, CC BY-SA 4.0, through kaikki.org and the @langle/en-defs package; entries were selected and shortened
- Wordset dictionary, CC BY-SA 4.0
- Webster's Unabridged Dictionary, 1913, public domain (used only for words missing elsewhere)
- Sentences from Tatoeba (tatoeba.org) contributors, CC BY 2.0. Repeated names were changed.
- Moby Thesaurus, public domain
- IPA from open-dict-data/ipa-dict, MIT
- Bengali meanings (`bn.json`), CC BY-SA 4.0: from the npm package @langle/en-bn, which draws on English Wiktionary contributors, Wikidata (CC0) and meanings written by AI. Entries were selected and filtered, and about 1,900 were corrected or added for this app with AI help. The lists are in `source/`.
- The Word power lessons and about 160 modern or basic entries were written for this app.
