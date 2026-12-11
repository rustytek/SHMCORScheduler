# Google Cloud Setup Guide

This guide explains how to get the **Client ID** and **Client Secret** needed for the Schedule Parser application.

## Prerequisites
- A Google Account (Gmail, Workspace, etc.).
- Access to the [Google Cloud Console](https://console.cloud.google.com/).

---

## Step 1: Create a Project
1.  Go to the [Google Cloud Console](https://console.cloud.google.com/).
2.  Click the **Select a project** dropdown at the top-left (or the name of your existing project).
3.  Click **New Project**.
4.  Enter a name (e.g., `ScheduleParser`) and click **Create**.
5.  Wait a moment, then select your new project from the notification bell or the dropdown.

## Step 2: Enable APIs
The app needs permission to talk to Google Calendar and Google Sheets.
1.  In the Dashboard, check the search bar at the very top.
2.  Search for **"Google Calendar API"**.
    - Click on it in the results.
    - Click **ENABLE**.
3.  Go back to the search bar.
4.  Search for **"Google Sheets API"**.
    - Click on it in the results.
    - Click **ENABLE**.

## Step 3: Configure Consent Screen
This configures the "Login with Google" screen.
1.  In the left menu (click the 3 lines if hidden), go to **APIs & Services** > **OAuth consent screen**.
2.  Select **External** and click **CREATE**.
3.  **App Information**:
    - **App name**: `ScheduleParser`
    - **User support email**: Select your email.
    - **Developer contact information**: Enter your email again.
4.  Click **SAVE AND CONTINUE**.
5.  **Scopes**: Skip this page. Scroll down and click **SAVE AND CONTINUE**.
6.  **Test Users**: If the app remains in Testing mode, add the Google account(s) that will use the application. Click **SAVE AND CONTINUE**.
7.  **Summary**: Click **BACK TO DASHBOARD**.

## Step 4: Create Credentials
Now we generate the specific keys for the app.
1.  In the left menu, go to **APIs & Services** > **Credentials**.
2.  Click **+ CREATE CREDENTIALS** at the top.
3.  Select **OAuth client ID**.
4.  **Application type**: Select **Desktop app**.
5.  **Name**: Leave as `Desktop client 1` or name it `App Key`.
6.  Click **CREATE**.

## Step 5: Get Your Keys
1.  A popup will appear saying "OAuth client created".
2.  You will see two long strings of text:
    - **Your Client ID**
    - **Your Client Secret**
3.  **COPY THESE** and keep them safe.
4.  When you run the Python application (`python main.py`) for the first time, it will ask for these. Paste them in.

---

## Printing to PDF
To save this guide as a PDF:
1.  Open this file in a web browser (or the HTML version provided).
2.  Right-click and select **Print**.
3.  Choose **Save as PDF** as the printer.
