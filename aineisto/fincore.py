import re, csv, pickle, time
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import SGDClassifier
from sklearn.multiclass import OneVsRestClassifier
from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import precision_recall_fscore_support, average_precision_score

csv.field_size_limit(10**9)
W = re.compile(r"[^\W\d_]+|[!?]|\d+")
norm = lambda t: " ".join(W.findall(t.lower())[:600]).replace("  ", " ")


def lue(n):
    X, Y = [], []
    for r in open(f"raaka/fincore/{n}.tsv", encoding="utf8"):
        a, _, b = r.partition("\t")
        if b.strip():
            X.append(norm(b))
            Y.append(a.split())
    return X, Y


if __name__ == "__main__":
    t = time.time()
    X, Y = lue("train")
    Xt, Yt = lue("test")
    L = ["MT", "DS", "PB", "TB", "OB", "CB", "OP", "RV", "NE", "OA", "IN", "DT", "EN", "RA", "HI", "ID", "LT", "FS", "RP", "IP", "NA", "IB", "SR", "PO"]
    b = MultiLabelBinarizer(classes=L)
    import warnings

    warnings.filterwarnings("ignore")
    Z = b.fit_transform(Y)
    Zt = b.transform(Yt)
    v = TfidfVectorizer(ngram_range=(1, 2), min_df=3, max_features=250000, sublinear_tf=True)
    A = v.fit_transform(X)
    At = v.transform(Xt)
    m = OneVsRestClassifier(CalibratedClassifierCV(SGDClassifier(alpha=2e-5, class_weight="balanced", max_iter=15), cv=3), n_jobs=6).fit(A, Z)
    P = m.predict_proba(At)
    for i, l in enumerate(L):
        p, r, f, _ = precision_recall_fscore_support(Zt[:, i], P[:, i] > 0.5, average="binary", zero_division=0)
        print(l, "n", Zt[:, i].sum(), f"t{p:.2f} s{r:.2f} AP{average_precision_score(Zt[:, i], P[:, i]):.2f}", end=" | ")
    pickle.dump((v, m, L), open("fincore.pkl", "wb"))
    print("\n", round(time.time() - t))
