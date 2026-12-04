"""
This file contains two classes. The first is `PipesAndGap`, which
describes a set consisting of two pipes and an opening; these move
together along the x-axis. The second class is `PipesGenerator`, which,
as the name suggests, acts as a generator for `PipesAndGap` objects.
This class is responsible for creating obstacles and targets at regular
intervals.

This module includes 2 libraries:
- pygame: for physics and sprites
- random: to choose between sprites and to generate a random opening
  position

API documentation reference:

- pygame: https://www.pygame.org/docs/
- random: https://docs.python.org/3/library/random.html
"""

import random

import pygame

import constants
from game_elements.dynamic_object.dynamic_object import DynamicObject
from utils.utils import Timer


class PipesAndGap:
    def __init__(self, x,
                 pipes_group: pygame.sprite.Group,
                 gaps_group: pygame.sprite.Group,
                 pipe_img: pygame.Surface):
        # Create the gap
        gap_y_center = random.randint(
            constants.INITIAL_PIPES_Y_MIN_POSE,
            constants.INITIAL_PIPES_Y_MAX_POSE
        )
        gap_surface = pygame.Surface(constants.GAP_SIZE, pygame.SRCALPHA)
        # gap_surface.fill("Green")

        self.gap = DynamicObject(x, gap_y_center, gap_surface)

        # Create pipes
        upper_pipe_img = pygame.transform.flip(pipe_img, False, True)

        self.upper_pipe = DynamicObject(x, 0, upper_pipe_img)
        self.lower_pipe = DynamicObject(x, 0, pipe_img)

        # Set pipes positions
        self.upper_pipe.rect.bottom = self.gap.rect.top
        self.lower_pipe.rect.top = self.gap.rect.bottom

        # Add the dynamic object to the sprite group
        gaps_group.add(self.gap)
        pipes_group.add(self.upper_pipe)
        pipes_group.add(self.lower_pipe)


class PipesGenerator:
    def __init__(self):
        self.timer = Timer()
        self.pipes_group = pygame.sprite.Group()
        self.gaps_group = pygame.sprite.Group()
        # Select a random pipe color
        self.pipe_img = random.choice(constants.PIPES_IMG_LIST)

    # Generate pipes and gap on the game
    def generate(self):
        if self.timer.get_seconds() > constants.GENERATION_TIME:
            PipesAndGap(
                constants.INITIAL_PIPES_X_POSE,
                self.pipes_group,
                self.gaps_group,
                self.pipe_img
            )
            self.timer.reset()

    # Draw the sprites on the screen
    def draw(self, window):
        self.pipes_group.draw(window)
        self.gaps_group.draw(window)

    # Empty all the groups and reset the timer
    def reset(self):
        self.pipes_group.empty()
        self.gaps_group.empty()
        self.timer.reset()

    # Update the dynamic objects and timer
    def update(self):
        self.timer.update()
        self.generate()
        self.pipes_group.update()
        self.gaps_group.update()

    # Get the pipes group
    def get_pipes_group(self):
        return self.pipes_group

    # Get the gaps group
    def get_gaps_group(self):
        return self.gaps_group