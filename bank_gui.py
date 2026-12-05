import tkinter as tk
from tkinter import messagebox
import random
import string
import json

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


def find_user(data, acc_no, pin):
    for user in data:
        if user["accountNo."] == acc_no and user["pin"] == pin:
            return user
    return None


def show_frame(frame):
    for f in all_frames:
        f.pack_forget()
    details_label.config(text="")
    frame.pack(pady=15)


def create_account():
    name = name_entry.get().strip()
    age = age_entry.get().strip()
    contact = contact_entry.get().strip()
    email = email_entry.get().strip()
    pin = pin_entry.get().strip()

    if not name or not age or not contact or not email or not pin:
        messagebox.showerror("Error", "All fields are required.")
        return

    if not age.isdigit() or int(age) < 18:
        messagebox.showerror("Error", "Age must be 18 or above.")
        return

    if not contact.isdigit() or len(contact) != 10:
        messagebox.showerror("Error", "Enter a valid 10-digit contact number.")
        return

    if not pin.isdigit() or len(pin) != 4:
        messagebox.showerror("Error", "PIN must be a 4-digit number.")
        return

    data = load_data()
    new_user = {
        "name": name,
        "age": int(age),
        "contact": int(contact),
        "email": email,
        "pin": int(pin),
        "accountNo.": generate_accountno(),
        "balance": 0
    }
    data.append(new_user)
    save_data(data)

    messagebox.showinfo("Success", f"Account created successfully!\nAccount No: {new_user['accountNo.']}")
    for box in [name_entry, age_entry, contact_entry, email_entry, pin_entry]:
        box.delete(0, tk.END)
    show_frame(menu_frame)


def deposit_money():
    acc_no = dep_acc_entry.get().strip()
    pin = dep_pin_entry.get().strip()
    amount = dep_amount_entry.get().strip()

    if not acc_no or not pin or not amount:
        messagebox.showerror("Error", "Please fill in all fields.")
        return

    if not pin.isdigit() or not amount.isdigit():
        messagebox.showerror("Error", "PIN and amount must be numeric.")
        return

    amount = int(amount)
    if amount <= 0 or amount > 10000:
        messagebox.showerror("Error", "Deposit amount must be between Rs. 1 and Rs. 10,000.")
        return

    data = load_data()
    user = find_user(data, acc_no, int(pin))

    if not user:
        messagebox.showerror("Error", "No such user exists.")
    else:
        user["balance"] += amount
        save_data(data)
        messagebox.showinfo("Success", f"Money deposited successfully.\nNew Balance: Rs. {user['balance']}")
        dep_acc_entry.delete(0, tk.END)
        dep_pin_entry.delete(0, tk.END)
        dep_amount_entry.delete(0, tk.END)
        show_frame(menu_frame)


def withdraw_money():
    acc_no = with_acc_entry.get().strip()
    pin = with_pin_entry.get().strip()
    amount = with_amount_entry.get().strip()

    if not acc_no or not pin or not amount:
        messagebox.showerror("Error", "Please fill in all fields.")
        return

    if not pin.isdigit() or not amount.isdigit():
        messagebox.showerror("Error", "PIN and amount must be numeric.")
        return

    amount = int(amount)
    if amount <= 0:
        messagebox.showerror("Error", "Enter a valid amount.")
        return

    data = load_data()
    user = find_user(data, acc_no, int(pin))

    if not user:
        messagebox.showerror("Error", "No such user exists.")
    elif amount > user["balance"]:
        messagebox.showerror("Error", f"Insufficient funds. Available balance: Rs. {user['balance']}")
    else:
        user["balance"] -= amount
        save_data(data)
        messagebox.showinfo("Success", f"Money withdrawn successfully.\nRemaining Balance: Rs. {user['balance']}")
        with_acc_entry.delete(0, tk.END)
        with_pin_entry.delete(0, tk.END)
        with_amount_entry.delete(0, tk.END)
        show_frame(menu_frame)


def show_details():
    acc_no = show_acc_entry.get().strip()
    pin = show_pin_entry.get().strip()

    if not acc_no or not pin or not pin.isdigit():
        messagebox.showerror("Error", "Enter valid account number and 4-digit PIN.")
        return

    data = load_data()
    user = find_user(data, acc_no, int(pin))

    if not user:
        details_label.config(text="")
        messagebox.showerror("Error", "No such user exists.")
    else:
        info_text = (
            f"Name: {user['name']}\n"
            f"Age: {user['age']}\n"
            f"Contact: {user.get('contact', 'N/A')}\n"
            f"Email: {user.get('email', 'N/A')}\n"
            f"Account No: {user['accountNo.']}\n"
            f"Balance: Rs. {user['balance']}"
        )
        details_label.config(text=info_text)


