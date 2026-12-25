# ESP32-S3 Bench Guide — Streamlit edition

A Streamlit port of [ESP32 Labs](https://github.com/agharsallah/esp-labs-web) by Abderrehmen Gharsallah
([kindzhon/esp-labs-web](https://github.com/kindzhon/esp-labs-web) fork): 32 hands-on ESP32-S3 labs with
live interactive simulators, a pinout, the firmware code reader, a readable chip datasheet, a C++ phrasebook
and Espressif's reference manual — in 12 languages.

Everything from the original React app is rendered natively by Streamlit:

| Section | What you get |
| --- | --- |
| **Labs** (home) | Hero with progress HUD, "continue" card, 6 tracks / 32 lessons, bench kit finder, ticked-step progress kept in the session |
| **Lesson** | Goal, "you will learn" chips, wiring table, commands table, DevKitC-1 pinout SVG, tickable steps, note, **interactive simulator**, prev/next navigation, and a **code tab** with the firmware files |
| **Datasheet** | Chip at a glance, pin picker with functions/strapping/gotchas, 32-block peripheral atlas with registers, memory map, clock tree, power modes, and a reference reader with inlined figures and search |
| **Phrasebook** | 196 C++ terms, each explained three ways (one line, plain words, deep dive) with an example |
| **Settings** | Language (12 locales, RTL aware), calm mode for the simulators, reset progress |
| **About** | Credits, license and links to the original projects |

## Run locally

```bash
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

Python 3.10+ is recommended (tested on 3.13 with Streamlit 1.69).

## How it is built

- `streamlit_app.py` — entry point: page config, session state, `st.navigation` top bar (Labs · Datasheet ·
  Phrasebook · Settings · About) and theme CSS injection.
- `app/data.py` — pure data layer over the JSON in `data/` (lessons, chip, glossary, firmware, UI catalogues),
  translations with i18n plural handling, progress state helpers.
- `app/i18n_extra.py` — shell-UI strings (navigation, section labels, settings/about pages) for the 10 locales
  that do not live in the original catalogues; English and Simplified Chinese are in `app/data.py`.
- `app/theme.py` — design tokens and CSS mirroring the original `tokens.css` (drafting-paper background, dark
  PCB hero, copper accents, terminal styling, RTL overrides).
- `app/simulators.py` + `app/sim_template.html` — the 13 preview widgets (`usb`, `hello`, `led`, `display`,
  `showcase`, `wifi`, `phone`, `weather`, `rfid`, `door`, `friends`, `ble`, `sound`) rebuilt as one
  self-contained HTML/CSS/Canvas component configured per lesson and embedded with `st.iframe`.
- `app/reference.py` — splits `assets/reference/ESP32-S3_REFERENCE.md` into chapters, resolves citations
  (`T26.2`, `C2.3.5`, …) and inlines figures as data URIs so they render inside Streamlit.
- `app/views/` — `labs.py`, `datasheet.py`, `glossary.py`, `settings.py`, `about.py`.
- `data/` — extracted from the original project: `tracks.json` (tracks, board, icons, kit, locales),
  `content/<loc>.json` (lessons, chip, glossary per language), `ui/<loc>.json` (UI catalogues per language),
  `firmware/index.json` + `<env>.json` (34 PlatformIO environments with file trees and line counts).
- `assets/reference/` — Espressif's ESP32-S3 reference manual (markdown) and its figures.
- `tests/` — `python -m tests.smoke` (or `--quick`): data integrity, reference parsing, simulator template JS
  syntax (`node --check`), every lesson × variant × tab through Streamlit's `AppTest`, datasheet tabs, glossary,
  settings, about, translation-key and placeholder checks.

## Data provenance

Lesson content, chip data, translations and firmware files were extracted from the original repository with a
one-off esbuild script that imports the real TypeScript modules (including the translation overlays) and writes
plain JSON. The simulator widgets were re-implemented from scratch in vanilla JS/Canvas against the same lesson
data, so no React runtime is needed.

## Credits & license

MIT — see [LICENSE](LICENSE). Based on **ESP32 Labs** by Abderrehmen Gharsallah:
<https://github.com/agharsallah/esp-labs-web>. Firmware lives in <https://github.com/agharsallah/esp-labs>.
The ESP32-S3 reference text belongs to Espressif Systems and is kept in its original English.

## Deploy to Streamlit Community Cloud

1. Push this folder to a GitHub repository (e.g. `kindzhon/esp-labs-streamlit`).
2. Go to <https://share.streamlit.io> → **Create app** → **Deploy a public app from GitHub**.
3. Repository: `kindzhon/esp-labs-streamlit`, Branch: `main`, Main file path: `streamlit_app.py`.
4. Click **Deploy**. `requirements.txt` pins Streamlit, and `.streamlit/config.toml` carries the theme.
