import streamlit as st
import json
import random
import string

DB_FILE = "data.json"


def load_data():
    try:
        with open(DB_FILE, "r") as fs:
            return json.loads(fs.read())
    except Exception:
        return []


def save_data(data):
    with open(DB_FILE, "w") as fs:
        fs.write(json.dumps(data, indent=4))


def generate_accountno():
    digits = random.sample(string.digits, 3)
    alpha = random.sample(string.ascii_letters, 2)
    special = random.sample("!@#$%^&*()", 2)
    acc_id = digits + alpha + special
    random.shuffle(acc_id)
    return "".join(acc_id)


def get_user_by_acc(data, acc_no):
    for user in data:
        if user["accountNo."] == acc_no:
            return user
    return None


st.set_page_config(page_title="Bank Management System", layout="centered")

if "logged_in_acc" not in st.session_state:
    st.session_state.logged_in_acc = None

st.title("Bank Management System")

# Before Login View
if st.session_state.logged_in_acc is None:
    menu = st.sidebar.radio("Menu", ["Login", "Create Account"])

    if menu == "Login":
        st.subheader("Customer Login")
        with st.form("login_form"):
            acc_no = st.text_input("Account Number").strip()
            pin = st.text_input("4-Digit PIN", type="password").strip()
            submitted = st.form_submit_button("Login")

            if submitted:
                if not acc_no or not pin or not pin.isdigit():
                    st.error("Enter a valid account number and 4-digit PIN.")
                else:
                    data = load_data()
                    user = get_user_by_acc(data, acc_no)
                    if user and user["pin"] == int(pin):
                        st.session_state.logged_in_acc = acc_no
                        st.rerun()
                    else:
                        st.error("Invalid account number or PIN.")

    elif menu == "Create Account":
        st.subheader("Open New Account")
        with st.form("create_form"):
            name = st.text_input("Full Name").strip()
            age = st.text_input("Age").strip()
            contact = st.text_input("Contact Number (10 digits)").strip()
            email = st.text_input("Email ID").strip()
            pin = st.text_input("Set 4-Digit PIN", type="password").strip()
            submitted = st.form_submit_button("Create Account")

            if submitted:
                if not name or not age or not contact or not email or not pin:
                    st.error("All fields are required.")
                elif not age.isdigit() or int(age) < 18:
                    st.error("Age must be 18 or above.")
                elif not contact.isdigit() or len(contact) != 10:
                    st.error("Enter a valid 10-digit contact number.")
                elif not pin.isdigit() or len(pin) != 4:
                    st.error("PIN must be a 4-digit number.")
                else:
                    data = load_data()
                    new_acc = generate_accountno()
                    new_user = {
                        "name": name,
                        "age": int(age),
                        "contact": int(contact),
                        "email": email,
                        "pin": int(pin),
                        "accountNo.": new_acc,
                        "balance": 0
                    }
                    data.append(new_user)
                    save_data(data)
                    st.success("Account created successfully! Save your Account Number:")
                    st.code(new_acc)

# After Login View
else:
    data = load_data()
    current_user = get_user_by_acc(data, st.session_state.logged_in_acc)

    if not current_user:
        st.session_state.logged_in_acc = None
        st.rerun()

    st.sidebar.write(f"Logged in as: **{current_user['name']}**")
    if st.sidebar.button("Logout"):
        st.session_state.logged_in_acc = None
        st.rerun()

    action = st.sidebar.radio(
        "Select Action",
        ["Account Details", "Deposit Money", "Withdraw Money", "Update Details", "Delete Account"]
    )

    if action == "Account Details":
        st.subheader("Account Overview")
        st.metric("Available Balance", f"Rs. {current_user['balance']}")
        st.write(f"**Name:** {current_user['name']}")
        st.write(f"**Account Number:** `{current_user['accountNo.']}`")
        st.write(f"**Age:** {current_user['age']}")
        st.write(f"**Contact:** {current_user.get('contact', 'N/A')}")
        st.write(f"**Email:** {current_user.get('email', 'N/A')}")

    elif action == "Deposit Money":
        st.subheader("Deposit Money")
        with st.form("deposit_form"):
            amount = st.number_input("Enter Amount (Rs. 1 - 10,000)", min_value=1, max_value=10000, step=100)
            submitted = st.form_submit_button("Deposit")

            if submitted:
                current_user["balance"] += int(amount)
                save_data(data)
                st.success(f"Rs. {int(amount)} deposited. New Balance: Rs. {current_user['balance']}")

    elif action == "Withdraw Money":
        st.subheader("Withdraw Money")
        with st.form("withdraw_form"):
            amount = st.number_input("Enter Amount", min_value=1, step=100)
            submitted = st.form_submit_button("Withdraw")

            if submitted:
                if amount > current_user["balance"]:
                    st.error(f"Insufficient balance. Available: Rs. {current_user['balance']}")
                else:
                    current_user["balance"] -= int(amount)
                    save_data(data)
                    st.success(f"Rs. {int(amount)} withdrawn. Remaining Balance: Rs. {current_user['balance']}")

    elif action == "Update Details":
        st.subheader("Update Account Details")
        with st.form("update_form"):
            new_name = st.text_input("New Name (leave blank to keep current)").strip()
            new_contact = st.text_input("New 10-Digit Contact (optional)").strip()
            new_email = st.text_input("New Email (optional)").strip()
            new_pin = st.text_input("New 4-Digit PIN (optional)", type="password").strip()
            submitted = st.form_submit_button("Save Changes")

            if submitted:
                if new_contact and (not new_contact.isdigit() or len(new_contact) != 10):
                    st.error("Contact must be 10 digits.")
                elif new_pin and (not new_pin.isdigit() or len(new_pin) != 4):
                    st.error("PIN must be 4 digits.")
                else:
                    if new_name:
                        current_user["name"] = new_name
                    if new_contact:
                        current_user["contact"] = int(new_contact)
                    if new_email:
                        current_user["email"] = new_email
                    if new_pin:
                        current_user["pin"] = int(new_pin)
                    save_data(data)
                    st.success("Details updated successfully.")

    elif action == "Delete Account":
        st.subheader("Delete Account")
        st.warning("This action cannot be undone. All account data will be removed.")
        confirm = st.checkbox("I confirm that I want to delete my account permanently.")
        if st.button("Delete My Account"):
            if confirm:
                data.remove(current_user)
                save_data(data)
                st.session_state.logged_in_acc = None
                st.rerun()
            else:
                st.error("Please check the confirmation box first.")