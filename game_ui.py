#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
游戏界面类
包含开始界面、暂停界面、通关界面、失败界面
"""

import pygame
from constants import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    WHITE,
    BLACK,
    RED,
    GREEN,
    BLUE,
    YELLOW,
    GRAY,
    DARK_GRAY
)


class GameUI:
    """游戏界面类"""
    
    def __init__(self, screen):
        self.screen = screen
        self.width = SCREEN_WIDTH
        self.height = SCREEN_HEIGHT
        
        # 尝试加载字体
        try:
            self.font_large = pygame.font.Font(None, 64)
            self.font_medium = pygame.font.Font(None, 48)
            self.font_small = pygame.font.Font(None, 32)
        except:
            # 如果无法加载字体，使用系统默认
            self.font_large = pygame.font.SysFont(None, 64)
            self.font_medium = pygame.font.SysFont(None, 48)
            self.font_small = pygame.font.SysFont(None, 32)
    
    def draw_text(self, text, font, color, x, y, center=True):
        """绘制文本"""
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        
        if center:
            text_rect.center = (x, y)
        else:
            text_rect.topleft = (x, y)
        
        self.screen.blit(text_surface, text_rect)
    
    def draw_button(self, text, x, y, width, height, color, hover_color, mouse_pos):
        """绘制按钮并返回是否被点击"""
        button_rect = pygame.Rect(x, y, width, height)
        
        # 检查鼠标是否在按钮上
        if button_rect.collidepoint(mouse_pos):
            pygame.draw.rect(self.screen, hover_color, button_rect)
            is_hovered = True
        else:
            pygame.draw.rect(self.screen, color, button_rect)
            is_hovered = False
        
        # 绘制按钮边框
        pygame.draw.rect(self.screen, WHITE, button_rect, 2)
        
        # 绘制按钮文本
        self.draw_text(text, self.font_medium, WHITE, 
                      x + width // 2, y + height // 2)
        
        return is_hovered
    
    def draw_start_screen(self, mouse_pos):
        """绘制开始界面"""
        # 背景
        self.screen.fill(DARK_GRAY)
        
        # 标题
        self.draw_text("BOMBERMAN", self.font_large, YELLOW,
                      self.width // 2, self.height // 4)
        
        self.draw_text("炸弹人", self.font_medium, WHITE,
                      self.width // 2, self.height // 4 + 60)
        
        # 操作说明
        self.draw_text("操作说明:", self.font_small, WHITE,
                      self.width // 2, self.height // 2 - 40)
        self.draw_text("方向键 / WASD - 移动", self.font_small, WHITE,
                      self.width // 2, self.height // 2)
        self.draw_text("空格键 - 放置炸弹", self.font_small, WHITE,
                      self.width // 2, self.height // 2 + 30)
        self.draw_text("P键 - 暂停", self.font_small, WHITE,
                      self.width // 2, self.height // 2 + 60)
        
        # 开始按钮
        button_width = 200
        button_height = 60
        button_x = self.width // 2 - button_width // 2
        button_y = self.height * 3 // 4
        
        is_hovered = self.draw_button(
            "开始游戏", button_x, button_y, button_width, button_height,
            GREEN, (0, 200, 0), mouse_pos
        )
        
        return is_hovered
    
    def draw_pause_screen(self, mouse_pos):
        """绘制暂停界面"""
        # 半透明背景
        pause_surface = pygame.Surface((self.width, self.height))
        pause_surface.set_alpha(200)
        pause_surface.fill(BLACK)
        self.screen.blit(pause_surface, (0, 0))
        
        # 暂停文本
        self.draw_text("游戏暂停", self.font_large, WHITE,
                      self.width // 2, self.height // 3)
        
        # 继续按钮
        button_width = 200
        button_height = 60
        button_x = self.width // 2 - button_width // 2
        button_y = self.height // 2
        
        continue_hovered = self.draw_button(
            "继续游戏", button_x, button_y, button_width, button_height,
            GREEN, (0, 200, 0), mouse_pos
        )
        
        # 重新开始按钮
        restart_y = button_y + button_height + 20
        restart_hovered = self.draw_button(
            "重新开始", button_x, restart_y, button_width, button_height,
            BLUE, (0, 100, 255), mouse_pos
        )
        
        return continue_hovered, restart_hovered
    
    def draw_win_screen(self, level, score, mouse_pos):
        """绘制通关界面"""
        # 背景
        self.screen.fill(DARK_GRAY)
        
        # 庆祝文本
        self.draw_text("恭喜通关!", self.font_large, GREEN,
                      self.width // 2, self.height // 4)
        
        self.draw_text(f"第 {level} 关完成!", self.font_medium, YELLOW,
                      self.width // 2, self.height // 4 + 70)
        
        self.draw_text(f"得分: {score}", self.font_medium, WHITE,
                      self.width // 2, self.height // 2)
        
        # 下一关按钮
        button_width = 200
        button_height = 60
        button_x = self.width // 2 - button_width // 2
        button_y = self.height * 2 // 3
        
        next_hovered = self.draw_button(
            "下一关", button_x, button_y, button_width, button_height,
            GREEN, (0, 200, 0), mouse_pos
        )
        
        return next_hovered
    
    def draw_lose_screen(self, level, score, mouse_pos):
        """绘制失败界面"""
        # 背景
        self.screen.fill(DARK_GRAY)
        
        # 失败文本
        self.draw_text("游戏结束", self.font_large, RED,
                      self.width // 2, self.height // 4)
        
        self.draw_text(f"到达第 {level} 关", self.font_medium, WHITE,
                      self.width // 2, self.height // 4 + 70)
        
        self.draw_text(f"最终得分: {score}", self.font_medium, YELLOW,
                      self.width // 2, self.height // 2)
        
        # 重新开始按钮
        button_width = 200
        button_height = 60
        button_x = self.width // 2 - button_width // 2
        button_y = self.height * 2 // 3
        
        restart_hovered = self.draw_button(
            "重新开始", button_x, button_y, button_width, button_height,
            RED, (200, 0, 0), mouse_pos
        )
        
        return restart_hovered
    
    def draw_hud(self, player, level, score, time_left=None):
        """绘制游戏状态面板"""
        # HUD背景
        hud_rect = pygame.Rect(0, SCREEN_HEIGHT - 60, SCREEN_WIDTH, 60)
        pygame.draw.rect(self.screen, DARK_GRAY, hud_rect)
        pygame.draw.line(self.screen, WHITE, (0, SCREEN_HEIGHT - 60), 
                        (SCREEN_WIDTH, SCREEN_HEIGHT - 60), 2)
        
        # 生命值
        hearts = "".join(["\u2665" for _ in range(player.lives)])
        self.draw_text(f"生命: {hearts}", self.font_small, RED,
                      80, SCREEN_HEIGHT - 30, center=False)
        
        # 炸弹数量
        self.draw_text(f"炸弹: {player.current_bombs}/{player.max_bombs}", 
                      self.font_small, BLUE,
                      250, SCREEN_HEIGHT - 30, center=False)
        
        # 火焰范围
        self.draw_text(f"火力: {player.fire_range}", self.font_small, YELLOW,
                      420, SCREEN_HEIGHT - 30, center=False)
        
        # 关卡
        self.draw_text(f"第 {level} 关", self.font_small, GREEN,
                      550, SCREEN_HEIGHT - 30, center=False)
        
        # 得分
        self.draw_text(f"得分: {score}", self.font_small, WHITE,
                      680, SCREEN_HEIGHT - 30, center=False)
        
        # 移动速度显示
        speed_text = f"速度: {player.speed:.1f}"
        self.draw_text(speed_text, self.font_small, (0, 255, 255),
                      SCREEN_WIDTH - 100, SCREEN_HEIGHT - 30, center=False)
