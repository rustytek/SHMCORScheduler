# AGENTS.md — SHMCORScheduler

This is the authoritative project and agent-instruction file for this repository. `CLAUDE.md` is a compatibility pointer only.

## Project overview

SHMCORScheduler is a small personal Python command-line utility that parses one specific work-schedule layout and copies selected shifts into the user's primary Google Calendar. It is tailored to hard-coded hospital shift codes, times, locations, and the `America/Los_Angeles` time zone. It is not a general-purpose calendar importer, web app, service, or distributable product.

Repository: https://github.com/rustytek/SHMCORScheduler

Implementation state:

- **Implemented:** interactive Google Sheets parsing, local CSV parsing, dry-run mode, hard-coded shift mapping, result logging, confirmation prompt, simple duplicate check, and Google Calendar event creation.
- **Partial/fragile:** duplicate prevention, handling of vacation/all-day entries, handling of some `Y` shift variants, and executable packaging.
- **Absent:** automated tests, CI, package metadata, command-line arguments, sample data, a tracked executable, and a PyInstaller spec file.

## Repository layout

```text
main.py                    Entire application: shift map, OAuth, Sheets fetch, parser,
                           calendar writes, and interactive menu
requirements.txt           Unpinned Python dependencies, including pyinstaller
GOOGLE_CLOUD_SETUP.md      Human setup guide for Google Cloud OAuth and API enablement
GOOGLE_CLOUD_SETUP.html    HTML rendering/copy of that setup guide
README.md                  Human-facing overview, capabilities, limitations, setup, and usage
.gitignore                 Excludes credentials, tokens, local schedules, debug output, and builds
```

There are no other source directories, tests, release artifacts, or persistent data files tracked in the repository.

## Runtime and data flow

1. `python main.py` starts a single interactive prompt. There are no CLI arguments.
2. The user either pastes/selects Google Sheets mode, enters local mode, or enters dry-run mode.
3. In Google modes, `get_credentials()` loads `token.pickle` if present, refreshes it if possible, or starts a localhost browser OAuth flow. If no `credentials.json` exists and no embedded client configuration has been filled in, the script prompts for a client ID and client secret and writes them to `credentials.json`.
4. `get_sheet_id_from_url()` extracts a spreadsheet ID from a normal Google Sheets URL or accepts a bare ID.
5. `get_sheet_data()` reads metadata for the spreadsheet, selects the first worksheet title, downloads values in range `A:ZZ`, and converts them to a pandas DataFrame with no header interpretation.
6. In local mode, `pd.read_csv('schedule.csv', header=None)` is used instead. `schedule.csv` is not tracked.
7. `parse_schedule()` searches for the first row whose first cell is exactly `DATE` after trimming/case normalization. It parses date header cells using `%m/%d/%y`, then scans subsequent rows until the first row whose first cell contains the entered user name, case-insensitively.
8. Each non-empty schedule cell is normalized by the active `clean_code()` implementation and looked up in the hard-coded `SHIFT_MAP`. Recognized entries become shift dicts; unknown entries are logged as skipped.
9. Parsed and skipped results are printed and written to `debug_output.txt` in the current working directory. This file includes the entered user name and schedule details.
10. Local mode and dry-run mode stop before calendar modification. Normal mode asks `Add these to Google Calendar? (y/n)`; only the exact answer `y` (case-insensitive) proceeds.
11. For each parsed shift, `create_calendar_event()` checks for an existing event with the exact same generated summary in a broad same-day query, then inserts a timed event into the hard-coded `primary` calendar.

## Build, run, and verification commands

Setup:

