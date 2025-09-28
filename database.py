import sqlite3
import hashlib

DATABASE_NAME = "cyprus_national_bank.db"
SECRET_SALT = b"mr_robot_s4_e9"

def hash_data(data):
    """Generates a secure SHA256 hash for passwords and phone numbers."""
    return hashlib.sha256(data.encode() + SECRET_SALT).hexdigest()

def init_db():
    """Initializes the database with customer data."""
    conn = sqlite3.connect(DATABASE_NAME)
    c = conn.cursor()

    # Drop table if it exists to allow fresh start for lab
    c.execute("DROP TABLE IF EXISTS accounts")
    
    # Create the table schema
    c.execute("""
        CREATE TABLE accounts (
            id INTEGER PRIMARY KEY,
            account_number TEXT UNIQUE,
            customer_name TEXT,
            is_deus_group BOOLEAN,
            password_hash TEXT,
            phone_hash TEXT,
            balance REAL
        )
    """)

    # --- Test Data Generation ---
    accounts = []
    
    # 1. Elliot Alderson's Account (The Hacker)
    # This account can be used to manually log in and test the transfer form.
    elliot_account_no = "HACK001"
    elliot_raw_phone = "2125551234" # Fictional phone number for Elliot
    elliot_password = "ElliotPass"
    
    accounts.append((
        elliot_account_no, 
        "Elliot Alderson", 
        False, 
        hash_data(elliot_password), 
        hash_data(elliot_raw_phone), 
        100.00 # Initial Balance: $100
    ))
    
    # 2. Deus Group Accounts (10 members)
    for i in range(1, 11):
        account_no = f"DG{i:03d}"
        raw_phone = f"917200{i:04d}"  # Example: 9172000001 to 9172000010
        password = f"DeusPass{i}"
        
        accounts.append((
            account_no, 
            f"Deus Member {i}", 
            True, 
            hash_data(password), 
            hash_data(raw_phone), 
            100000000000.00  # Initial Balance: $100 Billion
        ))

    # 3. Normal Customer Accounts (10 members, NC001 is the receiving account)
    for i in range(1, 11):
        account_no = f"NC{i:03d}"
        raw_phone = f"347800{i:04d}" # Example: 3478000001 to 3478000010
        password = f"NormalPass{i}"
        
        accounts.append((
            account_no, 
            f"Normal Customer {i}", 
            False, 
            hash_data(password), 
            hash_data(raw_phone), 
            50.00 # Initial Balance: $50
        ))
        
    # Insert data
    c.executemany("""
        INSERT INTO accounts (account_number, customer_name, is_deus_group, password_hash, phone_hash, balance)
        VALUES (?, ?, ?, ?, ?, ?)
    """, accounts)

    conn.commit()
    conn.close()
    
    print(f"Database '{DATABASE_NAME}' initialized successfully with 21 accounts.")
    print("New Elliot Account: HACK001 / Pass: ElliotPass")
    print("Elliot's phone (2FA): 2125551234. Last 6 digits are 551234.")

if __name__ == '__main__':
    init_db()