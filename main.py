import requests
import google.auth
import gspread
import pandas as pd
from google.oauth2.service_account import Credentials
import os


# 🔧 Replace with your values
API_KEY = os.environ("APPSHEET_API_KEY")
APP_ID = "41b22e83-8de3-4d43-9f3b-20b6274a47cc"
TABLE_NAME = "Purchase%20Requirement%20%20Parts"
TABLE_NAME_2= "Purchase%20Requirement%20Sub%20Parts"
TABLE_NAME_3= "Purchase%20Requirement%20Assembled%20Parts"


url = f"https://api.appsheet.com/api/v2/apps/{APP_ID}/tables/{TABLE_NAME}/Action"
stage = "Part"
def send_failure_email(stage):
    subject = f"Task Failed - Order Sequence Matrix - {stage}"
    sender_email = "infento.woocommerce.bot@gmail.com"
    receiver_email = ["vinu@infento.com"]
    password = "wkou jsqv ulwe djxn"
headers = {
    "ApplicationAccessKey": API_KEY,
    "Content-Type": "application/json"
}

payload = {
    "Action": "Find",
    "Properties": {},
    "Rows": []
}

response = requests.post(url, headers=headers, json=payload)

if response.status_code == 200:
    data = response.json()
    print("✅ Part Data retrieved:")
    print(data)
    df = pd.DataFrame(data)
    df = df.drop(columns=["_RowNumber"], errors="ignore")
    print(df.head())

    # -------------------------
    # 🔐 Google Sheets auth
    # -------------------------
    SCOPES = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]
    creds = Credentials.from_service_account_file(
        "token.json",
        scopes=SCOPES
    )

    client = gspread.authorize(creds)

    # -------------------------
    # 📄 Open sheet
    # -------------------------
    SPREADSHEET_NAME = "ERP Export 2026"
    SHEET_NAME = "Part upload Scheduled"

    sheet = client.open(SPREADSHEET_NAME).worksheet(SHEET_NAME)

    # -------------------------
    # 📤 Upload data (bulk)
    # -------------------------
    # Clear existing content
    sheet.clear()

    # Convert DataFrame to list of lists
    data_to_upload = [df.columns.tolist()] + df.values.tolist()

    # Bulk update
    sheet.update(data_to_upload)

    print("✅ Part Data Upload complete!")
else:
    stage = "Part"
    print(f"❌ Error Part Data Download: {response.status_code}")
    print(response.text)
    send_failure_email(stage)

#Upload Sub Parts

url_2 = f"https://api.appsheet.com/api/v2/apps/{APP_ID}/tables/{TABLE_NAME_2}/Action"


response = requests.post(url_2, headers=headers, json=payload)

if response.status_code == 200:
    data = response.json()
    print("✅ Data retrieved:")
    print(data)
    df = pd.DataFrame(data)
    df = df.drop(columns=["_RowNumber"], errors="ignore")
    print(df.head())
    SHEET_NAME_2 = "Sub Part upload Scheduled"

    sheet = client.open(SPREADSHEET_NAME).worksheet(SHEET_NAME_2)

    # Clear existing content
    sheet.clear()

    # Convert DataFrame to list of lists
    data_to_upload = [df.columns.tolist()] + df.values.tolist()

    # Bulk update
    sheet.update(data_to_upload)

    print("✅ Sub Part Data Upload complete!")
else:
    stage= "Sub Part"
    print(f"❌ Error Sub Part Data Download: {response.status_code}")
    print(response.text)
    send_failure_email(stage)

#Upload Ass Parts

url_3 = f"https://api.appsheet.com/api/v2/apps/{APP_ID}/tables/{TABLE_NAME_3}/Action"


response = requests.post(url_3, headers=headers, json=payload)

if response.status_code == 200:
    data = response.json()
    print("✅ Data retrieved:")
    print(data)
    df = pd.DataFrame(data)
    df = df.drop(columns=["_RowNumber"], errors="ignore")
    print(df.head())
    SHEET_NAME_3 = "Ass Part upload Scheduled"

    sheet = client.open(SPREADSHEET_NAME).worksheet(SHEET_NAME_3)

    # Clear existing content
    sheet.clear()

    # Convert DataFrame to list of lists
    data_to_upload = [df.columns.tolist()] + df.values.tolist()

    # Bulk update
    sheet.update(data_to_upload)

    print("✅ Ass Part Data Upload complete!")
else:
    stage="Ass Part"
    print(f"❌ Error Ass Part Data Download: {response.status_code}")
    print(response.text)
    send_failure_email(stage)
