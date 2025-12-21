import pandas as pd
import os
import datetime
import pickle
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

# --- Constants & Configuration ---
SCOPES = [
    'https://www.googleapis.com/auth/calendar',
    'https://www.googleapis.com/auth/spreadsheets.readonly'
]
CALENDAR_ID = 'primary' 

SHIFT_MAP = {
    # --- SHMC Shifts (Sacred Heart) ---
    'A':  {'start': '06:30', 'end': '15:00', 'location': 'Sacred Heart Medical Center, 101 W 8th Ave, Spokane, WA 99204'},
    'A1': {'start': '06:30', 'end': '15:00', 'location': 'Sacred Heart Medical Center, 101 W 8th Ave, Spokane, WA 99204'},
    'A2': {'start': '06:30', 'end': '15:00', 'location': 'Sacred Heart Medical Center, 101 W 8th Ave, Spokane, WA 99204'},
    'A3': {'start': '06:30', 'end': '15:00', 'location': 'Sacred Heart Medical Center, 101 W 8th Ave, Spokane, WA 99204'},
    'A4': {'start': '06:30', 'end': '15:00', 'location': 'Sacred Heart Medical Center, 101 W 8th Ave, Spokane, WA 99204'},
    'A5': {'start': '06:30', 'end': '15:00', 'location': 'Sacred Heart Medical Center, 101 W 8th Ave, Spokane, WA 99204'},
    
    'B':  {'start': '06:30', 'end': '17:00', 'location': 'Sacred Heart Medical Center, 101 W 8th Ave, Spokane, WA 99204'},
    
    'C':  {'start': '06:30', 'end': '19:00', 'location': 'Sacred Heart Medical Center, 101 W 8th Ave, Spokane, WA 99204'},
    'C1': {'start': '06:30', 'end': '19:00', 'location': 'Sacred Heart Medical Center, 101 W 8th Ave, Spokane, WA 99204'},
    
    'D':  {'start': '11:00', 'end': '23:00', 'location': 'Sacred Heart Medical Center, 101 W 8th Ave, Spokane, WA 99204'},
    'E':  {'start': '14:30', 'end': '23:00', 'location': 'Sacred Heart Medical Center, 101 W 8th Ave, Spokane, WA 99204'},
    'H':  {'start': '08:30', 'end': '12:30', 'location': 'Sacred Heart Medical Center, 101 W 8th Ave, Spokane, WA 99204'},
    'J':  {'start': '18:30', 'end': '07:00', 'location': 'Sacred Heart Medical Center, 101 W 8th Ave, Spokane, WA 99204'},
    'P':  {'start': '08:30', 'end': '15:00', 'location': 'Sacred Heart Medical Center, 101 W 8th Ave, Spokane, WA 99204'},
    'R':  {'start': '08:30', 'end': '17:00', 'location': 'Sacred Heart Medical Center, 101 W 8th Ave, Spokane, WA 99204'},
    'T':  {'start': '08:30', 'end': '19:00', 'location': 'Sacred Heart Medical Center, 101 W 8th Ave, Spokane, WA 99204'},
    'Y':  {'start': '06:30', 'end': '06:30', 'location': 'Sacred Heart Medical Center, 101 W 8th Ave, Spokane, WA 99204'}, # 24hr SHMC

    'OC': {'start': '07:00', 'end': '07:00', 'location': 'Sacred Heart Medical Center, 101 W 8th Ave, Spokane, WA 99204'}, # On Call

    # --- HFH Shifts (Holy Family) ---
    'L':  {'start': '06:30', 'end': '15:00', 'location': 'Holy Family Hospital, 5633 N Lidgerwood St, Spokane, WA 99208'},
    'L1': {'start': '06:30', 'end': '15:00', 'location': 'Holy Family Hospital, 5633 N Lidgerwood St, Spokane, WA 99208'},
    'L2': {'start': '06:30', 'end': '15:00', 'location': 'Holy Family Hospital, 5633 N Lidgerwood St, Spokane, WA 99208'},
    'L3': {'start': '06:30', 'end': '15:00', 'location': 'Holy Family Hospital, 5633 N Lidgerwood St, Spokane, WA 99208'},

    'M':  {'start': '06:30', 'end': '17:00', 'location': 'Holy Family Hospital, 5633 N Lidgerwood St, Spokane, WA 99208'},
    'M1': {'start': '06:30', 'end': '17:00', 'location': 'Holy Family Hospital, 5633 N Lidgerwood St, Spokane, WA 99208'},
    
    'N':  {'start': '06:30', 'end': '19:00', 'location': 'Holy Family Hospital, 5633 N Lidgerwood St, Spokane, WA 99208'},
    'N2': {'start': '06:30', 'end': '19:00', 'location': 'Holy Family Hospital, 5633 N Lidgerwood St, Spokane, WA 99208'},
    
    'F':  {'start': '08:30', 'end': '17:00', 'location': 'Holy Family Hospital, 5633 N Lidgerwood St, Spokane, WA 99208'},
    
    'Y HF':   {'start': '06:30', 'end': '07:00', 'location': 'Holy Family Hospital, 5633 N Lidgerwood St, Spokane, WA 99208'},
    'Y HFH':  {'start': '06:30', 'end': '07:00', 'location': 'Holy Family Hospital, 5633 N Lidgerwood St, Spokane, WA 99208'},
    
    'OCOR': {'start': '07:00', 'end': '07:00', 'location': 'Holy Family Hospital, 5633 N Lidgerwood St, Spokane, WA 99208'}, # On Call

    # --- Vacation / Off ---
    'X':  {'start': 'ALL_DAY', 'end': 'ALL_DAY', 'location': 'Vacation / Off'},
    'G':  {'start': 'ALL_DAY', 'end': 'ALL_DAY', 'location': 'Vacation'},
}
# ... (Embedded Config remains same) ...

