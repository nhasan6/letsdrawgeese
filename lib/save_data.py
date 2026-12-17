import json, os
from googleapiclient import discovery
from google.oauth2 import service_account


SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]


def _sheets_service():
    """Builds a sheets API client for the env service account"""
    raw = os.getenv("GOOGLE_SA_JSON")
    if not raw:
        raise RuntimeError("GOOGLE_SA_JSON is not set")
    info = json.loads(raw) # library needs a dict, not the env string
    credentials = service_account.Credentials.from_service_account_info(info, scopes=SCOPES)
    return discovery.build("sheets", "v4", credentials=credentials, cache_discovery=False)

def append_row(values: list) -> None:
    """Append one row to the sheet. Raises on failure. """
    sheet_id = os.getenv("SHEET_ID")
    if not sheet_id:
        raise RuntimeError("SHEET_ID is not set")

    s = _sheets_service()
    s.spreadsheets().values().append(
        spreadsheetId=sheet_id,
        range="Sheet1!A1", # location of header (where table starts)
        valueInputOption="RAW", # store exactly the data sent (no formula parsing)
        insertDataOption="INSERT_ROWS", # no overwriting, only inserts new data
        body={"values": [values]},
    ).execute(num_retries=2)
