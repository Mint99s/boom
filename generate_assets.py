#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
游戏素材生成器
生成炸弹人游戏所需的所有PNG素材图片
"""

import os
import sys
from PIL import Image, ImageDraw, ImageFont

# 游戏常量
TILE_SIZE = 48
IMAGES_DIR = "assets/images"

# 颜色定义
COLORS = {
    'player': (0, 128, 255),
    'player_outline': (0, 64, 128),
    'enemy1': (255, 0, 0),
    'enemy2': (255, 128, 0),
    'enemy3': (128, 0, 255),
    'enemy_outline': (64, 0, 0),
    'bomb': (50, 50, 50),
    'bomb_highlight': (80, 80, 80),
    'fuse': (200, 100, 0),
    'flame': (255, 100, 0),
    'flame_hot': (255, 200, 0),
    'flame_core': (255, 255, 0),
    'wall': (100, 100, 100),
    'wall_highlight': (140, 140, 140),
    'wall_shadow': (60, 60, 60),
    'breakable_wall': (139, 90, 43),
    'breakable_highlight': (180, 120, 60),
    'breakable_shadow': (100, 60, 20),
    'ground': (34, 139, 34),
    'ground_light': (50, 160, 50),
    'powerup_fire': (255, 0, 0),
    'powerup_bomb': (0, 0, 255),
    'powerup_speed': (0, 255, 0),
    'powerup_heart': (255, 0, 128),
}


def ensure_dir():
    """确保图像目录存在"""
    if not os.path.exists(IMAGES_DIR):
        os.makedirs(IMAGES_DIR)


def draw_player():
    """绘制玩家角色"""
    img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # 身体
    body_margin = 6
    draw.ellipse(
        [body_margin, body_margin, TILE_SIZE - body_margin, TILE_SIZE - body_margin],
        fill=COLORS['player'],
        outline=COLORS['player_outline'],
        width=2
    )
    
    # 眼睛
    eye_size = 8
    eye_y = TILE_SIZE // 2 - 5
    draw.ellipse(
        [TILE_SIZE // 3 - eye_size // 2, eye_y, 
         TILE_SIZE // 3 + eye_size // 2, eye_y + eye_size],
        fill=(255, 255, 255)
    )
    draw.ellipse(
        [2 * TILE_SIZE // 3 - eye_size // 2, eye_y, 
         2 * TILE_SIZE // 3 + eye_size // 2, eye_y + eye_size],
        fill=(255, 255, 255)
    )
    
    # 瞳孔
    pupil_size = 4
    draw.ellipse(
        [TILE_SIZE // 3, eye_y + 2, 
         TILE_SIZE // 3 + pupil_size, eye_y + 2 + pupil_size],
        fill=(0, 0, 0)
    )
    draw.ellipse(
        [2 * TILE_SIZE // 3, eye_y + 2, 
         2 * TILE_SIZE // 3 + pupil_size, eye_y + 2 + pupil_size],
        fill=(0, 0, 0)
    )
    
    # 微笑
    draw.arc(
        [TILE_SIZE // 4, TILE_SIZE // 2 + 5, 
         3 * TILE_SIZE // 4, 3 * TILE_SIZE // 4],
        start=0, end=180,
        fill=(0, 0, 0), width=2
    )
    
    img.save(os.path.join(IMAGES_DIR, "player.png"))


def draw_enemies():
    """绘制敌人角色（3种不同颜色）"""
    colors = [
        (COLORS['enemy1'], COLORS['enemy_outline']),
        (COLORS['enemy2'], (128, 64, 0)),
        (COLORS['enemy3'], (64, 0, 128))
    ]
    
    for i, (body_color, outline_color) in enumerate(colors, 1):
        img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # 身体（更圆一点）
        body_margin = 8
        draw.ellipse(
            [body_margin, body_margin + 4, 
             TILE_SIZE - body_margin, TILE_SIZE - body_margin],
            fill=body_color,
            outline=outline_color,
            width=2
        )
        
        # 眼睛（邪恶的小眼睛）
        eye_size = 6
        eye_y = TILE_SIZE // 2 - 2
        
        # 左眼
        draw.ellipse(
            [TILE_SIZE // 3 - eye_size - 2, eye_y, 
             TILE_SIZE // 3 - 2, eye_y + eye_size],
            fill=(255, 255, 255)
        )
        draw.ellipse(
            [TILE_SIZE // 3 - eye_size, eye_y + 2, 
             TILE_SIZE // 3, eye_y + 2 + 3],
            fill=(0, 0, 0)
        )
        
        # 右眼
        draw.ellipse(
            [2 * TILE_SIZE // 3 + 2, eye_y, 
             2 * TILE_SIZE // 3 + eye_size + 2, eye_y + eye_size],
            fill=(255, 255, 255)
        )
        draw.ellipse(
            [2 * TILE_SIZE // 3 + 2, eye_y + 2, 
             2 * TILE_SIZE // 3 + 2 + 3, eye_y + 2 + 3],
            fill=(0, 0, 0)
        )
        
        # 嘴巴（锯齿状的邪恶笑容）
        mouth_y = TILE_SIZE * 3 // 4 - 4
        points = []
        for x in range(TILE_SIZE // 4, 3 * TILE_SIZE // 4 + 1, 6):
            points.append((x, mouth_y))
            points.append((x + 3, mouth_y - 6))
        if points:
            points.append((3 * TILE_SIZE // 4, mouth_y))
            draw.polygon(points, fill=(0, 0, 0))
        
        img.save(os.path.join(IMAGES_DIR, f"enemy{i}.png"))


def draw_bomb():
    """绘制炸弹"""
    img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # 炸弹主体
    margin = 10
    draw.ellipse(
        [margin, margin + 4, TILE_SIZE - margin, TILE_SIZE - margin],
        fill=COLORS['bomb'],
        outline=(30, 30, 30),
        width=2
    )
    
    # 高光
    draw.ellipse(
        [margin + 5, margin + 8, margin + 15, margin + 18],
        fill=COLORS['bomb_highlight']
    )
    
    # 引信
    fuse_start_x = TILE_SIZE // 2
    fuse_start_y = margin + 4
    draw.line(
        [(fuse_start_x, fuse_start_y), 
         (fuse_start_x + 5, fuse_start_y - 8),
         (fuse_start_x, fuse_start_y - 14)],
        fill=COLORS['fuse'], width=3
    )
    
    # 火花
    spark_color = (255, 255, 0)
    spark_x = fuse_start_x
    spark_y = fuse_start_y - 14
    draw.ellipse(
        [spark_x - 4, spark_y - 4, spark_x + 4, spark_y + 4],
        fill=spark_color
    )
    draw.ellipse(
        [spark_x - 2, spark_y - 2, spark_x + 2, spark_y + 2],
        fill=(255, 200, 0)
    )
    
    img.save(os.path.join(IMAGES_DIR, "bomb.png"))


def draw_flame():
    """绘制火焰（中心和四个方向）"""
    # 中心火焰
    img_center = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img_center)
    
    margin = 4
    # 外层
    draw.ellipse(
        [margin, margin, TILE_SIZE - margin, TILE_SIZE - margin],
        fill=COLORS['flame']
    )
    # 中层
    draw.ellipse(
        [margin + 6, margin + 6, TILE_SIZE - margin - 6, TILE_SIZE - margin - 6],
        fill=COLORS['flame_hot']
    )
    # 核心
    draw.ellipse(
        [margin + 12, margin + 12, TILE_SIZE - margin - 12, TILE_SIZE - margin - 12],
        fill=COLORS['flame_core']
    )
    
    img_center.save(os.path.join(IMAGES_DIR, "flame_center.png"))
    
    # 水平火焰
    img_h = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img_h)
    
    # 左右延伸的火焰
    draw.rectangle(
        [0, margin + 8, TILE_SIZE, TILE_SIZE - margin - 8],
        fill=COLORS['flame']
    )
    draw.rectangle(
        [4, margin + 12, TILE_SIZE - 4, TILE_SIZE - margin - 12],
        fill=COLORS['flame_hot']
    )
    draw.rectangle(
        [8, margin + 16, TILE_SIZE - 8, TILE_SIZE - margin - 16],
        fill=COLORS['flame_core']
    )
    
    img_h.save(os.path.join(IMAGES_DIR, "flame_horizontal.png"))
    
    # 垂直火焰
    img_v = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img_v)
    
    # 上下延伸的火焰
    draw.rectangle(
        [margin + 8, 0, TILE_SIZE - margin - 8, TILE_SIZE],
        fill=COLORS['flame']
    )
    draw.rectangle(
        [margin + 12, 4, TILE_SIZE - margin - 12, TILE_SIZE - 4],
        fill=COLORS['flame_hot']
    )
    draw.rectangle(
        [margin + 16, 8, TILE_SIZE - margin - 16, TILE_SIZE - 8],
        fill=COLORS['flame_core']
    )
    
    img_v.save(os.path.join(IMAGES_DIR, "flame_vertical.png"))
    
    # 左端火焰
    img_left = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img_left)
    
    # 右端圆角（火焰末端）
    draw.rectangle(
        [0, margin + 8, TILE_SIZE - margin, TILE_SIZE - margin - 8],
        fill=COLORS['flame']
    )
    draw.ellipse(
        [0, margin + 8, margin * 2, TILE_SIZE - margin - 8],
        fill=COLORS['flame']
    )
    draw.rectangle(
        [8, margin + 12, TILE_SIZE - margin - 4, TILE_SIZE - margin - 12],
        fill=COLORS['flame_hot']
    )
    draw.ellipse(
        [4, margin + 12, margin + 12, TILE_SIZE - margin - 12],
        fill=COLORS['flame_hot']
    )
    
    img_left.save(os.path.join(IMAGES_DIR, "flame_left.png"))
    
    # 右端火焰
    img_right = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img_right)
    
    draw.rectangle(
        [margin, margin + 8, TILE_SIZE, TILE_SIZE - margin - 8],
        fill=COLORS['flame']
    )
    draw.ellipse(
        [TILE_SIZE - margin * 2, margin + 8, TILE_SIZE, TILE_SIZE - margin - 8],
        fill=COLORS['flame']
    )
    draw.rectangle(
        [margin + 4, margin + 12, TILE_SIZE - 8, TILE_SIZE - margin - 12],
        fill=COLORS['flame_hot']
    )
    draw.ellipse(
        [TILE_SIZE - margin - 12, margin + 12, TILE_SIZE - 4, TILE_SIZE - margin - 12],
        fill=COLORS['flame_hot']
    )
    
    img_right.save(os.path.join(IMAGES_DIR, "flame_right.png"))
    
    # 上端火焰
    img_up = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img_up)
    
    draw.rectangle(
        [margin + 8, margin, TILE_SIZE - margin - 8, TILE_SIZE],
        fill=COLORS['flame']
    )
    draw.ellipse(
        [margin + 8, 0, TILE_SIZE - margin - 8, margin * 2],
        fill=COLORS['flame']
    )
    draw.rectangle(
        [margin + 12, margin + 4, TILE_SIZE - margin - 12, TILE_SIZE - 8],
        fill=COLORS['flame_hot']
    )
    draw.ellipse(
        [margin + 12, 4, TILE_SIZE - margin - 12, margin + 12],
        fill=COLORS['flame_hot']
    )
    
    img_up.save(os.path.join(IMAGES_DIR, "flame_up.png"))
    
    # 下端火焰
    img_down = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img_down)
    
    draw.rectangle(
        [margin + 8, 0, TILE_SIZE - margin - 8, TILE_SIZE - margin],
        fill=COLORS['flame']
    )
    draw.ellipse(
        [margin + 8, TILE_SIZE - margin * 2, TILE_SIZE - margin - 8, TILE_SIZE],
        fill=COLORS['flame']
    )
    draw.rectangle(
        [margin + 12, 8, TILE_SIZE - margin - 12, TILE_SIZE - margin - 4],
        fill=COLORS['flame_hot']
    )
    draw.ellipse(
        [margin + 12, TILE_SIZE - margin - 12, TILE_SIZE - margin - 12, TILE_SIZE - 4],
        fill=COLORS['flame_hot']
    )
    
    img_down.save(os.path.join(IMAGES_DIR, "flame_down.png"))


def draw_walls():
    """绘制墙体（不可破坏和可破坏）"""
    # 不可破坏墙（石墙）
    img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # 砖块模式
    brick_w = TILE_SIZE // 2
    brick_h = TILE_SIZE // 2
    
    # 第一层砖
    draw.rectangle([0, 0, brick_w - 1, brick_h - 1], 
                   fill=COLORS['wall'], outline=COLORS['wall_shadow'])
    draw.rectangle([brick_w, 0, TILE_SIZE, brick_h - 1], 
                   fill=COLORS['wall'], outline=COLORS['wall_shadow'])
    
    # 第二层砖（错开）
    draw.rectangle([0, brick_h, brick_w - 1, TILE_SIZE], 
                   fill=COLORS['wall'], outline=COLORS['wall_shadow'])
    draw.rectangle([brick_w, brick_h, TILE_SIZE, TILE_SIZE], 
                   fill=COLORS['wall'], outline=COLORS['wall_shadow'])
    
    # 高光效果
    draw.line([2, 2, brick_w - 3, 2], fill=COLORS['wall_highlight'])
    draw.line([brick_w + 2, 2, TILE_SIZE - 3, 2], fill=COLORS['wall_highlight'])
    draw.line([2, brick_h + 2, brick_w - 3, brick_h + 2], fill=COLORS['wall_highlight'])
    draw.line([brick_w + 2, brick_h + 2, TILE_SIZE - 3, brick_h + 2], fill=COLORS['wall_highlight'])
    
    img.save(os.path.join(IMAGES_DIR, "wall.png"))
    
    # 可破坏墙（砖墙）
    img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # 砖块模式（更像红砖）
    # 第一层砖
    draw.rectangle([0, 0, brick_w - 1, brick_h - 1], 
                   fill=COLORS['breakable_wall'], outline=COLORS['breakable_shadow'])
    draw.rectangle([brick_w, 0, TILE_SIZE, brick_h - 1], 
                   fill=COLORS['breakable_wall'], outline=COLORS['breakable_shadow'])
    
    # 第二层砖（错开）
    draw.rectangle([0, brick_h, brick_w - 1, TILE_SIZE], 
                   fill=COLORS['breakable_wall'], outline=COLORS['breakable_shadow'])
    draw.rectangle([brick_w, brick_h, TILE_SIZE, TILE_SIZE], 
                   fill=COLORS['breakable_wall'], outline=COLORS['breakable_shadow'])
    
    # 高光效果
    draw.line([2, 2, brick_w - 3, 2], fill=COLORS['breakable_highlight'])
    draw.line([brick_w + 2, 2, TILE_SIZE - 3, 2], fill=COLORS['breakable_highlight'])
    draw.line([2, brick_h + 2, brick_w - 3, brick_h + 2], fill=COLORS['breakable_highlight'])
    draw.line([brick_w + 2, brick_h + 2, TILE_SIZE - 3, brick_h + 2], fill=COLORS['breakable_highlight'])
    
    # 添加一些纹理线
    draw.line([brick_w // 2, 2, brick_w // 2, brick_h - 3], fill=COLORS['breakable_shadow'])
    draw.line([TILE_SIZE - brick_w // 2, 2, TILE_SIZE - brick_w // 2, brick_h - 3], 
              fill=COLORS['breakable_shadow'])
    
    img.save(os.path.join(IMAGES_DIR, "breakable_wall.png"))


def draw_ground():
    """绘制地面"""
    img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), COLORS['ground'])
    draw = ImageDraw.Draw(img)
    
    # 添加一些草地纹理
    for i in range(15):
        x = (i * 13 + 7) % TILE_SIZE
        y = (i * 17 + 5) % TILE_SIZE
        draw.point((x, y), fill=COLORS['ground_light'])
    
    img.save(os.path.join(IMAGES_DIR, "ground.png"))


def draw_powerups():
    """绘制道具"""
    # 火焰范围道具
    img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    margin = 8
    # 圆形背景
    draw.ellipse([margin, margin, TILE_SIZE - margin, TILE_SIZE - margin], 
                 fill=COLORS['powerup_fire'], outline=(128, 0, 0), width=2)
    
    # 火焰图标
    flame_points = [
        (TILE_SIZE // 2, TILE_SIZE - margin - 4),
        (TILE_SIZE // 2 - 8, TILE_SIZE // 2 + 4),
        (TILE_SIZE // 2 - 4, TILE_SIZE // 2 + 8),
        (TILE_SIZE // 2, margin + 8),
        (TILE_SIZE // 2 + 4, TILE_SIZE // 2 + 8),
        (TILE_SIZE // 2 + 8, TILE_SIZE // 2 + 4),
    ]
    draw.polygon(flame_points, fill=(255, 200, 0))
    
    img.save(os.path.join(IMAGES_DIR, "powerup_fire.png"))
    
    # 炸弹数量道具
    img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    draw.ellipse([margin, margin, TILE_SIZE - margin, TILE_SIZE - margin], 
                 fill=COLORS['powerup_bomb'], outline=(0, 0, 128), width=2)
    
    # 炸弹图标（较小）
    bomb_margin = 14
    draw.ellipse([bomb_margin, bomb_margin + 2, TILE_SIZE - bomb_margin, TILE_SIZE - bomb_margin],
                 fill=(50, 50, 50), outline=(30, 30, 30), width=2)
    
    # 高光
    draw.ellipse([bomb_margin + 3, bomb_margin + 5, bomb_margin + 10, bomb_margin + 12],
                 fill=(80, 80, 80))
    
    img.save(os.path.join(IMAGES_DIR, "powerup_bomb.png"))
    
    # 移动速度道具
    img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    draw.ellipse([margin, margin, TILE_SIZE - margin, TILE_SIZE - margin], 
                 fill=COLORS['powerup_speed'], outline=(0, 128, 0), width=2)
    
    # 箭头图标
    arrow_points = [
        (TILE_SIZE // 2, margin + 6),
        (TILE_SIZE // 2 - 10, TILE_SIZE // 2),
        (TILE_SIZE // 2 - 4, TILE_SIZE // 2),
        (TILE_SIZE // 2 - 4, TILE_SIZE - margin - 6),
        (TILE_SIZE // 2 + 4, TILE_SIZE - margin - 6),
        (TILE_SIZE // 2 + 4, TILE_SIZE // 2),
        (TILE_SIZE // 2 + 10, TILE_SIZE // 2),
    ]
    draw.polygon(arrow_points, fill=(200, 255, 200))
    
    img.save(os.path.join(IMAGES_DIR, "powerup_speed.png"))
    
    # 生命值道具
    img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    draw.ellipse([margin, margin, TILE_SIZE - margin, TILE_SIZE - margin], 
                 fill=COLORS['powerup_heart'], outline=(128, 0, 64), width=2)
    
    # 心形图标
    heart_points = [
        (TILE_SIZE // 2, TILE_SIZE - margin - 8),
        (margin + 6, TILE_SIZE // 2),
        (margin + 6, TILE_SIZE // 3),
        (TILE_SIZE // 2, TILE_SIZE // 2 - 4),
        (TILE_SIZE - margin - 6, TILE_SIZE // 3),
        (TILE_SIZE - margin - 6, TILE_SIZE // 2),
    ]
    draw.polygon(heart_points, fill=(255, 200, 220))
    
    img.save(os.path.join(IMAGES_DIR, "powerup_heart.png"))


def main():
    """主函数"""
    print("正在生成游戏素材...")
    ensure_dir()
    
    draw_ground()
    draw_walls()
    draw_player()
    draw_enemies()
    draw_bomb()
    draw_flame()
    draw_powerups()
    
    print(f"素材已成功生成到 {IMAGES_DIR} 目录！")
    print("生成的素材列表:")
    for f in os.listdir(IMAGES_DIR):
        print(f"  - {f}")


if __name__ == "__main__":
    main()
