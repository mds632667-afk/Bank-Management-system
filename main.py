import json
import random 
import string

class Bank:
    database = "data.json"
    data = []
    try: 
        with open("data.json", "r") as fs:
            data = json.loads(fs.read())
    except Exception as err:
        print(f"An error occured as {err}")

    @classmethod
    def __update(cls):
        with open("data.json", "w") as fs:
            fs.write(json.dumps(Bank.data, indent=4))

    @staticmethod
    def __generate_accountno():
        digits = random.choices(string.digits, k=3)
        alpha = random.choices(string.ascii_letters, k=2)
        special = random.choices("!@#$%^&*()", k=2)
        id = digits + alpha + special
        random.shuffle(id)
        return "".join(id)

    def CreateAccount(self):
        info = {
            "name": input("Enter your name: "),
            "age": int(input("Enter your age: ")),
            "contact": int(input("Enter your contact: ")),
            "email": input("Enter your email ID: "),
            "pin": int(input("Enter your Pin: ")),
            "accountNo.": Bank.__generate_accountno(),
            "balance": 0
        } 
        if info["age"] < 18 or len(str(info["pin"])) != 4:
            print("Bank account cannot be created...")
        else:
            print("Bank Account Created Sucessfully...")
            for key, value in info.items():
                print(f"{key} : {value}")
            Bank.data.append(info)
            Bank.__update()

    def depositeMoney(self):
        accountNo = input("Enter your account number: ")
        pin = int(input("Enter your 4 digit pin: "))

        user = []
        for i in Bank.data:
            if i["accountNo."] == accountNo and i["pin"] == pin:
                user.append(i)

        if not user:
            print("No such user exists")
        else:
            amount = int(input("Enter amount to deposit: "))
            if amount > 10000 or amount <= 0:
                print("Sorry invalid or too big amount")
            else:
                user[0]["balance"] += amount 
                Bank.__update()
                print("Money deposited successfully...")

    def WithdrawMoney(self):
        accountNo = input("Enter your account number: ")
        pin = int(input("Enter your 4 digit pin: "))
    
        user = []
        for i in Bank.data:
            if i["accountNo."] == accountNo and i["pin"] == pin:
                user.append(i)
    
        if not user:
            print("No such user exists")
        else:
            amount = int(input("Enter amount to withdraw: "))
            if user[0]["balance"] < amount or amount <= 0:
                print("Insufficient funds or invalid amount...")
            else:
                user[0]["balance"] -= amount 
                Bank.__update()
                print("Money withdrawn successfully...")

    def ShowDetails(self):
        accountNo = input("Enter your account number: ")
        pin = int(input("Enter your 4 digit pin: "))
            
        user = []
        for i in Bank.data:
            if i["accountNo."] == accountNo and i["pin"] == pin:
                user.append(i)

        if not user:
            print("No such user exists")
        else:
            for key, value in user[0].items():
                print(f"{key} -> {value}")

    def UpdateDetails(self):
        accountNo = input("Enter your account number: ")
        pin = int(input("Enter your 4 digit pin: "))
            
        user = []
        for i in Bank.data:
            if i["accountNo."] == accountNo and i["pin"] == pin:
                user.append(i)

        if not user:
            print("No such user exists")
        else:
            print("Press Enter to skip any field you don't want to update.")
            name = input("Enter new name: ")
            email = input("Enter new email: ")
            contact = input("Enter new contact: ")
            new_pin = input("Enter new 4 digit pin: ")

            if name:
                user[0]["name"] = name
            if email:
                user[0]["email"] = email
            if contact:
                user[0]["contact"] = int(contact)
            if new_pin and len(new_pin) == 4:
                user[0]["pin"] = int(new_pin)

            Bank.__update()
            print("Details updated successfully...")

    def RemoveRecord(self):
        accountNo = input("Enter your account number: ")
        pin = int(input("Enter your 4 digit pin: "))
            
        user = []
        for i in Bank.data:
            if i["accountNo."] == accountNo and i["pin"] == pin:
                user.append(i)

        if not user:
            print("No such user exists")
        else:
            confirm = input("Are you sure you want to delete this account? (y/n): ")
            if confirm.lower() == "y":
                Bank.data.remove(user[0])
                Bank.__update()
                print("Record removed successfully...")
            else:
                print("Deletion cancelled...")


user = Bank()

while True:
    print("\n--- Bank Menu ---")
    print("Press 1 for Creating account")
    print("Press 2 for Depositing money")
    print("Press 3 for Withdrawing money")
    print("Press 4 for Showing details")
    print("Press 5 for Updating details")
    print("Press 6 for Removing records")
    print("Press 0 to Exit")

    choice = int(input("Enter your choice: "))
    if choice == 1:
        user.CreateAccount()
    elif choice == 2:
        user.depositeMoney()
    elif choice == 3:
        user.WithdrawMoney()
    elif choice == 4:
        user.ShowDetails()
    elif choice == 5:
        user.UpdateDetails()
    elif choice == 6:
        user.RemoveRecord()
    elif choice == 0:
        print("Thank you!")
        break
    else:
        print("Invalid choice...")