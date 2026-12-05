import streamlit as st
from brain import extract_expense
from database import init_db, save_expense, get_all_expenses

# 1. Page Setup & Database Initialization
st.set_page_config(page_title="GenAI Expense Tracker", page_icon="💸", layout="centered")
init_db()

st.title("💸 GenAI Daily Expense Tracker")
st.caption("Type your expense naturally—AI extracts the item, amount, category, and date automatically.")

# 2. Natural Language Input Form
with st.form("expense_form", clear_on_submit=True):
    user_input = st.text_input(
        "What did you spend on?",
        placeholder="e.g., Paid 450 for auto to railway station today"
    )
    submitted = st.form_submit_button("Add Expense", type="primary")

if submitted and user_input.strip():
    with st.spinner("Extracting expense details with AI..."):
        try:
            expense = extract_expense(user_input)
            save_expense(expense)
            st.success(
                f"Added: **{expense.item}** — ₹{expense.amount:,.2f} "
                f"({expense.category} on {expense.expense_date})"
            )
        except Exception as e:
            st.error(f"Could not process expense: {e}")

st.divider()

# 3. Live Dashboard & History
df = get_all_expenses()

if df.empty:
    st.info("No expenses recorded yet. Enter your first expense above!")
else:
    # Summary Metrics
    col1, col2 = st.columns(2)
    col1.metric("Total Spent", f"₹{df['amount'].sum():,.2f}")
    col2.metric("Total Transactions", len(df))

    # Category Breakdown Chart
    st.subheader("Spending by Category")
    category_totals = df.groupby("category")["amount"].sum()
    st.bar_chart(category_totals)

    # Expense History Table
    st.subheader("Recent Expenses")
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "id": None,  # Hide internal SQLite ID column
            "expense_date": "Date",
            "category": "Category",
            "item": "Item",
            "amount": st.column_config.NumberColumn("Amount (₹)", format="₹%.2f"),
        },
    )