import numpy as np
from sklearn.metrics import average_precision_score, roc_auc_score, precision_score, recall_score, confusion_matrix, roc_curve

def select_threshold(y, scores, max_fpr=.01):
    if not 0 <= max_fpr <= 1 or len(np.unique(y)) != 2:
        raise ValueError("Invalid false-positive budget or labels")
    fpr, tpr, thresholds = roc_curve(y, scores, drop_intermediate=False)
    eligible = np.flatnonzero(fpr <= max_fpr)
    return float(thresholds[eligible[np.argmax(tpr[eligible])]])

def evaluate(y, scores, threshold):
    pred = np.asarray(scores) >= threshold
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0,1]).ravel()
    return dict(average_precision=float(average_precision_score(y,scores)),
                roc_auc=float(roc_auc_score(y,scores)),
                precision=float(precision_score(y,pred,zero_division=0)),
                recall=float(recall_score(y,pred,zero_division=0)),
                false_positive_rate=float(fp/(fp+tn)), false_positives=int(fp),
                false_negatives=int(fn), true_positives=int(tp), true_negatives=int(tn))
