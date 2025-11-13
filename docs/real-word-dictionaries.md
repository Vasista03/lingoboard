Real-word dictionary growth (Roman script)

Goal: Ensure every added token in `packs/<lang>/dictionary.txt` is a real word, not synthetic.

1) Prepare wordlists (romanized)
- Create text files with one token per line, lowercase Latin only.
- Default location: `backend/data/wordlists/<lang>.txt` for `hi`, `bn`, `mr`, `te`, `ta`.
- You can use your own folder and pass it with `--lexicon <dir>`.

2) Replace previously generated gibberish
```powershell
py -3 backend\scripts\grow_dictionaries.py --languages hi,bn,mr,te,ta --input packs --replace-generated --lexicon backend\data\wordlists
```
The script finds the prior block titled `# Auto-generated additions (...)` at the end of each `dictionary.txt`, removes it, and inserts the SAME COUNT of real words sampled from your wordlists, assigning plausible frequencies.

3) Grow only with real words up to a target
```powershell
py -3 backend\scripts\grow_dictionaries.py --languages hi,bn,mr,te,ta --input packs --target 1000 --lexicon backend\data\wordlists
```
The tool no longer synthesizes tokens; it uses only your wordlists. If a list is too small, it will tell you how many more words to add.

4) Clean existing dictionaries by removing non-lexicon tokens, then fill with real words
```powershell
py -3 backend\scripts\grow_dictionaries.py --languages hi,bn,mr,te,ta --input packs --target 1000 --lexicon backend\data\wordlists --validate-existing
```
This keeps only tokens that exist in your wordlists and then adds more from the same lists until each dictionary reaches the target count.

Notes
- Starter wordlists are included under `backend/data/wordlists/` — expand them to your needs.
- Format for dictionary.txt remains `token frequency`. The generator assigns the frequency numbers for new entries.
