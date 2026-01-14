import json

class LuaGenerator:
    """第四个模块：ASCII地图转LUA脚本"""
    
    def generate(self, json_format, ascii_map):
        """从ASCII地图和JSON配置生成LUA脚本"""
        # 解析ASCII地图
        lines = ascii_map.strip().split('\n')
        lines = [line.rstrip() for line in lines if line.strip()]
        
        # 获取配置信息
        block_metadata = json_format.get('block_metadata', {})
        block_id = block_metadata.get('block_id', 1)
        theme = block_metadata.get('theme', 'AncientCity')
        size = block_metadata.get('size', [120, 120])
        ascii_grid = block_metadata.get('ascii_grid', [30, 30])
        
        palette = json_format.get('palette', {})
        
        # 计算缩放比例（ASCII网格到实际尺寸）
        scale_x = size[0] / ascii_grid[0]
        scale_y = size[1] / ascii_grid[1]
        
        # 收集所有需要放置的对象
        objects = []
        
        # 使用连通组件检测来识别每个对象
        visited = set()
        grid_height = len(lines)
        grid_width = len(lines[0]) if lines else 0
        
        for y in range(grid_height):
            for x in range(grid_width):
                if (x, y) in visited:
                    continue
                
                symbol = lines[y][x]
                if symbol == '.':
                    continue
                
                if symbol not in palette:
                    continue
                
                # BFS找到连通区域
                component = []
                queue = [(x, y)]
                visited.add((x, y))
                
                while queue:
                    cx, cy = queue.pop(0)
                    component.append((cx, cy))
                    
                    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                        nx, ny = cx + dx, cy + dy
                        if (0 <= nx < grid_width and 0 <= ny < grid_height and
                            (nx, ny) not in visited and lines[ny][nx] == symbol):
                            visited.add((nx, ny))
                            queue.append((nx, ny))
                
                # 计算对象的中心位置（在ASCII网格中）
                if component:
                    xs = [p[0] for p in component]
                    ys = [p[1] for p in component]
                    center_x = (min(xs) + max(xs)) / 2.0
                    center_y = (min(ys) + max(ys)) / 2.0
                    
                    # 转换为实际坐标
                    actual_x = int(center_x * scale_x)
                    actual_y = int(center_y * scale_y)
                    
                    # 获取资产ID
                    asset_id = palette[symbol].get('id', '')
                    
                    objects.append({
                        'asset_id': asset_id,
                        'x': actual_x,
                        'y': actual_y,
                        'symbol': symbol
                    })
        
        # 生成LUA脚本
        lua_lines = []
        lua_lines.append("local Blocks = {}")
        lua_lines.append(f"Blocks[{block_id}] = Env.AllocBlock({size[0]}, {size[1]})")
        lua_lines.append("")
        
        # 添加所有PlaceItem调用
        for obj in objects:
            lua_lines.append(f'Env.PlaceItem(Blocks[{block_id}], "{obj["asset_id"]}", {obj["x"]}, {obj["y"]})')
        
        lua_lines.append("")
        lua_lines.append(f'local MapData = Env.MakeMap(Blocks, "{theme}")')
        lua_lines.append("Env.Decorate(MapData)")
        lua_lines.append("Env.Build(MapData)")
        
        return '\n'.join(lua_lines)
