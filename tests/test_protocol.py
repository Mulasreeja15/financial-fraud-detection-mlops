import pandas as pd
from fraud.data import chronological_split, features
from fraud.evaluation import select_threshold, evaluate

def test_no_timestamp_overlap():
    df = pd.DataFrame({"TransactionDT":list(range(20))*2,"TransactionID":range(40),"isFraud":[0,1]*20})
    a,b,c = chronological_split(df)
    assert a.TransactionDT.max() < b.TransactionDT.min()
    assert b.TransactionDT.max() < c.TransactionDT.min()
    assert len(a)+len(b)+len(c)==len(df)
    assert "isFraud" not in features(a)

def test_threshold_budget():
    y=[0,0,0,1,1]
    p=[.1,.2,.4,.3,.9]
    t=select_threshold(y,p,0)
    result=evaluate(y,p,t)
    assert result["false_positive_rate"]==0
    assert result["recall"]==.5
