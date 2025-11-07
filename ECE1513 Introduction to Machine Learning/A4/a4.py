import torch.optim as optim
import numpy as np
import matplotlib.pyplot as plt
import torch
import torchvision
import torchvision.transforms as transforms
from torch.utils.data import DataLoader, random_split
import torch.nn as nn
import torch.nn.functional as F

# Transformations to apply to the CIFAR-10 dataset
transform = transforms.Compose([
    transforms.ToTensor(),
    transforms.Normalize((0.5, 0.5, 0.5), (0.5, 0.5, 0.5))  # Normalize images to [-1, 1]
])


def unpickle(file):
    import pickle
    with open(file, 'rb') as fo:
        dict = pickle.load(fo, encoding='bytes')
    return dict


test_dataset = unpickle('./data/test_batch')
data_set1 = unpickle('./data/data_batch_1')
data_set2 = unpickle('./data/data_batch_2')
data_set3 = unpickle('./data/data_batch_3')
data_set4 = unpickle('./data/data_batch_4')
train_dataset = {}
train_dataset[b'data'] = np.concatenate((data_set1[b'data'], data_set2[b'data'], data_set3[b'data'], data_set4[b'data']))
train_dataset[b'labels'] = data_set1[b'labels'] + data_set2[b'labels'] + data_set3[b'labels'] + data_set4[b'labels']
val_dataset = unpickle('./data/data_batch_5')

# Create DataLoader for each dataset
train_loader = DataLoader(train_dataset, batch_size=64, shuffle=True)
val_loader = DataLoader(val_dataset, batch_size=64, shuffle=False)
test_loader = DataLoader(test_dataset, batch_size=64, shuffle=False)

# Define neural network architecture
class Net(nn.Module):
    def __init__(self):
        super(Net, self).__init__()
        self.fc1 = nn.Linear(32*32*3, 92)
        self.fc2 = nn.Linear(92, 46)
        self.fc3 = nn.Linear(46, 10)  # Output size is 10 for CIFAR-10

    def forward(self, x):
        x = x.view(-1, 32*32*3)  # Flatten input image into a vector
        x = F.relu(self.fc1(x))   # First layer with ReLU activation
        x = F.relu(self.fc2(x))   # Second layer with ReLU activation
        x = self.fc3(x)           # Output layer (no activation needed here)
        return x

# Initialize the neural network
net = Net()

# Print network architecture
print(net)

# Define loss function and optimizer
criterion = nn.CrossEntropyLoss()
optimizer = optim.SGD(net.parameters(), lr=0.001)

# Training loop
num_epochs = 20
train_accuracy_history = []

for epoch in range(num_epochs):
    running_loss = 0.0
    correct = 0
    total = 0
    for i, data in enumerate(train_loader, 0):
        inputs, labels = data

        optimizer.zero_grad()

        # Forward pass
        outputs = net(inputs)
        loss = criterion(outputs, labels)

        # Backward pass and optimize
        loss.backward()
        optimizer.step()

        # Compute statistics
        running_loss += loss.item()
        _, predicted = torch.max(outputs.data, 1)
        total += labels.size(0)
        correct += (predicted == labels).sum().item()

    # Print statistics
    epoch_accuracy = 100 * correct / total
    print(f"Epoch [{epoch + 1}/{num_epochs}], Loss: {running_loss / len(train_loader):.4f}, Accuracy: {epoch_accuracy:.2f}%")
    train_accuracy_history.append(epoch_accuracy)

# Plot training accuracy vs. number of epochs
plt.plot(range(1, num_epochs + 1), train_accuracy_history)
plt.xlabel('Epoch')
plt.ylabel('Training Accuracy (%)')
plt.title('Training Accuracy vs. Number of Epochs')
plt.grid(True)
plt.show()