"""
This module contains the main class.
This class has the intention to bring together all the game elements.
It also manages the window, the button bindings, the game score and
the game flow.

This module has some important libraries, the first is the pygame
library, that manages the window creation, the sprites, animations
and clock.
The last one is the python native library, random. This last one
only works for select the background theme.

API documentation reference:

- Pygame: https://www.pygame.org/docs/
- Random: https://docs.python.org/3/library/random.html
"""
import random

import pygame

import constants
from game_elements.bird.bird import Bird
from game_elements.dynamic_object.dynamic_object import BackgroundDynamicImage
from game_elements.pipes_generator.pipes_generator import PipesGenerator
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
    "assets/sprites/game_play/get_ready_message.png"
)
game_over_img = pygame.image.load("assets/sprites/game_play/game_over.png")
reload_button = scale_image(
    pygame.image.load("assets/sprites/game_play/reload_button.png"), 0.45
)
reload_button.set_alpha(240)  # Change opacity

reload_button_rect = reload_button.get_rect(
    center=constants.RELOAD_BUTTON_POSITION
)

# Reload sound effect
reload_sound = pygame.mixer.Sound("assets/audio/swoosh.wav")

# !!!! Create Bird !!!!
bird = Bird(constants.WINDOW_WIDTH / 2, constants.WINDOW_HEIGHT / 2)

# Create the bird list (this is made like this to make easier the Neural
# Network training)
bird_group = pygame.sprite.Group()
bird_group.add(bird)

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
score = 0

# Draw the score on the screen
def draw_score():
    text = str(score)
    draw_text(
        text,
        pygame.Color("Black"),
        constants.SCORE_TEXT_SIZE,
        constants.SCORE_TEXT_POSITION,
        window
    )

# Draw the game over button on the screen
def game_over():
    # Draw game over img
    window.blit(game_over_img, constants.GAME_OVER_IMG_POSITION)

    # Draw reload button
    window.blit(reload_button, reload_button_rect)


# Reset and reload the game
def reset_game():
    global start_game

    # Stop the game
    start_game = False

    # Reset game elements state
    bird.reset(constants.WINDOW_WIDTH / 2, constants.WINDOW_HEIGHT / 2)
    pipes_generator.reset()

    # play the reload sound effect
    reload_sound.play()


while running:
    # fill the screen with a color to wipe away anything from last frame
    window.fill(constants.WINDOW_BACKGROUND_COLOR)

    # poll for events
    # pygame.QUIT event means the user clicked X to close your window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                start_game = True

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if not start_game:
                    start_game = True

                bird.jump()

            # Reload Button
            if (reload_button_rect.collidepoint(event.pos)
                    and not bird.is_alive()):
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
        score = bird.get_score()
        draw_score()

        if not bird.is_alive():
            game_over()

    else:
        window.blit(get_ready_img, constants.GET_READY_IMG_POSITION)

    # !!!! Game Over if the bird collides with a pipe !!!!

    # flip() the display to put your work on screen
    pygame.display.flip()

    clock.tick(60)  # limits FPS to 60

pygame.quit()