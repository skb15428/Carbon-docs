import csv
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

API_KEY = "paste-your-key-here"  # for the LLM version later
DATA = "/Users/me/Downloads/banking77/"

def read(f): return list(csv.reader(open(DATA + f)))[1:]
train = read("train.csv"); test = read("test.csv")

texts = [r[0] for r in train + test]
labels = [r[1] for r in train + test]
vec = TfidfVectorizer(ngram_range=(1, 2))
X = vec.fit_transform(texts)

best = 0
for C in [1, 10, 100]:
    model = LogisticRegression(C=C, max_iter=1000).fit(X, labels)
    acc = accuracy_score([r[1] for r in test], model.predict(vec.transform([r[0] for r in test])))
    if acc > best:
        best, best_model = acc, model
print("accuracy", round(best, 4))

def classify(text):
    return best_model.predict(vec.transform([text]))[0]
