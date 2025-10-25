import streamlit as st
import datetime
from hashlib import sha256

# ---------------- User Setup ----------------
USER_FILE = "users.json"

def load_users():
    import json, os
    if os.path.exists(USER_FILE):
        with open(USER_FILE, "r") as f:
            return json.load(f)
    return {}

def save_users(users):
    import json
    with open(USER_FILE, "w") as f:
        json.dump(users, f)

def hash_password(password):
    return sha256(password.encode()).hexdigest()

def verify_user(username, password):
    users = load_users()
    return username in users and users[username] == hash_password(password)

def add_user(username, password):
    users = load_users()
    if username in users:
        return False
    users[username] = hash_password(password)
    save_users(users)
    return True

# ---------------- Blockchain Classes ----------------
class Block:
    def __init__(self, index, timestamp, data, previous_hash):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        value = str(self.index) + self.timestamp + str(self.data) + self.previous_hash
        return sha256(value.encode()).hexdigest()

class Blockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]

    def create_genesis_block(self):
        return Block(0, str(datetime.datetime.now()), {"message": "Genesis Block"}, "0")

    def add_block(self, data):
        latest = self.chain[-1]
        new_block = Block(len(self.chain), str(datetime.datetime.now()), data, latest.hash)
        self.chain.append(new_block)

    def get_user_chain(self):
        return self.chain[1:]

# ---------------- Session State ----------------
if "blood_chain" not in st.session_state:
    st.session_state.blood_chain = Blockchain()
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""

blood_chain = st.session_state.blood_chain

# ---------------- Streamlit Config ----------------
st.set_page_config(page_title="Blood Donation Blockchain", page_icon="🩸", layout="centered")

# ---------------- Login / Sign Up ----------------
if not st.session_state.logged_in:
    st.title("🩸 Blood Donation Blockchain - Login / Sign Up 🩸")
    auth_choice = st.radio("Choose Action", ["Login", "Sign Up"], horizontal=True)

    if auth_choice == "Sign Up":
        st.subheader("Create a new account")
        new_user = st.text_input("Username", key="signup_user")
        new_pass = st.text_input("Password", type="password", key="signup_pass")
        if st.button("Sign Up"):
            if new_user and new_pass:
                if add_user(new_user, new_pass):
                    st.success("✅ Account created! Please login now.")
                else:
                    st.warning("⚠ Username already exists.")
            else:
                st.warning("⚠ Fill all fields.")

    elif auth_choice == "Login":
        st.subheader("Login to your account")
        username = st.text_input("Username", key="login_user")
        password = st.text_input("Password", type="password", key="login_pass")
        if st.button("Login"):
            if verify_user(username, password):
                st.session_state.logged_in = True
                st.session_state.username = username
                st.success(f"✅ Welcome {username}!")
            else:
                st.error("❌ Invalid username or password")

# ---------------- Main App ----------------
if st.session_state.logged_in:
    st.sidebar.title(f"Welcome, {st.session_state.username} 🩸")
    menu = st.sidebar.radio("Navigation", ["Home", "Add Donor", "View Donors", "Search Donor", "Logout"])

    # ---------------- Home ----------------
    if menu == "Home":
        st.title("🏠 Home")
        chain = blood_chain.get_user_chain()
        st.write(f"Total Donor Records: *{len(chain)}*")
        if chain:
            last = chain[-1].data
            st.markdown(f"*Most Recent Donor:* {last['name']} ({last['blood']}, {last['city']})")
        st.info("Use the sidebar to add or view donors.")

    # ---------------- Add Donor ----------------
    elif menu == "Add Donor":
        st.title("➕ Add Donor Record")
        name = st.text_input("Donor Name", key="add_name")
        blood = st.text_input("Blood Group (e.g., A+, O-, B+)", key="add_blood")
        city = st.text_input("City", key="add_city")
        if st.button("Add Record", key="add_button"):
            if name and blood and city:
                blood_chain.add_block({"name": name, "blood": blood, "city": city})
                st.success("✅ Donor Record Added Successfully!")
            else:
                st.warning("⚠ Please fill all fields.")

    # ---------------- View Donors ----------------
    elif menu == "View Donors":
        st.title("📜 View Donor Records")
        chain = blood_chain.get_user_chain()
        if not chain:
            st.info("No donor records added yet.")
        else:
            for block in chain:
                st.markdown(f"*Donor #{block.index}*")
                st.markdown(f"Name: {block.data['name']}")
                st.markdown(f"Blood Group: {block.data['blood']}")
                st.markdown(f"City: {block.data['city']}")
                st.markdown("---")

    # ---------------- Search Donor ----------------
    elif menu == "Search Donor":
        st.title("🔍 Search Donors")
        chain = blood_chain.get_user_chain()
        blood_input = st.text_input("Blood Group (leave blank to skip)", key="search_blood")
        city_input = st.text_input("City (leave blank to skip)", key="search_city")
        if st.button("Search", key="search_button"):
            results = [b.data for b in chain if
                       (not blood_input or b.data['blood'].lower() == blood_input.lower()) and
                       (not city_input or b.data['city'].lower() == city_input.lower())]
            if results:
                st.success(f"Found {len(results)} donor(s):")
                for r in results:
                    st.markdown(f"Name: {r['name']}  |  Blood Group: {r['blood']}  |  City: {r['city']}")
            else:
                st.warning("No matching donors found.")

    # ---------------- Logout ----------------
    elif menu == "Logout":
        if st.button("Logout"):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.success("✅ Logged out successfully! Please login again.")