def update_details():
    acc_no = upd_acc_entry.get().strip()
    pin = upd_pin_entry.get().strip()
    new_name = upd_new_name.get().strip()
    new_contact = upd_new_contact.get().strip()
    new_email = upd_new_email.get().strip()
    new_pin = upd_new_pin.get().strip()

    if not acc_no or not pin or not pin.isdigit():
        messagebox.showerror("Error", "Account number and current PIN are required.")
        return

    data = load_data()
    user = find_user(data, acc_no, int(pin))

    if not user:
        messagebox.showerror("Error", "No such user exists.")
        return

    if new_name:
        user["name"] = new_name

    if new_contact:
        if not new_contact.isdigit() or len(new_contact) != 10:
            messagebox.showerror("Error", "Enter a valid 10-digit contact number.")
            return
        user["contact"] = int(new_contact)

    if new_email:
        user["email"] = new_email

    if new_pin:
        if not new_pin.isdigit() or len(new_pin) != 4:
            messagebox.showerror("Error", "New PIN must be 4 digits.")
            return
        user["pin"] = int(new_pin)

    save_data(data)
    messagebox.showinfo("Success", "Details updated successfully.")
    for box in [upd_acc_entry, upd_pin_entry, upd_new_name, upd_new_contact, upd_new_email, upd_new_pin]:
        box.delete(0, tk.END)
    show_frame(menu_frame)


def remove_record():
    acc_no = rem_acc_entry.get().strip()
    pin = rem_pin_entry.get().strip()

    if not acc_no or not pin or not pin.isdigit():
        messagebox.showerror("Error", "Enter valid account number and PIN.")
        return

    data = load_data()
    user = find_user(data, acc_no, int(pin))

    if not user:
        messagebox.showerror("Error", "No such user exists.")
    else:
        confirm = messagebox.askyesno("Confirm", f"Are you sure you want to delete {user['name']}'s account?")
        if confirm:
            data.remove(user)
            save_data(data)
            messagebox.showinfo("Success", "Record removed successfully.")
            rem_acc_entry.delete(0, tk.END)
            rem_pin_entry.delete(0, tk.END)
            show_frame(menu_frame)


root = tk.Tk()
root.title("Bank Management System")
root.geometry("420x540")

# Main Menu
menu_frame = tk.Frame(root)
tk.Label(menu_frame, text="Bank Management System", font=("Arial", 16, "bold")).pack(pady=15)
tk.Button(menu_frame, text="1. Create Account", width=26, command=lambda: show_frame(create_frame)).pack(pady=6)
tk.Button(menu_frame, text="2. Deposit Money", width=26, command=lambda: show_frame(deposit_frame)).pack(pady=6)
tk.Button(menu_frame, text="3. Withdraw Money", width=26, command=lambda: show_frame(withdraw_frame)).pack(pady=6)
tk.Button(menu_frame, text="4. Show Details", width=26, command=lambda: show_frame(show_frame_ui)).pack(pady=6)
tk.Button(menu_frame, text="5. Update Details", width=26, command=lambda: show_frame(update_frame)).pack(pady=6)
tk.Button(menu_frame, text="6. Remove Record", width=26, command=lambda: show_frame(remove_frame)).pack(pady=6)

# Create Account Screen
create_frame = tk.Frame(root)
tk.Label(create_frame, text="Create New Account", font=("Arial", 14, "bold")).pack(pady=8)
tk.Label(create_frame, text="Full Name:").pack()
name_entry = tk.Entry(create_frame)
name_entry.pack(pady=2)
tk.Label(create_frame, text="Age:").pack()
age_entry = tk.Entry(create_frame)
age_entry.pack(pady=2)
tk.Label(create_frame, text="Contact Number:").pack()
contact_entry = tk.Entry(create_frame)
contact_entry.pack(pady=2)
tk.Label(create_frame, text="Email ID:").pack()
email_entry = tk.Entry(create_frame)
email_entry.pack(pady=2)
tk.Label(create_frame, text="4-Digit PIN:").pack()
pin_entry = tk.Entry(create_frame, show="*")
pin_entry.pack(pady=2)
tk.Button(create_frame, text="Create Account", command=create_account).pack(pady=10)
tk.Button(create_frame, text="Back", command=lambda: show_frame(menu_frame)).pack()

