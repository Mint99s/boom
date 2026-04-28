#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
道具类
"""

import pygame
import random
from constants import (
    TILE_SIZE,
    POWERUP_FIRE,
    POWERUP_BOMB,
    POWERUP_SPEED,
    POWERUP_HEART
)


class PowerUp(pygame.sprite.Sprite):
    """道具类"""
    
    def __init__(self, x, y, powerup_type, images):
        super().__init__()
        self.type = powerup_type
        self.images = images
        self.image = self._get_image()
        self.rect = self.image.get_rect()
        self.rect.x = x * TILE_SIZE
        self.rect.y = y * TILE_SIZE
        self.grid_x = x
        self.grid_y = y
        
        # 动画相关
        self.animation_timer = 0
        self.animation_interval = 200
        self.visible = True
    
    def _get_image(self):
        """根据道具类型获取对应的图片"""
        if self.type == POWERUP_FIRE:
            return self.images["powerup_fire"]
        elif self.type == POWERUP_BOMB:
            return self.images["powerup_bomb"]
        elif self.type == POWERUP_SPEED:
            return self.images["powerup_speed"]
        elif self.type == POWERUP_HEART:
            return self.images["powerup_heart"]
        return self.images["powerup_fire"]
    
    def update(self, current_time):
        """更新道具动画"""
        if current_time - self.animation_timer > self.animation_interval:
            self.animation_timer = current_time
            self.visible = not self.visible
    
    def apply_effect(self, player):
        """应用道具效果到玩家"""
        if self.type == POWERUP_FIRE:
            player.fire_range += 1
            return "火焰范围提升!"
        elif self.type == POWERUP_BOMB:
            player.max_bombs += 1
            return "炸弹数量增加!"
        elif self.type == POWERUP_SPEED:
            player.speed = min(player.speed + 0.5, 6.0)
            return "移动速度提升!"
        elif self.type == POWERUP_HEART:
            player.lives = min(player.lives + 1, 5)
            return "生命值恢复!"
        return ""
    
    @staticmethod
    def get_random_type():
        """随机获取一个道具类型"""
        types = [POWERUP_FIRE, POWERUP_BOMB, POWERUP_SPEED, POWERUP_HEART]
        weights = [30, 30, 25, 15]
        return random.choices(types, weights=weights, k=1)[0]
