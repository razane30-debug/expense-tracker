

import os
from email_validator import validate_email, EmailNotValidError
import hashlib
from datetime import datetime

if not os.path.exists("expense-tracker"):
    os.mkdir("expense-tracker")

user_credentials= os.path.join("expense-tracker","credentials.txt")

current_user_email = None

# check if both files exist
if not os.path.exists(user_credentials): 
    open(user_credentials, "w").close()



def handle_account():
    while True:
        user_input = input("Do you have an account (yes/no) ").lower().strip()
        if user_input == "yes":
            if log_in():
                menu()
                break

        elif user_input == "no":
            if create_account():
               menu()
               break

        else:
            print("Please enter 'yes' or 'no' ")

def create_account():
    global current_user_email

    email = input("Enter your email: ")

    try:
        if validate_email(email):
            print("Valid email!")
    except EmailNotValidError:
        print("Invalid email!\n")
        return False
    
    with open(user_credentials, "r") as file:
        for line in file:
            parts= line.split("|")
            if  parts[0] == email:
                print("This email already exists")
                return False
    
    password = input("Enter your password: ")
    has_lower = any(char.islower() for char in password)
    has_upper = any(char.isupper() for char in password)
    has_number = any(char.isdigit()  for char in password)
    password_length = len(password) >= 6
    if not (has_lower and has_upper and has_number and password_length):
        print("Invalid password! Requirements:")
        print("- At least 6 characters")
        print("- At least one uppercase letter")
        print("- At least one lowercase letter")
        print("- At least one number")
        return False
    else:
        print("Valid Password!")

    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    with open(user_credentials,"a") as file:
            file.write(f"{email}|{hashed_password}\n")

    current_user_email = email
    print("Account created successfully")
    return True

def user_expenses(email):
    safe_email = email.replace("@","_").replace(".","_")
    user_expenses_file = os.path.join("expense-tracker",f"{safe_email}.txt")
    return user_expenses_file

def log_in():
    global current_user_email

    user_email = input("Email address: ").lower()
    user_password = input("Password: ")

    hashed_user_password = hashlib.sha256(user_password.encode()).hexdigest()
    try:
        with open(user_credentials,"r") as file:
            for line in file:
                parts = line.strip().split("|")
                if parts[0].strip().lower() == user_email and parts[1].strip() == hashed_user_password:
                    print("Login successful")
                    current_user_email = user_email
                    return True
            print("Incorrect email or password!")
            return False
    except FileNotFoundError:
            print("No accounts found! Please create an account first.")
            return False
    

def menu():
    while True:
        print("\n=== Menu ===")
        print()
        print("1. Add an expense")
        print("2. View expenses")
        print("3. Calculate total spending")
        print("4. Filter expenses by category")
        print("5. Exit")
        try:
            user_choice = int(input("Choose a number: (1-5)? "))
            if user_choice == 1:
                add_expense()
            elif user_choice == 2:
                view_expenses()
            elif user_choice == 3:
                calculate_total_spending()
            elif user_choice == 4:
                filter_expenses_by_category()
            elif user_choice == 5:
                print("Goodbye")
                break
            else:
                print("Please enter a number between 1 and 5")
        except ValueError:
            print("Please enter a valid number")


def add_expense():
    category = input("Category: ").strip()
    if not category:
        print("Category cannot be empty")
        return
    try:
        amount = float(input("Amount: "))
    except ValueError:
        print("Amount must be a number!")
        return
    
    date = input("Date (YYYY-MM-DD): ")
    try:
        datetime.strptime(date,"%Y-%m-%d")
    except ValueError:
        print("Incorrect Format! Please use YYYY-MM-DD")
        return
    
    try:
        with open(user_expenses(current_user_email),"a") as file:
            file.write(f"{category},{amount:.2f},{date}\n")
        print("Your expense has been successfully added!\n")
        
    except Exception:
        print("Unable to save expense")


def view_expenses():
    try:
        with open(user_expenses(current_user_email),"r") as file:
            print("\n=== Your expenses ===")
            for line in file:
                parts = line.strip().split(",")
                if len(parts) < 3:
                    continue
                category = parts[0]
                amount = float(parts[1]) 
                date = parts[2]
                print(f"\nCategory: {category} | Amount: ${amount:.2f} | Date: {date}\n")

    except FileNotFoundError:
        print("No expenses found")


def calculate_total_spending():
    try:
        with open(user_expenses(current_user_email),"r") as file:
            total = 0
            for line in file:
                parts = line.strip().split(",")
                if len(parts) < 3:
                    continue
                total += float(parts[1])
        print(f"Total spending: ${total:.2f}")
    except FileNotFoundError:
        print("No expenses found")

def filter_expenses_by_category():
    category_choice = input("Category: ").lower()
    try:
        with open(user_expenses(current_user_email),"r") as file:
            total = 0
            found = False
            for line in file:
                parts = line.strip().split(",")
                if parts[0].lower() == category_choice:
                    total += float(parts[1])
                    found = True

            if found:
                print(f"Total for {category_choice}: ${total:.2f}")
            else:
                print(f"No expenses found for category '{category_choice}' ")
    except FileNotFoundError:
        print("No expenses found!")

if __name__ == "__main__":
    handle_account()