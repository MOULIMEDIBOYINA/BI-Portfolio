import pandas as pd

def transform_data(df: pd.DataFrame) -> pd.DataFrame:

    df['policy_status']= df['policy_status'].str.strip().str.upper()
    df['coverage_type']= df['coverage_type'].str.strip().str.upper()
    df['payment_frequency']= df['payment_frequency'].str.strip().str.upper()
    df['claim_status']= df['claim_status'].str.strip().str.upper()
    df['underwriting_decision']= df['underwriting_decision'].str.strip().str.upper()
    df['gender'] = df['gender'].str.strip().str.upper()
    df['payment_frequency'] = df['payment_frequency'].str.strip().str.upper()
    df['claim_status'] = df['claim_status'].str.strip().str.upper()
    df['churn_risk'] = df['churn_risk'].str.strip().str.upper()
    gender_mapping = {
    'F': 'Female',
    'FEMALE': 'Female',
    'M': 'Male',
    'MALE': 'Male',
    'OTHER': 'Other',
    'DIVERS': 'Divers'}

    df['gender'] = df['gender'].map(gender_mapping)
    df['gender']=df['gender'].fillna('NA')

    date_columns=['date_of_birth',
              'policy_start_date',
              'policy_end_date',
              'renewal_date',
              'claim_date',
              'incident_date',
              'adjustment_date',
              'settlement_date',
              'created_at',
              'updated_at']

    for col in date_columns:
        df[col] = pd.to_datetime(df[col], format='mixed', errors='coerce')

    payment_frequency_mapping = {
    'single_payment': 'Single Payment',
    'quarterly': 'Quarterly',
    'semi_annual': 'Semi Annual',
    'annual': 'Annual',
    'Monthly': 'Monthly',
    'Annual': 'Annual',
    'Quarterly': 'Quarterly',
    'monthly': 'Monthly',
    'Single Payment': 'Single Payment',
    'Semi-Annual': 'Semi Annual'
    }

    df['payment_frequency'] = df['payment_frequency'].map(payment_frequency_mapping)

    claim_status_mapping = {
    'UNDER_REVIEW': 'UNDERREVIEW',
    'IN_PROGRESS': 'INPROGRESS',
    'IN PROGRESS': 'INPROGRESS',
    'UNDER REVIEW': 'UNDERREVIEW'}

    df['claim_status'] = df['claim_status'].replace(claim_status_mapping)
    
    return df