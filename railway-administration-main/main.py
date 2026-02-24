import streamlit as st
import sqlite3
import pandas as pd
import hashlib
from datetime import datetime

# ----------------------------
# DATABASE SETUP
# ----------------------------

conn = sqlite3.connect('railway_system.db', check_same_thread=False)
c = conn.cursor()

def create_DB():
    c.execute('''CREATE TABLE IF NOT EXISTS users
                (username TEXT PRIMARY KEY, password TEXT)''')

    c.execute('''CREATE TABLE IF NOT EXISTS trains
                (train_number TEXT,
                 train_name TEXT,
                 departure_date TEXT,
                 starting_destination TEXT,
                 ending_destination TEXT)''')
    conn.commit()

create_DB()

# ----------------------------
# SESSION STATE INIT
# ----------------------------

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "admin_authenticated" not in st.session_state:
    st.session_state.admin_authenticated = False


# ----------------------------
# PASSWORD HASHING
# ----------------------------

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


# ----------------------------
# AUTH FUNCTIONS
# ----------------------------

def register(username, password):
    try:
        hashed_pw = hash_password(password)
        c.execute("INSERT INTO users VALUES (?, ?)", (username, hashed_pw))
        conn.commit()
        st.success("✅ Registration Successful!")
    except sqlite3.IntegrityError:
        st.error("❌ Username already exists.")


def login(username, password):
    hashed_pw = hash_password(password)
    c.execute("SELECT * FROM users WHERE username=? AND password=?",
              (username, hashed_pw))
    user = c.fetchone()

    if user:
        st.session_state.authenticated = True
        st.rerun()
    else:
        st.error("❌ Invalid Credentials")


def logout():
    st.session_state.authenticated = False
    st.session_state.admin_authenticated = False
    st.rerun()


# ----------------------------
# TRAIN FUNCTIONS
# ----------------------------

def add_train(train_number, train_name, departure_date, start, end):
    c.execute("INSERT INTO trains VALUES (?, ?, ?, ?, ?)",
              (train_number, train_name, departure_date, start, end))
    conn.commit()
    st.success("🚆 Train Added Successfully!")


def view_trains():
    trains = c.execute("SELECT * FROM trains").fetchall()
    if trains:
        df = pd.DataFrame(trains, columns=[
            "Train Number", "Train Name", "Departure Date",
            "Starting Destination", "Ending Destination"])
        st.dataframe(df)
    else:
        st.warning("No trains available.")


def delete_train(train_number):
    c.execute("DELETE FROM trains WHERE train_number=?", (train_number,))
    conn.commit()
    st.success("🗑️ Train Deleted Successfully!")


def search_train(train_number):
    train = c.execute("SELECT * FROM trains WHERE train_number=?",
                      (train_number,)).fetchone()
    if train:
        df = pd.DataFrame([train], columns=[
            "Train Number", "Train Name", "Departure Date",
            "Starting Destination", "Ending Destination"])
        st.table(df)
    else:
        st.error("Train not found.")


# ----------------------------
# UI
# ----------------------------

st.set_page_config(page_title="Railway Management System", layout="wide")

st.title("🚆 Railway Management System")

st.sidebar.title("Navigation")

if st.sidebar.button("Logout"):
    logout()

user_type = st.sidebar.selectbox("Login As", ["User", "Admin"])

# ----------------------------
# ADMIN LOGIN
# ----------------------------

if user_type == "Admin":
    admin_password = st.sidebar.text_input("Admin Password", type="password")
    if st.sidebar.button("Admin Login"):
        if admin_password == "admin@123":
            st.session_state.admin_authenticated = True
        else:
            st.error("Wrong Admin Password")

    if st.session_state.admin_authenticated:
        st.header("📊 Admin Dashboard")
        tables = c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        for table in tables:
            st.subheader(f"Table: {table[0]}")
            data = c.execute(f"SELECT * FROM {table[0]}").fetchall()
            if data:
                st.dataframe(pd.DataFrame(data))
            else:
                st.write("No data available")


# ----------------------------
# USER AUTH SECTION
# ----------------------------

elif not st.session_state.authenticated:

    option = st.sidebar.radio("Select Option", ["Login", "Register"])

    if option == "Login":
        username = st.sidebar.text_input("Username")
        password = st.sidebar.text_input("Password", type="password")

        if st.sidebar.button("Login"):
            login(username, password)

    elif option == "Register":
        new_user = st.sidebar.text_input("New Username")
        new_pass = st.sidebar.text_input("New Password", type="password")

        if st.sidebar.button("Register"):
            if new_user and new_pass:
                register(new_user, new_pass)
            else:
                st.error("Fill all fields.")


# ----------------------------
# MAIN TRAIN FUNCTIONS
# ----------------------------

else:

    menu = st.sidebar.radio("Train Operations", [
        "Add Train",
        "View Trains",
        "Search Train",
        "Delete Train"
    ])

    if menu == "Add Train":
        st.header("Add New Train")

        with st.form("add_train_form"):
            train_number = st.text_input("Train Number")
            train_name = st.text_input("Train Name")
            departure_date = st.date_input("Departure Date")
            start = st.text_input("Starting Destination")
            end = st.text_input("Ending Destination")

            submitted = st.form_submit_button("Add Train")

        if submitted:
            if train_number and train_name and start and end:
                add_train(train_number, train_name,
                          str(departure_date), start, end)
            else:
                st.error("All fields required")

    elif menu == "View Trains":
        st.header("Available Trains")
        view_trains()

    elif menu == "Search Train":
        st.header("Search Train")
        train_number = st.text_input("Enter Train Number")

        if st.button("Search"):
            search_train(train_number)

    elif menu == "Delete Train":
        st.header("Delete Train")
        train_number = st.text_input("Enter Train Number")

        if st.button("Delete"):
            delete_train(train_number)

conn.close()