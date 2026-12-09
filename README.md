# Karthik Tamil's Website

My personal website, built with React and Vite and hosted on GitHub Pages.
It includes my academic and personal projects such as an Etymology Tree Generator.

## Etymology Tree Generator

Enter an English word to see its ancestry as a tree. A Python script preprocesses Wiktionary data into small JSON files, so no backend is needed.

## Building the word JSONs

The generated files are not committed for space reasons. They are built before running or
deploying the site.

These are steps I took to generate these files:
1. Download [raw-wiktextract-data.jsonl.gz](https://kaikki.org/dictionary/raw-wiktextract-data.jsonl.gz)
   (about 2.9 GB) into the project root.
2. Run the script from the project root:

   ```bash
   python scripts/build_ety.py
   ```

The output goes to `public/ety/`, grouped by the first two letters of each word.

## Data credit

Etymology data comes from [Wiktionary](https://en.wiktionary.org) via
[Kaikki](https://kaikki.org), under CC BY-SA.