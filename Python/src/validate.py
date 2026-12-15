import pandas as pd


def validate_null_policy_id(df):
    null_df = df[df["policy_id"].isnull()].copy()
    null_df["rejected_reason"] = "Null policy_id"
    valid_df = df[df["policy_id"].notnull()].copy()
    return valid_df, null_df


def validate_duplicate_policy_id(df, rejected_df):
    df_sorted = df.sort_values(by="updated_at", ascending=False)
    dup_mask = df_sorted.duplicated(subset=["policy_id"], keep="first")

    new_dups = df_sorted[dup_mask].copy()
    new_dups["rejected_reason"] = "Duplicate policy_id"

    valid_df = df_sorted[~dup_mask].copy()
    combined_rejected = pd.concat([rejected_df, new_dups], ignore_index=True)
    return valid_df, combined_rejected


def validate_negative_premium(df, rejected_df):
    neg_df = df[df["premium_amount_eur"] <= 0].copy()
    neg_df["rejected_reason"] = "Invalid or negative premium_amount_eur"

    valid_df = df[df["premium_amount_eur"] > 0].copy()
    combined_rejected = pd.concat([rejected_df, neg_df], ignore_index=True)
    return valid_df, combined_rejected


def validate_negative_claim(df, rejected_df):
    neg_df = df[df["claim_amount_eur"] < 0].copy()
    neg_df["rejected_reason"] = "Negative claim_amount_eur"

    valid_df = df[df["claim_amount_eur"] >= 0].copy()
    combined_rejected = pd.concat([rejected_df, neg_df], ignore_index=True)
    return valid_df, combined_rejected


def validate_negative_settlement(df, rejected_df):
    neg_df = df[df["settlement_amount_eur"] < 0].copy()
    neg_df["rejected_reason"] = "Negative settlement_amount_eur"

    valid_df = df[df["settlement_amount_eur"] >= 0].copy()
    combined_rejected = pd.concat([rejected_df, neg_df], ignore_index=True)
    return valid_df, combined_rejected


def validate_data(df):
    rejected_records = pd.DataFrame()
    df, rejected_records = validate_null_policy_id(df)
    df, rejected_records = validate_duplicate_policy_id(df, rejected_records)
    df, rejected_records = validate_negative_premium(df, rejected_records)
    df, rejected_records = validate_negative_claim(df, rejected_records)
    df, rejected_records = validate_negative_settlement(df, rejected_records)
    return df, rejected_records

if __name__ == "__main__":
    df=pd.read_csv("D:/My projects/BI-Portfolio/Python/data/raw/insurance_policies_claims_2018_2025.csv")
    df, rejected_records = validate_data(df)
    print(f"Rejected records: {rejected_records.shape[0]}")
    print(f"Valid records count: {df.shape[0]}")