def clean_code(code):
    """
    Cleans shift codes:
    - Removes leading/trailing slashes (e.g., '/A' -> 'A')
    - Removes whitespace
    - Splits extra info for SOME codes, but keeps others like 'Y HF'
    """
    if not isinstance(code, str):
        return str(code)
    code = code.strip()
    if code.startswith('/'): code = code[1:]
    if code.endswith('/'): code = code[:-1]
    
    # Special handling for Y HF / Y HFH
    if 'Y HF' in code or 'Y HFH' in code:
        return 'Y HF'
        
    # Handle 'A(1)' or 'A 1' by taking first part, BUT careful not to break 'Y HF'
    parts = code.split(' ')
    if len(parts) > 0 and parts[0] in SHIFT_MAP:
        return parts[0]
        
    return code.split(' ')[0] # Default Fallback

# ... (get_sheet_id_from_url, get_sheet_data, parse_schedule remain same) ...

def create_calendar_event(service, shift):
    start_dt_str = f"{shift['date']} {shift['start']}"
    
    if shift['start'] == 'ALL_DAY':
        # All-Day Event
        event = {
            'summary': f"{shift['original_code']} - {shift['location']}", # e.g., "X - Vacation / Off"
            'location': shift['location'], # Optional for all day?
            'description': f"Shift Code: {shift['code']}\nUploaded by Schedule Parser",
            'start': {
                'date': shift['date'].strftime('%Y-%m-%d'),
            },
            'end': {
                'date': shift['date'].strftime('%Y-%m-%d'), 
            },
        }
    else:
        # Timed Event
        start_time = datetime.datetime.strptime(shift['start'], "%H:%M").time()
        end_time = datetime.datetime.strptime(shift['end'], "%H:%M").time()
        
        date_obj = shift['date']
        
        # Determine End Date (Handle Overnight)
        if end_time < start_time:
             # Ends next day (e.g., N shift 22:30 -> 07:00)
             # ALSO handles Y shift 06:30 -> 06:30 (next day) because 06:30 !< 06:30 is False? 
             # Wait: 06:30 < 06:30 is False. 
             # IF start == end (24hr exact), we want next day.
             end_date_obj = date_obj + datetime.timedelta(days=1)
        elif end_time == start_time:
             # 24 Hour Shift case (06:30 to 06:30)
             end_date_obj = date_obj + datetime.timedelta(days=1)
        else:
             end_date_obj = date_obj
            
        start_dt_iso = datetime.datetime.combine(date_obj, start_time).isoformat()
        end_dt_iso = datetime.datetime.combine(end_date_obj, end_time).isoformat()
        
        event = {
            'summary': f"{shift['original_code']} - Work",
            'location': shift['location'],
            'description': f"Shift Code: {shift['code']}\nUploaded by Schedule Parser",
            'start': {
                'dateTime': start_dt_iso,
                'timeZone': 'America/Los_Angeles', 
            },
            'end': {
                'dateTime': end_dt_iso,
                'timeZone': 'America/Los_Angeles',
            },
        }

    try:
        event = service.events().insert(calendarId=CALENDAR_ID, body=event).execute()
        print(f"Event created: {event.get('htmlLink')}")
    except Exception as e:
        print(f"An error occurred: {e}")

