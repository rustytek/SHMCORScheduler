# Schedule Parser User Manual

2.  Sign in with your Google Account.
3.  **Allow Access**: You must check the boxes to allow reading Sheets and writing to Calendar.
4.  Copy the code (if shown) or just close the window if it auto-completes.

## Routine Use
After the first time:
1.  Run the App.
2.  Enter Sheet URL (or it remembers if you modify the code to save it).
3.  Enter Name.
4.  App finds shifts -> Type 'y' -> Done.

## Test Mode (No Login Required)
If you want to test the parsing without logging in:
1.  Run the app.
2.  When asked for Sheet URL, type `local`.
3.  Ensure a `schedule.csv` file is in the same folder.
4.  The app will read the local file and show you what it found, *skipping* the calendar add step.

## Sheets Dry-Run Mode (Login Check)
If you want to test the Google Sheets login and parsing *without* adding events to the calendar:
1.  Run the app.
2.  Choose **Option 3** (or type `test`).
3.  Enter your Google Sheets URL and login if prompted.
4.  The app will fetch and parse the data, but will **NOT** create any calendar events.

## Files
- `ScheduleParser.exe`: The main app.
- `credentials.json`: Created after you enter the Client ID/Secret. **Keep this secret.**
- `token.pickle`: Created after you log in. Matches your Google User to the App.
