import sqlite3
import hashlib

# --- Configuration (Matching database.py) ---
DATABASE_NAME = "../cyprus_national_bank.db"
SECRET_SALT = b"mr_robot_s4_e9"
INPUT_FILE = "phones.txt"
OUTPUT_FILE = "verified_accounts.txt"

def hash_data(data):
    """Generates a secure SHA256 hash, matching the one used by the bank."""
    return hashlib.sha256(data.encode() + SECRET_SALT).hexdigest()

def connect_db():
    """Connects to the bank database (Elliot's access)."""
    return sqlite3.connect(DATABASE_NAME)

def correlate_phones():
    """Performs the correlation between raw phone numbers and bank database hashes."""
    print("--- Starting Phone Verification and Data Correlation ---")
    
    conn = connect_db()
    c = conn.cursor()
    
    verified_count = 0
    total_count = 0
    
    # Clear the previous output file
    with open(OUTPUT_FILE, 'w') as f:
        f.write("")
        
    try:
        with open(INPUT_FILE, 'r') as input_f, open(OUTPUT_FILE, 'a') as output_f:
            
            for line in input_f:
                total_count += 1
                raw_phone = line.strip()
                if not raw_phone or not raw_phone.isdigit():
                    continue

                phone_hash = hash_data(raw_phone)
                
                # Search for a match in the Hashed Phone column
                c.execute("""
                    SELECT account_number, customer_name, is_deus_group
                    FROM accounts 
                    WHERE phone_hash=?
                """, (phone_hash,))
                result = c.fetchone()
                
                if result:
                    account_number, name, is_deus = result
                    verified_count += 1
                    status = "Deus Found" if is_deus else "Customer Found"
                    
                    # Output to console
                    print(f"  [ACCOUNT FOUND] Phone: {raw_phone} | Account: {account_number} ({name}) - {status}")
                    
                    # Output to file: Format: ACCOUNT_NUMBER, RAW_PHONE_NUMBER
                    output_f.write(f"{account_number},{raw_phone}\n")
                else:
                    # Output to console
                    print(f"  [NOT FOUND] Phone: {raw_phone} not correlated to any account.")

    except FileNotFoundError:
        print(f"ERROR: Input file '{INPUT_FILE}' not found. Please create it first.")
        
    finally:
        conn.close()
    
    print(f"\n--- Correlation Complete ---")
    print(f"Total Phones Scanned: {total_count}")
    print(f"Verified Accounts Found: {verified_count}")
    print(f"Verified accounts written to '{OUTPUT_FILE}' for the next step.")

if __name__ == '__main__':
    correlate_phones()