EMBEDDED_CLIENT_CONFIG = {
    "installed": {
        "client_id": "PASTE_CLIENT_ID_HERE",
        "project_id": "schedule-parser",
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token",
        "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
        "client_secret": "PASTE_CLIENT_SECRET_HERE",
        "redirect_uris": ["http://localhost"]
    }
}

def clean_code(code):
    """
    Cleans shift codes:
    - Removes leading/trailing slashes (e.g., '/A' -> 'A')
    - Removes whitespace
    - Splits extra info (e.g., 'A (Charge)' -> 'A')
    """
    if not isinstance(code, str):
        return str(code)
    code = code.strip()
    if code.startswith('/'): code = code[1:]
    if code.endswith('/'): code = code[:-1]
    # Handle 'A(1)' or 'A 1'
    code = code.split(' ')[0]
    return code

def get_sheet_id_from_url(url):
    """
    Extracts the Spreadsheet ID from a Google Sheets URL.
    Typical URL: https://docs.google.com/spreadsheets/d/SPREADSHEET_ID/edit...
    """
    if "spreadsheets/d/" in url:
        part = url.split("spreadsheets/d/")[1]
        return part.split("/")[0]
    return url # Assume they might have pasted just the ID

def get_sheet_data(creds, spreadsheet_id):
    try:
        service = build('sheets', 'v4', credentials=creds)
        sheet = service.spreadsheets()
        
        # Get sheet metadata to find the real title of the first sheet
        sheet_metadata = sheet.get(spreadsheetId=spreadsheet_id).execute()
        first_sheet_title = sheet_metadata.get('sheets', '')[0].get('properties', {}).get('title', 'Sheet1')
        
        print(f"Reading from sheet: {first_sheet_title}")
        # Use simple range notation which defaults to the whole sheet usually, or just Title
        result = sheet.values().get(spreadsheetId=spreadsheet_id, range=f"'{first_sheet_title}'!A:ZZ").execute()
        values = result.get('values', [])
        
        if not values:
            return None
            
        return pd.DataFrame(values)
    except Exception as e:
        print(f"Error reading Google Sheet: {e}")
        return None

def parse_schedule(df_raw, user_name):
    # Logic adapted from previous CSV version
    # df_raw is now a Pandas DataFrame from the Sheet API values
    
    print("Analyzing schedule data...")
    
    # Find the row index that contains "DATE" in the first column (or A)
    # The API returns a list of lists, usually converted to strings
    # We need to find the "DATE" row.
    
    date_row_idx = None
    for idx, row in df_raw.iterrows():
        # Check first few columns
        if len(row) > 0 and str(row[0]).strip().upper() == 'DATE':
            date_row_idx = idx
            break
            
    if date_row_idx is None:
        print("Could not find a row starting with 'DATE'. Check format.")
        return [], []
        
    print(f"Found DATE header at row {date_row_idx}")
    
    # Extract dates
    date_row = df_raw.iloc[date_row_idx]
    
    # Map column index to Date object
    col_date_map = {}
    for col_idx in range(len(date_row)):
        val = date_row[col_idx]
        if val and isinstance(val, str):
            try:
                # Handle 12/28/25 format
                val = val.strip()
                if not val:
                    continue
                # Sheets might return different formats, but CSV usually 12/28/25
                dt = datetime.datetime.strptime(val, "%m/%d/%y").date()
                col_date_map[col_idx] = dt
            except ValueError:
                pass 
    
    print(f"Found {len(col_date_map)} date columns.")

    # Find User Row
    user_row = None
    for idx, row in df_raw.iterrows():
        if idx <= date_row_idx:
            continue
        # Check first column for name
        if len(row) > 0:
            name_cell = str(row[0])
            if user_name.lower() in name_cell.lower():
                user_row = row
                print(f"Found user: {name_cell}")
                break
            
    if user_row is None:
        print(f"User '{user_name}' not found in schedule.")
        return [], []

    shifts = []
    skipped_items = []
    
    for col_idx, dt in col_date_map.items():
        if col_idx < len(user_row):
            cell_val = user_row[col_idx]
        else:
            continue # User row doesn't have data for this long
        
        if not cell_val: # Empty string or None
            continue
            
        code = str(cell_val)
        cleaned_code = clean_code(code)
        
        if cleaned_code in SHIFT_MAP:
            shift_info = SHIFT_MAP[cleaned_code]
            shifts.append({
                'date': dt,
                'code': cleaned_code,
                'original_code': code,
                'start': shift_info['start'],
                'end': shift_info['end'],
                'location': shift_info['location']
            })
        else:
            # Log skipped codes for debugging
            msg = f"{dt.strftime('%a %m/%d')}: '{code}' (Cleaned: '{cleaned_code}')"
            print(f"[DEBUG] Skipped unknown code: {msg}")
            skipped_items.append(msg)

    return shifts, skipped_items

