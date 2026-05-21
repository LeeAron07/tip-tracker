import streamlit as st
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
from datetime import date

st.set_page_config(page_title="Cash Tip Tracker", page_icon="💵")

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

# Connect to Google using your JSON file
creds = Credentials.from_service_account_info(
    st.secrets["gcp_service_account"],
    scopes=SCOPES
)

client = gspread.authorize(creds)

# Open your Google Sheet by name
sheet = client.open("Tip Tracker").sheet1

st.title("💵 Cash Tip Tracker")
st.write("Track daily cash tips.")

with st.form("tip_form"):
    tip_date = st.date_input("Date", value=date.today())
    amount = st.number_input("Tip Amount ($)", min_value=0.0, step=1.0)
    note = st.text_input("Note", placeholder="Example: Friday dinner shift")

    submitted = st.form_submit_button("Add Tip")

    if submitted:
        if amount <= 0:
            st.error("Please enter an amount greater than $0.")
        else:
            sheet.append_row([
                tip_date.strftime("%Y-%m-%d"),
                amount,
                note
            ])
            st.success("Tip added!")
            st.rerun()

records = sheet.get_all_records()
df = pd.DataFrame(records)

if not df.empty:
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").fillna(0)

    st.subheader("Tip History")
    st.dataframe(df)

    total = df["Amount"].sum()

    st.subheader("Total Tips")
    st.metric("Total Earned", f"${total:.2f}")
else:
    st.info("No tips added yet.")