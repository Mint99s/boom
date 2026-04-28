#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
炸弹人游戏主文件
"""

import pygame
import os
import sys
import random

# 导入游戏模块
from constants import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    FPS,
    TILE_SIZE,
    PLAYER_START_X,
    PLAYER_START_Y,
    STATE_START,
    STATE_PLAYING,
    STATE_PAUSED,
    STATE_WIN,
    STATE_LOSE,
    TILE_WALL,
    TILE_BREAKABLE,
    POWERUP_DROP_CHANCE,
    GRAY
)
from player import Player
from bomb import Bomb
from flame import Flame
from wall import Wall, BreakableWall
from enemy import Enemy
from powerup import PowerUp
from game_map import GameMap
from game_ui import GameUI


class BombermanGame:
    """炸弹人游戏主类"""
    
    def __init__(self):
        # 初始化pygame
        pygame.init()
        
        # 设置中文字体支持
        try:
            # 尝试加载系统中文字体
            font_paths = [
                "C:/Windows/Fonts/simhei.ttf",
                "C:/Windows/Fonts/msyh.ttc",
                "C:/Windows/Fonts/simsun.ttc"
            ]
            for font_path in font_paths:
                if os.path.exists(font_path):
                    self.chinese_font = pygame.font.Font(font_path, 32)
                    self.chinese_font_large = pygame.font.Font(font_path, 48)
                    break
            else:
                self.chinese_font = pygame.font.SysFont(None, 32)
                self.chinese_font_large = pygame.font.SysFont(None, 48)
        except:
            self.chinese_font = pygame.font.SysFont(None, 32)
            self.chinese_font_large = pygame.font.SysFont(None, 48)
        
        # 创建游戏窗口
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("炸弹人 - Bomberman")
        
        # 游戏时钟
        self.clock = pygame.time.Clock()
        
        # 加载素材
        self.images = {}
        self._load_images()
        
        # 创建UI
        self.ui = GameUI(self.screen)
        
        # 游戏状态
        self.state = STATE_START
        self.level = 1
        self.score = 0
        
        # 游戏对象
        self.player = None
        self.bombs = pygame.sprite.Group()
        self.flames = pygame.sprite.Group()
        self.walls = pygame.sprite.Group()
        self.breakable_walls = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.powerups = pygame.sprite.Group()
        
        # 地图
        self.game_map = GameMap()
        self.map_data = []
        
        # 消息显示
        self.message = ""
        self.message_timer = 0
        self.message_duration = 2000
    
    def _load_images(self):
        """加载游戏素材"""
        image_dir = os.path.join("assets", "images")
        
        # 需要加载的图片列表
        image_files = [
            "player", "enemy1", "enemy2", "enemy3",
            "bomb", "wall", "breakable_wall", "ground",
            "flame_center", "flame_horizontal", "flame_vertical",
            "flame_left", "flame_right", "flame_up", "flame_down",
            "powerup_fire", "powerup_bomb", "powerup_speed", "powerup_heart"
        ]
        
        for name in image_files:
            path = os.path.join(image_dir, f"{name}.png")
            if os.path.exists(path):
                image = pygame.image.load(path).convert_alpha()
                # 缩放到正确的大小
                if image.get_size() != (TILE_SIZE, TILE_SIZE):
                    image = pygame.transform.scale(image, (TILE_SIZE, TILE_SIZE))
                self.images[name] = image
            else:
                # 创建一个简单的占位图像
                placeholder = pygame.Surface((TILE_SIZE, TILE_SIZE))
                placeholder.fill(GRAY)
                self.images[name] = placeholder
    
    def _init_level(self):
        """初始化关卡"""
        # 清空所有精灵组
        self.bombs.empty()
        self.flames.empty()
        self.walls.empty()
        self.breakable_walls.empty()
        self.enemies.empty()
        self.powerups.empty()
        
        # 生成地图
        self.map_data = self.game_map.generate(self.level)
        
        # 创建墙体
        for y in range(len(self.map_data)):
            for x in range(len(self.map_data[y])):
                tile = self.map_data[y][x]
                if tile == TILE_WALL:
                    wall = Wall(x, y, self.images["wall"])
                    self.walls.add(wall)
                elif tile == TILE_BREAKABLE:
                    wall = BreakableWall(x, y, self.images["breakable_wall"])
                    self.breakable_walls.add(wall)
        
        # 创建玩家
        if self.player is None:
            self.player = Player(PLAYER_START_X, PLAYER_START_Y, self.images["player"])
        else:
            # 保留玩家属性，但重置位置
            self.player.rect.x = PLAYER_START_X * TILE_SIZE
            self.player.rect.y = PLAYER_START_Y * TILE_SIZE
            self.player.grid_x = PLAYER_START_X
            self.player.grid_y = PLAYER_START_Y
            self.player.current_bombs = 0
            self.player.invincible = False
            self.player.visible = True
        
        # 生成敌人
        enemy_count = min(3 + self.level, 8)
        enemy_positions = self.game_map.get_enemy_spawn_positions(enemy_count)
        
        for i, (x, y) in enumerate(enemy_positions):
            enemy_type = (i % 3) + 1
            enemy_image = self.images[f"enemy{enemy_type}"]
            enemy = Enemy(x, y, enemy_image, enemy_type)
            # 随关卡增加敌人速度
            enemy.speed = 1.5 + self.level * 0.2
            self.enemies.add(enemy)
        
        # 显示关卡开始消息
        self._show_message(f"第 {self.level} 关开始!")
    
    def _show_message(self, text):
        """显示消息"""
        self.message = text
        self.message_timer = pygame.time.get_ticks()
    
    def _create_bomb(self):
        """玩家放置炸弹"""
        if not self.player.can_place_bomb():
            return
        
        for bomb in self.bombs:
            if bomb.grid_x == self.player.grid_x and bomb.grid_y == self.player.grid_y:
                return
        
        bomb = Bomb(
            self.player.grid_x,
            self.player.grid_y,
            self.player,
            self.images["bomb"],
            self.player.fire_range,
            pygame.time.get_ticks()
        )
        self.bombs.add(bomb)
        self.player.current_bombs += 1
    
    def _create_enemy_bomb(self, enemy):
        """敌人放置炸弹"""
        if enemy.current_bombs >= enemy.max_bombs:
            return
        
        for bomb in self.bombs:
            if bomb.grid_x == enemy.grid_x and bomb.grid_y == enemy.grid_y:
                return
        
        bomb = Bomb(
            enemy.grid_x,
            enemy.grid_y,
            enemy,
            self.images["bomb"],
            enemy.fire_range,
            pygame.time.get_ticks()
        )
        self.bombs.add(bomb)
        enemy.current_bombs += 1
    
    def _explode_bomb(self, bomb):
        """炸弹爆炸"""
        center_pos, horizontal_positions, vertical_positions, destroyed_walls = \
            bomb.get_explosion_positions(self.map_data, self.walls, self.breakable_walls)
        
        current_time = pygame.time.get_ticks()
        
        flame = Flame(center_pos[0], center_pos[1], Flame.CENTER, self.images, current_time)
        self.flames.add(flame)
        
        for x, y, direction in horizontal_positions:
            flame = Flame(x, y, direction, self.images, current_time)
            self.flames.add(flame)
        
        for x, y, direction in vertical_positions:
            flame = Flame(x, y, direction, self.images, current_time)
            self.flames.add(flame)
        
        for wall in destroyed_walls:
            wall_x = wall.rect.x // TILE_SIZE
            wall_y = wall.rect.y // TILE_SIZE
            if 0 <= wall_y < len(self.map_data) and 0 <= wall_x < len(self.map_data[wall_y]):
                self.map_data[wall_y][wall_x] = 0
            
            if random.random() < POWERUP_DROP_CHANCE:
                powerup_type = PowerUp.get_random_type()
                powerup = PowerUp(wall_x, wall_y, powerup_type, self.images)
                self.powerups.add(powerup)
            
            wall.kill()
            self.score += 10
        
        bomb.kill()
        if hasattr(bomb.owner, 'is_enemy') and bomb.owner.is_enemy:
            bomb.owner.current_bombs -= 1
        elif bomb.owner == self.player:
            self.player.current_bombs -= 1
    
    def _check_collisions(self):
        """检查碰撞"""
        current_time = pygame.time.get_ticks()
        
        # 检查火焰与玩家的碰撞
        for flame in self.flames:
            if self.player.rect.colliderect(flame.rect):
                if self.player.take_damage(current_time):
                    self.state = STATE_LOSE
                    self._show_message("游戏结束!")
                else:
                    self._show_message("你受伤了!")
        
        # 检查火焰与敌人的碰撞
        enemies_hit = pygame.sprite.groupcollide(
            self.enemies, self.flames, True, False
        )
        for enemy in enemies_hit:
            self.score += 50
        
        # 检查玩家与敌人的碰撞
        for enemy in self.enemies:
            if self.player.rect.colliderect(enemy.rect):
                if self.player.take_damage(current_time):
                    self.state = STATE_LOSE
                    self._show_message("游戏结束!")
                else:
                    self._show_message("你受伤了!")
        
        # 检查玩家与道具的碰撞
        powerups_collected = pygame.sprite.spritecollide(
            self.player, self.powerups, True
        )
        for powerup in powerups_collected:
            message = powerup.apply_effect(self.player)
            if message:
                self._show_message(message)
            self.score += 20
    
    def _check_win_condition(self):
        """检查通关条件"""
        if len(self.enemies) == 0:
            self.state = STATE_WIN
            self._show_message(f"恭喜通过第 {self.level} 关!")
    
    def _draw_background(self):
        """绘制背景"""
        # 填充地面
        for y in range(len(self.map_data)):
            for x in range(len(self.map_data[y])):
                self.screen.blit(
                    self.images["ground"],
                    (x * TILE_SIZE, y * TILE_SIZE)
                )
    
    def _draw_message(self):
        """绘制消息"""
        current_time = pygame.time.get_ticks()
        if self.message and current_time - self.message_timer < self.message_duration:
            # 创建半透明背景
            text_surface = self.chinese_font_large.render(self.message, True, (255, 255, 0))
            text_rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
            
            # 绘制背景框
            bg_rect = text_rect.inflate(40, 20)
            bg_surface = pygame.Surface(bg_rect.size)
            bg_surface.set_alpha(180)
            bg_surface.fill((0, 0, 0))
            self.screen.blit(bg_surface, bg_rect)
            
            # 绘制文本
            self.screen.blit(text_surface, text_rect)
    
    def handle_events(self):
        """处理事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                
                if self.state == STATE_PLAYING:
                    if event.key == pygame.K_SPACE:
                        self._create_bomb()
                    elif event.key == pygame.K_p:
                        self.state = STATE_PAUSED
                
                elif self.state == STATE_PAUSED:
                    if event.key == pygame.K_p:
                        self.state = STATE_PLAYING
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                
                if self.state == STATE_START:
                    # 检查开始按钮
                    button_width = 200
                    button_height = 60
                    button_x = SCREEN_WIDTH // 2 - button_width // 2
                    button_y = SCREEN_HEIGHT * 3 // 4
                    
                    button_rect = pygame.Rect(button_x, button_y, button_width, button_height)
                    if button_rect.collidepoint(mouse_pos):
                        self.level = 1
                        self.score = 0
                        self.player = None
                        self._init_level()
                        self.state = STATE_PLAYING
                
                elif self.state == STATE_PAUSED:
                    button_width = 200
                    button_height = 60
                    button_x = SCREEN_WIDTH // 2 - button_width // 2
                    
                    # 继续按钮
                    continue_y = SCREEN_HEIGHT // 2
                    continue_rect = pygame.Rect(button_x, continue_y, button_width, button_height)
                    if continue_rect.collidepoint(mouse_pos):
                        self.state = STATE_PLAYING
                    
                    # 重新开始按钮
                    restart_y = continue_y + button_height + 20
                    restart_rect = pygame.Rect(button_x, restart_y, button_width, button_height)
                    if restart_rect.collidepoint(mouse_pos):
                        self.level = 1
                        self.score = 0
                        self.player = None
                        self._init_level()
                        self.state = STATE_PLAYING
                
                elif self.state == STATE_WIN:
                    button_width = 200
                    button_height = 60
                    button_x = SCREEN_WIDTH // 2 - button_width // 2
                    button_y = SCREEN_HEIGHT * 2 // 3
                    
                    button_rect = pygame.Rect(button_x, button_y, button_width, button_height)
                    if button_rect.collidepoint(mouse_pos):
                        self.level += 1
                        self._init_level()
                        self.state = STATE_PLAYING
                
                elif self.state == STATE_LOSE:
                    button_width = 200
                    button_height = 60
                    button_x = SCREEN_WIDTH // 2 - button_width // 2
                    button_y = SCREEN_HEIGHT * 2 // 3
                    
                    button_rect = pygame.Rect(button_x, button_y, button_width, button_height)
                    if button_rect.collidepoint(mouse_pos):
                        self.level = 1
                        self.score = 0
                        self.player = None
                        self._init_level()
                        self.state = STATE_PLAYING
        
        return True
    
    def update(self):
        """更新游戏状态"""
        current_time = pygame.time.get_ticks()
        
        if self.state == STATE_PLAYING:
            # 获取按键状态
            keys = pygame.key.get_pressed()
            
            # 更新玩家
            self.player.update(current_time, keys, self.map_data, 
                             self.walls, self.breakable_walls, self.bombs)
            
            # 更新炸弹
            for bomb in self.bombs.copy():
                if bomb.update(current_time):
                    self._explode_bomb(bomb)
            
            # 更新火焰
            self.flames.update(current_time)
            
            for enemy in self.enemies:
                should_place_bomb = enemy.update(
                    current_time, self.map_data, self.walls,
                    self.breakable_walls, self.bombs, self.player
                )
                if should_place_bomb:
                    self._create_enemy_bomb(enemy)
            
            # 更新道具动画
            for powerup in self.powerups:
                powerup.update(current_time)
            
            # 检查碰撞
            self._check_collisions()
            
            # 检查通关
            self._check_win_condition()
    
    def draw(self):
        """绘制游戏"""
        mouse_pos = pygame.mouse.get_pos()
        
        if self.state == STATE_START:
            self.ui.draw_start_screen(mouse_pos)
        
        elif self.state == STATE_PLAYING or self.state == STATE_PAUSED:
            # 绘制游戏画面
            self._draw_background()
            
            # 绘制墙体
            self.walls.draw(self.screen)
            self.breakable_walls.draw(self.screen)
            
            # 绘制道具
            for powerup in self.powerups:
                if powerup.visible:
                    self.screen.blit(powerup.image, powerup.rect)
            
            # 绘制炸弹
            self.bombs.draw(self.screen)
            
            # 绘制火焰
            self.flames.draw(self.screen)
            
            # 绘制敌人
            self.enemies.draw(self.screen)
            
            # 绘制玩家
            self.player.draw(self.screen)
            
            # 绘制HUD
            self.ui.draw_hud(self.player, self.level, self.score)
            
            # 绘制消息
            self._draw_message()
            
            # 如果暂停，绘制暂停界面
            if self.state == STATE_PAUSED:
                self.ui.draw_pause_screen(mouse_pos)
        
        elif self.state == STATE_WIN:
            self.ui.draw_win_screen(self.level, self.score, mouse_pos)
        
        elif self.state == STATE_LOSE:
            self.ui.draw_lose_screen(self.level, self.score, mouse_pos)
        
        # 更新显示
        pygame.display.flip()
    
    def run(self):
        """运行游戏主循环"""
        running = True
        
        while running:
            # 控制帧率
            self.clock.tick(FPS)
            
            # 处理事件
            running = self.handle_events()
            
            # 更新游戏状态
            self.update()
            
            # 绘制游戏
            self.draw()
        
        # 退出游戏
        pygame.quit()
        sys.exit()


def main():
    """主函数"""
    game = BombermanGame()
    game.run()


if __name__ == "__main__":
    main()
