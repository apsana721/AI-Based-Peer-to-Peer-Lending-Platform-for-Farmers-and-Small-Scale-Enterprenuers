import os
import pandas as pd
import joblib

# Load pre-trained model
pkl_filename = "C:/Peer-to-Peer/models/loan_model.pkl"
if not os.path.exists(pkl_filename):
    raise FileNotFoundError(f"Error: The model file '{pkl_filename}' was not found. Please train the model first.")

model = joblib.load(pkl_filename)
print("\n✅ Model loaded successfully.")

# Load dataset
file_path = "C:/Peer-to-Peer/Master_Loan_Summary.csv"
df = pd.read_csv(file_path, delimiter=",")

# Standardize text values (Remove extra spaces and convert to uppercase)
df["loan_status_description"] = df["loan_status_description"].astype(str).str.strip().str.title()
df["grade"] = df["grade"].astype(str).str.strip().str.upper()

# USD to INR conversion rate
USD_TO_INR = 83  # Update this rate if needed

# Function to determine loan eligibility & amount
def categorize_loan(loan_status, grade, income, dti, credit_score, emp_length):
    loan_status = loan_status.strip().title()  # Ensure consistent formatting
    grade = grade.strip().upper()

    # **Loan Status & Grade Eligibility**
    if loan_status in ["Fully Paid", "Current"] and grade in ["A", "B", "C"]:
        basic_eligibility = "Eligible"
    elif loan_status in ["Charged Off", "Default", "Late (31-120 days)", "Late (16-30 days)"]:
        return "❌ Rejected - Payment Issues", 0.0
    elif grade in ["E", "F", "G"]:
        return "❌ Rejected - Low Credit Grade", 0.0
    elif loan_status == "In Grace Period" and grade in ["A", "B", "C", "D"]:
        return "⚠️ Mismatched", 0.0
    else:
        return "❌ Not Eligible", 0.0

    # **Financial Checks for Eligibility**
    if income < 25000:
        return "❌ Rejected - Low Income", 0.0
    if dti > 40:
        return "❌ Rejected - High Debt-to-Income Ratio", 0.0
    if credit_score < 600:
        return "❌ Rejected - Low Credit Score", 0.0
    if emp_length < 1:
        return "❌ Rejected - Insufficient Employment History", 0.0

    # **Calculate Loan Amount in INR**
    max_credit_score = 850  # Normalized max credit score
    base_factor = 0.45  # Borrowers can take up to 45% of their annual income
    dti_factor = max(0, (40 - dti) / 40)  # Reduce amount if DTI is high

    # Loan amount formula in INR
    loan_amount_inr = (income * base_factor) * (credit_score / max_credit_score) * dti_factor * USD_TO_INR

    return "✅ Eligible", round(loan_amount_inr, 2)

# User input section
print("\n🔹 Check eligibility for a new applicant 🔹")
loan_status = input("Enter Loan Status (e.g., Fully Paid, Default, Current, Late (31-120 days)): ").strip().title()
loan_grade = input("Enter Loan Grade (A, B, C, D, E, F, G): ").strip().upper()
annual_income = float(input("Enter Annual Income (INR): "))  # Now input is in INR
dti_ratio = float(input("Enter Debt-to-Income Ratio (%): "))
credit_score = int(input("Enter Credit Score (300-850): "))
employment_length = int(input("Enter Employment Length (years): "))

# Get eligibility result & loan amount
user_eligibility, loan_amount_inr = categorize_loan(
    loan_status, loan_grade, annual_income, dti_ratio, credit_score, employment_length
)

# Display result
print(f"\n✅ Loan Application Status: **{user_eligibility}**")
if loan_amount_inr > 0:
    print(f"💰 Recommended Loan Amount: **₹{loan_amount_inr:,.2f} INR**")
else:
    print("❌ No loan amount offered due to eligibility criteria.")


# Add this new function
def calculate_emi(principal, annual_interest_rate, tenure_months):
    """
    Calculates EMI (monthly installment) using standard formula
    :param principal: Loan amount
    :param annual_interest_rate: Annual interest rate in percentage
    :param tenure_months: Loan tenure in months
    :return: emi_amount, total_interest, total_payment
    """
    monthly_interest_rate = (annual_interest_rate / 100) / 12
    if monthly_interest_rate == 0:
        emi = principal / tenure_months
    else:
        emi = (principal * monthly_interest_rate * (1 + monthly_interest_rate) ** tenure_months) / ((1 + monthly_interest_rate) ** tenure_months - 1)
    total_payment = emi * tenure_months
    total_interest = total_payment - principal
    return round(emi, 2), round(total_interest, 2), round(total_payment, 2)

# After user inputs existing data, ask for months:
loan_months = int(input("Enter Loan Tenure (Months): "))

# Get eligibility
user_eligibility, loan_amount_inr = categorize_loan(
    loan_status, loan_grade, annual_income, dti_ratio, credit_score, employment_length
)

# Display eligibility result
print(f"\n✅ Loan Application Status: **{user_eligibility}**")
if loan_amount_inr > 0:
    print(f"💰 Recommended Loan Amount: ₹{loan_amount_inr:,.2f} INR")
    
    # Now calculate interest, emi, total repayment
    INTEREST_RATE = 12.0  # Example: 12% annual interest
    emi, total_interest, total_payment = calculate_emi(loan_amount_inr, INTEREST_RATE, loan_months)
    
    print(f"\n📈 Loan Details:")
    print(f"➡️ EMI (Monthly Installment): ₹{emi:,.2f} INR")
    print(f"➡️ Total Interest Payable: ₹{total_interest:,.2f} INR")
    print(f"➡️ Total Repayment Amount: ₹{total_payment:,.2f} INR")
else:
    print("❌ No loan amount offered due to eligibility criteria.")
