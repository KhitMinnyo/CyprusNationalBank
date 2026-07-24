# Cyprus National Bank (Labs)

## 🤖 Mr. Robot Deus Group Heist Lab (S04E09: Rome Falls)

This lab simulates the final, critical step of the Deus Group takedown.  
Your mission, as Elliot Alderson, is to combine leaked raw phone numbers with internal bank logic to bypass the 2FA system and execute a mass transfer.

---

## 1. Narrative & Learning Objective

**Bank Flaw:**  
The bank uses a fatally flawed 2FA mechanism:  
> The transaction code is derived directly from the last six digits of the customer's raw phone number.

*(Note: this weak-derivation concept is what `hacker_script/transfer_funds.py` demonstrates by computing `sms_code = raw_phone[-6:]` for its own log output. The live web app's `/transfer` form does **not** actually check `sms_code` against the real phone-derived value at all — it only validates the format (6 digits). So testing "the 2FA bypass" through the browser won't show this specific weakness; it's only demonstrated by the offline script.)*

**Darlene's Contribution:**  
She provided the list of raw phone numbers intercepted at the Cipriani meeting.

**Your Challenge:**  
Write a custom script that:
- Iterates through verified accounts
- Calculates the 2FA code automatically
- Directly manipulates the database balance (just as Elliot did)

**You Will Learn:**
- Data correlation attacks
- Weaponization of internal system logic
- Writing bespoke exploit code

---

## 2. Lab Setup & Credentials

### Setup

1. **Initialize the Database:**  
   Creates `cyprus_national_bank.db` and populates it with 21 customer accounts (including 10 high-value Deus Group accounts).
   ```bash
   python database.py
   ```

2. **Run the Bank Application:**  
   Starts the Flask web server.
   ```bash
   python app.py
   ```

### Test Credentials

Use this account to log in to the Bank Portal (`http://127.0.0.1:8080/`) and manually verify balances before and after the heist.

| Account Type | Account Number | Password    | Raw Phone    | Initial Balance |
|--------------|---------------|-------------|--------------|----------------|
| Elliot (Hacker) | HACK001     | ElliotPass  | 2125551234   | $100.00        |

*(Matches `database.py`, which sets Elliot's balance to `100.00`. He's meant to be a modest, low-balance attacker account — a deliberate contrast against Deus Group's $100,000,000,000.00 each.)*

### Data Input

Darlene's intercepted phone list is provided in the `hacker_script` folder, mixed with "noise" (non-matching numbers) to simulate a realistic correlation challenge.

- **Input File:** `hacker_script/phones.txt`

---

## 3. Lab Missions

### Mission 1: Data Correlation & Verification

Match Darlene's raw phone numbers against the bank's hashed phone numbers to identify target accounts and prepare the required data file.

**Steps:**
1. Navigate to the hacker script directory:
   ```bash
   cd hacker_script
   ```
2. Run the verification script:
   ```bash
   python verify_phones.py
   ```
3. **Output:**  
   Generates `verified_accounts.txt` containing only the Account Number and corresponding Raw Phone Number (the key to the 2FA bypass).

---

### Mission 2: Write the Mass Transfer Script (Custom Exploit)

> **Note:** `hacker_script/transfer_funds.py` already contains a complete reference solution. Try writing your own version first — read `verified_accounts.txt`, iterate the Deus accounts, extract the last six digits of each raw phone number, connect via `sqlite3`, and `UPDATE` balances — then compare against the provided script.

**Your Script Must:**
- Read `verified_accounts.txt`
- Iterate through each Deus account
- Extract the last six digits of the Raw Phone Number (the 2FA code)
- Use `sqlite3` to connect to the database
- Execute `UPDATE` commands to drain funds from source accounts (`DGxxx`) and add them to the target account (`NC001`)

**Execution:**
```bash
python transfer_funds.py  # runs the provided reference solution
```

---

### ⚠️ Advanced Mission: SQL Injection (Vulnerability Test)

Test the bank's login system, which contains an intentional SQL Injection vulnerability in `app.py`.

**Note on the injection point:** `app.py` hashes the password (`hash_data(password)`) *before* concatenating it into the query — so a quote character typed into the Password field ends up inside a SHA-256 hex string, not the raw SQL. That neutralizes any injection attempt through Password. The `account_number` field is **not** hashed and **is** concatenated raw — that's the real injection point.

**Login Bypass Test (tested and confirmed working):**
- Go to the Bank Login page in your browser
- **Account Number:** `' OR '1'='1' -- `
- **Password:** anything (e.g. `x`)
- This logs you in as whichever row the database returns first (typically `HACK001`).

**Targeted Bypass — log in as a specific account (e.g. a Deus Group account):**
- **Account Number:** `' UNION SELECT 'DG001','Deus Member 1' -- `
- **Password:** anything
- This logs you in *as* `DG001` without ever knowing its real password. Visit `/status` afterward — it'll show DG001's real balance ($100,000,000,000.00), since your session now holds that account number.

**Analyze Attack Vector:**  
Observe the terminal output (where the vulnerable query is printed) to see how the injected code successfully overrides the password check.

---

## Summary

This setup ensures that you must actively apply the knowledge gained from the other files to succeed in the main mission.  
**Good luck!**