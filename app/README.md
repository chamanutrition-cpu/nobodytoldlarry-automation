# Banterly app source

Edit files here, never `docs/english/index.html` directly.

- `index.template.html` — the page markup, with include markers.
- `styles/` — all CSS, joined in the order listed in the template (later files win). `17-tokens.css` holds all colours, depth and motion; `18-look-a-premium.css` is the current design.
- `scripts/main/` — the main app script, split by area (state, sound, talk, lessons, review, course, onboarding...). Joined in order into one script.
- `scripts/` — extra scripts (icons and haptics, report a problem, home and reminders).

Build: `python3 tools/banterly/build.py` writes `docs/english/index.html`. The tests check that the built file matches the source.