def create_calendar_event(service, shift):
    start_dt_str = f"{shift['date']} {shift['start']}"
    # Handle overnight shifts (end time < start time)
    start_time = datetime.datetime.strptime(shift['start'], "%H:%M").time()
    end_time = datetime.datetime.strptime(shift['end'], "%H:%M").time()
    
    date_obj = shift['date']
    if end_time < start_time:
        # Ends the next day
        end_date_obj = date_obj + datetime.timedelta(days=1)
    else:
        end_date_obj = date_obj
        
    start_dt_iso = datetime.datetime.combine(date_obj, start_time).isoformat()
    end_dt_iso = datetime.datetime.combine(end_date_obj, end_time).isoformat()
    
    
    event_summary = f"{shift['original_code']} - Work"

    # --- Duplicate Check ---
    try:
        # Search events for the whole day to avoid timezone misses
        day_start = datetime.datetime.combine(date_obj, datetime.time(0,0)).isoformat() + 'Z'
        day_end = datetime.datetime.combine(date_obj, datetime.time(23,59)).isoformat() + 'Z'
        
        existing = service.events().list(
            calendarId=CALENDAR_ID,
            timeMin=day_start,
            timeMax=day_end,
            singleEvents=True
        ).execute()
        
        for e in existing.get('items', []):
            if e.get('summary') == event_summary:
                print(f"[SKIP] Duplicate event exists for {shift['date']}: {event_summary}")
                return
    except Exception as e:
        print(f"Warning: Could not check for duplicates ({e})")

    event = {
        'summary': event_summary,
        'location': shift['location'],
        'description': f"Shift Code: {shift['code']}\nUploaded by Schedule Parser",
        'start': {
            'dateTime': start_dt_iso,
            'timeZone': 'America/Los_Angeles', # Assume PST/PDT based on context
        },
        'end': {
            'dateTime': end_dt_iso,
            'timeZone': 'America/Los_Angeles',
        },
    }

    try:
        event = service.events().insert(calendarId=CALENDAR_ID, body=event).execute()
        print(f"Event created: {event.get('htmlLink')}")
    except Exception as e:
        print(f"An error occurred: {e}")

# RE-WRITING authenticate_google to return CREDENTIALS only, to allow building multiple services
def get_credentials():
    creds = None
    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)
    
    # Check if creds valid and has correct scopes
    valid = True
    if creds:
        if not all(s in creds.scopes for s in SCOPES):
            print("Scopes changed, re-authenticating...")
            valid = False
            
    if not valid or not creds or not creds.valid:
        if valid and creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = None
            if os.path.exists('credentials.json'):
                flow = InstalledAppFlow.from_client_secrets_file(
                    'credentials.json', SCOPES)
            elif EMBEDDED_CLIENT_CONFIG["installed"]["client_id"] != "PASTE_CLIENT_ID_HERE":
                print("Using embedded client configuration.")
                flow = InstalledAppFlow.from_client_config(
                    EMBEDDED_CLIENT_CONFIG, SCOPES)
            else:
                print("\n" + "="*60)
                print("                 FIRST TIME SETUP REQUIRED")
                print("="*60)
                print("To connect this app to your Google Calendar, you need two 'Keys':")
                print("1. Client ID     (Like a username for the app)")
                print("2. Client Secret (Like a password for the app)")
                print("\nIf you do not have these, follow these steps exactly:")
                print("-" * 60)
                print("1. Go to: https://console.cloud.google.com/")
                print("2. Login and click 'Create Project' (or select existing).")
                print("   - Name it something like 'ScheduleParser'.")
                print("3. Use the Search Bar at the top to find and ENABLE two libraries:")
                print("   - Search 'Google Calendar API' -> Click ENABLE.")
                print("   - Search 'Google Sheets API'   -> Click ENABLE.")
                print("4. Configure OAuth Consent Screen (if asked):")
                print("   - Go to 'APIs & Services' -> 'OAuth consent screen'.")
                print("   - Choose 'External' -> Create.")
                print("   - App Name: 'ScheduleParser', Support Email: Your email.")
                print("   - Skip scopes/test users (just keep clicking Save/Continue).")
                print("5. Create Credentials:")
                print("   - Go to 'APIs & Services' -> 'Credentials'.")
                print("   - Click '+ CREATE CREDENTIALS' -> 'OAuth client ID'.")
                print("   - Application Type: Select 'Desktop app'.")
                print("   - Name: 'Desktop Client 1' (default is fine) -> Create.")
                print("6. Copy Your Keys:")
                print("   - You will see 'Client ID' and 'Client Secret'.")
                print("   - Copy and paste them below when asked.")
                print("-" * 60)
                
                client_id = input("\nPaste Client ID: ").strip()
                client_secret = input("Paste Client Secret: ").strip()
                
                if not client_id or not client_secret: return None
                
                config = {
                    "installed": {
                        "client_id": client_id,
                        "project_id": "schedule-parser", 
                        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                        "token_uri": "https://oauth2.googleapis.com/token",
                        "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
                        "client_secret": client_secret,
                        "redirect_uris": ["http://localhost"]
                    }
                }
                
                try:
                    import json
                    with open('credentials.json', 'w') as f:
                        json.dump(config, f, indent=4)
                except: pass

                flow = InstalledAppFlow.from_client_config(config, SCOPES)
                
            creds = flow.run_local_server(port=0)
        
        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)
            
    return creds

