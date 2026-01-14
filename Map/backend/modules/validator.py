import json

class MapValidator:
    """第三个模块：验证ASCII地图是否符合JSON规范"""
    
    def validate(self, json_format, ascii_map):
        """验证ASCII地图是否符合JSON配置的要求"""
        errors = []
        
        # 解析ASCII地图
        lines = ascii_map.strip().split('\n')
        lines = [line.rstrip() for line in lines if line.strip()]  # 移除空行和尾随空格
        
        # 1. 检查尺寸
        block_metadata = json_format.get('block_metadata', {})
        ascii_grid = block_metadata.get('ascii_grid', [30, 30])
        expected_height = ascii_grid[1]
        expected_width = ascii_grid[0]
        
        if len(lines) != expected_height:
            errors.append(f"地图高度不匹配：期望 {expected_height} 行，实际 {len(lines)} 行")
            # 如果高度不匹配，不继续检查宽度，避免大量错误
            return {'valid': False, 'errors': errors}
        
        # 检查宽度（只检查前几行，避免错误信息过多）
        width_errors = []
        for i, line in enumerate(lines):
            if len(line) != expected_width:
                width_errors.append(f"第 {i+1} 行宽度不匹配：期望 {expected_width} 个字符，实际 {len(line)} 个字符")
                # 只记录前10个宽度错误
                if len(width_errors) >= 10:
                    width_errors.append(f"... 还有更多行宽度不匹配")
                    break
        
        errors.extend(width_errors)
        
        if errors:
            return {'valid': False, 'errors': errors}
        
        # 2. 检查边界留白
        spatial_constraints = json_format.get('spatial_constraints', {})
        margin = spatial_constraints.get('margin', 2)
        
        for y in range(expected_height):
            for x in range(expected_width):
                # 检查是否在边界留白区域
                in_margin = (x < margin or x >= expected_width - margin or 
                            y < margin or y >= expected_height - margin)
                
                if in_margin and lines[y][x] != '.':
                    errors.append(f"边界留白区域 ({x}, {y}) 应该是 '.'，但发现 '{lines[y][x]}'")
        
        # 3. 检查禁放区
        forbidden_zones = spatial_constraints.get('forbidden_zones', [])
        for zone in forbidden_zones:
            rect = zone.get('rect', [])
            if len(rect) == 4:
                x1, y1, x2, y2 = rect
                for y in range(y1, y2):
                    if 0 <= y < expected_height:
                        for x in range(x1, x2):
                            if 0 <= x < expected_width:
                                if lines[y][x] != '.':
                                    errors.append(f"禁放区 [{x1},{y1},{x2},{y2}] 内的位置 ({x}, {y}) 不能有非空地符号，但发现 '{lines[y][x]}'")
        
        # 4. 检查符号有效性
        palette = json_format.get('palette', {})
        valid_symbols = set(palette.keys())
        valid_symbols.add('.')  # 空地符号
        
        for y in range(expected_height):
            for x in range(expected_width):
                symbol = lines[y][x]
                if symbol not in valid_symbols:
                    errors.append(f"位置 ({x}, {y}) 使用了无效符号 '{symbol}'，有效符号为: {sorted(valid_symbols)}")
        
        # 5. 检查对象完整性（每个对象必须完整占用其size_hint指定的矩形）
        # 这个检查比较复杂，需要识别每个对象的边界
        object_positions = {}  # symbol -> list of positions
        
        for y in range(expected_height):
            for x in range(expected_width):
                symbol = lines[y][x]
                if symbol != '.':
                    if symbol not in object_positions:
                        object_positions[symbol] = []
                    object_positions[symbol].append((x, y))
        
        # 检查每个符号的对象是否完整
        for symbol, positions in object_positions.items():
            if symbol not in palette:
                continue
            
            size_hint = palette[symbol].get('size_hint', [1, 1])
            obj_width, obj_height = size_hint
            
            # 使用简单的连通组件检测来识别对象
            visited = set()
            objects = []
            
            for pos in positions:
                if pos in visited:
                    continue
                
                # BFS找到连通区域
                component = []
                queue = [pos]
                visited.add(pos)
                
                while queue:
                    cx, cy = queue.pop(0)
                    component.append((cx, cy))
                    
                    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                        nx, ny = cx + dx, cy + dy
                        if (0 <= nx < expected_width and 0 <= ny < expected_height and
                            (nx, ny) not in visited and lines[ny][nx] == symbol):
                            visited.add((nx, ny))
                            queue.append((nx, ny))
                
                objects.append(component)
            
            # 检查每个对象是否完整
            for obj in objects:
                if len(obj) != obj_width * obj_height:
                    # 检查是否是矩形
                    xs = [p[0] for p in obj]
                    ys = [p[1] for p in obj]
                    min_x, max_x = min(xs), max(xs)
                    min_y, max_y = min(ys), max(ys)
                    
                    actual_width = max_x - min_x + 1
                    actual_height = max_y - min_y + 1
                    
                    if actual_width != obj_width or actual_height != obj_height:
                        errors.append(f"符号 '{symbol}' 的对象在 ({min_x}, {min_y}) 附近不完整：期望 {obj_width}×{obj_height}，实际 {actual_width}×{actual_height}")
                    
                    # 检查矩形内是否都是该符号
                    for y in range(min_y, max_y + 1):
                        for x in range(min_x, max_x + 1):
                            if lines[y][x] != symbol:
                                errors.append(f"符号 '{symbol}' 的对象在 ({x}, {y}) 位置被其他符号 '{lines[y][x]}' 占用")
        
        # 6. 检查布局要求（基本检查）
        composition = json_format.get('composition', {})
        main_focus = composition.get('main_focus', {})
        main_focus_type = main_focus.get('type', '')
        
        if main_focus_type:
            # 检查主焦点是否存在
            found_main = False
            for y in range(expected_height):
                for x in range(expected_width):
                    if lines[y][x] == main_focus_type:
                        found_main = True
                        break
                if found_main:
                    break
            
            if not found_main:
                errors.append(f"未找到主焦点元素 '{main_focus_type}'")
        
        # 检查次要元素数量
        secondary_elements = composition.get('secondary_elements', [])
        for elem in secondary_elements:
            elem_type = elem.get('type', '')
            expected_count = elem.get('count', 0)
            
            actual_count = sum(1 for y in range(expected_height) 
                             for x in range(expected_width) 
                             if lines[y][x] == elem_type)
            
            if actual_count < expected_count:
                errors.append(f"次要元素 '{elem_type}' 数量不足：期望至少 {expected_count} 个，实际 {actual_count} 个")
        
        return {
            'valid': len(errors) == 0,
            'errors': errors
        }
