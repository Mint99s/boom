#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
敌人类
"""

import pygame
import random
from constants import (
    TILE_SIZE,
    MAP_WIDTH,
    MAP_HEIGHT,
    ENEMY_SPEED,
    ENEMY_MOVE_INTERVAL,
    DIRS
)


class Enemy(pygame.sprite.Sprite):
    """敌人类"""
    
    def __init__(self, x, y, image, enemy_type=1):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.x = x * TILE_SIZE
        self.rect.y = y * TILE_SIZE
        self.grid_x = x
        self.grid_y = y
        self.type = enemy_type
        
        # 移动相关
        self.speed = ENEMY_SPEED
        self.direction = random.choice(DIRS)
        self.move_timer = 0
        self.move_interval = ENEMY_MOVE_INTERVAL
        self.is_moving = False
        
        # 碰撞检测的偏移量（稍微小一点以避免卡住）
        self.collision_offset = 4
    
    def update(self, current_time, game_map, walls, breakable_walls, bombs, player):
        """更新敌人状态"""
        # 定时改变方向
        if current_time - self.move_timer > self.move_interval:
            self.move_timer = current_time
            
            # 有一定概率改变方向
            if random.random() < 0.3:
                self.direction = random.choice(DIRS)
        
        # 尝试移动
        self._try_move(game_map, walls, breakable_walls, bombs)
    
    def _try_move(self, game_map, walls, breakable_walls, bombs):
        """尝试移动到当前方向"""
        dx, dy = self.direction
        new_x = self.rect.x + dx * self.speed
        new_y = self.rect.y + dy * self.speed
        
        # 创建临时矩形用于碰撞检测
        temp_rect = self.rect.copy()
        temp_rect.x = new_x
        temp_rect.y = new_y
        
        # 检查碰撞
        if self._check_collision(temp_rect, game_map, walls, breakable_walls, bombs):
            # 碰到障碍物，改变方向
            self._change_direction(game_map, walls, breakable_walls, bombs)
        else:
            # 可以移动
            self.rect.x = new_x
            self.rect.y = new_y
            
            # 更新网格位置（当完全在一个格子中时）
            if self.rect.x % TILE_SIZE == 0 and self.rect.y % TILE_SIZE == 0:
                self.grid_x = self.rect.x // TILE_SIZE
                self.grid_y = self.rect.y // TILE_SIZE
    
    def _check_collision(self, rect, game_map, walls, breakable_walls, bombs):
        """检查碰撞"""
        # 检查地图边界
        if rect.left < 0 or rect.right > MAP_WIDTH * TILE_SIZE or \
           rect.top < 0 or rect.bottom > MAP_HEIGHT * TILE_SIZE:
            return True
        
        # 检查与墙的碰撞
        for wall in walls:
            if rect.colliderect(wall.rect):
                return True
        
        # 检查与可破坏墙的碰撞
        for wall in breakable_walls:
            if rect.colliderect(wall.rect):
                return True
        
        # 检查与炸弹的碰撞
        for bomb in bombs:
            bomb_rect = pygame.Rect(
                bomb.grid_x * TILE_SIZE,
                bomb.grid_y * TILE_SIZE,
                TILE_SIZE,
                TILE_SIZE
            )
            if rect.colliderect(bomb_rect):
                return True
        
        return False
    
    def _change_direction(self, game_map, walls, breakable_walls, bombs):
        """改变移动方向"""
        # 获取所有可行的方向
        possible_dirs = []
        
        for d in DIRS:
            dx, dy = d
            temp_rect = self.rect.copy()
            temp_rect.x += dx * self.speed
            temp_rect.y += dy * self.speed
            
            if not self._check_collision(temp_rect, game_map, walls, breakable_walls, bombs):
                possible_dirs.append(d)
        
        if possible_dirs:
            self.direction = random.choice(possible_dirs)
        else:
            # 如果没有可行方向，保持当前方向（可能被卡住）
            pass
