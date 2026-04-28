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
        
        self.speed = PLAYER_SPEED
        self.max_bombs = PLAYER_MAX_BOMBS
        self.current_bombs = 0
        self.fire_range = PLAYER_FIRE_RANGE
        self.lives = PLAYER_LIVES
        
        self.dx = 0
        self.dy = 0
        
        self.invincible = False
        self.invincible_timer = 0
        self.invincible_duration = 2000
        
        self.visible = True
        self.blink_timer = 0
        self.blink_interval = 100
        
        self.is_enemy = False
    
    def update(self, current_time, keys, game_map, walls, breakable_walls, bombs):
        """更新玩家状态"""
        if self.invincible:
            if current_time - self.invincible_timer > self.invincible_duration:
                self.invincible = False
                self.visible = True
            else:
                if current_time - self.blink_timer > self.blink_interval:
                    self.blink_timer = current_time
                    self.visible = not self.visible
        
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
        
        self._try_move(game_map, walls, breakable_walls, bombs)
    
    def _try_move(self, game_map, walls, breakable_walls, bombs):
        """尝试移动"""
        if self.dx != 0 and self.dy != 0:
            original_x = self.rect.x
            original_y = self.rect.y
            
            new_x = original_x + self.dx
            temp_rect_x = self.rect.copy()
            temp_rect_x.x = new_x
            
            new_y = original_y + self.dy
            temp_rect_y = self.rect.copy()
            temp_rect_y.y = new_y
            
            can_move_x = not self._check_collision(temp_rect_x, game_map, walls, breakable_walls, bombs)
            can_move_y = not self._check_collision(temp_rect_y, game_map, walls, breakable_walls, bombs)
            
            if can_move_x:
                self.rect.x = new_x
            if can_move_y:
                self.rect.y = new_y
        else:
            if self.dx != 0:
                new_x = self.rect.x + self.dx
                temp_rect = self.rect.copy()
                temp_rect.x = new_x
                
                if not self._check_collision(temp_rect, game_map, walls, breakable_walls, bombs):
                    self.rect.x = new_x
            
            if self.dy != 0:
                new_y = self.rect.y + self.dy
                temp_rect = self.rect.copy()
                temp_rect.y = new_y
                
                if not self._check_collision(temp_rect, game_map, walls, breakable_walls, bombs):
                    self.rect.y = new_y
        
        self.grid_x = self.rect.centerx // TILE_SIZE
        self.grid_y = self.rect.centery // TILE_SIZE
    
    def _check_collision(self, rect, game_map, walls, breakable_walls, bombs):
        """检查碰撞"""
        if rect.left < 0 or rect.right > MAP_WIDTH * TILE_SIZE or \
           rect.top < 0 or rect.bottom > MAP_HEIGHT * TILE_SIZE:
            return True
        
        for wall in walls:
            if rect.colliderect(wall.rect):
                return True
        
        for wall in breakable_walls:
            if rect.colliderect(wall.rect):
                return True
        
        for bomb in bombs:
            bomb_rect = pygame.Rect(
                bomb.grid_x * TILE_SIZE,
                bomb.grid_y * TILE_SIZE,
                TILE_SIZE,
                TILE_SIZE
            )
            
            if rect.colliderect(bomb_rect):
                current_grid_x = self.rect.centerx // TILE_SIZE
                current_grid_y = self.rect.centery // TILE_SIZE
                
                new_grid_x = rect.centerx // TILE_SIZE
                new_grid_y = rect.centery // TILE_SIZE
                
                current_in_bomb = (current_grid_x == bomb.grid_x and current_grid_y == bomb.grid_y)
                new_in_bomb = (new_grid_x == bomb.grid_x and new_grid_y == bomb.grid_y)
                
                if not current_in_bomb and new_in_bomb:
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
        
        self.invincible = True
        self.invincible_timer = current_time
        return False
    
    def draw(self, surface):
        """绘制玩家"""
        if self.visible or not self.invincible:
            surface.blit(self.image, self.rect)
