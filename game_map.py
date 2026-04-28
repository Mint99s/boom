#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
地图生成类
"""

import random
from constants import (
    MAP_WIDTH,
    MAP_HEIGHT,
    TILE_EMPTY,
    TILE_WALL,
    TILE_BREAKABLE
)


class GameMap:
    """游戏地图类"""
    
    def __init__(self):
        self.width = MAP_WIDTH
        self.height = MAP_HEIGHT
        self.map_data = []
    
    def generate(self, level=1):
        """生成地图
        level: 关卡等级，影响可破坏墙的数量
        """
        self.map_data = []
        
        # 初始化空地图
        for y in range(self.height):
            row = [TILE_EMPTY] * self.width
            self.map_data.append(row)
        
        # 生成边界墙
        for x in range(self.width):
            self.map_data[0][x] = TILE_WALL
            self.map_data[self.height - 1][x] = TILE_WALL
        
        for y in range(self.height):
            self.map_data[y][0] = TILE_WALL
            self.map_data[y][self.width - 1] = TILE_WALL
        
        # 生成内部固定墙（每隔一格）
        for y in range(2, self.height - 2, 2):
            for x in range(2, self.width - 2, 2):
                self.map_data[y][x] = TILE_WALL
        
        # 生成可破坏墙
        breakable_chance = 0.6 + level * 0.05  # 随关卡增加
        
        for y in range(1, self.height - 1):
            for x in range(1, self.width - 1):
                if self.map_data[y][x] == TILE_EMPTY:
                    # 玩家起始位置附近不生成墙
                    if x <= 2 and y <= 2:
                        continue
                    
                    # 随机决定是否生成可破坏墙
                    if random.random() < breakable_chance:
                        self.map_data[y][x] = TILE_BREAKABLE
        
        # 确保玩家起始位置周围是空的
        self._ensure_player_start_area()
        
        return self.map_data
    
    def _ensure_player_start_area(self):
        """确保玩家起始位置周围是空的"""
        # 玩家起始位置 (1, 1)
        start_positions = [
            (1, 1), (2, 1), (1, 2)
        ]
        
        for x, y in start_positions:
            if 0 <= x < self.width and 0 <= y < self.height:
                if self.map_data[y][x] == TILE_BREAKABLE:
                    self.map_data[y][x] = TILE_EMPTY
    
    def get_enemy_spawn_positions(self, count=3):
        """获取敌人生成位置
        确保不在玩家附近，不在墙里
        """
        positions = []
        attempts = 0
        max_attempts = 100
        
        while len(positions) < count and attempts < max_attempts:
            x = random.randint(1, self.width - 2)
            y = random.randint(1, self.height - 2)
            
            # 检查是否是空地
            if self.map_data[y][x] != TILE_EMPTY:
                attempts += 1
                continue
            
            # 检查是否离玩家太近
            if x <= 3 and y <= 3:
                attempts += 1
                continue
            
            # 检查是否已添加
            if (x, y) not in positions:
                positions.append((x, y))
            
            attempts += 1
        
        return positions
    
    def get_tile(self, x, y):
        """获取指定位置的地图块类型"""
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.map_data[y][x]
        return TILE_WALL
    
    def is_walkable(self, x, y):
        """检查指定位置是否可以行走"""
        tile = self.get_tile(x, y)
        return tile == TILE_EMPTY
