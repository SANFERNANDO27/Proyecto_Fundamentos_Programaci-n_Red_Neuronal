"""
This file defines two classes: DynamicObject and
BackgroundDynamicImage. DynamicObject is a class that creates objects
that—as the name suggests—are dynamic; specifically, models that move
along the x-axis. BackgroundDynamicImage is a class that inherits from
the former; however, it contains two segments that overlap to create
the effect of a repeating background.

This file contains only the Pygame library, used for managing rects,
sprites, and physics.

API documentation reference:

- pygame: https://www.pygame.org/docs/
"""

import pygame

import constants


class DynamicObject(pygame.sprite.Sprite):
    def __init__(self, x, y, image: pygame.Surface):
        super().__init__()
        self.image = image
        self.rect = image.get_rect()
        self.rect.center = (x, y)

    # Move the object on the x-axis
    def move(self):
        self.rect.x -= constants.DELTA_X

        # kill the object if pass through window
        if self.rect.right < 0:
            self.kill()

    # Draw the sprites on the screen
    def draw(self, window, draw_hitbox=False):
        # draw image
        window.blit(self.image, self.rect)
        # Draw hitbox
        if draw_hitbox:
            pygame.draw.rect(window, pygame.Color("red"), self.rect, 1)

    # Update the object each frame
    def update(self):
        self.move()


class BackgroundDynamicImage(DynamicObject):
    def __init__(self, image: pygame.Surface):
        image = image
        self.width = image.get_width()
        self.height = image.get_height()
        self.x = 0
        self.y = constants.WINDOW_HEIGHT - self.height / 2

        super().__init__(self.x, self.y, image)

        self.rect2 = image.get_rect()
        self.rect2.center = (self.rect.x + self.width * 1.5, self.y)
        self.rect_list = [self.rect, self.rect2]
        self.rect_index = 0

    # Draw the sprites of the background
    # This override is important because it replaces the image
    # when the current background goes off the screen
    def draw(self, window):
        window.blit(self.image, self.rect)
        window.blit(self.image, self.rect2)

        if self.rect_list[self.rect_index].right < 0:
            self.rect_list[self.rect_index].x = (
                self.rect_list[self.rect_index - 1].x + self.width
            )
            self.rect_index += 1

        if self.rect_index >= len(self.rect_list):
            self.rect_index = 0

    # Move both backgrounds on the x-axis
    def move(self, velocity_multiplier=1):
        self.rect.x -= constants.DELTA_X
        self.rect2.x -= constants.DELTA_X