import numpy as np
import matplotlib.pyplot as plt

# Constant
x1 = 1/4
x2 = 1/4
x3 = 1/4
y1 = 1/4
y2 = 1/4
y3 = 1/4
a = 3
iteration = 1000
h = 0.01  # steps

x = [x1, x2, x3, 1-x1-x2-x3]
y = [y1, y2, y3, 1-y1-y2-y3]
A = np.asarray([[-1, -1, -10, 1000], [-1.5, -1, -1, 1000], [a, 0.5, 0, -1000], [0, 0, 0, 0]])
B = -A

x_arr = np.zeros((iteration, 4))
y_arr = np.zeros((iteration, 4))


# Function
def dx(arr1, arr2, M):
    return np.multiply(arr1, (np.matmul(M, arr2) - np.matmul(np.matmul(arr1, M), arr2)))


def rk(arr1, arr2, M, h):
    k1 = h * dx(arr1, arr2, M)
    k2 = h * dx(arr1 + 0.5 * k1, arr2, M)
    k3 = h * dx(arr1 + 0.5 * k2, arr2, M)
    k4 = h * dx(arr1 + 0.5 * k3, arr2, M)
    return (k1 + 2 * k2 + 2 * k3 + k4) / 6


# Main loop
for ite in range(iteration):
    x += rk(x, y, A, 0.01)
    y += rk(y, x, B, 0.01)

    x_arr[ite][:] = x[:]
    y_arr[ite][:] = y[:]

# Plotting
plt.plot(y_arr)
plt.legend(['Rock', 'Paper', 'Scissors'])
plt.show()

fig = plt.figure()  # Create graph
ax = fig.gca(projection='3d')  # set up 3d
ax.plot(y_arr[:,0],y_arr[:,1],y_arr[:,2])  # plot the graph
ax.set_xlabel('Rock')  # labels
ax.set_ylabel('Paper')
ax.set_zlabel('Scissors')
plt.title('x2=1/3+0.01, sigma>0')
plt.show()