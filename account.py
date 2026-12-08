
class Account:
    def __init__(self, account_num, owner, pin_hash, balance=0):
        self.account_num = account_num
        self.owner = owner
        self.pin_hash = pin_hash
        self.balance = balance

    def get_balance(self):
        return self.balance

    def display_details(self):
        print("\n========== ACCOUNT DETAILS ==========")
        print(f"Account Number: {self.account_num}")
        print(f"Account Owner: {self.owner}")
        print(f"Account Balance: ₦{self.balance / 100:,.2f}")
