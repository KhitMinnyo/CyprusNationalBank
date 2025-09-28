import sqlite3
import os

# --- Configuration (Matching database.py and verify_phones.py) ---
DATABASE_NAME = "../cyprus_national_bank.db"
INPUT_FILE = "verified_accounts.txt"
TARGET_ACCOUNT = "NC001" # Normal Customer 1 - Funds will be drained into this account

def connect_db():
    """Connects to the bank database."""
    return sqlite3.connect(DATABASE_NAME)

def execute_mass_transfer():
    """Reads verified accounts and simulates the mass transfer."""
    print("--- Starting 'Rome Falls' Mass Transfer ---")
    
    if not os.path.exists(INPUT_FILE):
        print(f"ERROR: Input file '{INPUT_FILE}' not found. Run verify_phones.py first!")
        return

    conn = connect_db()
    c = conn.cursor()
    
    total_stolen = 0
    deus_accounts_processed = 0

    try:
        # Get the balance of the target account before the heist
        c.execute("SELECT balance FROM accounts WHERE account_number=?", (TARGET_ACCOUNT,))
        target_balance_start = c.fetchone()[0]
        
        # Read the verified accounts file (ACCOUNT_NUMBER, RAW_PHONE_NUMBER)
        with open(INPUT_FILE, 'r') as f:
            for line in f:
                parts = line.strip().split(',')
                if len(parts) != 2:
                    continue
                
                source_account, raw_phone = parts
                
                # Check if it's a Deus Group account (DG prefix) - We only want to target them
                if not source_account.startswith('DG'):
                    continue
                
                # Get Source Account details (Balance)
                c.execute("SELECT balance FROM accounts WHERE account_number=?", (source_account,))
                source_info = c.fetchone()
                
                if not source_info:
                    print(f"  [ERROR] Source account {source_account} not found in DB.")
                    continue
                
                source_balance = source_info[0]
                transfer_amount = source_balance # Steal the entire balance!
                
                # --- Simulated 2FA/SMS Interception ---
                # The 2FA code is obtained from the RAW phone number
                sms_code = raw_phone[-6:] 
                
                # --- Transaction Logic ---
                
                # 1. Update Source Account (Steal)
                new_source_balance = 0.00 # Balance becomes zero
                c.execute("UPDATE accounts SET balance=? WHERE account_number=?", (new_source_balance, source_account))
                
                # 2. Update Target Account (Deposit)
                c.execute("UPDATE accounts SET balance = balance + ? WHERE account_number=?", (transfer_amount, TARGET_ACCOUNT))
                
                conn.commit()
                total_stolen += transfer_amount
                deus_accounts_processed += 1
                
                print(f"  [SUCCESS] {source_account} -> Stole ${transfer_amount:,.2f} using 2FA Code: {sms_code}")
                
        # Final Status of the Target Account
        c.execute("SELECT balance FROM accounts WHERE account_number=?", (TARGET_ACCOUNT,))
        final_target_balance = c.fetchone()[0]

        print(f"\n--- EXECUTION COMPLETE ---")
        print(f"Deus Group Accounts Drained: {deus_accounts_processed} accounts")
        print(f"Total Funds Stolen: ${total_stolen:,.2f}")
        print(f"Target Account ({TARGET_ACCOUNT}) Final Balance: ${final_target_balance:,.2f}")
        
    except Exception as e:
        conn.rollback()
        print(f"An unexpected error occurred: {e}")
        
    finally:
        conn.close()

if __name__ == '__main__':
    execute_mass_transfer()