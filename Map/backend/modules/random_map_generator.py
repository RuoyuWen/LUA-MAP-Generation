import json
import random

class RandomMapGenerator:
    """随机地图生成器：作为最后的backup，当AI生成失败时使用"""
    
    def __init__(self, seed=None):
        """初始化随机数生成器"""
        if seed is not None:
            random.seed(seed)
        else:
            random.seed()  # 使用系统时间作为种子
    
    def generate(self, json_format):
        """根据JSON配置随机生成ASCII地图
        
        Args:
            json_format: JSON配置对象
            
        Returns:
            str: 生成的ASCII地图字符串
        """
        # 提取配置信息
        block_metadata = json_format.get('block_metadata', {})
        ascii_grid = block_metadata.get('ascii_grid', [30, 30])
        grid_width = ascii_grid[0]
        grid_height = ascii_grid[1]
        
        spatial_constraints = json_format.get('spatial_constraints', {})
        margin = spatial_constraints.get('margin', 2)
        forbidden_zones = spatial_constraints.get('forbidden_zones', [])
        
        palette = json_format.get('palette', {})
        composition = json_format.get('composition', {})
        main_focus = composition.get('main_focus', {})
        secondary_elements = composition.get('secondary_elements', [])
        
        # 创建空白地图（全部是'.'）
        map_grid = [['.' for _ in range(grid_width)] for _ in range(grid_height)]
        
        # 计算可用区域（排除margin和forbidden zones）
        available_positions = self._get_available_positions(
            grid_width, grid_height, margin, forbidden_zones
        )
        
        # 收集需要放置的元素
        elements_to_place = []
        
        # 1. 主焦点元素
        main_focus_type = main_focus.get('type', '')
        if main_focus_type and main_focus_type in palette:
            main_size = palette[main_focus_type].get('size_hint', [1, 1])
            elements_to_place.append({
                'symbol': main_focus_type,
                'size': main_size,
                'count': 1,
                'priority': 1  # 主焦点优先
            })
        
        # 2. 次要元素
        for elem in secondary_elements:
            elem_type = elem.get('type', '')
            count = elem.get('count', 0)
            if elem_type in palette and count > 0:
                elem_size = palette[elem_type].get('size_hint', [1, 1])
                elements_to_place.append({
                    'symbol': elem_type,
                    'size': elem_size,
                    'count': count,
                    'priority': 2  # 次要元素
                })
        
        # 按优先级排序（主焦点优先）
        elements_to_place.sort(key=lambda x: x['priority'])
        
        # 放置元素
        placed_count = {}
        for element in elements_to_place:
            symbol = element['symbol']
            size = element['size']
            count = element['count']
            
            placed = 0
            max_attempts = len(available_positions) * 10  # 最多尝试次数
            attempts = 0
            
            while placed < count and attempts < max_attempts:
                attempts += 1
                
                # 随机选择一个位置
                if not available_positions:
                    break  # 没有可用位置了
                
                pos_idx = random.randint(0, len(available_positions) - 1)
                x, y = available_positions[pos_idx]
                
                # 检查是否可以放置（检查矩形是否完全在可用区域内）
                if self._can_place_at(map_grid, x, y, size[0], size[1], 
                                     grid_width, grid_height, margin, forbidden_zones):
                    # 放置元素
                    self._place_element(map_grid, x, y, size[0], size[1], symbol)
                    placed += 1
                    
                    # 移除已占用的位置（简单处理：移除这个位置）
                    # 注意：这里可以优化，移除整个矩形区域
                    available_positions.pop(pos_idx)
                    
                    # 移除被占用的其他位置（简化处理）
                    self._remove_occupied_positions(available_positions, x, y, size[0], size[1])
            
            placed_count[symbol] = placed
        
        # 转换为字符串
        ascii_map = '\n'.join([''.join(row) for row in map_grid])
        
        print(f"[RandomMapGenerator] 生成完成:")
        print(f"  - 地图尺寸: {grid_width}×{grid_height}")
        print(f"  - 边界留白: {margin}")
        print(f"  - 放置的元素:")
        for symbol, count in placed_count.items():
            print(f"    {symbol}: {count} 个")
        
        return ascii_map
    
    def _get_available_positions(self, grid_width, grid_height, margin, forbidden_zones):
        """获取所有可用位置（排除margin和forbidden zones）"""
        available = []
        
        for y in range(grid_height):
            for x in range(grid_width):
                # 检查是否在margin内
                in_margin = (x < margin or x >= grid_width - margin or 
                           y < margin or y >= grid_height - margin)
                
                if in_margin:
                    continue
                
                # 检查是否在forbidden zone内
                in_forbidden = False
                for zone in forbidden_zones:
                    rect = zone.get('rect', [])
                    if len(rect) == 4:
                        x1, y1, x2, y2 = rect
                        # 半开区间: x in [x1, x2), y in [y1, y2)
                        if x1 <= x < x2 and y1 <= y < y2:
                            in_forbidden = True
                            break
                
                if not in_forbidden:
                    available.append((x, y))
        
        return available
    
    def _can_place_at(self, map_grid, x, y, width, height, 
                     grid_width, grid_height, margin, forbidden_zones):
        """检查是否可以在指定位置放置元素"""
        # 检查边界
        if x + width > grid_width or y + height > grid_height:
            return False
        
        # 检查是否在margin内
        if (x < margin or x + width > grid_width - margin or
            y < margin or y + height > grid_height - margin):
            return False
        
        # 检查是否与forbidden zone重叠
        for zone in forbidden_zones:
            rect = zone.get('rect', [])
            if len(rect) == 4:
                x1, y1, x2, y2 = rect
                # 检查矩形是否重叠（半开区间）
                if not (x + width <= x1 or x >= x2 or y + height <= y1 or y >= y2):
                    return False
        
        # 检查位置是否已被占用
        for dy in range(height):
            for dx in range(width):
                if map_grid[y + dy][x + dx] != '.':
                    return False
        
        return True
    
    def _place_element(self, map_grid, x, y, width, height, symbol):
        """在指定位置放置元素"""
        for dy in range(height):
            for dx in range(width):
                map_grid[y + dy][x + dx] = symbol
    
    def _remove_occupied_positions(self, available_positions, x, y, width, height):
        """从可用位置列表中移除被占用的位置"""
        positions_to_remove = []
        for pos in available_positions:
            px, py = pos
            if x <= px < x + width and y <= py < y + height:
                positions_to_remove.append(pos)
        
        for pos in positions_to_remove:
            if pos in available_positions:
                available_positions.remove(pos)
