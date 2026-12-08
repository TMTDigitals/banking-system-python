
import sqlite3
import secrets
import hashlib
import hmac

from pathlib import Path
from datetime import datetime

from account import Account


class Bank:
    def __init__(self):
        self.db_path = Path(__file__).resolve().parent / "bank.db"
        self.connection = sqlite3.connect(self.db_path)
        self.connection.execute("PRAGMA foreign_keys = ON")

        self.current_account = None
        self.create_tables()

    def create_tables(self):
        cursor = self.connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS accounts (
                account_num TEXT PRIMARY KEY,
                owner TEXT NOT NULL,
                pin_hash TEXT NOT NULL,
                balance INTEGER NOT NULL DEFAULT 0
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_num TEXT NOT NULL,
                type TEXT NOT NULL,
                amount INTEGER NOT NULL,
                balance_after INTEGER NOT NULL,
                related_account TEXT,
                date TEXT NOT NULL,
                FOREIGN KEY (account_num)
                    REFERENCES accounts(account_num)
            )
        """)

        self.connection.commit()

    def hash_pin(self, pin, salt=None):
        if salt is None:
            salt = secrets.token_bytes(16)

        pin_hash = hashlib.scrypt(
            pin.encode(),
            salt=salt,
            n=2**14,
            r=8,
            p=1
        )

        return f"{salt.hex()}:{pin_hash.hex()}"

    def verify_pin(self, pin, stored_hash):
        salt_hex, expected_hash = stored_hash.split(":")
        salt = bytes.fromhex(salt_hex)

        actual_hash = self.hash_pin(pin, salt)
        actual_hash = actual_hash.split(":")[1]

        return hmac.compare_digest(actual_hash, expected_hash)

    def create_account(self, owner, pin):
        owner = owner.strip()

        if not owner:
            raise ValueError("Account name cannot be empty.")

        if not pin.isdigit() or not 4 <= len(pin) <= 6:
            raise ValueError("PIN must contain 4 to 6 digits.")

        pin_hash = self.hash_pin(pin)
        cursor = self.connection.cursor()

        while True:
            account_num = str(
                secrets.randbelow(9000000000) + 1000000000
            )

            try:
                cursor.execute("""
                    INSERT INTO accounts (account_num, owner, pin_hash)
                    VALUES (?, ?, ?)
                """, (account_num, owner, pin_hash))

                self.connection.commit()
                break

            except sqlite3.IntegrityError:
                self.connection.rollback()

        print("\nAccount created successfully!")
        print(f"Account Number: {account_num}")
        print(f"Account Name: {owner}")

        return account_num

    def login(self, account_num, pin):
        cursor = self.connection.cursor()

        cursor.execute("""
            SELECT account_num, owner, pin_hash, balance
            FROM accounts
            WHERE account_num = ?
        """, (account_num.strip(),))

        account_data = cursor.fetchone()

        if account_data is None:
            print("Account not found.")
            return False

        if not self.verify_pin(pin, account_data[2]):
            print("Incorrect PIN.")
            return False

        self.current_account = Account(
            account_data[0],
            account_data[1],
            account_data[2],
            account_data[3]
        )

        print(f"\nWelcome, {self.current_account.owner}!")
        return True

    def logout(self):
        self.current_account = None
        print("\nYou have logged out successfully.")

    def _require_login(self):
        if self.current_account is None:
            raise ValueError("Please log in first.")

    def _record_transaction(
        self, cursor, account_num, transaction_type,
        amount, balance_after, related_account=None
    ):
        transaction_date = datetime.now().astimezone().isoformat(
            timespec="seconds"
        )

        cursor.execute("""
            INSERT INTO transactions (
                account_num, type, amount, balance_after,
                related_account, date
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            account_num,
            transaction_type,
            amount,
            balance_after,
            related_account,
            transaction_date
        ))

    def deposit(self, amount):
        self._require_login()

        if amount <= 0:
            raise ValueError("Deposit amount must be greater than zero.")

        cursor = self.connection.cursor()
        account = self.current_account
        new_balance = account.balance + amount

        try:
            cursor.execute("""
                UPDATE accounts
                SET balance = ?
                WHERE account_num = ?
            """, (new_balance, account.account_num))

            self._record_transaction(
                cursor, account.account_num, "DEPOSIT",
                amount, new_balance
            )

            self.connection.commit()
            account.balance = new_balance

        except Exception:
            self.connection.rollback()
            raise

        print(f"\nDeposit successful: ₦{amount / 100:,.2f}")
        print(f"New balance: ₦{new_balance / 100:,.2f}")

    def withdraw(self, amount):
        self._require_login()

        if amount <= 0:
            raise ValueError("Withdrawal amount must be greater than zero.")

        account = self.current_account

        if amount > account.balance:
            raise ValueError("Insufficient funds.")

        new_balance = account.balance - amount
        cursor = self.connection.cursor()

        try:
            cursor.execute("""
                UPDATE accounts
                SET balance = ?
                WHERE account_num = ?
            """, (new_balance, account.account_num))

            self._record_transaction(
                cursor, account.account_num, "WITHDRAWAL",
                amount, new_balance
            )

            self.connection.commit()
            account.balance = new_balance

        except Exception:
            self.connection.rollback()
            raise

        print(f"\nWithdrawal successful: ₦{amount / 100:,.2f}")
        print(f"New balance: ₦{new_balance / 100:,.2f}")

    def transfer(self, recipient_num, amount):
        self._require_login()

        if amount <= 0:
            raise ValueError("Transfer amount must be greater than zero.")

        sender = self.current_account
        recipient_num = recipient_num.strip()

        if recipient_num == sender.account_num:
            raise ValueError("You cannot transfer to your own account.")

        if amount > sender.balance:
            raise ValueError("Insufficient funds.")

        cursor = self.connection.cursor()

        cursor.execute("""
            SELECT account_num, balance
            FROM accounts
            WHERE account_num = ?
        """, (recipient_num,))

        recipient = cursor.fetchone()

        if recipient is None:
            raise ValueError("Recipient account not found.")

        recipient_balance = recipient[1] + amount
        sender_balance = sender.balance - amount

        try:
            self.connection.execute("BEGIN IMMEDIATE")

            cursor.execute("""
                UPDATE accounts
                SET balance = ?
                WHERE account_num = ?
            """, (sender_balance, sender.account_num))

            cursor.execute("""
                UPDATE accounts
                SET balance = ?
                WHERE account_num = ?
            """, (recipient_balance, recipient_num))

            self._record_transaction(
                cursor, sender.account_num, "TRANSFER OUT",
                amount, sender_balance, recipient_num
            )

            self._record_transaction(
                cursor, recipient_num, "TRANSFER IN",
                amount, recipient_balance, sender.account_num
            )

            self.connection.commit()
            sender.balance = sender_balance

        except Exception:
            self.connection.rollback()
            raise

        print("\nTransfer successful!")
        print(f"Amount: ₦{amount / 100:,.2f}")
        print(f"Recipient: {recipient_num}")
        print(f"New balance: ₦{sender.balance / 100:,.2f}")

    def transaction_history(self):
        self._require_login()

        cursor = self.connection.cursor()

        cursor.execute("""
            SELECT type, amount, balance_after, related_account, date
            FROM transactions
            WHERE account_num = ?
            ORDER BY id DESC
        """, (self.current_account.account_num,))

        transactions = cursor.fetchall()

        if not transactions:
            print("\nNo transactions found.")
            return

        print("\n========== TRANSACTION HISTORY ==========")

        for transaction in transactions:
            transaction_type, amount, balance, related, date = transaction

            print(f"\nType: {transaction_type}")
            print(f"Amount: ₦{amount / 100:,.2f}")
            print(f"Balance After: ₦{balance / 100:,.2f}")

            if related:
                print(f"Related Account: {related}")

            print(f"Date: {date}")

    def close(self):
        self.connection.close()
