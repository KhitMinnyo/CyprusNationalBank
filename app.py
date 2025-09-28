from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
# Note: hash_data is still imported, but is intentionally misused in the vulnerable login function
from database import hash_data, DATABASE_NAME, init_db, SECRET_SALT

app = Flask(__name__)
app.secret_key = SECRET_SALT

# Ensure DB is initialized before running the app
# init_db() 

@app.route('/')
def index():
    if 'account_number' in session:
        return redirect(url_for('account_status'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        account_number = request.form['account_number']
        password = request.form['password']
        
        conn = sqlite3.connect(DATABASE_NAME)
        c = conn.cursor()
        
        # ----------------------------------------------------------------------
        # !!! WARNING: HIGHLY VULNERABLE TO SQL INJECTION (SQLi) !!!
        # The user inputs are concatenated directly into the SQL query string.
        # This is the "Elliot" vulnerability spot.
        # ----------------------------------------------------------------------
        
        # Note: We still hash the password input, but the quotes around it allow injection.
        hashed_password_input = hash_data(password)
        
        query = "SELECT account_number, customer_name FROM accounts WHERE account_number='" + account_number + \
                "' AND password_hash='" + hashed_password_input + "'"
        
        print(f"Executing VULNERABLE Query: {query}") # Debugging the attack payload
        
        # Execute the vulnerable query
        c.execute(query) 
        
        # ----------------------------------------------------------------------
        # END VULNERABLE CODE
        # ----------------------------------------------------------------------
        
        account = c.fetchone()
        
        conn.close()

        if account:
            session['account_number'] = account[0]
            session['customer_name'] = account[1]
            flash('Login Successful!', 'success')
            return redirect(url_for('account_status'))
        else:
            flash('Invalid Account Number or Password.', 'error')
            
    return render_template('bank_login.html')

@app.route('/status')
def account_status():
    if 'account_number' not in session:
        flash('Please login to view your account.', 'warning')
        return redirect(url_for('login'))
    
    account_number = session['account_number']
    
    conn = sqlite3.connect(DATABASE_NAME)
    c = conn.cursor()
    # SECURE Query used here as it only retrieves based on session data
    c.execute("SELECT customer_name, balance FROM accounts WHERE account_number=?", (account_number,)) 
    account_info = c.fetchone()
    conn.close()
    
    if account_info:
        name, balance = account_info
        return render_template('bank_status.html', name=name, account_number=account_number, balance=f"{balance:,.2f}")
    else:
        flash('Account not found.', 'error')
        return redirect(url_for('login'))

# The transfer function is intentionally left secure as the main hack relies on the script, 
# not the web transfer form itself.
@app.route('/transfer', methods=['GET', 'POST'])
def transfer():
    if 'account_number' not in session:
        flash('Please login to transfer funds.', 'warning')
        return redirect(url_for('login'))
        
    if request.method == 'POST':
        source_account = session['account_number']
        target_account = request.form['target_account']
        amount = request.form['amount']
        sms_code = request.form['sms_code']
        
        try:
            amount = float(amount)
        except ValueError:
            flash('Invalid amount.', 'error')
            return redirect(url_for('transfer'))

        conn = sqlite3.connect(DATABASE_NAME)
        c = conn.cursor()

        # 1. Check Source Account Balance (Secure Query)
        c.execute("SELECT balance FROM accounts WHERE account_number=?", (source_account,))
        source_info = c.fetchone()
        
        if not source_info:
            flash('Source account not found.', 'error')
            conn.close()
            return redirect(url_for('account_status'))
        
        # 2FA check logic simplified for the web form
        if len(sms_code) != 6 or not sms_code.isdigit():
             flash('Invalid SMS Code. Must be last 6 digits of your phone.', 'error')
             conn.close()
             return redirect(url_for('transfer'))
        
        # 2. Check Balance
        source_balance = source_info[0]
        if source_balance < amount:
            flash('Insufficient funds.', 'error')
            conn.close()
            return redirect(url_for('transfer'))

        # 3. Check Target Account (Secure Query)
        c.execute("SELECT balance FROM accounts WHERE account_number=?", (target_account,))
        target_info = c.fetchone()
        if not target_info:
            flash('Target account not found.', 'error')
            conn.close()
            return redirect(url_for('transfer'))
            
        target_balance = target_info[0]

        # 4. Perform Transactions (Secure Queries)
        new_source_balance = source_balance - amount
        new_target_balance = target_balance + amount
        
        c.execute("UPDATE accounts SET balance=? WHERE account_number=?", (new_source_balance, source_account))
        c.execute("UPDATE accounts SET balance=? WHERE account_number=?", (new_target_balance, target_account))
        
        conn.commit()
        conn.close()

        flash(f'Transfer of ${amount:,.2f} to {target_account} successful!', 'success')
        return redirect(url_for('account_status'))

    return render_template('bank_transfer.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True, port=8080)
