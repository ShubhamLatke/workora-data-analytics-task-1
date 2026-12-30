import pandas as pd
import numpy as np

# Load raw dataset as text to prevent silent type coercion
df = pd.read_csv("zephyrlink_customers_raw.csv", dtype=str, keep_default_na=False)

# 1. Standardize column headers
col_map = {
    'Customer ID': 'CustomerID', 'signup_date': 'SignupDate', 'City ': 'City',
    'STATE': 'State', 'gender': 'Gender', 'Age Band': 'AgeBand', 'plan': 'Plan',
    'Contract Type': 'ContractType', 'payment_method': 'PaymentMethod',
    'Paperless Billing': 'PaperlessBilling', 'Monthly Charges': 'MonthlyChargeINR',
    'TotalCharges': 'TotalChargesINR', 'tenure (months)': 'TenureMonths',
    'Support Tickets (90d)': 'SupportTickets90d', 'Avg Monthly Data GB': 'AvgMonthlyDataGB',
    'Streaming Add-on': 'StreamingAddOn', 'Churn': 'Churned', 'Churn Date': 'ChurnDate'
}
df = df.rename(columns=col_map)

# 2. Remove exact duplicates and resolve conflicting CustomerIDs
df = df.drop_duplicates(keep='first').reset_index(drop=True)
df['_tickets_num'] = pd.to_numeric(df['SupportTickets90d'], errors='coerce').fillna(-1)
df = (df.sort_values(['CustomerID', '_tickets_num'], ascending=[True, False])
        .drop_duplicates(subset=['CustomerID'], keep='first')
        .drop(columns=['_tickets_num'])
        .reset_index(drop=True))

# 3. Standardize categorical strings
city_map = {
    'Bangalore': 'Bengaluru', 'Calcutta': 'Kolkata', 'Cochin': 'Kochi',
    'Gurgaon': 'Gurugram', 'Mangalore': 'Mangaluru', 'Mysore': 'Mysuru',
    'Trivandrum': 'Thiruvananthapuram', 'Vizag': 'Visakhapatnam'
}
df['City'] = df['City'].str.strip().str.title().replace(city_map)

state_map = {
    'DL': 'Delhi', 'GJ': 'Gujarat', 'HR': 'Haryana', 'KA': 'Karnataka',
    'KL': 'Kerala', 'MH': 'Maharashtra', 'TN': 'Tamil Nadu',
    'TS': 'Telangana', 'UP': 'Uttar Pradesh', 'WB': 'West Bengal'
}
df['State'] = df['State'].str.strip().replace(state_map)
df['Gender'] = df['Gender'].str.strip().replace({'M': 'Male', 'F': 'Female', '': np.nan})
df['AgeBand'] = df['AgeBand'].str.strip().replace({'': np.nan})
df['ContractType'] = df['ContractType'].str.strip().replace({
    'month to month': 'Month-to-month', 'Monthly': 'Month-to-month',
    '1 Year': 'One year', 'one year': 'One year', '2 yr': 'Two year', 'Two Year': 'Two year'
})
df['PaymentMethod'] = df['PaymentMethod'].str.strip().replace({
    'UPI autopay': 'UPI AutoPay', 'credit card': 'Credit card',
    'Netbanking': 'Net banking', 'cash': 'Cash at store'
})
df['StreamingAddOn'] = df['StreamingAddOn'].str.strip().replace({'Y': 'Yes', 'N': 'No'})
df['Churned'] = df['Churned'].str.strip().replace({'1': 'Yes', '0': 'No'})

# 4. Standardize dates to YYYY-MM-DD
for dcol in ['SignupDate', 'ChurnDate']:
    parsed = pd.to_datetime(df[dcol].str.strip().replace({'': np.nan}), errors='coerce', dayfirst=True)
    df[dcol] = parsed.dt.strftime('%Y-%m-%d')

# 5. Clean numeric columns
def clean_money(s):
    return pd.to_numeric(s.astype(str).str.strip().str.replace(r'(?i)(rs\.?|inr|₹|,|\s)', '', regex=True), errors='coerce')

df['MonthlyChargeINR'] = clean_money(df['MonthlyChargeINR'])
df['TotalChargesINR'] = clean_money(df['TotalChargesINR'])
df['TenureMonths'] = pd.to_numeric(df['TenureMonths'], errors='coerce')
df['SupportTickets90d'] = pd.to_numeric(df['SupportTickets90d'], errors='coerce')
df['AvgMonthlyDataGB'] = pd.to_numeric(df['AvgMonthlyDataGB'], errors='coerce')

# Impute missing MonthlyChargeINR where derivable
mask = df['MonthlyChargeINR'].isna() & df['TotalChargesINR'].notna() & (df['TenureMonths'] > 0)
df.loc[mask, 'MonthlyChargeINR'] = (df.loc[mask, 'TotalChargesINR'] / df.loc[mask, 'TenureMonths']).round(2)

# Save cleaned dataset
df.to_csv("zephyrlink_customers_clean.csv", index=False)
print(f"Saved zephyrlink_customers_clean.csv with {len(df)} rows and {len(df.columns)} columns.")
