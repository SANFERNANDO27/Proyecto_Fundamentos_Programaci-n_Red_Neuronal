"""
This module is similar to the main class, with the difference that it
spawns 10 birds to play simultaneously.
It also removes player controls and handles file saving and loading.

This module has some important libraries:
- pygame: manages the window creation, the sprites, animations and
  clock.
- random: Manages some random operations.
- Copy: It is used to create copies of objects such that changes to
  these copies do not affect the original.
- os: It is used to check whether a file for a previously saved model
  exists.

API documentation reference:

- Pygame: https://www.pygame.org/docs/
- Random: https://docs.python.org/3/library/random.html
- Copy: https://docs.python.org/3/library/copy.html
- Os: https://docs.python.org/3/library/os.html
"""
import copy
import os
import random

import pygame

import constants
from game_elements.bird.bird_nn import Bird
from game_elements.dynamic_object.dynamic_object import BackgroundDynamicImage
from game_elements.pipes_generator.pipes_generator import PipesGenerator
from neural_network.neural_network import NeuralNetwork
from utils.utils import draw_text, scale_image

# pygame setup (window, clock and flow variables)
pygame.init()
pygame.mixer.init()
window = pygame.display.set_mode(
    (constants.WINDOW_WIDTH, constants.WINDOW_HEIGHT)
)
clock = pygame.time.Clock()

# This variable controls the window flow, if true the window will run.
running = True

# This variable controls the game flow, if true the game will begin.
start_game = False

# Images
get_ready_img = pygame.image.load(
    "assets/sprites/Game_play/get_ready_message.png"
)
game_over_img = pygame.image.load("assets/sprites/Game_play/game_over.png")
reload_button = scale_image(
    pygame.image.load("assets/sprites/Game_play/reload_button.png"), 0.45
)
reload_button.set_alpha(240)  # Change opacity

reload_button_rect = reload_button.get_rect(
    center=constants.RELOAD_BUTTON_POSITION
)

# Reload sound effect
reload_sound = pygame.mixer.Sound("assets/audio/swoosh.wav")

# !!!! Create Background !!!!
# Select randomly between two background images (day and night)
# Select random background (day or night)
background_image = random.choice(constants.BACKGROUND_IMAGE_LIST)
background = BackgroundDynamicImage(background_image)


# !!!! Create Horizon !!!!
horizon = BackgroundDynamicImage(constants.HORIZON_IMAGE)

# !!!! Pipe generator !!!!
pipes_generator = PipesGenerator()

# !!!! Score variable !!!!
best_score = 0
# !!!! Best neural network !!!!
best_fitness = 0
best_nn = None

# Create the bird list (this is made like this to make easier the Neural
# Network training)
birds_num = 10
bird_group = pygame.sprite.Group()


# Check if we have a saved model and load it
def load_model():
    global best_nn

    nn_dir = "neural_network"
    best_nn_path = constants.BEST_MODEL_PATH
    path_list = [nn_dir, best_nn_path]

    path = "/".join(path_list)

    if os.path.exists(path):
        best_nn = NeuralNetwork.load_model(path)
        print("Model loaded correctly")
    else:
        print("No model found")


# Create new birds and mutate their neural nets
def reset_and_mutate_birds(bird_group, birds_num):
    learning_rate = 0.03
    mutate_probability = 0.2
    # The number of birds that will have the exactly same best nn without
    # mutation
    elitism = 1

    for i in range(birds_num):
        # Define a new neural network based on the best one
        nn = copy.deepcopy(best_nn)

        if i > elitism - 1:
            nn.mutate(learning_rate, mutate_probability)

        # Create the new bird
        bird = Bird(
            constants.WINDOW_WIDTH / 2, constants.WINDOW_HEIGHT / 2, nn
        )
        bird_group.add(bird)


# Create new birds. If we have a saved model, we clone and mutate the nn.
# Else, we create new ones
def create_birds(bird_group, birds_num):
    if best_nn is None:
        for i in range(birds_num):
            bird = Bird(
                constants.WINDOW_WIDTH / 2, constants.WINDOW_HEIGHT / 2
            )
            bird_group.add(bird)
    else:
        reset_and_mutate_birds(bird_group, birds_num)


# Check if the birds list is empty
def is_bird_group_empty():
    return len(bird_group) == 0


# Draw the score on the top of the window
def draw_score():
    text = str(best_score)
    draw_text(
        text,
        pygame.Color("Black"),
        constants.SCORE_TEXT_SIZE,
        constants.SCORE_TEXT_POSITION,
        window
    )


# Reset the game if all the birds die
def game_over():
    reset_game()


# Reset and reload the game
def reset_game():
    global best_score

    # Reset game elements state and create new birds
    reset_and_mutate_birds(bird_group, birds_num)
    pipes_generator.reset()

    # Reset score
    best_score = 0

    # play the reload sound effect
    reload_sound.play()


# Save the best neural network in keras format
def save_best_model():
    if best_nn is None:
        print("No model to save")
        return

    nn_dir = "neural_network"
    best_nn_path = constants.BEST_MODEL_PATH
    path_list = [nn_dir, best_nn_path]

    path = "/".join(path_list)

    best_nn.save_model(path)


# Find the best neural network
# It chooses the models with the best score, with the most frame survived
# and those who were more close to pass through the gap
def set_best_neural_network():
    global best_fitness, best_score, best_nn

    for bird in bird_group:
        fitness = bird.get_fitness()
        score = bird.get_score()

        # Update the best score of the generation
        if score > best_score:
            best_score = score

        # Check if the bird has better score than the overall
        # best generations score (best_fitness)
        if fitness > best_fitness:
            # Set the new score record
            best_fitness = fitness
            # Update the new best nn
            best_nn = bird.get_neural_network()

        # print(f"best fitness: {best_fitness}, fitness: {fitness}")


# Load model if exist
load_model()

# !!!! Create Birds !!!!
create_birds(bird_group, birds_num)

while running:
    # fill the screen with a color to wipe away anything from last frame
    window.fill(constants.WINDOW_BACKGROUND_COLOR)

    # poll for events
    # pygame.QUIT event means the user clicked X to close your window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            save_best_model()
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                start_game = True

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if not start_game:
                    start_game = True

            # Reload Button
            if (reload_button_rect.collidepoint(event.pos)
                    and is_bird_group_empty()):
                reset_game()

    # !!!! Render the game !!!!

    # Draw elements
    background.draw(window)
    pipes_generator.draw(window)
    horizon.draw(window)
    bird_group.draw(window)

    if start_game:
        # Update elements
        background.update()
        pipes_generator.update()
        horizon.update()
        bird_group.update(
            window,
            pipes_generator.get_pipes_group(),
            pipes_generator.get_gaps_group()
        )

        # Update score and draw score
        if not is_bird_group_empty():  # Only update if we have birds
            set_best_neural_network()  # Update best neural network

        draw_score()

        if is_bird_group_empty():
            game_over()

    else:
        window.blit(get_ready_img, constants.GET_READY_IMG_POSITION)

    # !!!! Game Over if the bird collides with a pipe !!!!

    # flip() the display to put your work on screen
    pygame.display.flip()

    clock.tick(60)  # limits FPS to 60

pygame.quit()