def main():
    print("--- Schedule Parser ---")
    print("Options:")
    print("1. Paste Google Sheets URL (Normal Mode)")
    print("2. Type 'local' (Test with schedule.csv)")
    print("3. Type 'test' (Dry-Run with Google Sheets - Login only)")
    
    user_input = input("\nEnter selection or URL: ").strip()
    
    sheet_url = user_input
    dry_run = False
    
    if user_input.lower() in ['test', 'dryrun', '3']:
        dry_run = True
        sheet_url = input("Enter Google Sheets URL (or ID) for Dry-Run: ").strip()
    elif user_input == '2':
        sheet_url = 'local'
    elif user_input == '1':
        sheet_url = input("Enter Google Sheets URL (or ID): ").strip()
    
    df = None
    creds = None
    
    if sheet_url.lower() == 'local':
        print("TEST MODE: Loading local schedule.csv...")
        if os.path.exists('schedule.csv'):
            df = pd.read_csv('schedule.csv', header=None)
        else:
            print("schedule.csv not found.")
            return
            
        user_name = input("Enter your name (as it appears in the schedule): ").strip()
    else:
        sheet_id = get_sheet_id_from_url(sheet_url)
        
        if not sheet_id:
            print("Invalid URL.")
            return
            
        user_name = input("Enter your name (as it appears in the schedule): ").strip()

        print("\nAuthenticating with Google...")
        creds = get_credentials()
        if not creds:
            print("Authentication failed.")
            return

        print("Fetching schedule...")
        df = get_sheet_data(creds, sheet_id)
    
    if df is None:
        print("Failed to read schedule data.")
        return

    shifts, skipped = parse_schedule(df, user_name)
    
    print(f"\nFound {len(shifts)} shifts for {user_name}:")
    
    # Debug output to file for validation
    with open('debug_output.txt', 'w') as f:
        f.write(f"Found {len(shifts)} shifts for {user_name}:\n")
        for s in shifts:
            line = f"{s['date'].strftime('%a %m/%d')}: {s['original_code']} ({s['start']}-{s['end']}) @ {s['location']}"
            print(line)
            f.write(line + "\n")
        
        if skipped:
            f.write("\n--- Skipped / Unknown Codes ---\n")
            print("\n--- Skipped / Unknown Codes ---")
            for item in skipped:
                print(item)
                f.write(item + "\n")
            
    if not shifts and not skipped:
        return
        
    if sheet_url.lower() == 'local':
        print("\n[TEST MODE] Results saved to debug_output.txt")
        print("[TEST MODE] Skipping Calendar Sync prompt.")
        return
        
    if dry_run:
        print("\n[DRY RUN] Completed successfully. Results saved to debug_output.txt")
        print("[DRY RUN] No events created in Google Calendar.")
        return

    confirm = input("\nAdd these to Google Calendar? (y/n): ")
    if confirm.lower() == 'y':
        service_cal = build('calendar', 'v3', credentials=creds)
        print("Adding events...")
        for shift in shifts:
            create_calendar_event(service_cal, shift)
    else:
        print("Skipped calendar sync.")

if __name__ == '__main__':
    main()
