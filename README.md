# workora-data-analytics-task-1
This repository contains the cleaned customer dataset, reproducible Python cleaning script, and Excel cleaning report for **Zephyrlink Fibre** (a fictional Indian home broadband provider). The raw export contained 4,038 customer records across 18 columns with duplicates, inconsistent formatting, mixed date styles, currency text in numeric fields, and missing values.


## Repository Contents

| File | Description |
| :--- | :--- |
| `zephyrlink_customers_clean.csv` | Final cleaned and validated dataset (4,000 unique customer records, 18 columns) |
| `clean_zephyrlink.py` | Reproducible Python script that transforms the raw CSV into the cleaned dataset |
| `zephyrlink_cleaning_report.xlsx` | Excel workbook containing the **Cleaning Log** and **Cleaned Data** sheets |
| `zephyrlink_customers_raw.csv` | Original raw export *(kept untouched for reproducibility)* |


## Cleaning Summary

* **Rows before cleaning:** `4,038`
* **Exact duplicate rows removed:** `30`
* **Conflicting `CustomerID` pairs resolved:** `8` pairs (16 rows → 8 records, retaining the row with the higher `SupportTickets90d` count)
* **Rows after cleaning:** `4,000` (100% unique `CustomerID` values)

### Transformations & Decisions

| Column | Issue Found | Cleaning Action | Reasoning |
| :--- | :--- | :--- | :--- |
| **All columns** | Mixed naming conventions & trailing space on `City ` | Renamed all 18 columns to PascalCase per the data dictionary | Ensures consistent programmatic access |
| **All rows / `CustomerID`** | 30 exact duplicates & 8 conflicting `CustomerID` pairs | Dropped exact copies; kept the record with higher `SupportTickets90d` for conflicts | Enforces one row per customer account |
| **`City`** | Trailing spaces, lowercase entries, and former city names (`Bangalore`, `Calcutta`, `Cochin`, `Gurgaon`, `Mangalore`, `Mysore`, `Trivandrum`, `Vizag`) | Trimmed whitespace, title-cased, and mapped to official names (`Bengaluru`, `Kolkata`, `Kochi`, `Gurugram`, `Mangaluru`, `Mysuru`, `Thiruvananthapuram`, `Visakhapatnam`) | Prevents duplicate geographic categories |
| **`State`** | 2-letter abbreviations (`DL`, `GJ`, `HR`, `KA`, `KL`, `MH`, `TN`, `TS`, `UP`, `WB`) | Mapped abbreviations to full official state names | Standardizes state names for grouping and mapping |
| **`Gender`** | Abbreviations (`M`, `F`) and 60 blank entries | Mapped `M` → `Male`, `F` → `Female`; retained blanks as null | Avoids inventing demographic data |
| **`AgeBand`** | 15 missing entries | Retained blanks as null | Cannot reliably infer age group without guessing |
| **`ContractType`** | Mixed casing & shorthand (`month to month`, `Monthly`, `1 Year`, `one year`, `2 yr`, `Two Year`) | Standardized to `Month-to-month`, `One year`, and `Two year` | Enforces one spelling per category |
| **`PaymentMethod`** | Mixed casing & naming (`UPI autopay`, `credit card`, `Netbanking`, `cash`) | Standardized to `UPI AutoPay`, `Credit card`, `Net banking`, and `Cash at store` | Enforces one spelling per category |
| **`StreamingAddOn` & `Churned`** | Shorthand (`Y`/`N`) and numeric (`1`/`0`) values | Standardized to `Yes` and `No` | Keeps boolean columns consistent |
| **`SignupDate` & `ChurnDate`** | Mixed formats (`DD/MM/YYYY`, `Mon DD YYYY`, etc.) | Standardized to ISO `YYYY-MM-DD`; kept `ChurnDate` blank when `Churned = No` | Enables reliable date sorting and time-series analysis |
| **`MonthlyChargeINR` & `TotalChargesINR`** | Currency prefixes/symbols (`Rs.`, `INR`, `₹`), commas, and text placeholders | Stripped symbols/text and cast to numeric float; imputed missing `MonthlyChargeINR` via `TotalChargesINR / TenureMonths` where available (21 rows) | Enables accurate numerical aggregation |


## Handling Missing Values

Remaining null values in `zephyrlink_customers_clean.csv` are intentional and documented:

* **`Gender` (60 nulls):** Kept blank to avoid guessing undisclosed customer information.
* **`AgeBand` (15 nulls):** Kept blank because age group cannot be reliably derived from other fields.
* **`MonthlyChargeINR` (4 nulls):** Could not be derived because `TenureMonths` is 0 or `TotalChargesINR` is missing.
* **`TotalChargesINR` (291 nulls):** Blank for newly signed-up accounts (`TenureMonths = 0`) that have not been billed yet.
* **`SupportTickets90d` (40 nulls):** Kept blank rather than assuming zero support tickets.
* **`ChurnDate` (3,137 nulls):** Expected blank value for active customers (`Churned = No`).


## How to Run

### Prerequisites
* Python 3.8+
* `pandas` and `numpy`

```bash
pip install pandas numpy
```

### Execute the Cleaning Script
Place `zephyrlink_customers_raw.csv` in the same directory as `clean_zephyrlink.py` and run:

```bash
python clean_zephyrlink.py
```

This generates `zephyrlink_customers_clean.csv` with 4,000 rows and 18 standardized columns.
