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
    DIRS,
    PLAYER_MAX_BOMBS,
    PLAYER_FIRE_RANGE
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
        
        self.speed = ENEMY_SPEED
        self.direction = random.choice(DIRS)
        self.move_timer = 0
        self.move_interval = ENEMY_MOVE_INTERVAL
        
        self.max_bombs = PLAYER_MAX_BOMBS
        self.current_bombs = 0
        self.fire_range = PLAYER_FIRE_RANGE
        
        self.bomb_place_timer = 0
        self.bomb_place_interval = 3000
        self.is_enemy = True
    
    def update(self, current_time, game_map, walls, breakable_walls, bombs, player):
        """更新敌人状态"""
        if current_time - self.move_timer > self.move_interval:
            self.move_timer = current_time
            
            if random.random() < 0.4:
                self._smart_direction(player, game_map, walls, breakable_walls, bombs)
            elif random.random() < 0.3:
                self.direction = random.choice(DIRS)
        
        self._try_move(game_map, walls, breakable_walls, bombs)
        
        should_place_bomb = self._should_place_bomb(current_time, player, game_map, walls, breakable_walls, bombs)
        return should_place_bomb
    
    def _smart_direction(self, player, game_map, walls, breakable_walls, bombs):
        """智能选择方向（追踪玩家或躲避）"""
        player_grid_x = player.grid_x
        player_grid_y = player.grid_y
        
        dx = 0
        dy = 0
        
        if random.random() < 0.6:
            if self.grid_x < player_grid_x:
                dx = 1
            elif self.grid_x > player_grid_x:
                dx = -1
            
            if self.grid_y < player_grid_y:
                dy = 1
            elif self.grid_y > player_grid_y:
                dy = -1
        else:
            if self.grid_x < player_grid_x:
                dx = -1
            elif self.grid_x > player_grid_x:
                dx = 1
            
            if self.grid_y < player_grid_y:
                dy = -1
            elif self.grid_y > player_grid_y:
                dy = 1
        
        possible_dirs = []
        if dx != 0:
            possible_dirs.append((dx, 0))
        if dy != 0:
            possible_dirs.append((0, dy))
        
        if possible_dirs:
            preferred_dir = random.choice(possible_dirs)
            temp_rect = self.rect.copy()
            temp_rect.x += preferred_dir[0] * self.speed
            temp_rect.y += preferred_dir[1] * self.speed
            
            if not self._check_collision(temp_rect, game_map, walls, breakable_walls, bombs):
                self.direction = preferred_dir
                return
        
        self._change_direction(game_map, walls, breakable_walls, bombs)
    
    def _should_place_bomb(self, current_time, player, game_map, walls, breakable_walls, bombs):
        """决定是否应该放置炸弹"""
        if self.current_bombs >= self.max_bombs:
            return False
        
        for bomb in bombs:
            if bomb.grid_x == self.grid_x and bomb.grid_y == self.grid_y:
                return False
        
        if current_time - self.bomb_place_timer < self.bomb_place_interval:
            return False
        
        player_distance = abs(self.grid_x - player.grid_x) + abs(self.grid_y - player.grid_y)
        
        if player_distance <= 3:
            if random.random() < 0.5:
                self.bomb_place_timer = current_time
                return True
        
        for dx, dy in DIRS:
            check_x = self.grid_x + dx
            check_y = self.grid_y + dy
            
            for wall in breakable_walls:
                wall_grid_x = wall.rect.x // TILE_SIZE
                wall_grid_y = wall.rect.y // TILE_SIZE
                if wall_grid_x == check_x and wall_grid_y == check_y:
                    if random.random() < 0.3:
                        self.bomb_place_timer = current_time
                        return True
        
        if random.random() < 0.05:
            self.bomb_place_timer = current_time
            return True
        
        return False
    
    def _try_move(self, game_map, walls, breakable_walls, bombs):
        """尝试移动到当前方向"""
        dx, dy = self.direction
        new_x = self.rect.x + dx * self.speed
        new_y = self.rect.y + dy * self.speed
        
        temp_rect = self.rect.copy()
        temp_rect.x = new_x
        temp_rect.y = new_y
        
        if self._check_collision(temp_rect, game_map, walls, breakable_walls, bombs):
            self._change_direction(game_map, walls, breakable_walls, bombs)
        else:
            self.rect.x = new_x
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
    
    def _change_direction(self, game_map, walls, breakable_walls, bombs):
        """改变移动方向"""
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
