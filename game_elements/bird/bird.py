"""
This class is made for the main character of the game, the bird
It works as a pygame.Sprite child, so it needs an image, and a rect.
(A rect is a 2D geometric figure that describes the movement and
collisions of a game element)

This module includes 3 important libraries:
- pygame: for physics render and animations
- math: for some angle calculations
- random: to choose between three sprites (blue, red or yellow bird)

API documentation reference:

- Pygame: https://www.pygame.org/docs/
- Random: https://docs.python.org/3/library/random.html
- Math: https://docs.python.org/3/library/math.html

The idea of the bird is that it only moves along the y-axis and all
the other game elements move toward the bird. This creates an
effect that makes the player believe the bird is moving.
This method simplifies the physics calculations and memory.
"""

import math
import random

import pygame

import constants
from utils.utils import Timer


class Bird(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        # Define animation
        # Select a random animation
        self.animation = random.choice(constants.ANIMATIONS_LIST)
        self.frame_index = 0
        self.timer = Timer()
        self.score = 0

        # Define img
        self.image = self.animation[self.frame_index]

        # Define sound effects
        self.jump_sound = pygame.mixer.Sound("assets/audio/wing.wav")
        self.point_sound = pygame.mixer.Sound("assets/audio/point.wav")
        self.die_sound = pygame.mixer.Sound("assets/audio/die.wav")
        self.hit_sound = pygame.mixer.Sound("assets/audio/hit.wav")

        # Define and configure rect
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)

        # Define and configure the hitbox of the bird (smaller than the
        # image rect)
        self.hitbox = pygame.Rect(
            x, y,
            constants.BIRD_HIT_BOX_SIZE_X,
            constants.BIRD_HIT_BOX_SIZE_Y
        )

        # Y velocity of the bird
        self.delta_y = 0

        # Alive
        self.alive = True
        self.dead_angle = 0

    # this function manages the frame control of the flying animation.
    # It also calculates the angle of the bird when is jumping or falling
    def update_animation(self):
        # Fly animation
        frame = self.animation[self.frame_index]

        # If the timer exceeds the cooldown, we change the frame
        if self.timer.get_millie_seconds() > constants.BIRD_ANIMATION_COOLDOWN:
            self.frame_index += 1
            self.timer.reset()

        # If the frame index exceeds the max frame len we come back to
        # the first frame
        if self.frame_index == len(self.animation):
            self.frame_index = 0

        self.timer.update()  # This method is essential for the timer to work

        # Bird Rotation
        # Find the angle trigonometry (Imaginary x velocity)
        angle = -math.degrees(
            math.atan2(self.delta_y, constants.BIRD_DELTA_X)
        )
        # Apply angle limits
        angle = max(
            constants.MIN_BIRD_ANGLE,
            min(angle, constants.MAX_BIRD_ANGLE)
        )

        # Rotate the image, but not the rect
        self.image = pygame.transform.rotate(frame, angle)

    # This function resets the delta y velocity.
    # This cancels the gravity for a moment and propels upwards the bird
    def jump(self):
        # The bird can jump only if is alive
        if self.alive:
            self.delta_y = -constants.JUMPING_VELOCITY
            self.jump_sound.play()

    # This function controls the gravity, so if the player
    # doesn't jump, the bird falls with constant acceleration.
    def gravity(self):
        self.delta_y += constants.GRAVITY

        # Max velocity 10 px/sec
        self.rect.y += min(self.delta_y, 10)

        # Center the hitbox to the image rect
        self.hitbox.center = self.rect.center

    # Kill the bird and trigger the game over sound
    def game_over(self):
        if self.alive:
            self.hit_sound.play()
            self.die_sound.play()

        self.alive = False

    # This function detects other elements that are in the parameter
    # list. If it detects an obstacle, the bird dies. If it detects a
    # gap the score increases by 1.
    def verify_collision(self, obstacle_group, gap_group):
        # Iterate for each obstacle to detect a collision
        for obstacle in obstacle_group:
            if self.hitbox.colliderect(obstacle.rect):
                # Kill the bird in case of collision
                self.game_over()

        # Iterate for each gap to detect a collision
        for gap in gap_group:
            # Check if the bird is alive to avoid sum a point when
            # falling in the dead effect
            if self.hitbox.colliderect(gap.rect) and self.alive:
                # gain score if we pass through the gap
                self.score += 1
                self.point_sound.play()
                # Kill the gap to avoid obtaining more than 1 point
                gap.kill()

    # Verify that the bird does not exceed the sky or the horizon
    # In case that the bird over-escapes any of those, trigger the game
    # over
    def verify_limits(self):
        if self.rect.center[1] > 390 or self.rect.center[1] < -25:
            self.game_over()

    # This function draws the rect and hitbox of the bird.
    # It is not normally used in the game, is only made for debugging
    # and for visualize the areas.
    def draw(self, window):
        pygame.draw.rect(window, "red", self.rect)
        pygame.draw.rect(window, "green", self.hitbox)

    # Reset pose, velocity, frame, score and alive variable
    def reset(self, x, y):
        # Revive
        self.alive = True

        # Reset position
        self.rect.center = (x, y)

        # Reset y velocity
        self.delta_y = 0

        # Reset animation
        frame = self.animation[0]
        self.image = pygame.transform.rotate(frame, 0)

        # Reset score
        self.score = 0

    # Get current score
    def get_score(self):
        return self.score

    # Return true if the bird is alive
    def is_alive(self):
        return self.alive

    # This is the function that we call in the main module for execute
    # all the other important physics and animations functions
    def update(self, window, obstacle_group, gap_group):
        self.update_animation()
        self.gravity()
        self.verify_collision(obstacle_group, gap_group)
        self.verify_limits()

        # game over spinning effect
        if not self.alive:
            self.dead_angle -= 5
            self.image = pygame.transform.rotate(
                self.animation[0], self.dead_angle
            )