import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.svm import LinearSVC
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.datasets import load_iris

data = load_iris()
X_train, X_test, y_train, y_test = train_test_split(data.data[:, :2], data.target[:], test_size=0.4, random_state=0)

# Part 2

# 2.1
# clf = LogisticRegression()
clf = LinearSVC()
clf.fit(X_train, y_train)
coef = clf.coef_[0]
intercept = clf.intercept_
plt.scatter(data.data[:, 0], data.data[:, 1], c=data.target[:])
plt.plot(np.linspace(4, 7, 10), -(coef[0] * np.linspace(4, 7, 10) + intercept) / coef[1])
decision_function = clf.decision_function(X_train)
support_vector_indices = np.where(np.abs(decision_function) <= 1 + 1e-15)[0]
support_vectors = X_train[support_vector_indices]
plt.scatter(
        support_vectors[:, 0],
        support_vectors[:, 1],
        s=100,
        linewidth=1,
        facecolors="none",
        edgecolors="k",
    )
# plt.savefig("2-8.png")
plt.show()

# 2.2
clf_pred = clf.predict(X_test)
print(accuracy_score(y_test, clf_pred))
clf_pred_train = clf.predict(X_train)
print(accuracy_score(y_train, clf_pred_train))

# 2.4
svm = LinearSVC()
svm.fit(X_train, y_train)
print(accuracy_score(y_test, svm.predict(X_test)))
print(accuracy_score(y_train, svm.predict(X_train)))
coef = svm.coef_[0]

# Compute the magnitude of the coefficient vector
magnitude = np.linalg.norm(coef)

# Calculate the margin value
margin = 1 / magnitude
print(margin)
# 2.6
# w is orthogonal to the decision boundary

# 2.8
# X_train, X_test, y_train, y_test = train_test_split(data.data[:100], data.target[:100], test_size=0.4, random_state=0)
# svm_eight = LinearSVC()
# svm_eight.fit(X_train, y_train)
# print(accuracy_score(y_test, svm_eight.predict(X_test)))

# 2.9
# X_train, X_test, y_train, y_test = train_test_split(data.data, data.target, test_size=0.4, random_state=0)
# svm_nine = LinearSVC()
# svm_nine.fit(X_train, y_train)
# print(accuracy_score(y_test, svm_nine.predict(X_test)))