# Deposit Screen
deposit_frame = tk.Frame(root)
tk.Label(deposit_frame, text="Deposit Money", font=("Arial", 14, "bold")).pack(pady=10)
tk.Label(deposit_frame, text="Account Number:").pack()
dep_acc_entry = tk.Entry(deposit_frame)
dep_acc_entry.pack(pady=3)
tk.Label(deposit_frame, text="4-Digit PIN:").pack()
dep_pin_entry = tk.Entry(deposit_frame, show="*")
dep_pin_entry.pack(pady=3)
tk.Label(deposit_frame, text="Amount:").pack()
dep_amount_entry = tk.Entry(deposit_frame)
dep_amount_entry.pack(pady=3)
tk.Button(deposit_frame, text="Deposit", command=deposit_money).pack(pady=10)
tk.Button(deposit_frame, text="Back", command=lambda: show_frame(menu_frame)).pack()

# Withdraw Screen
withdraw_frame = tk.Frame(root)
tk.Label(withdraw_frame, text="Withdraw Money", font=("Arial", 14, "bold")).pack(pady=10)
tk.Label(withdraw_frame, text="Account Number:").pack()
with_acc_entry = tk.Entry(withdraw_frame)
with_acc_entry.pack(pady=3)
tk.Label(withdraw_frame, text="4-Digit PIN:").pack()
with_pin_entry = tk.Entry(withdraw_frame, show="*")
with_pin_entry.pack(pady=3)
tk.Label(withdraw_frame, text="Amount:").pack()
with_amount_entry = tk.Entry(withdraw_frame)
with_amount_entry.pack(pady=3)
tk.Button(withdraw_frame, text="Withdraw", command=withdraw_money).pack(pady=10)
tk.Button(withdraw_frame, text="Back", command=lambda: show_frame(menu_frame)).pack()

# Show Details Screen
show_frame_ui = tk.Frame(root)
tk.Label(show_frame_ui, text="Account Details", font=("Arial", 14, "bold")).pack(pady=10)
tk.Label(show_frame_ui, text="Account Number:").pack()
show_acc_entry = tk.Entry(show_frame_ui)
show_acc_entry.pack(pady=3)
tk.Label(show_frame_ui, text="4-Digit PIN:").pack()
show_pin_entry = tk.Entry(show_frame_ui, show="*")
show_pin_entry.pack(pady=3)
tk.Button(show_frame_ui, text="Show Details", command=show_details).pack(pady=10)
details_label = tk.Label(show_frame_ui, text="", font=("Arial", 11), fg="blue", justify="left")
details_label.pack(pady=8)
tk.Button(show_frame_ui, text="Back", command=lambda: show_frame(menu_frame)).pack()

# Update Details Screen
update_frame = tk.Frame(root)
tk.Label(update_frame, text="Update Account Details", font=("Arial", 14, "bold")).pack(pady=6)
tk.Label(update_frame, text="Account Number (Required):").pack()
upd_acc_entry = tk.Entry(update_frame)
upd_acc_entry.pack(pady=2)
tk.Label(update_frame, text="Current PIN (Required):").pack()
upd_pin_entry = tk.Entry(update_frame, show="*")
upd_pin_entry.pack(pady=2)
tk.Label(update_frame, text="New Name (Optional):").pack()
upd_new_name = tk.Entry(update_frame)
upd_new_name.pack(pady=2)
tk.Label(update_frame, text="New Contact (Optional):").pack()
upd_new_contact = tk.Entry(update_frame)
upd_new_contact.pack(pady=2)
tk.Label(update_frame, text="New Email (Optional):").pack()
upd_new_email = tk.Entry(update_frame)
upd_new_email.pack(pady=2)
tk.Label(update_frame, text="New 4-Digit PIN (Optional):").pack()
upd_new_pin = tk.Entry(update_frame, show="*")
upd_new_pin.pack(pady=2)
tk.Button(update_frame, text="Update", command=update_details).pack(pady=8)
tk.Button(update_frame, text="Back", command=lambda: show_frame(menu_frame)).pack()

# Remove Record Screen
remove_frame = tk.Frame(root)
tk.Label(remove_frame, text="Remove Account", font=("Arial", 14, "bold")).pack(pady=10)
tk.Label(remove_frame, text="Account Number:").pack()
rem_acc_entry = tk.Entry(remove_frame)
rem_acc_entry.pack(pady=3)
tk.Label(remove_frame, text="4-Digit PIN:").pack()
rem_pin_entry = tk.Entry(remove_frame, show="*")
rem_pin_entry.pack(pady=3)
tk.Button(remove_frame, text="Delete Account", fg="red", command=remove_record).pack(pady=10)
tk.Button(remove_frame, text="Back", command=lambda: show_frame(menu_frame)).pack()

all_frames = [menu_frame, create_frame, deposit_frame, withdraw_frame, show_frame_ui, update_frame, remove_frame]

show_frame(menu_frame)
root.mainloop()