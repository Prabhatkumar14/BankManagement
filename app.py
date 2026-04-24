import streamlit as st
import pandas as pd
import time
from hello import Bank

# Must be the first Streamlit command
st.set_page_config(page_title="Premium Bank", page_icon="🏦", layout="centered")

# Custom CSS for better aesthetics
st.markdown("""
    <style>
    .big-font {
        font-size: 24px !important;
        font-weight: 600;
        color: #4A90E2;
    }
    .balance-box {
        padding: 20px;
        border-radius: 10px;
        background-color: #1E1E1E;
        text-align: center;
        border: 2px solid #4A90E2;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin-bottom: 25px;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize Session State Variables
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'user_acc' not in st.session_state:
    st.session_state.user_acc = None
if 'user_pin' not in st.session_state:
    st.session_state.user_pin = None

def login():
    st.title("🏦 Welcome to Premium Bank")
    st.write("Please sign in or create an account to continue.")
    
    tab1, tab2 = st.tabs(["🔒 Sign In", "📝 Open Account"])
    
    with tab1:
        st.subheader("Sign In")
        acc_no = st.text_input("Account Number", key="login_acc")
        pin = st.text_input("PIN Password", type="password", key="login_pin")
        
        if st.button("Access Account", use_container_width=True):
            if acc_no and pin:
                if pin.isdigit():
                    user = Bank.find_user(acc_no.strip(), int(pin))
                    if user:
                        st.session_state.logged_in = True
                        st.session_state.user_acc = acc_no.strip()
                        st.session_state.user_pin = int(pin)
                        st.rerun()
                    else:
                        st.error("Invalid Account Number or PIN.")
                else:
                    st.error("PIN must be a number.")
            else:
                st.warning("Please enter your account number and PIN.")
                
    with tab2:
        st.subheader("Join Premium Bank")
        with st.form("open_account_form"):
            col1, col2 = st.columns(2)
            name = col1.text_input("Full Name")
            age = col2.number_input("Age (Must be 18+)", min_value=1, step=1)
            email = st.text_input("Email Address")
            new_pin = st.text_input("Choose 4-digit PIN", type="password")
            
            submitted = st.form_submit_button("Create My Account", use_container_width=True)
            if submitted:
                if name and email and new_pin:
                    if new_pin.isdigit() and len(new_pin) == 4:
                        user, msg = Bank.create_account(name, int(age), email, int(new_pin))
                        if user:
                            st.balloons()
                            st.success(f"🎊 {msg}")
                            st.info(f"**Your Account Number:** `{user['accountNo.']}`\nPlease save this number to login.")
                        else:
                            st.error(msg)
                    else:
                        st.warning("PIN must be exactly 4 digits.")
                else:
                    st.warning("Please fill all fields.")


def dashboard():
    # Fetch updated data
    user = Bank.find_user(st.session_state.user_acc, st.session_state.user_pin)
    if not user:
        st.session_state.clear()
        st.warning("Session expired or account not found.")
        st.rerun()

    # Sidebar Logout
    with st.sidebar:
        st.title("Premium Bank 🏦")
        st.markdown("---")
        st.write(f"Logged in as: **{user['name']}**")
        st.write(f"Account: `{user['accountNo.']}`")
        st.write(f"Email: {user['email']}")
        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.clear()
            st.rerun()

    # Main Dashboard
    st.markdown(f"<h2>Hello, {user['name']} 👋</h2>", unsafe_allow_html=True)
    
    # Beautiful Balance Metric
    st.markdown(f"""
        <div class="balance-box">
            <p style='color:#888; margin:0;'>Available Balance</p>
            <h1 style='color:#4CE0D2; font-size:48px; margin:0;'>₹ {user['balance']:,.2f}</h1>
        </div>
    """, unsafe_allow_html=True)

    # Tabs for Operations
    t1, t2, t3, t4, t5 = st.tabs(["💰 Deposit", "🏧 Withdraw", "💸 Transfer", "📋 Transactions", "⚙️ Settings"])
    
    with t1:
        st.subheader("Deposit Funds")
        with st.form("deposit_form", clear_on_submit=True):
            amount = st.number_input("Enter Amount to Deposit (₹)", min_value=1, step=100)
            pin_confirm = st.text_input("Enter PIN to confirm", type="password")
            
            submitted = st.form_submit_button("Deposit Now", type="primary")
            
        if submitted:
            if not pin_confirm or not pin_confirm.isdigit() or int(pin_confirm) != user['pin']:
                st.error("Incorrect PIN. Transaction cancelled.")
            else:
                success, msg = Bank.deposit(user['accountNo.'], user['pin'], amount)
                if success:
                    st.balloons()
                    st.success(f"✅ {amount} effectively deposited!")
                    time.sleep(1.5)
                    st.rerun()
                else:
                    st.error(msg)

    with t2:
        st.subheader("Withdraw Funds")
        with st.form("withdraw_form", clear_on_submit=True):
            amount = st.number_input("Enter Amount to Withdraw (₹)", min_value=1, step=100)
            pin_confirm = st.text_input("Enter PIN to confirm", type="password")
            
            submitted = st.form_submit_button("Withdraw Now", type="primary")
            
        if submitted:
            if not pin_confirm or not pin_confirm.isdigit() or int(pin_confirm) != user['pin']:
                st.error("Incorrect PIN. Transaction cancelled.")
            else:
                success, msg = Bank.withdraw(user['accountNo.'], user['pin'], amount)
                if success:
                    st.success(f"✅ Pick up your cash: ₹{amount}")
                    time.sleep(1.5)
                    st.rerun()
                else:
                    st.error(msg)

    with t3:
        st.subheader("Transfer Money")
        st.write("Send money instantly to other Premium Bank accounts.")
        with st.form("transfer_form", clear_on_submit=True):
            receiver_acc = st.text_input("Recipient's Account Number")
            amount = st.number_input("Transfer Amount (₹)", min_value=1, step=100)
            pin_confirm = st.text_input("Enter PIN to confirm", type="password")
            
            submitted = st.form_submit_button("Send Money 🚀", type="primary")
            
        if submitted:
            if not pin_confirm or not pin_confirm.isdigit() or int(pin_confirm) != user['pin']:
                st.error("Incorrect PIN. Transaction cancelled.")
            elif receiver_acc.strip() == user['accountNo.']:
                st.error("You cannot transfer money to your own account.")
            elif receiver_acc:
                success, msg = Bank.transfer(user['accountNo.'], user['pin'], receiver_acc.strip(), amount)
                if success:
                    st.toast("Money Sent successfully! 🚀", icon="✅")
                    st.success(msg)
                    time.sleep(1.5)
                    st.rerun()
                else:
                    st.error(msg)
            else:
                st.warning("Please enter recipient's account number")

    with t4:
        st.subheader("Recent Transactions")
        txs = user.get('transactions', [])
        if len(txs) == 0:
            st.info("No recent transactions found.")
        else:
            df = pd.DataFrame(txs)
            # Reorder columns for better presentation
            df = df[['date', 'type', 'amount', 'balance', 'details']]
            df = df.sort_values(by='date', ascending=False)
            
            # Highlight different types of transactions
            def style_amount(val, tx_type):
                if 'Deposit' in tx_type or 'In' in tx_type:
                    return f'+₹{val}'
                return f'-₹{val}'

            df['amount_display'] = df.apply(lambda row: style_amount(row['amount'], row['type']), axis=1)
            
            st.dataframe(
                df[['date', 'type', 'details', 'amount_display', 'balance']], 
                use_container_width=True,
                hide_index=True
            )

    with t5:
        st.subheader("Account Settings")
        with st.expander("Update Personal Info"):
            new_name = st.text_input("New Name", value=user['name'])
            new_email = st.text_input("New Email", value=user['email'])
            new_pin = st.text_input("New PIN (4 digits)", type="password")
            
            if st.button("Save Changes"):
                p_update = new_pin if new_pin else str(user['pin'])
                success, msg = Bank.update_user(user['accountNo.'], user['pin'], new_name, new_email, p_update)
                if success:
                    st.success("Details Updated!")
                    if new_pin:  # Update session state if PIN changed
                        st.session_state.user_pin = int(new_pin)
                    time.sleep(1.5)
                    st.rerun()
                else:
                    st.error(msg)
                    
        with st.expander("Danger Zone ⚠️"):
            st.warning("Once you delete your account, there is no going back. Please be certain.")
            confirm_pin = st.text_input("Confirm PIN to Delete Account", type="password", key="del_pin")
            if st.button("Delete My Account", type="secondary"):
                if confirm_pin and confirm_pin.isdigit() and int(confirm_pin) == user['pin']:
                    success, msg = Bank.delete_user(user['accountNo.'], user['pin'])
                    if success:
                        st.session_state.clear()
                        st.rerun()
                else:
                    st.error("Incorrect PIN.")


if __name__ == '__main__':
    if st.session_state.logged_in:
        dashboard()
    else:
        login()