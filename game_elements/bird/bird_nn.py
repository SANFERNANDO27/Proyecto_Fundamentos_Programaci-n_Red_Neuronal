"""
This is a modified version of the bird class. It functions in a similar
way, with the difference that a neural network controls its operation.

This module includes 4 important libraries:
- pygame: for physics render and animations
- math: for some angle calculations
- random: to choose between three sprites (blue, red or yellow bird)
- tensorflow: controls the conversion of inputs into tensors

API documentation reference:

- pygame: https://www.pygame.org/docs/
- math: https://docs.python.org/3/library/math.html
- random: https://docs.python.org/3/library/random.html
- tensorflow: https://www.tensorflow.org/learn


The idea of the bird is that it only moves along the y-axis and all
the other game elements move toward the bird. This creates an
effect that makes the player believe the bird is moving.
This method simplifies the physics calculations and memory.
"""

import math
import random

import pygame
import tensorflow as tf

import constants
from neural_network.neural_network import NeuralNetwork
from utils.utils import Timer


class Bird(pygame.sprite.Sprite):
    def __init__(self, x, y, neural_network=None):
        # Define neural network
        if neural_network is None:
            self.neural_network = NeuralNetwork()
        else:
            self.neural_network = neural_network

        pygame.sprite.Sprite.__init__(self)
        # Define animation
        # Select a random animation
        self.animation = random.choice(constants.ANIMATIONS_LIST)
        self.frame_index = 0
        self.timer = Timer()
        self.frames_alive = 0
        self.score = 0  # Fitness 1, the score
        self.best_y_distance = 1000  # Fitness 2, the y distance to the gap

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

        # the current gap that the bird has collided with
        self.current_gap = None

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
        # also the bird only can jump if delta y is positive, so the nn
        # cannot spam the jump
        if self.alive and self.delta_y > 0:
            self.delta_y = -constants.JUMPING_VELOCITY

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
                # Trigger game over function that it kills
                # the bird
                self.game_over()

        # Iterate for each gap to detect a collision
        for gap in gap_group:
            # Check if the bird is alive to avoid sum a point when
            # falling in the dead effect
            if gap != self.current_gap and self.hitbox.colliderect(gap.rect) and self.alive:
                # gain score if we pass through the gap
                self.score += 1
                self.point_sound.play()
                # Save the current gap to not check it again
                self.current_gap = gap

    # Verify that the bird does not exceed the sky or the horizon
    # In case that the bird over-escapes any of those, trigger the game
    # over
    def verify_limits(self):
        y_position = self.rect.center[1]
        if y_position > 390 or y_position < -25:
            self.game_over()

        # Delete the bird if it falls out the window
        if y_position > constants.WINDOW_HEIGHT:
            self.kill()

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

    # Get the current score of the bird
    def get_score(self):
        return self.score

    # Get the fitness: 100score + 0.1f + k/(1 + d)
    # Where score are the points of the bird, f the frames survived, k
    # is the proximity recompense and d is the y gap distance
    def get_fitness(self):
        score = self.get_score()
        frames = self.frames_alive
        y_distance = self.best_y_distance
        k = 10

        fitness = (
            score * 100
            + frames * 0.1
            + k / (1 + y_distance)
        )

        return fitness

    # Returns true if the bird is alive
    def is_alive(self):
        return self.alive

    # Neural Network variables
    def get_y_position(self):
        return self.rect.centery

    # Get the x position of the bird
    def get_x_position(self):
        return self.rect.x

    # Get the y position of the bird
    def get_y_velocity(self):
        return self.delta_y

    # Returns the x position of the closest obstacle and the x distance
    # between the bird and the obstacle as a tuple
    # The x reference point of the pipe is the centerx, this to let the nn
    # identify when the bird leaves the pipe
    # Format: closest_obstacle_x_position, closest_distance
    # If the obstacle group is empty, returns 2 zeros: 0, 0
    def get_closest_obstacle(self, obstacle_group):
        # Verify if we have obstacles
        if len(obstacle_group) > 0:
            closest_obstacle_x_position = 0
            # An unreal initial distance to always replace it (window
            # width)
            closest_distance = float("inf")

            # Find the closest obstacle by x distance
            # The distance can not be 0 to avoid the nn detect pipes at
            # the back
            for obstacle in obstacle_group:
                distance = obstacle.rect.centerx - self.get_x_position()

                if distance > 0 and distance < closest_distance:
                    # Define closest obstacle
                    closest_obstacle_x_position = obstacle.rect.centerx
                    closest_distance = distance

            return closest_obstacle_x_position, closest_distance

        return 0.0, 0.0

    # Returns the y position of the closest gap and the y distance
    # between the bird and the gap as a tuple
    # The y reference point of the gap is the center
    # Format: gap_y, y_distance
    # If the gap group is empty, returns the half height of the
    # window.
    def get_closest_gap(self, gap_group):

        closest_gap = None
        closest_x_distance = float("inf")

        for gap in gap_group:

            x_distance = gap.rect.centerx - self.rect.centerx

            # if x_distance >= 0 and x_distance < closest_x_distance:
            if x_distance < closest_x_distance:
                closest_x_distance = x_distance
                closest_gap = gap

        if closest_gap is None:
            return constants.WINDOW_HEIGHT / 2, constants.WINDOW_HEIGHT / 2

        gap_y = closest_gap.rect.centery
        y_distance = gap_y - self.rect.centery

        return gap_y, y_distance

    # Get the neural network of the bird
    def get_neural_network(self):
        return self.neural_network

    # This is the function that we call in the main module for execute
    # all the other important physics and animations functions
    def update(self, window, obstacle_group, gap_group):
        self.update_animation()
        self.gravity()
        self.verify_collision(obstacle_group, gap_group)
        self.verify_limits()

        # Neural Network control

        # Define and preprocess inputs
        obstacle_x_position, obstacle_x_distance = self.get_closest_obstacle(
            obstacle_group
        )
        gap_y_position, gap_y_distance = self.get_closest_gap(gap_group)

        # The inputs are: y bird position, y bird velocity, obstacle x
        # distance, gap y position and gap y distance
        # Divide over window width and height to maintain the input
        # variables between -1 and 1

        inputs = tf.convert_to_tensor([
            [self.rect.centery / constants.WINDOW_HEIGHT,
             self.delta_y / 100,
             obstacle_x_distance / constants.WINDOW_WIDTH,
             gap_y_position / constants.WINDOW_HEIGHT,
             gap_y_distance / constants.WINDOW_HEIGHT]
        ], dtype=tf.float32)

        # Predict the action
        prediction = self.neural_network.predict(inputs)
        prediction = prediction.numpy()[0][0]

        # Define the action
        # If the prediction is more than 0.5, then the bird jump; else
        # the bird falls
        if prediction >= 0.5:
            self.jump()

        # Define the fitness, in this case the absolute gap_y_distance
        # This will help us find the birds that were closer to pass
        # through a gap
        # We only do this when the bird is alive
        if self.alive:
            self.best_y_distance = min(
                self.best_y_distance, abs(gap_y_distance)
            )
            self.frames_alive += 1  # Update the frames alive

        else:
            # game over spinning effect
            self.dead_angle -= 5
            self.image = pygame.transform.rotate(
                self.animation[0], self.dead_angle
            )