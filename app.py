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


st.set_page_config(page_title="Bank Management System", layout="wide")

if "logged_in_acc" not in st.session_state:
    st.session_state.logged_in_acc = None
if "flash" not in st.session_state:
    st.session_state.flash = None

# Login and Registration Screen
if st.session_state.logged_in_acc is None:
    _, center_col, _ = st.columns([1, 2, 1])

    with center_col:
        st.title("Bank Management System")
        st.caption("Secure Customer Banking Portal")

        with st.container(border=True):
            login_tab, register_tab = st.tabs(["Customer Login", "Open New Account"])

            with login_tab:
                with st.form("login_form"):
                    acc_no = st.text_input("Account Number", placeholder="Enter your account ID").strip()
                    pin = st.text_input("4-Digit PIN", type="password", placeholder="****").strip()
                    submitted = st.form_submit_button("Login", use_container_width=True)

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

            with register_tab:
                with st.form("create_form"):
                    col1, col2 = st.columns(2)
                    with col1:
                        name = st.text_input("Full Name").strip()
                        contact = st.text_input("Contact Number (10 digits)").strip()
                        pin = st.text_input("Set 4-Digit PIN", type="password").strip()
                    with col2:
                        age = st.text_input("Age (18+)").strip()
                        email = st.text_input("Email ID").strip()

                    submitted = st.form_submit_button("Create Account", use_container_width=True)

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
                            st.success("Account created! Copy your Account Number to login:")
                            st.code(new_acc)

# Customer Dashboard
else:
    data = load_data()
    current_user = get_user_by_acc(data, st.session_state.logged_in_acc)

    if not current_user:
        st.session_state.logged_in_acc = None
        st.rerun()

    head_left, head_right = st.columns([4, 1])
    with head_left:
        st.title(f"Welcome, {current_user['name']}")
        st.caption("Personal Banking Dashboard")
    with head_right:
        st.write("")
        if st.button("Logout", use_container_width=True):
            st.session_state.logged_in_acc = None
            st.session_state.flash = None
            st.rerun()

    # Top Summary Cards
    c1, c2, c3 = st.columns(3)
    with c1:
        with st.container(border=True):
            st.metric("Available Balance", f"Rs. {current_user['balance']}")
    with c2:
        with st.container(border=True):
            st.metric("Account Number", current_user["accountNo."])
    with c3:
        with st.container(border=True):
            st.metric("Account Status", "Active")

    if st.session_state.flash:
        msg_type, msg_text = st.session_state.flash
        if msg_type == "success":
            st.success(msg_text)
        else:
            st.error(msg_text)
        st.session_state.flash = None

    st.write("")

    tab_overview, tab_deposit, tab_withdraw, tab_update, tab_delete = st.tabs(
        ["Account Details", "Deposit", "Withdraw", "Update Profile", "Close Account"]
    )

    with tab_overview:
        with st.container(border=True):
            st.subheader("Profile Information")
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**Account Holder:** {current_user['name']}")
                st.write(f"**Age:** {current_user['age']} years")
                st.write(f"**Account ID:** `{current_user['accountNo.']}`")
            with col2:
                st.write(f"**Contact Number:** {current_user.get('contact', 'N/A')}")
                st.write(f"**Email Address:** {current_user.get('email', 'N/A')}")
                st.write(f"**Current Balance:** Rs. {current_user['balance']}")

    with tab_deposit:
        with st.container(border=True):
            st.subheader("Deposit Funds")
            with st.form("deposit_form"):
                amount = st.number_input("Amount (Rs. 1 - 10,000)", min_value=1, max_value=10000, step=100)
                if st.form_submit_button("Confirm Deposit"):
                    current_user["balance"] += int(amount)
                    save_data(data)
                    st.session_state.flash = ("success", f"Rs. {int(amount)} deposited successfully.")
                    st.rerun()

    with tab_withdraw:
        with st.container(border=True):
            st.subheader("Withdraw Funds")
            with st.form("withdraw_form"):
                amount = st.number_input("Amount to Withdraw", min_value=1, step=100)
                if st.form_submit_button("Confirm Withdrawal"):
                    if amount > current_user["balance"]:
                        st.session_state.flash = ("error", f"Insufficient balance. Available: Rs. {current_user['balance']}")
                    else:
                        current_user["balance"] -= int(amount)
                        save_data(data)
                        st.session_state.flash = ("success", f"Rs. {int(amount)} withdrawn successfully.")
                    st.rerun()

    with tab_update:
        with st.container(border=True):
            st.subheader("Update Account Details")
            st.caption("Leave any field blank if you do not want to change it.")
            with st.form("update_form"):
                col1, col2 = st.columns(2)
                with col1:
                    new_name = st.text_input("New Full Name").strip()
                    new_contact = st.text_input("New 10-Digit Contact").strip()
                with col2:
                    new_email = st.text_input("New Email ID").strip()
                    new_pin = st.text_input("New 4-Digit PIN", type="password").strip()

                if st.form_submit_button("Save Changes"):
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
                        st.session_state.flash = ("success", "Profile updated successfully.")
                        st.rerun()

    with tab_delete:
        with st.container(border=True):
            st.subheader("Close Bank Account")
            st.warning("This will permanently remove your account and remaining balance.")
            confirm = st.checkbox("I confirm that I want to close my account permanently.")
            if st.button("Delete Account"):
                if confirm:
                    data.remove(current_user)
                    save_data(data)
                    st.session_state.logged_in_acc = None
                    st.rerun()
                else:
                    st.error("Please tick the confirmation box first.")