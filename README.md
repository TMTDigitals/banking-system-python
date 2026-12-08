
# SHITTIM TRUST BANK

A command-line banking application built with Python and SQLite.
The application demonstrates object-oriented programming, database
management, authentication, transaction processing and input validation.

## Features

- Create customer accounts with unique account numbers.
- Authenticate customers using PINs.
- Securely hash PINs using salted scrypt.
- Deposit funds.
- Withdraw funds with insufficient-balance validation.
- Transfer funds between accounts.
- View account details and account balances.
- View transaction history.
- Persist account and transaction records using SQLite.
- Record transaction dates and times.
- Handle invalid inputs and banking operations.

## Technologies

- Python 3
- SQLite3
- Object-Oriented Programming
- Python standard library

## Project Structure

```text
banking_system/
├── main.py
├── account.py
├── bank.py
├── bank.db
├── README.md
└── .gitignore
```

## How to Run

1. Clone the repository.
2. Navigate into the project directory.
3. Run:

```bash
python3 main.py
```

No third-party Python packages are required.

## Database Design

### Accounts

Stores:
- Account number
- Account owner's name
- Hashed PIN
- Account balance in kobo

### Transactions

Stores:
- Transaction ID
- Account number
- Transaction type
- Transaction amount
- Balance after transaction
- Related account, where applicable
- Transaction date and time

## Financial Data Representation

Money is stored as integer kobo rather than floating-point Naira
to avoid floating-point arithmetic inaccuracies.

100 kobo = ₦1.

## Security and Limitations

PINs are stored using salted scrypt hashing.

Transfers are processed as database transactions to ensure that
both accounts are updated together or neither account is updated.

This project is an educational portfolio application and is not
intended for real-world banking operations.

## Future Improvements

- Automated unit and integration tests.
- Password/PIN reset functionality.
- Failed-login limits and account lockouts.
- Role-based administration.
- Web-based user interface.
- REST API integration.
