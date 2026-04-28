#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
玩家类
"""

import pygame
from constants import (
    TILE_SIZE,
    MAP_WIDTH,
    MAP_HEIGHT,
    PLAYER_SPEED,
    PLAYER_MAX_BOMBS,
    PLAYER_FIRE_RANGE,
    PLAYER_LIVES
)


class Player(pygame.sprite.Sprite):
    """玩家类"""
    
    def __init__(self, x, y, image):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.x = x * TILE_SIZE
        self.rect.y = y * TILE_SIZE
        self.grid_x = x
        self.grid_y = y
        
        # 玩家属性
        self.speed = PLAYER_SPEED
        self.max_bombs = PLAYER_MAX_BOMBS
        self.current_bombs = 0
        self.fire_range = PLAYER_FIRE_RANGE
        self.lives = PLAYER_LIVES
        
        # 移动状态
        self.dx = 0
        self.dy = 0
        
        # 无敌时间（受伤后短暂无敌）
        self.invincible = False
        self.invincible_timer = 0
        self.invincible_duration = 2000
        
        # 闪烁效果
        self.visible = True
        self.blink_timer = 0
        self.blink_interval = 100
    
    def update(self, current_time, keys, game_map, walls, breakable_walls, bombs):
        """更新玩家状态"""
        # 处理无敌状态
        if self.invincible:
            if current_time - self.invincible_timer > self.invincible_duration:
                self.invincible = False
                self.visible = True
            else:
                # 闪烁效果
                if current_time - self.blink_timer > self.blink_interval:
                    self.blink_timer = current_time
                    self.visible = not self.visible
        
        # 处理移动输入
        self.dx = 0
        self.dy = 0
        
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.dx = -self.speed
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.dx = self.speed
        
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.dy = -self.speed
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.dy = self.speed
        
        # 尝试移动
        self._try_move(game_map, walls, breakable_walls, bombs)
    
    def _try_move(self, game_map, walls, breakable_walls, bombs):
        """尝试移动"""
        # 水平移动
        if self.dx != 0:
            new_x = self.rect.x + self.dx
            temp_rect = self.rect.copy()
            temp_rect.x = new_x
            
            if not self._check_collision(temp_rect, game_map, walls, breakable_walls, bombs):
                self.rect.x = new_x
        
        # 垂直移动
        if self.dy != 0:
            new_y = self.rect.y + self.dy
            temp_rect = self.rect.copy()
            temp_rect.y = new_y
            
            if not self._check_collision(temp_rect, game_map, walls, breakable_walls, bombs):
                self.rect.y = new_y
        
        # 更新网格位置
        self.grid_x = (self.rect.x + TILE_SIZE // 2) // TILE_SIZE
        self.grid_y = (self.rect.y + TILE_SIZE // 2) // TILE_SIZE
    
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
        
        # 检查与炸弹的碰撞（但允许离开自己放置的炸弹）
        for bomb in bombs:
            bomb_rect = pygame.Rect(
                bomb.grid_x * TILE_SIZE,
                bomb.grid_y * TILE_SIZE,
                TILE_SIZE,
                TILE_SIZE
            )
            # 只有当玩家不在炸弹所在格子时才阻止移动
            if rect.colliderect(bomb_rect):
                # 检查玩家当前是否在这个炸弹格子里
                current_in_bomb = (
                    self.grid_x == bomb.grid_x and 
                    self.grid_y == bomb.grid_y
                )
                if not current_in_bomb:
                    return True
        
        return False
    
    def can_place_bomb(self):
        """检查是否可以放置炸弹"""
        return self.current_bombs < self.max_bombs
    
    def take_damage(self, current_time):
        """玩家受到伤害"""
        if self.invincible:
            return False
        
        self.lives -= 1
        if self.lives <= 0:
            return True
        
        # 进入无敌状态
        self.invincible = True
        self.invincible_timer = current_time
        return False
    
    def draw(self, surface):
        """绘制玩家"""
        if self.visible or not self.invincible:
            surface.blit(self.image, self.rect)
