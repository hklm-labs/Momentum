# Momentum

A gamified, Persian-language (RTL) daily task-management app built with [Flet](https://flet.dev) (Python).

> **Status:** Development halted by the original author at **v0.6.8**. The code is published here in case someone wants to pick it up and keep going — issues, forks, and PRs are welcome.

## Screenshots
![Home screen](screenshots/home.jpg)
![Reports screen](screenshots/reports.jpg)
![Home screen2](screenshots/home2.jpg)
![AboutUs_screen](screenshots/abous_us.jpg)
![Overduedtasks_bottomsheet](screenshots/overdued-bottomsheet.jpg)

## Features

- **Task management** — add, edit, delete, and complete tasks with priority, owner, date, and time
- **Recurring tasks** — completing a repeating task automatically spawns its next occurrence
- **Streaks** — tracks daily completion streaks, with an alert if a streak gets broken
- **XP & tiers** — six user tiers (from جوینده to اسطوره) based on XP and streak milestones
- **Badges** — 10 unlockable achievement badges (first task, 7/30-day streaks, XP milestones, etc.)
- **Reports** — weekly breakdown and stats view
- **Overdue tasks** — dedicated bottom-sheet view for anything past due
- **Settings** — light/dark theme toggle, clear-all-tasks option

## Tech stack

- **Language:** Python 3
- **UI framework:** [Flet](https://flet.dev) (Python wrapper over Flutter)
- **Persistence:** flat-file JSON (`tasks.json` in the working directory) — no database or backend
- **No environment variables or external services required**

## Getting started

```bash
pip install -r requirements.txt
python main.py
```

### Assets

The app expects an `assets/` folder alongside `main.py` containing:

- `Vazir-Medium.ttf` (the Vazir font, used throughout the UI)
- Badge and tier icon images (e.g. `badge1.png`, `Icon_T1.png`, etc. — see `badges.py` for the full list of referenced filenames)

Without these, the app should still run, but fonts and icons will be missing.

## Project structure

```
main.py                        # App entry point, core Task/App logic, main UI
badges.py                       # Badge definitions and XP tier logic
views/
  reports_view.py               # Stats/reports screen
  settings_view.py              # Settings screen
  weekly_details.py             # Weekly breakdown view
  overdue_bottom_sheet.py       # Overdue tasks bottom sheet
```

## Known gaps / incomplete areas

These were left unfinished when development was halted:

- Several settings are placeholders / disabled stubs: theme customization, Google Calendar sync, alarm sound, and the donation/support link (currently points to flet.dev)
- The "About us" section's GitHub link is a placeholder URL
- No automated tests
- UI text and code comments are in Persian; no English localization yet

## Contributing

This project has no active maintainer right now. If you'd like to continue it, feel free to fork and open a pull request. MIT license has been set. Contributions are welcome under the terms of the MIT License.
## Contact

- Email: `hklm.labs@gmail.com`
- Telegram: [@The_V4nguarD](https://t.me/The_V4nguarD)
