#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
火焰类
"""

import pygame
from constants import TILE_SIZE, BOMB_EXPLOSION_TIME


class Flame(pygame.sprite.Sprite):
    """爆炸火焰类"""
    
    CENTER = "center"
    HORIZONTAL = "horizontal"
    VERTICAL = "vertical"
    LEFT = "left"
    RIGHT = "right"
    UP = "up"
    DOWN = "down"
    
    def __init__(self, x, y, direction, images, start_time):
        super().__init__()
        self.grid_x = x
        self.grid_y = y
        self.direction = direction
        self.images = images
        self.start_time = start_time
        self.duration = BOMB_EXPLOSION_TIME
        
        self.image = self._get_image()
        self.rect = self.image.get_rect()
        self.rect.x = x * TILE_SIZE
        self.rect.y = y * TILE_SIZE
        
        # 动画帧
        self.frame_index = 0
        self.animation_timer = start_time
        self.animation_interval = 100
    
    def _get_image(self):
        """根据方向获取对应的火焰图片"""
        if self.direction == Flame.CENTER:
            return self.images["flame_center"]
        elif self.direction == Flame.HORIZONTAL:
            return self.images["flame_horizontal"]
        elif self.direction == Flame.VERTICAL:
            return self.images["flame_vertical"]
        elif self.direction == Flame.LEFT:
            return self.images["flame_left"]
        elif self.direction == Flame.RIGHT:
            return self.images["flame_right"]
        elif self.direction == Flame.UP:
            return self.images["flame_up"]
        elif self.direction == Flame.DOWN:
            return self.images["flame_down"]
        return self.images["flame_center"]
    
    def update(self, current_time):
        """更新火焰状态"""
        # 检查火焰是否应该消失
        if current_time - self.start_time > self.duration:
            self.kill()
            return
        
        # 简单的闪烁效果
        if current_time - self.animation_timer > self.animation_interval:
            self.animation_timer = current_time
            # 可以在这里添加帧动画
    
    def is_expired(self, current_time):
        """检查火焰是否已过期"""
        return current_time - self.start_time > self.duration
