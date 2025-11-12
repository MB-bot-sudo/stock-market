# stock_tracker_streamlit.py
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# Initialize session state for transactions
if "transactions" not in st.session_state:
    st.session_state.transactions = pd.DataFrame(columns=["Symbol", "Quantity", "Price", "Average Price"])

# --- Header ---
st.title("📈 Stock Average Price Calculator")

# --- Input Section ---
st.subheader("Add New Transaction")
col1, col2, col3 = st.columns(3)
with col1:
    symbol = st.text_input("Stock Symbol").upper()
with col2:
    quantity = st.number_input("Quantity", min_value=1, step=1)
with col3:
    price = st.number_input("Price per Stock", min_value=0.01, step=0.01, format="%.2f")

if st.button("Add Transaction"):
    if symbol and quantity > 0 and price > 0:
        # Filter previous transactions of the symbol
        prev = st.session_state.transactions[st.session_state.transactions["Symbol"] == symbol]
        if not prev.empty:
            prev_qty = prev["Quantity"].sum()
            prev_total = (prev["Quantity"] * prev["Price"]).sum()
            new_avg = (prev_total + quantity*price) / (prev_qty + quantity)
        else:
            new_avg = price
        # Add transaction
        st.session_state.transactions = pd.concat([
            st.session_state.transactions,
            pd.DataFrame({
                "Symbol": [symbol],
                "Quantity": [quantity],
                "Price": [price],
                "Average Price": [new_avg]
            })
        ], ignore_index=True)
        st.success(f"Transaction added! New average price for {symbol}: {new_avg:.2f}")
    else:
        st.error("Please enter valid symbol, quantity, and price.")

# --- Show Transactions Table ---
st.subheader("📋 All Transactions")
st.dataframe(st.session_state.transactions)

# --- Select Symbol to show final average ---
st.subheader("🔍 Final Average Price by Symbol")
if not st.session_state.transactions.empty:
    unique_symbols = st.session_state.transactions["Symbol"].unique()
    selected_symbol = st.selectbox("Select Stock Symbol", unique_symbols)
    filtered = st.session_state.transactions[st.session_state.transactions["Symbol"] == selected_symbol]
    final_avg = filtered["Average Price"].iloc[-1]
    st.markdown(f"**Final Average Price for {selected_symbol}: <span style='color:red'>{final_avg:.2f}</span>**", unsafe_allow_html=True)

    # --- Plot average price trend ---
    st.subheader("📈 Average Price Trend")
    plt.figure(figsize=(8,4))
    plt.plot(filtered.index+1, filtered["Average Price"], marker='o')
    plt.xlabel("Transaction #")
    plt.ylabel("Average Price")
    plt.title(f"Average Price Trend for {selected_symbol}")
    plt.grid(True)
    st.pyplot(plt)
else:
    st.info("Add some transactions to see the table and average price.")

# --- Export Transactions ---
st.subheader("💾 Export Transactions")
if st.button("Export to Excel"):
    st.session_state.transactions.to_excel("stock_transactions.xlsx", index=False)
    st.success("Transactions exported to 'stock_transactions.xlsx' in current folder!")
