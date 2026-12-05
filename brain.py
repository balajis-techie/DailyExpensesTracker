import datetime
import os
from pathlib import Path
from typing import Literal
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI

load_dotenv(Path(__file__).resolve().with_name(".env"))

# 2. Define the Pydantic Blueprint (Data Schema)
class Expense(BaseModel):
    item: str = Field(
        description="Short name or description of what was purchased (e.g., 'Lunch at Saravana Bhavan', 'Uber ride')"
    )
    amount: float = Field(
        description="The numeric cost of the expense without currency symbols (e.g., 250.0)"
    )
    category: Literal[
        "Food & Dining",
        "Transport",
        "Groceries",
        "Utilities & Bills",
        "Shopping",
        "Entertainment",
        "Health",
        "Other"
    ] = Field(
        description="The single best-matching category for this expense"
    )
    expense_date: str = Field(
        description="Date of the expense in YYYY-MM-DD format"
    )

api_key = os.getenv("OPENAI_API_KEY", "").strip()
if not api_key:
    raise RuntimeError(
        "OPENAI_API_KEY is missing. Copy .env.example to .env and add your OpenAI API key."
    )

# Initialize OpenAI and bind the Pydantic schema
llm = ChatOpenAI(model="gpt-5-mini", temperature=0, api_key=api_key)
structured_llm = llm.with_structured_output(Expense)

# 4. Create the Extraction Function
def extract_expense(user_text: str) -> Expense:
    today = datetime.date.today().isoformat()
    
    prompt = f"""
    You are an accurate personal finance assistant.
    Extract the expense details from the user's message.
    Today's date is {today}. If the user mentions 'today', 'yesterday', or no date at all, calculate the exact YYYY-MM-DD date based on today's date.
    
    User message: {user_text}
    """
    
    return structured_llm.invoke(prompt)

# 5. Quick Test Block
if __name__ == "__main__":
    sample_input = "Paid 320 for filter coffee and masala dosa yesterday"
    extracted = extract_expense(sample_input)
    
    print("Raw Pydantic Object:", extracted)
    print(f"Item: {extracted.item} | Amount: {extracted.amount} | Category: {extracted.category} | Date: {extracted.expense_date}")