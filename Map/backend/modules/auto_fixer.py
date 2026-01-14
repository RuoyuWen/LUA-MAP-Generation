import json

class AutoFixer:
    """自动修正模块：处理简单的错误，不需要AI"""
    
    def can_fix(self, error_msg):
        """判断错误是否可以通过自动修正解决"""
        simple_errors = [
            "地图高度不匹配",
            "宽度不匹配",
            "边界留白区域",
            "禁放区",
            "使用了无效符号",
            "无效符号"
        ]
        return any(keyword in error_msg for keyword in simple_errors)
    
    def fix(self, json_format, ascii_map, errors):
        """自动修正简单错误
        
        Returns:
            tuple: (fixed_ascii_map, remaining_errors)
        """
        # 解析ASCII地图
        lines = ascii_map.strip().split('\n')
        lines = [line.rstrip() for line in lines if line.strip()]
        
        # 获取配置
        block_metadata = json_format.get('block_metadata', {})
        ascii_grid = block_metadata.get('ascii_grid', [30, 30])
        expected_height = ascii_grid[1]
        expected_width = ascii_grid[0]
        
        spatial_constraints = json_format.get('spatial_constraints', {})
        margin = spatial_constraints.get('margin', 0)
        forbidden_zones = spatial_constraints.get('forbidden_zones', [])
        
        palette = json_format.get('palette', {})
        valid_symbols = set(palette.keys())
        valid_symbols.add('.')
        
        fixed_count = 0
        remaining_errors = []
        
        # 分类错误
        simple_errors = [e for e in errors if self.can_fix(e)]
        complex_errors = [e for e in errors if not self.can_fix(e)]
        
        print(f"[AutoFixer] 发现 {len(simple_errors)} 个简单错误，{len(complex_errors)} 个复杂错误")
        
        # 1. 修正尺寸问题
        if len(lines) != expected_height:
            print(f"[AutoFixer] 修正高度：{len(lines)} -> {expected_height}")
            if len(lines) < expected_height:
                # 添加空行
                empty_line = '.' * expected_width
                lines.extend([empty_line] * (expected_height - len(lines)))
            else:
                # 删除多余行
                lines = lines[:expected_height]
            fixed_count += 1
        
        # 修正每行宽度
        for i in range(len(lines)):
            if len(lines[i]) != expected_width:
                print(f"[AutoFixer] 修正第 {i+1} 行宽度：{len(lines[i])} -> {expected_width}")
                if len(lines[i]) < expected_width:
                    # 补充'.'
                    lines[i] = lines[i] + '.' * (expected_width - len(lines[i]))
                else:
                    # 截断
                    lines[i] = lines[i][:expected_width]
                fixed_count += 1
        
        # 确保所有行都存在
        while len(lines) < expected_height:
            lines.append('.' * expected_width)
        
        # 2. 修正边界留白
        margin_fixed = 0
        for y in range(expected_height):
            for x in range(expected_width):
                in_margin = (x < margin or x >= expected_width - margin or 
                            y < margin or y >= expected_height - margin)
                
                if in_margin and lines[y][x] != '.':
                    lines[y] = lines[y][:x] + '.' + lines[y][x+1:]
                    margin_fixed += 1
        
        if margin_fixed > 0:
            print(f"[AutoFixer] 修正了 {margin_fixed} 个边界留白错误")
            fixed_count += margin_fixed
        
        # 3. 修正禁放区
        forbidden_fixed = 0
        for zone in forbidden_zones:
            rect = zone.get('rect', [])
            if len(rect) == 4:
                x1, y1, x2, y2 = rect
                for y in range(y1, y2):
                    if 0 <= y < expected_height:
                        for x in range(x1, x2):
                            if 0 <= x < expected_width:
                                if lines[y][x] != '.':
                                    lines[y] = lines[y][:x] + '.' + lines[y][x+1:]
                                    forbidden_fixed += 1
        
        if forbidden_fixed > 0:
            print(f"[AutoFixer] 修正了 {forbidden_fixed} 个禁放区错误")
            fixed_count += forbidden_fixed
        
        # 4. 修正无效符号
        invalid_symbol_fixed = 0
        for y in range(expected_height):
            for x in range(expected_width):
                symbol = lines[y][x]
                if symbol not in valid_symbols:
                    lines[y] = lines[y][:x] + '.' + lines[y][x+1:]
                    invalid_symbol_fixed += 1
        
        if invalid_symbol_fixed > 0:
            print(f"[AutoFixer] 修正了 {invalid_symbol_fixed} 个无效符号错误")
            fixed_count += invalid_symbol_fixed
        
        # 重新构建ASCII地图
        fixed_ascii_map = '\n'.join(lines)
        
        print(f"[AutoFixer] 总共修正了 {fixed_count} 个错误")
        
        return fixed_ascii_map, complex_errors