```bash
python3 -m venv .venv       # use python -m venv .venv if python3 is unavailable
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Run:

```bash
python main.py
```

Cheap syntax verification:

```bash
python3 -m compileall main.py   # or python -m compileall main.py inside an activated venv
```

There is no automated test suite. Manual verification options:

- Local/offline parser check: place a non-sensitive `schedule.csv` in the repo root, run `python main.py`, choose local mode, and inspect console output plus `debug_output.txt`.
- Google integration check: use a test spreadsheet and dry-run mode. This requires network access, OAuth credentials, and spreadsheet permission.
- Calendar-write verification: only use a test calendar/account or explicit user approval, because normal mode writes real events to the primary calendar.

`pyinstaller` is present in `requirements.txt`, but there is no tracked `.spec` file, `dist/` artifact, release binary, or documented packaging command. Treat executable packaging as incomplete rather than inventing release instructions.

## Important implementation caveats and latent defects

Do not assume the first function definitions in `main.py` are active. Python uses the later duplicate definitions:

- `clean_code()` is defined twice. The second definition overrides the earlier, more nuanced implementation. The active implementation strips whitespace and slashes, then keeps only the text before the first space.
- Because of that override, cells such as `Y HF` or `Y HFH` normalize to plain `Y`, which maps to the hard-coded 24-hour shift for the wrong location family. Do not treat `Y HF`/`Y HFH` handling as correct.
- `create_calendar_event()` is also defined twice. The later implementation overrides the earlier implementation that contained special handling for `ALL_DAY` entries.
- The active `create_calendar_event()` immediately parses `shift['start']` and `shift['end']` as `%H:%M`. Parsed vacation/off entries use `ALL_DAY`, so attempting to sync one raises `ValueError` before event creation. Vacation/off calendar creation is therefore broken even though those entries are present in `SHIFT_MAP` and can appear in parse output.
- The active event creator handles overnight shifts only when `end_time < start_time`. Shifts with identical start and end times (for example 24-hour/on-call-style mappings) become zero-duration same-day events rather than next-day events.
- Duplicate detection is intentionally simple but fragile: it compares exact summaries only and uses midnight-to-11:59 PM strings suffixed with `Z`, while event timestamps use `America/Los_Angeles`. This can miss duplicates because of timezone boundaries, changed codes, or summary variations.
- Date parsing accepts only `%m/%d/%y`; two-digit years and exact cell formatting are assumptions, not generalized input handling.
- The user-name match is the first case-insensitive substring match in column order after the date header. Similar names can select the wrong row.
- Errors from Google API calls are mostly printed rather than structured or fatal with clear exit statuses.

These are documented as current behavior. Fix them only when the user asks for behavior changes or bug fixes; documentation-only passes must not alter source code.

## Project conventions and constraints

- Preserve the simple interactive single-script model unless the user explicitly approves CLI arguments, batch operation, services, or scheduling.
- Do not commit credentials, OAuth tokens, real schedule exports, debug output, generated executables, virtual environments, or build artifacts. `.gitignore` already covers the known sensitive/generated files.
- Do not add real names, schedule data, calendar IDs, spreadsheet IDs, tokens, client secrets, or personal details to documentation, tests, fixtures, issues, or examples.
- Do not replace the hard-coded shift map with guessed values. Shift meanings and locations are domain-specific; require authoritative user input before changing them.
- Do not change the target calendar, timezone, or duplicate semantics without flagging the behavioral impact.
- Dependencies in `requirements.txt` are unpinned. Keep the project lightweight; do not add frameworks or large dependencies without need.
- `GOOGLE_CLOUD_SETUP.md` and `GOOGLE_CLOUD_SETUP.html` are user-facing setup material. Keep them consistent if either is edited.
- Do not commit or push as part of routine documentation or code edits unless the user explicitly asks; repository synchronization is managed centrally in the parent workspace.

## Security, privacy, and external-service notes

- The app uses Google OAuth scopes for calendar access and read-only Google Sheets access. Calendar scope allows writes; normal mode can create real events.
- OAuth uses an installed/desktop-app localhost flow. The embedded client configuration in `main.py` contains placeholders, not real secret values.
- `credentials.json` contains OAuth client configuration and `token.pickle` contains reusable user authorization material. Both are local-only and gitignored; never expose or commit them.
- `schedule.csv` and `debug_output.txt` can contain personal work-schedule information. Both are gitignored; never commit them or quote their contents in reports.
- Google Sheets and Calendar modes transmit schedule and calendar data to Google APIs. Local mode avoids those API calls but still writes potentially sensitive parse results to `debug_output.txt`.
- Use test accounts/test spreadsheets for verification whenever possible. Do not create or modify real calendar events without explicit user confirmation.
- Be a good API citizen: this is an interactive single-user utility, not a batch poller. Do not add loops, synchronization daemons, or repeated API calls without explicit approval.

## Agent quick reference

| Task | Where |
|------|-------|
| Change parsing behavior | `parse_schedule()` and active (later) `clean_code()` in `main.py` |
| Change shift meanings/times/locations | `SHIFT_MAP` in `main.py`, only with authoritative input |
| Change Google authentication | `get_credentials()` in `main.py` |
| Change Sheets retrieval | `get_sheet_id_from_url()` / `get_sheet_data()` in `main.py` |
| Change event creation or duplicate behavior | active (later) `create_calendar_event()` in `main.py` |
| Update human setup instructions | `README.md`, `GOOGLE_CLOUD_SETUP.md`, and matching HTML if applicable |
| Verify syntax | `python3 -m compileall main.py` |
