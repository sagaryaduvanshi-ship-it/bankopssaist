import streamlit as st

st.set_page_config(page_title="Bank of Sagar", page_icon="🏧", layout="centered")

# Initialize state once per session
if "pin" not in st.session_state:
    st.session_state.pin = "1234"
if "balance" not in st.session_state:
    st.session_state.balance = 1000
if "history" not in st.session_state:
    st.session_state.history = []
if "unlocked" not in st.session_state:
    st.session_state.unlocked = False


def verify_pin(entered_pin: str, label: str = "PIN") -> bool:
    if not entered_pin:
        st.error(f"Enter your 4-digit {label}.")
        return False
    if entered_pin == st.session_state.pin:
        return True
    st.error(f"Wrong {label}!")
    return False


st.title("Sagar ka Bank")
st.caption("Bank of Sagar — Streamlit ATM")

# PIN gate so actions aren't exposed before authentication
if not st.session_state.unlocked:
    with st.form("pin_form"):
        entered_pin = st.text_input("Enter your 4-digit PIN", type="password", max_chars=4)
        submitted = st.form_submit_button("Unlock ATM")
        if submitted:
            if verify_pin(entered_pin):
                st.session_state.unlocked = True
                st.rerun()
    st.stop()

# Top ATM screen
col_status, col_lock = st.columns([3, 1])
with col_status:
    st.metric(label="Balance", value=f"₹{st.session_state.balance}")
with col_lock:
    if st.button("Lock", use_container_width=True):
        st.session_state.unlocked = False
        st.rerun()

tab_bal, tab_dep, tab_wd, tab_pin, tab_stmt = st.tabs(
    ["Balance", "Deposit", "Withdraw", "Change PIN", "Mini Statement"]
)

with tab_bal:
    st.write(f"Current available balance: **₹{st.session_state.balance}**")

with tab_dep:
    with st.form("deposit_form", clear_on_submit=True):
        amt = st.number_input("Deposit amount (₹)", min_value=1, step=100, value=500)
        pin_check = st.text_input("Confirm PIN", type="password", max_chars=4)
        if st.form_submit_button("Deposit"):
            if verify_pin(pin_check):
                st.session_state.balance += int(amt)
                st.session_state.history.append(f"+ ₹{int(amt)}")
                st.success(f"Deposited ₹{int(amt)}.")
                st.rerun()

with tab_wd:
    with st.form("withdraw_form", clear_on_submit=True):
        amt = st.number_input("Withdraw amount (₹)", min_value=1, step=100, value=500)
        pin_check = st.text_input("Confirm PIN", type="password", max_chars=4)
        if st.form_submit_button("Withdraw"):
            if verify_pin(pin_check):
                if amt > st.session_state.balance:
                    st.warning("Not enough balance.")
                else:
                    st.session_state.balance -= int(amt)
                    st.session_state.history.append(f"- ₹{int(amt)}")
                    st.success(f"Withdrew ₹{int(amt)}.")
                    st.rerun()

with tab_pin:
    with st.form("pin_change_form", clear_on_submit=True):
        current_pin = st.text_input("Current PIN", type="password", max_chars=4)
        new_pin = st.text_input("New 4-digit PIN", type="password", max_chars=4)
        confirm_pin = st.text_input("Confirm new PIN", type="password", max_chars=4)
        if st.form_submit_button("Change PIN"):
            if verify_pin(current_pin, "current PIN"):
                if not (new_pin.isdigit() and len(new_pin) == 4):
                    st.warning("New PIN must be exactly 4 digits.")
                elif new_pin != confirm_pin:
                    st.warning("PINs do not match.")
                else:
                    st.session_state.pin = new_pin
                    st.success("PIN changed!")

with tab_stmt:
    if st.session_state.history:
        st.code("\n".join(reversed(st.session_state.history)), language="text")
    else:
        st.info("No transactions yet.")
