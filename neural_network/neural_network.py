"""
This module contains the Artificial Intelligence model that will play the game.
It consists of a neural network of 5 input variables, 1 hidden layer of 8 neurons (ReLu activation)
and 1 output.

The inputs are: y bird position, bird y velocity, obstacle x distance, gap y position and gap y distance
The output are: jump probability

The train method is evolutive. We set several birds play, and then we select the one with the best score.
Then we clone the best bird several times and mutate each of its children. We repeat this cycle until
we get an efficient model.

This class includes 2 libraries: TensorFlow for neural network development, Keras for tensor handling, and NumPy for
various operations and matrix generation.

Api documentation reference:

- TensorFlow and Keras: https://www.tensorflow.org/learn
- Numpy: https://numpy.org/doc/stable/
"""

import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers


class NeuralNetwork:
    def __init__(self):
        self.model = keras.Sequential([
            # Hidden ReLu layers
            layers.Dense(units=8, activation='relu', input_shape=[5]),
            layers.Dense(units=8, activation='relu'),
            # Output layer
            layers.Dense(units=1, activation='sigmoid')
        ])

    # This is the function that make predictions
    # It receives the matrix with the data of the game,
    # and it returns the probability of jump or do nothing
    @tf.function
    def predict(self, x):
        prediction = self.model(x, training=False)

        return prediction

    # Mutate the weights and biases of each layer of the neural network
    # The first parameter "learningRate" refers to the intensity of mutation
    # that our weight can experiment.
    # The second parameter is the probability of each parameter to be mutated
    # with a logic mask.

    def mutate(self, learning_rate, probability):
        for layer in self.model.layers:
            weights = layer.get_weights()

            # skip the layer if it doesn't have any weights
            if len(weights) == 0:
                continue

            w, b = weights

            # Probability mask
            w_mask = np.random.random(w.shape) < probability
            b_mask = np.random.random(b.shape) < probability

            # Gaussian distribution noise
            w_noise = np.random.normal(0, learning_rate, w.shape)
            b_noise = np.random.normal(0, learning_rate, b.shape)

            # Mutate the weights
            w += w_noise * w_mask
            b += b_noise * b_mask

            # Apply the mutation to the neural net
            layer.set_weights([w, b])

    # Save the model in .keras format
    def save_model(self, path="best_model.keras"):
        self.model.save(path)
        print("model saved correctly")

    # Load a .keras file with a trained model
    @staticmethod
    def load_model(path="best_model.keras"):
        nn = NeuralNetwork()
        nn.model = keras.models.load_model(path)

        return nn