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
if "created_acc" not in st.session_state:
    st.session_state.created_acc = None

# Login and Registration Split Screen
if st.session_state.logged_in_acc is None:
    st.write("")
    left_hero, right_auth = st.columns([1.25, 1], gap="large")

    with left_hero:
        st.title("Bank Management System")
        st.subheader("Simple, Fast & Secure Digital Banking")
        st.write(
            "Manage your savings account online—open an instant account, "
            "deposit or withdraw funds, and update your profile anytime."
        )
        st.divider()

        f1, f2 = st.columns(2)
        with f1:
            with st.container(border=True):
                st.write("**Instant Account Setup**")
                st.caption("Generate a unique 7-character account ID in seconds.")
            with st.container(border=True):
                st.write("**Zero Hidden Charges**")
                st.caption("Free deposits up to ₹ 10,000 per transaction.")
        with f2:
            with st.container(border=True):
                st.write("**4-Digit PIN Security**")
                st.caption("Protected customer access with PIN authentication.")
            with st.container(border=True):
                st.write("**24/7 Account Access**")
                st.caption("Check live balance and update contact details anytime.")

    with right_auth:
        with st.container(border=True):
            login_tab, register_tab = st.tabs(["Customer Login", "Open New Account"])

            with login_tab:
                st.write("")
                with st.form("login_form", border=False):
                    acc_no = st.text_input("Account Number", placeholder="e.g. *97gb@2").strip()
                    pin = st.text_input("4-Digit PIN", type="password", placeholder="****").strip()
                    st.write("")
                    submitted = st.form_submit_button("Login to Account", type="primary", use_container_width=True)

                    if submitted:
                        if not acc_no or not pin or not pin.isdigit():
                            st.error("Enter a valid account number and 4-digit PIN.")
                        else:
                            data = load_data()
                            user = get_user_by_acc(data, acc_no)
                            if user and user["pin"] == int(pin):
                                st.session_state.logged_in_acc = acc_no
                                st.session_state.created_acc = None
                                st.rerun()
                            else:
                                st.error("Invalid account number or PIN.")

            with register_tab:
                st.write("")
                with st.form("create_form", border=False):
                    col1, col2 = st.columns(2)
                    with col1:
                        name = st.text_input("Full Name").strip()
                        contact = st.text_input("Contact (10 digits)").strip()
                        pin = st.text_input("Set 4-Digit PIN", type="password").strip()
                    with col2:
                        age = st.text_input("Age (18+)").strip()
                        email = st.text_input("Email ID").strip()

                    st.write("")
                    submitted = st.form_submit_button("Create Account", type="primary", use_container_width=True)

                    if submitted:
                        with st.spinner("Creating account..."):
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
                                st.session_state.created_acc = new_acc

                if st.session_state.created_acc:
                    st.success("Account created! Copy your Account Number to login:")
                    st.code(st.session_state.created_acc)

