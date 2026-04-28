#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
墙体系类
"""

import pygame
from constants import TILE_SIZE, TILE_WALL, TILE_BREAKABLE


class Wall(pygame.sprite.Sprite):
    """不可破坏的墙"""
    
    def __init__(self, x, y, image):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.x = x * TILE_SIZE
        self.rect.y = y * TILE_SIZE
        self.type = TILE_WALL


class BreakableWall(pygame.sprite.Sprite):
    """可破坏的墙"""
    
    def __init__(self, x, y, image):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.x = x * TILE_SIZE
        self.rect.y = y * TILE_SIZE
        self.type = TILE_BREAKABLE
