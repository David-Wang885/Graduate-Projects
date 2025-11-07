import numpy as np
import matplotlib.pyplot as plt

# Constant
x1 = 1/3+0.01
x2 = 1/3
y1 = 1/3
y2 = 1/3
sigma_x = 0.1
sigma_y = -0.1
iteration = 10000
h = 0.01  # steps

x = [x1, x2, 1-x1-x2]
y = [y1, y2, 1-y1-y2]
A = np.asarray([[sigma_x, -1, 1], [1, sigma_x, -1], [-1, 1, sigma_x]])
B = np.asarray([[sigma_y, -1, 1], [1, sigma_y, -1], [-1, 1, sigma_y]])

x_arr = np.zeros((iteration, 3))
y_arr = np.zeros((iteration, 3))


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

    # x_arr[ite][2] = 1 - x_arr[ite][0] - x_arr[ite][1]
    # y_arr[ite][2] = 1 - y_arr[ite][0] - y_arr[ite][1]

# Plotting
fig1, axs = plt.subplots(2)
axs[0].plot(x_arr[:,:])
axs[0].set_title('Mixed Strategy for Sigma = 0')
axs[1].plot(y_arr[:,:])
axs[0].legend(['Rock', 'Paper', 'Scissors'])
axs[1].legend(['Rock', 'Paper', 'Scissors'])
# plt.savefig('2dsigmage0zoom.png')
plt.show()

fig2 = plt.figure()  # Create graph
ax = fig2.gca(projection='3d')  # set up 3d
ax.plot(x_arr[:, 0], x_arr[:, 1], x_arr[:, 2])  # plot the graph
ax.set_xlabel('Rock')  # labels
ax.set_ylabel('Paper')
ax.set_zlabel('Scissors')
plt.title('3D plot for Sigma = 0')
# plt.savefig('3dsigmage0zoom.png')
plt.show()

# fig3 = plt.figure()
# bins = np.linspace(0, 1, 11)
# plt.hist(y_arr[:, 0], bins=bins, edgecolor='black', alpha=0.7)

# Set labels and title
# plt.xlabel('Value')
# plt.ylabel('Frequency')
# plt.title('Histogram of Rock from Player 2')
# plt.savefig('histRockP2.png')
# plt.show()
