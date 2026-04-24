import json
import random
import string
import datetime
from pathlib import Path


class Bank:
    database = 'data.json'
    
    @classmethod
    def load_data(cls):
        if Path(cls.database).exists():
            with open(cls.database, 'r') as fs:
                try:
                    data = json.load(fs)
                except json.JSONDecodeError:
                    data = []
                
                # Update legacy data to include transactions
                for user in data:
                    if 'transactions' not in user:
                        user['transactions'] = []
                return data
        return []

    @classmethod
    def save_data(cls, data):
        with open(cls.database, 'w') as fs:
            json.dump(data, fs, indent=4)

    @classmethod
    def generate_account_number(cls):
        chars = random.choices(string.ascii_letters, k=3) + \
                random.choices(string.digits, k=3) + \
                random.choices("!@#$%^&*", k=1)
        random.shuffle(chars)
        return ''.join(chars)

    @classmethod
    def create_account(cls, name, age, email, pin):
        data = cls.load_data()
        if age < 18 or len(str(pin)) != 4:
            return None, "Age must be 18+ and PIN should be 4 digits"
        acc_no = cls.generate_account_number()
        user = {
            "name": name,
            "age": age,
            "email": email,
            "pin": pin,
            "accountNo.": acc_no,
            "balance": 0,
            "transactions": []
        }
        data.append(user)
        cls.save_data(data)
        return user, "Account created successfully"

    @classmethod
    def find_user(cls, acc_no, pin):
        data = cls.load_data()
        for user in data:
            if user['accountNo.'] == acc_no and user['pin'] == pin:
                return user
        return None

    @classmethod
    def deposit(cls, acc_no, pin, amount):
        data = cls.load_data()
        for user in data:
            if user['accountNo.'] == acc_no and user['pin'] == pin:
                if 0 < amount <= 100000:
                    user['balance'] += amount
                    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    user['transactions'].append({
                        "date": timestamp,
                        "type": "Deposit",
                        "amount": amount,
                        "balance": user['balance'],
                        "details": "Self Deposit"
                    })
                    cls.save_data(data)
                    return True, "Deposit successful"
                return False, "Amount must be between 1 and 100,000"
        return False, "Invalid account or PIN"

    @classmethod
    def withdraw(cls, acc_no, pin, amount):
        data = cls.load_data()
        for user in data:
            if user['accountNo.'] == acc_no and user['pin'] == pin:
                if user['balance'] >= amount:
                    user['balance'] -= amount
                    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    user['transactions'].append({
                        "date": timestamp,
                        "type": "Withdrawal",
                        "amount": amount,
                        "balance": user['balance'],
                        "details": "Self Withdrawal"
                    })
                    cls.save_data(data)
                    return True, "Withdrawal successful"
                return False, "Insufficient balance"
        return False, "Invalid account or PIN"

    @classmethod
    def transfer(cls, sender_acc, sender_pin, receiver_acc, amount):
        data = cls.load_data()
        sender = None
        receiver = None

        if 0 >= amount:
             return False, "Amount must be greater than 0"

        for u in data:
            if u['accountNo.'] == sender_acc and u['pin'] == sender_pin:
                sender = u
            if u['accountNo.'] == receiver_acc:
                receiver = u
                
        if not sender:
            return False, "Invalid Sender Account Number or PIN"
        if not receiver:
            return False, "Invalid Receiver Account Number"
        if sender_acc == receiver_acc:
            return False, "Cannot transfer to same account"
        if sender['balance'] < amount:
            return False, "Insufficient balance"
            
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Deduct from sender
        sender['balance'] -= amount
        sender['transactions'].append({
            "date": timestamp,
            "type": "Transfer Out",
            "amount": float(amount),
            "balance": float(sender['balance']),
            "details": f"To AC: {receiver_acc}"
        })
        
        # Add to receiver
        receiver['balance'] += amount
        receiver['transactions'].append({
            "date": timestamp,
            "type": "Transfer In",
            "amount": float(amount),
            "balance": float(receiver['balance']),
            "details": f"From AC: {sender_acc}"
        })
        
        cls.save_data(data)
        return True, "Transfer successful"

    @classmethod
    def update_user(cls, acc_no, pin, name=None, email=None, new_pin=None):
        data = cls.load_data()
        for user in data:
            if user['accountNo.'] == acc_no and user['pin'] == pin:
                user['name'] = name or user['name']
                user['email'] = email or user['email']
                user['pin'] = int(new_pin) if (str(new_pin).strip().isdigit() and len(str(new_pin).strip())==4) else user['pin']
                cls.save_data(data)
                return True, "User details updated"
        return False, "User not found"

    @classmethod
    def delete_user(cls, acc_no, pin):
        data = cls.load_data()
        for i, user in enumerate(data):
            if user['accountNo.'] == acc_no and user['pin'] == pin:
                data.pop(i)
                cls.save_data(data)
                return True, "Account deleted"
        return False, "Account not found"