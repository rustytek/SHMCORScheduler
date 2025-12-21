# Schedule Parser

A Python utility to parse work schedules from Google Sheets and automatically populate them into Google Calendar. It handles complex shift patterns, multiple locations (Sacred Heart & Holy Family), and vacation days.

## Features
- **Google Sheets Integration**: Directly reads your schedule from a Sheets URL.
- **Smart Parsing**: Recognizes shift codes (e.g., A, L, M, N) and maps them to specific times and locations.
- **Dry Run Mode**: Test login and parsing without modifying your calendar.
- **Local Mode**: Parse a local CSV file for testing.
- **Duplicate Prevention**: (To be implemented or handled by Calendar API logic).

---

## 🚀 First-Time Setup (Google Cloud Credentials)

To use this application, you must first create a "Client ID" and "Client Secret" to allow the app to securely access your Google account. This is free and takes about 2 minutes.

### Step 1: Create a Project
1.  Go to the [Google Cloud Console](https://console.cloud.google.com/).
2.  Click the **Select a project** dropdown at the top-left -> **New Project**.
3.  Enter a name (e.g., `ScheduleParser`) and click **Create**.
4.  Select your new project.

### Step 2: Enable APIs
1.  Search for **"Google Calendar API"** -> Click **ENABLE**.
2.  Search for **"Google Sheets API"** -> Click **ENABLE**.

### Step 3: Configure Consent Screen
1.  Go to **APIs & Services** > **OAuth consent screen**.
2.  Select **External** -> **CREATE**.
3.  Enter App Name: `ScheduleParser`, Support Email: (Your email), Developer Contact: (Your email).
4.  Click **SAVE AND CONTINUE** through the Scopes and Test Users sections (skip them).

### Step 4: Create Credentials
1.  Go to **APIs & Services** > **Credentials**.
2.  Click **+ CREATE CREDENTIALS** > **OAuth client ID**.
3.  **Application type**: Select **Desktop app**.
4.  Click **CREATE**.

### Step 5: Get Your Keys
1.  Copy the **Client ID** and **Client Secret**.
2.  Launch `ScheduleParser.exe`. It will ask you to paste these keys.

---

## How to Run

### Installation
1.  Download `ScheduleParser.exe` from the Releases (or `dist` folder).
2.  Place it in a folder of your choice (e.g., `Documents\ScheduleParser`).

### Usage Modes
When you run the app, you will see a menu:

1.  **Normal Mode (Paste URL)**:
    - Paste your Google Sheets URL.
    - The app will log in, read shifts, and ask to add them to your Google Calendar.

2.  **Local Test Mode**:
    - Place a `schedule.csv` file in the same folder.
    - Select this option to test parsing logic on that local file.

3.  **Dry-Run Mode (Login Only)**:
    - Best for verifying your Google Login and Sheet permissions.
    - Paste your URL. The app will fetch and parse data but **will NOT create any events**.

---

## Files
- `ScheduleParser.exe`: The main application.
- `credentials.json`: Stores your Client ID/Secret locally (keep safe!).
- `token.pickle`: Stores your login sesion so you don't have to log in every time.
- `debug_output.txt`: A log of what the app found (useful for checking accuracy).
