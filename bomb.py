#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
炸弹类
"""

import pygame
from constants import TILE_SIZE, BOMB_TIMER


class Bomb(pygame.sprite.Sprite):
    """炸弹类"""
    
    def __init__(self, x, y, owner, image, fire_range, start_time):
        super().__init__()
        self.grid_x = x
        self.grid_y = y
        self.owner = owner
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.x = x * TILE_SIZE
        self.rect.y = y * TILE_SIZE
        self.fire_range = fire_range
        self.start_time = start_time
        self.timer = BOMB_TIMER
        
        # 动画相关
        self.animation_timer = start_time
        self.animation_interval = 200
        self.scale = 1.0
        self.growing = True
        self.original_image = image.copy()
    
    def update(self, current_time):
        """更新炸弹状态"""
        # 检查是否应该爆炸
        if current_time - self.start_time >= self.timer:
            return True
        
        # 跳动动画
        if current_time - self.animation_timer > self.animation_interval:
            self.animation_timer = current_time
            
            if self.growing:
                self.scale = 1.1
                self.growing = False
            else:
                self.scale = 1.0
                self.growing = True
            
            # 缩放图像
            new_size = (int(TILE_SIZE * self.scale), int(TILE_SIZE * self.scale))
            self.image = pygame.transform.scale(self.original_image, new_size)
            # 保持中心位置
            self.rect = self.image.get_rect()
            self.rect.centerx = self.grid_x * TILE_SIZE + TILE_SIZE // 2
            self.rect.centery = self.grid_y * TILE_SIZE + TILE_SIZE // 2
        
        return False
    
    def get_explosion_positions(self, game_map, walls, breakable_walls):
        """
        获取爆炸应该影响的所有位置
        返回: (中心位置列表, 水平方向列表, 垂直方向列表, 可破坏墙列表)
        """
        center_pos = (self.grid_x, self.grid_y)
        horizontal_positions = []
        vertical_positions = []
        destroyed_walls = []
        
        # 四个方向: 左、右、上、下
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        is_horizontal = [True, True, False, False]
        end_directions = [
            Flame.LEFT, Flame.RIGHT,
            Flame.UP, Flame.DOWN
        ]
        middle_directions = [
            Flame.HORIZONTAL, Flame.HORIZONTAL,
            Flame.VERTICAL, Flame.VERTICAL
        ]
        
        for i, (dx, dy) in enumerate(directions):
            for distance in range(1, self.fire_range + 1):
                new_x = self.grid_x + dx * distance
                new_y = self.grid_y + dy * distance
                
                # 检查边界
                if new_x < 0 or new_x >= len(game_map[0]) or \
                   new_y < 0 or new_y >= len(game_map):
                    break
                
                # 检查是否是不可破坏墙
                if game_map[new_y][new_x] == 1:
                    break
                
                # 检查是否是可破坏墙
                is_breakable = False
                for wall in breakable_walls:
                    if wall.rect.x // TILE_SIZE == new_x and \
                       wall.rect.y // TILE_SIZE == new_y:
                        is_breakable = True
                        destroyed_walls.append(wall)
                        break
                
                if is_breakable:
                    # 可破坏墙会被摧毁，爆炸在此停止
                    break
                
                # 添加到火焰位置
                if distance == self.fire_range:
                    # 最远的一个使用端点方向
                    if is_horizontal[i]:
                        horizontal_positions.append((new_x, new_y, end_directions[i]))
                    else:
                        vertical_positions.append((new_x, new_y, end_directions[i]))
                else:
                    # 中间的使用中间方向
                    if is_horizontal[i]:
                        horizontal_positions.append((new_x, new_y, middle_directions[i]))
                    else:
                        vertical_positions.append((new_x, new_y, middle_directions[i]))
        
        return center_pos, horizontal_positions, vertical_positions, destroyed_walls


# 在这里导入Flame以避免循环导入
from flame import Flame
