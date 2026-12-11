# SHMCORScheduler

SHMCORScheduler is a small, interactive Python utility for copying a personal work schedule from a Google Sheet into the primary Google Calendar. It is tailored to one specific schedule format and a hard-coded set of shift codes, times, and hospital locations; it is not a general-purpose scheduling application.

## Capabilities

- Reads values from the first worksheet of a Google Sheets spreadsheet using the Google Sheets API.
- Can load a local `schedule.csv` instead of Google Sheets for offline parser testing.
- Finds a row beginning with `DATE`, reads date columns in `MM/DD/YY` form, and finds the first later row whose first cell contains the supplied user name.
- Recognizes the hard-coded shift codes in `main.py`, including timed shifts, on-call-style entries, and vacation/off codes.
- Prints the parsed schedule and writes the same results, plus unknown/skipped codes, to `debug_output.txt`.
- Supports a Google Sheets dry-run mode that authenticates and parses without creating calendar events.
- In normal mode, asks for confirmation and then creates events in the user's primary Google Calendar.
- Performs a simple same-day, exact-summary duplicate check before creating a timed event.
- Stores OAuth credentials locally so subsequent runs do not always require repeating the browser login.

## Limitations

- There is no packaged executable in this repository. `pyinstaller` is listed as a dependency, but no executable, spec file, or release artifact is tracked here.
- The parser is highly format-specific. It expects dates in `%m/%d/%y` format, a first-column `DATE` header, and the user's name in the first column.
- Shift codes, times, locations, calendar selection (`primary`), and time zone (`America/Los_Angeles`) are hard-coded.
- Duplicate prevention is approximate: it compares exact event summaries within a day query and may not catch all duplicates or variants.
- Vacation/off codes are parsed, but calendar creation for `ALL_DAY` entries is currently broken by duplicate function definitions in `main.py`.
- Related latent issues exist for some `Y HF`/`Y HFH` shift variants and shifts whose start and end times are equal; see `AGENTS.md` for details before modifying the parser.
- There are no automated tests, continuous integration, packaging metadata, or command-line arguments.
- Network access, a Google account, Google Cloud OAuth credentials, and access permission to the spreadsheet are required for Google Sheets/Calendar modes.
- `schedule.csv` is not included and is intentionally gitignored because it may contain personal schedule information.

## Requirements and setup

Python 3 is required. Install dependencies from `requirements.txt`:

```bash
python3 -m venv .venv       # use python -m venv .venv if python3 is unavailable
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

For Google access, follow [`GOOGLE_CLOUD_SETUP.md`](./GOOGLE_CLOUD_SETUP.md) to create a Google Cloud OAuth desktop client and enable the Google Calendar and Google Sheets APIs. On first run, the script can prompt for the client ID and client secret and writes them to `credentials.json`; the browser OAuth flow then writes `token.pickle`.

Do not commit `credentials.json`, `token.pickle`, `schedule.csv`, or `debug_output.txt`; they are gitignored and may contain credentials or personal schedule data.

## Usage

Run the script interactively:

```bash
python main.py
```

The prompt offers three modes:

1. **Normal Google Sheets mode**: paste a Google Sheets URL or ID when prompted. After parsing and review, answer `y` to create calendar events.
2. **Local test mode**: enter `local` or option `2` with a `schedule.csv` file in the current directory. This parses and writes `debug_output.txt` without contacting Google Calendar.
3. **Google dry-run mode**: enter `test`, `dryrun`, or option `3`, then provide a sheet URL or ID. This uses Google authentication and Sheets access but does not create events.

The script also asks for the user's name as it appears in the first column of the schedule. Matching is case-insensitive substring matching.

## Development and verification

There is no test suite. A cheap syntax check is:

```bash
python3 -m compileall main.py   # or python -m compileall main.py inside an activated venv
```

Manual verification normally uses local mode with a non-sensitive sample CSV, or Google dry-run mode against a test spreadsheet. Do not use real schedule exports or credential files as committed test fixtures.