# Customer Dashboard
else:
    data = load_data()
    current_user = get_user_by_acc(data, st.session_state.logged_in_acc)

    if not current_user:
        st.session_state.logged_in_acc = None
        st.rerun()

    head_left, head_right = st.columns([5, 1])
    with head_left:
        st.header(f"Welcome, {current_user['name'].title()}")
        st.caption("Savings Account Dashboard")
    with head_right:
        if st.button("Logout", use_container_width=True):
            st.session_state.logged_in_acc = None
            st.session_state.flash = None
            st.rerun()

    c1, c2, c3 = st.columns(3)
    with c1:
        with st.container(border=True):
            st.metric("Available Balance", f"₹ {current_user['balance']:,}")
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

    tab_overview, tab_deposit, tab_withdraw, tab_update, tab_delete = st.tabs(
        ["Account Details", "Deposit", "Withdraw", "Update Profile", "Close Account"]
    )

    with tab_overview:
        left_col, right_col = st.columns([1.6, 1])
        with left_col:
            with st.container(border=True):
                st.subheader("Holder Information")
                col1, col2 = st.columns(2)
                with col1:
                    st.write("**Full Name**")
                    st.write(current_user["name"].title())
                    st.write("**Age**")
                    st.write(f"{current_user['age']} Years")
                with col2:
                    st.write("**Contact Number**")
                    st.write(str(current_user.get("contact", "N/A")))
                    st.write("**Email Address**")
                    st.write(current_user.get("email", "N/A"))
        with right_col:
            with st.container(border=True):
                st.subheader("Account Summary")
                st.write(f"**Account ID:** `{current_user['accountNo.']}`")
                st.write(f"**Current Balance:** ₹ {current_user['balance']:,}")
                st.write("**Account Type:** Savings")

    with tab_deposit:
        left_col, right_col = st.columns([1.6, 1])
        with left_col:
            with st.container(border=True):
                st.subheader("Deposit Money")
                with st.form("deposit_form", border=False):
                    amount = st.number_input("Enter Amount (₹ 1 - ₹ 10,000)", min_value=1, max_value=10000, step=100)
                    if st.form_submit_button("Confirm Deposit", type="primary"):
                        current_user["balance"] += int(amount)
                        save_data(data)
                        st.session_state.flash = ("success", f"₹ {int(amount):,} deposited successfully.")
                        st.rerun()
        with right_col:
            with st.container(border=True):
                st.subheader("Deposit Rules")
                st.write("- Minimum deposit: ₹ 1")
                st.write("- Maximum per transaction: ₹ 10,000")
                st.write("- Instant balance update")

    with tab_withdraw:
        left_col, right_col = st.columns([1.6, 1])
        with left_col:
            with st.container(border=True):
                st.subheader("Withdraw Money")
                with st.form("withdraw_form", border=False):
                    amount = st.number_input("Enter Amount to Withdraw", min_value=1, step=100)
                    if st.form_submit_button("Confirm Withdrawal", type="primary"):
                        if amount > current_user["balance"]:
                            st.session_state.flash = ("error", f"Insufficient balance. Available: ₹ {current_user['balance']:,}")
                        else:
                            current_user["balance"] -= int(amount)
                            save_data(data)
                            st.session_state.flash = ("success", f"₹ {int(amount):,} withdrawn successfully.")
                        st.rerun()
        with right_col:
            with st.container(border=True):
                st.subheader("Withdrawal Info")
                st.write(f"**Available to Withdraw:** ₹ {current_user['balance']:,}")
                st.write("- Minimum withdrawal: ₹ 1")
                st.write("- Zero transaction fee")

    with tab_update:
        left_col, right_col = st.columns([1.6, 1])
        with left_col:
            with st.container(border=True):
                st.subheader("Update Profile Details")
                st.caption("Leave any field blank to keep existing value.")
                with st.form("update_form", border=False):
                    col1, col2 = st.columns(2)
                    with col1:
                        new_name = st.text_input("New Full Name").strip()
                        new_contact = st.text_input("New 10-Digit Contact").strip()
                    with col2:
                        new_email = st.text_input("New Email ID").strip()
                        new_pin = st.text_input("New 4-Digit PIN", type="password").strip()

                    if st.form_submit_button("Save Changes", type="primary"):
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
        with right_col:
            with st.container(border=True):
                st.subheader("Security Note")
                st.write("- PIN must be 4 numeric digits.")
                st.write("- Contact number must be 10 digits.")

    with tab_delete:
        left_col, _ = st.columns([1.6, 1])
        with left_col:
            with st.container(border=True):
                st.subheader("Close Bank Account")
                st.warning("This will permanently delete your account and remaining balance.")
                confirm = st.checkbox("I confirm that I want to close my account permanently.")
                if st.button("Delete Account", type="primary"):
                    if confirm:
                        data.remove(current_user)
                        save_data(data)
                        st.session_state.logged_in_acc = None
                        st.rerun()
                    else:
                        st.error("Please tick the confirmation box first.")