import numpy as np
import matplotlib.pyplot as plt
import torch
import random
import torch.backends.cudnn as cudnn
random.seed(1000)
torch.manual_seed(1000)
np.random.seed(1000)
cudnn.deterministic = True
import torch.optim as optim
from glob import glob
import os
from animal_face_dataset import *
from Animal_Classification_Network import *
from torch.utils.data.sampler import SubsetRandomSampler
from sklearn.model_selection import train_test_split


def main():
    l = []
    tl = []
    vl = []
    lr = [5e-5, 1e-4, 5e-4]
    bs = [16, 32, 64]
    val_coef = 10
    best = (0, 0)
    for LEARNING_RATE in lr:
        for BATCH_SIZE in bs:
            print("Learning rate = ", LEARNING_RATE, "Batch size = ", BATCH_SIZE)
            # hyper-parameters for network training
            ###############################################################################
            N_CLASSES = 20 # num of classes
            # BATCH_SIZE = 32 # training batch size
            EPOCH_NUMBER = 30 # num of epochs
            VALIDATION_PER = 0.2 # Validation Percentage (you can play with this parameter)
            # LEARNING_RATE = 1e-4 # Learning Rate
            IS_SHOW_IMAGES = False
            ###############################################################################



            # Load training dataset
            ###########################################################################################################
            # DO NOT MAKE ANY CHANGES IN THIS BLOCK
            label_map = {0: "Cat", 1: "Dog", 2: "Bear", 3: "Chicken", 4: "Cow", 5: "Deer", 6: "Duck", 7: "Eagle",
                         8: "Elephant", 9: "Human", 10: "Lion", 11: "Monkey", 12: "Mouse", 13: "Panda", 14: "Pigeon",
                         15: "Pig", 16: "Rabbit", 17: "Sheep", 18: "Tiger", 19: "Wolf"}
            main_path = "../AnimalFace/train/"
            paths = []
            labels = []

            for i in range(N_CLASSES):
                folder = label_map[i] + 'Head'
                path_i = os.path.join(main_path, folder, "*")
                for each_file in glob(path_i):
                    paths.append(each_file)
                    labels.append(i)
            dataset = AnimalDataset(paths, labels, (150, 150))
            ###########################################################################################################



            # Split the full train dataset into "Train Set" and "Validation Set"
            ###########################################################################################################
            # DO NOT MAKE ANY CHANGES IN THIS BLOCK
            dataset_indices = list(range(0, len(dataset)))
            train_indices, test_indices = train_test_split(dataset_indices, test_size=VALIDATION_PER, random_state=42)
            print("Number of train samples: ", len(train_indices))
            print("Number of validation samples: ", len(test_indices))

            # Training Set
            train_sampler = SubsetRandomSampler(train_indices)
            train_loader = torch.utils.data.DataLoader(dataset, batch_size=BATCH_SIZE,
                                                       sampler=train_sampler)

            # Validation Set: We have not used it in the training yet
            # !!! Students are expected to use the validation set to monitor the training progress !!!
            test_sampler = SubsetRandomSampler(test_indices)
            validation_loader = torch.utils.data.DataLoader(dataset, batch_size=BATCH_SIZE,
                                                            sampler=test_sampler)
            ###########################################################################################################



            # Show image examples, require matplotlib package
            # Not show by default
            ####################################################
            if IS_SHOW_IMAGES:
                images, labels = iter(train_loader).next()
                fig, axis = plt.subplots(3, 5, figsize=(15, 10))
                for i, ax in enumerate(axis.flat):
                    with torch.no_grad():
                        npimg = images[i].numpy()
                        npimg = np.transpose(npimg, (1, 2, 0))
                        label = label_map[int(labels[i])]
                        ax.imshow(npimg)
                        ax.set(title=f"{label}")
                plt.show()
            ####################################################



            # Set up device (gpu or cpu), load CNN model, define Loss function and Optimizer
            #################################################################################
            device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
            model = CNN(N_CLASSES).to(device)
            criterion = nn.CrossEntropyLoss()
            # TODO: Change to other optimizers
            # optimizer = optim.RMSprop(model.parameters(), lr=LEARNING_RATE)
            optimizer = optim.Adam(model.parameters(), lr=LEARNING_RATE)
            #################################################################################



            # Training!!!
            ####################################################################################
            TRAIN_LOSS = []
            VALIDATION_LOSS = []

            for epoch in range(1, EPOCH_NUMBER + 1):
                epoch_loss = 0.0
                for data_, target_ in train_loader:
                    # Load data and label
                    target_ = target_.to(device)
                    data_ = data_.to(device)

                    # Clean up the gradients
                    optimizer.zero_grad()

                    # Get output from our CNN model and compute the loss
                    outputs = model(data_)
                    loss = criterion(outputs, target_)

                    # Backpropagation and optimizing our CNN model
                    loss.backward()
                    optimizer.step()

                    # Compute loss
                    epoch_loss = epoch_loss + loss.item()

                # TODO: Add validation Loop here
                #################################
                val_loss = 0.0
                for data_, target_ in validation_loader:
                    # Load data and label
                    target_ = target_.to(device)
                    data_ = data_.to(device)

                    # Clean up the gradients
                    optimizer.zero_grad()

                    # Get output from our CNN model and compute the loss
                    outputs = model(data_)
                    loss = criterion(outputs, target_)

                    # Backpropagation and optimizing our CNN model
                    loss.backward()
                    optimizer.step()

                    # Compute loss
                    val_loss = val_loss + loss.item()
                #################################

                # Append result to the lists for each epoch
                ##############################################################################
                TRAIN_LOSS.append(epoch_loss/len(train_loader))
                print(f"Epoch {epoch}, Training Loss: {epoch_loss/len(train_loader)}")
                # TODO: Append validation results to the lists for each epoch
                VALIDATION_LOSS.append(val_loss / len(validation_loader))
                print(f"Epoch {epoch}, Validation Loss: {val_loss/len(validation_loader)}")
                ##############################################################################

                if epoch_loss/len(train_loader) <= val_coef:
                    val_coef = epoch_loss/len(train_loader)
                    torch.save(model.state_dict(), "model.pt")
                    best = (LEARNING_RATE, BATCH_SIZE)
            tl.append(TRAIN_LOSS)
            vl.append(VALIDATION_LOSS)
            # l.append(VALIDATION_LOSS[-1])
            # if VALIDATION_LOSS[-1] <= min(l):
            #     torch.save(model.state_dict(), "model.pt")
    print("Best validation loss", val_coef)
    print("Best hyperparameter", best)
    # TODO: Plot the training loss and validation loss in the same graph
    #################################################################################
    # Your Code
    for i in range(len(lr)):
        for j in range(len(bs)):
            plt.subplots(figsize=(6, 4))
            plt.title("Learning Rate "+str(lr[i])+" Batch Size " + str(bs[j]))
            plt.plot(range(EPOCH_NUMBER), tl[i], color="blue", label="Training Set")
            plt.plot(range(EPOCH_NUMBER), vl[i], color="red", label="Validation Set")
            plt.legend()
            plt.xlabel("Number of Epochs")
            plt.ylabel("Loss")
            plt.show()
    #################################################################################

    print(l)
    return



if __name__ == '__main__':
    main()