import numpy as np
import matplotlib.pyplot as plt

# Part 1
x = np.array([1, 2, 3, 4, 5, 6, 7])
t = np.array([6, 4, 2, 1, 3, 6, 10])

plt.scatter(x, t)
plt.xlabel('x')
plt.ylabel('t')
plt.savefig('part1.1.jpg')
plt.show()

w_opt1 = np.polyfit(x, t, 1)
print(w_opt1)

# Part 2
x_matrix = np.array([[1, 1], [2, 1], [3, 1], [4, 1], [5, 1], [6, 1], [7, 1]])
w_opt2 = np.matmul(np.linalg.inv(np.matmul(np.transpose(x_matrix), x_matrix)), np.matmul(np.transpose(x_matrix), t))
print(w_opt2)
