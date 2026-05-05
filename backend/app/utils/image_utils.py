"""图像处理工具"""
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from typing import List, Dict, Tuple
from pathlib import Path

def draw_masking_boxes(image_path: str, mask_regions: List[Dict], output_path: str) -> str:
    """在图片上绘制脱敏遮盖框"""
    img = Image.open(image_path).convert("RGB")
    draw = ImageDraw.Draw(img)
    
    for region in mask_regions:
        pos = region.get("position", {})
        if not pos:
            continue
        x, y, w, h = pos.get("x", 0), pos.get("y", 0), pos.get("w", 0), pos.get("h", 0)
        level = region.get("level", "L2")
        
        # 按等级选择遮盖颜色
        colors = {"L4": "#000000", "L3": "#333333", "L2": "#666666", "L1": "#999999"}
        color = colors.get(level, "#333333")
        draw.rectangle([x, y, x + w, y + h], fill=color)
        
        # 添加等级标签
        try:
            draw.text((x, y - 15), f"[{level}]", fill="#FF0000")
        except:
            pass
    
    img.save(output_path)
    return output_path

def create_thumbnail(image_path: str, output_path: str, size: Tuple[int, int] = (300, 400)):
    """创建缩略图"""
    img = Image.open(image_path)
    img.thumbnail(size)
    img.save(output_path)
