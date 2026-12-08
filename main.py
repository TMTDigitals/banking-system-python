
from decimal import Decimal, InvalidOperation

from bank import Bank


def get_amount():
    try:
        amount = Decimal(input("Enter amount in Naira: "))

        if not amount.is_finite() or amount <= 0:
            raise ValueError("Enter a valid positive amount.")

        kobo = amount * 100

        if kobo != kobo.to_integral_value():
            raise ValueError("Amount cannot contain more than two decimal places.")

        return int(kobo)

    except InvalidOperation:
        raise ValueError("Please enter a valid numerical amount.")


def main():
    bank = Bank()

    try:
        while True:
            if bank.current_account is None:
                print("\n========== SHITTIM TRUST BANK ==========")
                print("1. Create Account")
                print("2. Login")
                print("3. Exit")

                choice = input("\nSelect an option: ").strip()

                try:
                    if choice == "1":
                        owner = input("Enter your full name: ").strip()
                        pin = input("Create a 4-6 digit PIN: ")
                        confirm_pin = input("Confirm your PIN: ")

                        if pin != confirm_pin:
                            print("PINs do not match.")
                            continue

                        bank.create_account(owner, pin)

                    elif choice == "2":
                        account_num = input("Account Number: ")
                        pin = input("PIN: ")
                        bank.login(account_num, pin)

                    elif choice == "3":
                        print("Thank you for banking with us.")
                        break

                    else:
                        print("Invalid option. Try again.")

                except ValueError as error:
                    print(f"Error: {error}")

            else:
                print("\n========== CUSTOMER DASHBOARD ==========")
                print(f"Welcome, {bank.current_account.owner}")
                print("1. Account Details")
                print("2. Check Balance")
                print("3. Deposit")
                print("4. Withdraw")
                print("5. Transfer")
                print("6. Transaction History")
                print("7. Logout")

                choice = input("\nSelect an option: ").strip()

                try:
                    if choice == "1":
                        bank.current_account.display_details()

                    elif choice == "2":
                        balance = bank.current_account.get_balance()
                        print(f"Available Balance: ₦{balance / 100:,.2f}")

                    elif choice == "3":
                        bank.deposit(get_amount())

                    elif choice == "4":
                        bank.withdraw(get_amount())

                    elif choice == "5":
                        recipient = input("Recipient Account Number: ")
                        amount = get_amount()
                        bank.transfer(recipient, amount)

                    elif choice == "6":
                        bank.transaction_history()

                    elif choice == "7":
                        bank.logout()

                    else:
                        print("Invalid option. Try again.")

                except ValueError as error:
                    print(f"Error: {error}")

    finally:
        bank.close()


if __name__ == "__main__":
    main()
