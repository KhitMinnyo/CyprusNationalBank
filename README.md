# Cyprus National Bank (Labs)

## 🤖 Mr. Robot Deus Group Heist Lab (S04E09: Rome Falls)

This lab simulates the final, critical step of the Deus Group takedown.  
Your mission, as Elliot Alderson, is to combine leaked raw phone numbers with internal bank logic to bypass the 2FA system and execute a mass transfer.

---

## 1. Narrative & Learning Objective

**Bank Flaw:**  
The bank uses a fatally flawed 2FA mechanism:  
> The transaction code is derived directly from the last six digits of the customer's raw phone number.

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
   pip3 install -r requirements.txt
   #if you use Kali, use virtual environment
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
| Elliot (Hacker) | HACK001     | ElliotPass  | 2125551234   | $100,000.00    |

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

> **CRITICAL:** There is no pre-written `transfer_funds.py` file.

**Your Script Must:**
- Read `verified_accounts.txt`
- Iterate through each Deus account
- Extract the last six digits of the Raw Phone Number (the 2FA code)
- Use `sqlite3` to connect to the database
- Execute `UPDATE` commands to drain funds from source accounts (`DGxxx`) and add them to the target account (`NC001`)

**Execution:**
```bash
python transfer_funds.py  # Use your custom script
```

---

### ⚠️ Advanced Mission: SQL Injection (Vulnerability Test)

Test the bank's login system, which contains an intentional SQL Injection vulnerability in `app.py`.

**Login Bypass Test:**
- Go to the Bank Login page in your browser
- Use the classic bypass payload:
  - **Account Number:** DG001 (or any valid number)
  - **Password:** `' OR 1=1 --`

**Analyze Attack Vector:**  
Observe the terminal output (where the vulnerable query is printed) to see how the injected code successfully overrides the password check.

---

## Summary

This setup ensures that you must actively apply the knowledge gained from the other files to succeed in the main mission.  
**Good luck!**
