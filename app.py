import streamlit as st
import requests
import datetime as dt
import sqlite3

@st.cache_data
def get_holidays():
    url = "https://date.nager.at/api/v3/publicholidays/2025/US"
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    return resp.json()

def init_db():
    conn = sqlite3.connect("history.db")
    cur = conn.cursor()
    cur.execute(
        "CREATE TABLE IF NOT EXISTS lookups "
        "(id INTEGER PRIMARY KEY, holiday TEXT, days_left INTEGER, looked_up TIMESTAMP)"
    )
    conn.commit()
    return conn

st.title("Days until US holiday (2025)")
holidays = get_holidays()
names = [h["localName"] for h in holidays]
choice = st.selectbox("Choose a holiday", names)

if st.button("Calculate"):
    today = dt.date.today()
    h = next(item for item in holidays if item["localName"] == choice)
    holiday_date = dt.date.fromisoformat(h["date"])
    days_left = (holiday_date - today).days
    st.success(f"{days_left} days until {choice}!")

    conn = init_db()
    with conn:
        conn.execute(
            "INSERT INTO lookups (holiday, days_left, looked_up) VALUES (?, ?, ?)",
            (choice, days_left, dt.datetime.now()),
        ) 

#History
conn = init_db()
rows = conn.execute(
    "SELECT holiday, days_left, looked_up FROM lookups ORDER BY looked_up DESC"
).fetchall()
if rows:
    st.subheader("Lookup history")
    st.table(rows)