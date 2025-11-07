import matplotlib.pyplot as plt
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.datasets import load_iris

from sklearn.datasets import make_blobs
from sklearn.inspection import DecisionBoundaryDisplay
from sklearn.svm import LinearSVC

data = load_iris()
X_train, X_test, y_train, y_test = train_test_split(data.data[:, :2], data.target[:], test_size=0.4, random_state=0)

plt.figure(figsize=(10, 5))
# for i, C in enumerate([1, 100]):
    # "hinge" is the standard SVM loss
clf = LinearSVC(random_state=0).fit(X_train, y_train)
# obtain the support vectors through the decision function
decision_function = clf.decision_function(X_train)
# we can also calculate the decision function manually
# decision_function = np.dot(X, clf.coef_[0]) + clf.intercept_[0]
# The support vectors are the samples that lie within the margin
# boundaries, whose size is conventionally constrained to 1
support_vector_indices = np.where(np.abs(decision_function) <= 1 + 1e-15)[0]
support_vectors = X_train[support_vector_indices]

# plt.subplot(1, 2, i + 1)
plt.scatter(X_train[:, 0], X_train[:, 1], c=y_train, s=30, cmap=plt.cm.Paired)
ax = plt.gca()
DecisionBoundaryDisplay.from_estimator(
    clf,
    X_train,
    ax=ax,
    grid_resolution=50,
    plot_method="contour",
    colors="k",
    levels=[-1, 0, 1],
    alpha=0.5,
    linestyles=["--", "-", "--"],
)
plt.scatter(
    support_vectors[:, 0],
    support_vectors[:, 1],
    s=100,
    linewidth=1,
    facecolors="none",
    edgecolors="k",
)
# plt.title("C=" + str(C))
plt.tight_layout()
plt.savefig("2-9.png")
plt.show()