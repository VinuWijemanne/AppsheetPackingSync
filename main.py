import requests
import google.auth
import gspread
import pandas as pd
from google.oauth2.service_account import Credentials
import os
import smtplib


# 🔧 Replace with your values
API_KEY = os.environ.get("APPSHEET_API_KEY")
APP_ID = "41b22e83-8de3-4d43-9f3b-20b6274a47cc"
TABLE_NAME = "Packing"
TABLE_NAME_2= "Outgoing%20Boxes"


url = f"https://api.appsheet.com/api/v2/apps/{APP_ID}/tables/{TABLE_NAME}/Action"
stage = "Packing"
def send_failure_email(stage):
    subject = f"Task Failed - Packing ERP - {stage}"
    sender_email = "infento.woocommerce.bot@gmail.com"
    receiver_email = ["vinu@infento.com"]
    password = "wkou jsqv ulwe djxn"
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com") as server:
            server.login(sender_email, password)
            server.sendmail(from_addr=sender_email, to_addrs=receiver_email, msg=subject)
        print("ERROR : Notifiaction sent successfully")
    except Exception as e:
        print(f"Failed to send email: {e}")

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
    print("✅ Packing Data retrieved:")
    print(data)
    df = pd.DataFrame(data)

    df = df.drop(columns=["_RowNumber"], errors="ignore")
    df["Quantity"] = (
        df["Quantity"]
        .astype(str)
        .str.strip()
        .pipe(pd.to_numeric, errors="coerce")
        .astype("Int64")
    )
    df["Price"] = pd.to_numeric(
        df["Price"].astype(str).str.strip(),
        errors="coerce"
    )
    df["Value of Packed Boxes"] = (
        df["Value of Packed Boxes"]
        .astype(str)
        .str.strip()
        .pipe(pd.to_numeric, errors="coerce")
        .astype("Int64")
    )
    df["Date"] = pd.to_datetime(
        df["Date"],
        dayfirst=True,
        errors="coerce"
    )

    df["Date"] = df["Date"].dt.strftime("%Y-%m-%d")
    df = df.where(pd.notna(df), None)
    df = df.fillna(0)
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
    SPREADSHEET_NAME = "Production Cost Efficiency"
    SHEET_NAME = "Made Boxes ERP"

    sheet = client.open(SPREADSHEET_NAME).worksheet(SHEET_NAME)

    # -------------------------
    # 📤 Upload data (bulk)
    # -------------------------
    # Clear existing content
    sheet.clear()

    # Convert DataFrame to list of lists
    data_to_upload = [df.columns.tolist()] + df.values.tolist()
    # Bulk update
    sheet.update(data_to_upload,value_input_option="USER_ENTERED")


    print("✅ Packing Data Upload complete!")
else:
    stage = "Part"
    print(f"❌ Error Packing Data Download: {response.status_code}")
    print(response.text)
    send_failure_email(stage)

#Made boxes

url_2 = f"https://api.appsheet.com/api/v2/apps/{APP_ID}/tables/{TABLE_NAME_2}/Action"


response = requests.post(url_2, headers=headers, json=payload)

if response.status_code == 200:
    data = response.json()
    print("✅ Data retrieved:")
    print(data)
    df = pd.DataFrame(data)

    df = df.drop(columns=["_RowNumber"], errors="ignore")
    df["Quantity"] = (
        df["Quantity"]
        .astype(str)
        .str.strip()
        .pipe(pd.to_numeric, errors="coerce")
        .astype("Int64")
    )
    df["Price"] = pd.to_numeric(
        df["Price"].astype(str).str.strip(),
        errors="coerce"
    )
    df["Value of Outgoing Boxes"] = pd.to_numeric(
        df["Value of Outgoing Boxes"].astype(str).str.strip(),
        errors="coerce"
    )
    df["Date"] = pd.to_datetime(
        df["Date"],
        dayfirst=True,
        errors="coerce"
    )

    df["Date"] = df["Date"].dt.strftime("%Y-%m-%d")
    df = df.where(pd.notna(df), None)
    df = df.fillna(0)
    print(df.head())
    SHEET_NAME_2 = "Outgoing Boxes ERP"

    sheet = client.open(SPREADSHEET_NAME).worksheet(SHEET_NAME_2)

    # Clear existing content
    sheet.clear()

    # Convert DataFrame to list of lists
    data_to_upload = [df.columns.tolist()] + df.values.tolist()
    # Bulk update
    sheet.update(data_to_upload,value_input_option="USER_ENTERED")

    print("✅ Outgoing Box Data Upload complete!")
else:
    stage= "Outgoing Boxes"
    print(f"❌ Error Sub Part Data Download: {response.status_code}")
    print(response.text)
    send_failure_email(stage)

