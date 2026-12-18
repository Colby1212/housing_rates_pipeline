CREATE TABLE policy_rate_daily (
    obs_date date PRIMARY KEY,
    rate numeric(4,2) NOT NULL CHECK (rate >= 0)
);

CREATE TABLE housing_index_monthly (
    ref_month date PRIMARY KEY,
    index_value numeric(7, 1) NOT NULL CHECK (index_value > 0),
    status text
);

CREATE TABLE household_debt_quarterly(
    quarter_start date PRIMARY KEY,
    debt_to_income numeric(7,2) NOT NULL CHECK (debt_to_income > 0)
);

CREATE TABLE quarterly_summary (
    quarter_start date PRIMARY KEY,
    avg_policy_rate numeric(5,3) NOT NULL,
    end_policy_rate numeric(4,2) NOT NULL,
    avg_housing_index numeric(7,2) NOT NULL,
    debt_to_income numeric (7,2) NOT NULL
);

