import pandas as pd

def load_data(transaction_path, identity_path=None):
    df = pd.read_csv(transaction_path)
    required = {"TransactionID", "TransactionDT", "isFraud"}
    if not required.issubset(df.columns):
        raise ValueError("Missing required transaction columns")
    if df.TransactionID.duplicated().any() or not df.isFraud.isin([0, 1]).all() or df.TransactionDT.isna().any():
        raise ValueError("Invalid transaction identifiers, timestamps or labels")
    if identity_path:
        identity = pd.read_csv(identity_path)
        df = df.merge(identity, on="TransactionID", how="left", validate="one_to_one")
    return df

def chronological_split(df):
    times = sorted(df.TransactionDT.unique())
    if len(times) < 10:
        raise ValueError("At least ten distinct timestamps required")
    a, b = times[int(len(times)*.6)], times[int(len(times)*.8)]
    return (df[df.TransactionDT < a].copy(),
            df[(df.TransactionDT >= a) & (df.TransactionDT < b)].copy(),
            df[df.TransactionDT >= b].copy())

def features(df):
    return df.drop(columns=["TransactionID", "TransactionDT", "isFraud"], errors="ignore")
