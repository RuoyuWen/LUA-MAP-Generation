# 模块调用示例

本文档提供各个模块的直接调用示例，方便其他开发者参考实现。

## 目录
1. [AI Module 1 示例](#ai-module-1-示例)
2. [AI Module 2 示例](#ai-module-2-示例)
3. [AI Module 3 示例](#ai-module-3-示例)
4. [MapValidator 示例](#mapvalidator-示例)
5. [AutoFixer 示例](#autofixer-示例)
6. [LuaGenerator 示例](#luagenerator-示例)
7. [完整流程示例](#完整流程示例)

---

## AI Module 1 示例

### 基本用法

```python
from modules.ai_module_1 import AIModule1

# 初始化
module1 = AIModule1(
    api_key="sk-your-api-key",
    model="gpt-4o"
)

# 生成JSON配置
natural_language = "创建一个古代城市市场，中心有一个3x3的主建筑，周围有5个商店，4个火把，2个防御塔"

json_config = module1.generate(natural_language)

print(json_config)
```

### 使用预定义元素列表

```python
building_list = [
    {
        "symbol": "B",
        "id": "Build_Build3",
        "label": "MainBuilding",
        "size_hint": [3, 3],
        "count": 1
    },
    {
        "symbol": "T",
        "id": "Prop_Tower",
        "label": "Defense",
        "size_hint": [1, 1],
        "count": 2
    },
    {
        "symbol": "M",
        "id": "Prop_Market",
        "label": "Shop",
        "size_hint": [2, 1],
        "count": 5
    },
    {
        "symbol": "F",
        "id": "Prop_Fires",
        "label": "Light",
        "size_hint": [1, 1],
        "count": 4
    }
]

json_config = module1.generate(natural_language, building_list)
```

### 自定义Prompt

```python
# 获取当前prompt
current_prompt = AIModule1.get_prompt()
print(current_prompt)

# 设置新prompt
new_prompt_json = """
{
    "system": "You are a custom generator...",
    "task": "...",
    ...
}
"""
AIModule1.set_prompt(new_prompt_json)
```

---

## AI Module 2 示例

### 基本用法

```python
from modules.ai_module_2 import AIModule2

# 初始化
module2 = AIModule2(
    api_key="sk-your-api-key",
    model="gpt-4o"
)

# JSON配置（从Module 1获得）
json_config = {
    "block_metadata": {
        "block_id": 1,
        "theme": "AncientCity_Market",
        "size": [120, 120],
        "ascii_grid": [30, 30]
    },
    "palette": {
        "B": {
            "id": "Build_Build3",
            "label": "MainBuilding",
            "size_hint": [3, 3]
        },
        "T": {
            "id": "Prop_Tower",
            "label": "Defense",
            "size_hint": [1, 1]
        }
    },
    "composition": {
        "style": "cluttered",
        "symmetry": "none",
        "main_focus": {
            "type": "B",
            "position_anchor": "center",
            "importance": "high"
        },
        "secondary_elements": [
            {
                "type": "T",
                "count": 2,
                "logic": "peripheral_corners"
            }
        ]
    },
    "spatial_constraints": {
        "forbidden_zones": [],
        "margin": 2
    }
}

# 生成ASCII地图
ascii_map = module2.generate(json_config)

print(ascii_map)
```

### 自定义Prompt

```python
# 获取当前prompt
current_prompt = AIModule2.get_prompt()

# 设置新prompt
AIModule2.set_prompt(new_prompt_json)
```

---

## AI Module 3 示例

### 基本用法

```python
from modules.ai_module_3 import AIModule3

# 初始化
module3 = AIModule3(
    api_key="sk-your-api-key",
    model="gpt-4o"
)

# 当前有错误的ASCII地图
current_map = """
......................
......................
....BBBBBBBBBBBB....
....BBBBBBBBBBBB....
....BBBBBBBBBBBB....
......................
......................
"""

# 错误列表（会自动按类型分类）
errors = [
    "地图高度不匹配：期望 30 行，实际 8 行",
    "边界留白区域 (0, 0) 应该是 '.'，但发现 'B'",
    "边界留白区域 (1, 0) 应该是 '.'，但发现 'B'",
    "未找到主焦点元素 'B'",
    "次要元素 'T' 数量不足：期望至少 2 个，实际 0 个"
]

# 修复地图（错误会自动分类并格式化）
fixed_map = module3.fix(json_config, current_map, errors)

print(fixed_map)
```

### 错误分类示例

AI Module 3会自动将错误按类型分类：

```python
# 错误会被自动分类为：
# - DIMENSION ERRORS: 尺寸相关错误
# - MARGIN ERRORS: 边界留白错误
# - FORBIDDEN ZONE ERRORS: 禁放区错误
# - INVALID SYMBOL ERRORS: 无效符号错误
# - FOOTPRINT ERRORS: 对象完整性错误
# - MISSING ELEMENT ERRORS: 缺少元素错误
# - COUNT ERRORS: 数量错误
# - OTHER ERRORS: 其他错误

# 每类错误最多显示10个，便于AI理解和修复
```

### Prompt优化说明

Module 3的prompt经过优化：
- **简化信息**: 只包含修复必需的信息
- **错误分类**: 自动将错误按类型分组
- **Token优化**: 相比原版本减少约40-50%的token使用
- **针对性修复**: 针对每类错误提供具体的修复方法

### 自定义Prompt

```python
# 获取当前prompt（优化后的结构）
current_prompt = AIModule3.get_prompt()
print(current_prompt)  # JSON格式

# 设置新prompt
AIModule3.set_prompt(new_prompt_json)
```

### 内部方法说明

Module 3提供了以下内部方法用于格式化信息：

```python
# 格式化调色板尺寸（简化版）
palette_sizes = module3._format_palette_sizes(palette)
# 输出: "'B':3×3, 'T':1×1, 'M':2×1"

# 格式化次要元素摘要
summary = module3._format_secondary_elements_summary(secondary_elements)
# 输出: "T×2, M×5, F×4"

# 错误分类
categories = module3._categorize_errors(errors)
# 返回按类型分类的错误字典

# 按类别格式化错误
formatted_errors = module3._format_errors_by_category(errors)
# 返回分类后的错误文本
```

---

## MapValidator 示例

### 基本用法

```python
from modules.validator import MapValidator

# 初始化
validator = MapValidator()

# 验证地图
result = validator.validate(json_config, ascii_map)

# 检查结果
if result['valid']:
    print("地图验证通过！")
else:
    print(f"发现 {len(result['errors'])} 个错误：")
    for error in result['errors']:
        print(f"  - {error}")
```

### 错误分类

```python
from modules.auto_fixer import AutoFixer

fixer = AutoFixer()
errors = result['errors']

# 分类错误
simple_errors = [e for e in errors if fixer.can_fix(e)]
complex_errors = [e for e in errors if not fixer.can_fix(e)]

print(f"简单错误: {len(simple_errors)}")
print(f"复杂错误: {len(complex_errors)}")
```

---

## AutoFixer 示例

### 基本用法

```python
from modules.auto_fixer import AutoFixer

# 初始化
fixer = AutoFixer()

# 判断错误是否可以自动修正
error_msg = "地图高度不匹配：期望 30 行，实际 25 行"
can_fix = fixer.can_fix(error_msg)
print(f"可以自动修正: {can_fix}")

# 自动修正
fixed_map, remaining_errors = fixer.fix(json_config, ascii_map, errors)

print(f"修正后的地图:")
print(fixed_map)
print(f"剩余错误: {len(remaining_errors)}")
```

### 可修正的错误类型

```python
# 这些错误可以自动修正
fixable_errors = [
    "地图高度不匹配",
    "宽度不匹配",
    "边界留白区域",
    "禁放区",
    "使用了无效符号"
]

# 这些错误需要AI修复
ai_errors = [
    "未找到主焦点元素",
    "次要元素数量不足",
    "对象不完整"
]
```

---

## RandomMapGenerator 示例

### 基本用法

```python
from modules.random_map_generator import RandomMapGenerator

# 初始化（使用系统时间作为随机种子）
generator = RandomMapGenerator()

# 或者使用固定种子（用于测试）
# generator = RandomMapGenerator(seed=42)

# 生成ASCII地图
ascii_map = generator.generate(json_config)

print(ascii_map)
```

### 在完整流程中使用

```python
# 当所有AI重试失败后，使用backup生成器
from modules.random_map_generator import RandomMapGenerator
from modules.validator import MapValidator

# 假设所有AI重试都失败了
backup_generator = RandomMapGenerator()
ascii_map = backup_generator.generate(json_config)

# 验证生成的地图
validator = MapValidator()
result = validator.validate(json_config, ascii_map)

if result['valid']:
    print("Backup生成器成功生成有效地图！")
    # 继续生成LUA脚本
else:
    print(f"Backup生成器也失败了: {result['errors']}")
```

### 特性说明

```python
# RandomMapGenerator会：
# 1. 遵守所有约束（尺寸、边界、禁放区）
# 2. 确保元素数量正确（主焦点1个，次要元素按count）
# 3. 随机选择位置，避免重叠
# 4. 保证元素完整占用其size_hint矩形

# 示例：生成一个简单的地图
json_config = {
    "block_metadata": {
        "ascii_grid": [20, 20]
    },
    "spatial_constraints": {
        "margin": 2,
        "forbidden_zones": []
    },
    "palette": {
        "B": {
            "id": "Build_Build3",
            "label": "MainBuilding",
            "size_hint": [3, 3]
        },
        "T": {
            "id": "Prop_Tower",
            "label": "Defense",
            "size_hint": [1, 1]
        }
    },
    "composition": {
        "main_focus": {
            "type": "B"
        },
        "secondary_elements": [
            {
                "type": "T",
                "count": 4
            }
        ]
    }
}

generator = RandomMapGenerator()
ascii_map = generator.generate(json_config)
# 会生成一个20×20的地图，包含1个B（3×3）和4个T（1×1）
```

---

## LuaGenerator 示例

### 基本用法

```python
from modules.lua_generator import LuaGenerator

# 初始化
generator = LuaGenerator()

# 生成LUA脚本（地图必须已验证通过）
lua_script = generator.generate(json_config, ascii_map)

print(lua_script)
```

---

## 完整流程示例

### 完整工作流程

```python
from modules.ai_module_1 import AIModule1
from modules.ai_module_2 import AIModule2
from modules.ai_module_3 import AIModule3
from modules.validator import MapValidator
from modules.auto_fixer import AutoFixer
from modules.lua_generator import LuaGenerator

# 配置
api_key = "sk-your-api-key"
model = "gpt-4o"
max_retries = 10

# 初始化模块
module1 = AIModule1(api_key, model)
module2 = AIModule2(api_key, model)
module3 = AIModule3(api_key, model)
validator = MapValidator()
fixer = AutoFixer()
generator = LuaGenerator()

# Step 1: 生成JSON配置
natural_language = "创建一个古代城市市场..."
building_list = [...]  # 可选

json_config = module1.generate(natural_language, building_list)
print("JSON配置生成成功")

# Step 2: 生成ASCII地图（带重试）
ascii_map = None
validation_result = None

for attempt in range(max_retries):
    print(f"\n尝试 {attempt + 1}/{max_retries}")
    
    # 生成或修复
    if attempt == 0:
        # 首次生成
        ascii_map = module2.generate(json_config)
        print("使用Module 2生成地图")
    else:
        # 修复错误
        errors = validation_result.get('errors', [])
        ascii_map = module3.fix(json_config, ascii_map, errors)
        print(f"使用Module 3修复 {len(errors)} 个错误")
    
    # 验证
    validation_result = validator.validate(json_config, ascii_map)
    
    if validation_result['valid']:
        print("地图验证通过！")
        break
    
    # 尝试自动修正简单错误
    errors = validation_result.get('errors', [])
    simple_errors = [e for e in errors if fixer.can_fix(e)]
    
    if simple_errors:
        print(f"自动修正 {len(simple_errors)} 个简单错误")
        ascii_map, remaining_errors = fixer.fix(json_config, ascii_map, errors)
        validation_result = validator.validate(json_config, ascii_map)
        
        if validation_result['valid']:
            print("自动修正后验证通过！")
            break
    
    if attempt == max_retries - 1:
        # 所有AI重试失败，使用backup生成器
        print("达到最大重试次数，使用Backup随机生成器")
        from modules.random_map_generator import RandomMapGenerator
        backup_generator = RandomMapGenerator()
        ascii_map = backup_generator.generate(json_config)
        validation_result = validator.validate(json_config, ascii_map)
        
        if validation_result['valid']:
            print("Backup生成器成功生成有效地图！")
        else:
            print("Backup生成器也失败了")
            print(f"剩余错误: {validation_result.get('errors', [])}")

# Step 3: 生成LUA脚本
if validation_result['valid']:
    lua_script = generator.generate(json_config, ascii_map)
    print("\nLUA脚本生成成功！")
    print(lua_script)
else:
    print("地图验证未通过，无法生成LUA脚本")
```

### 错误处理示例

```python
try:
    json_config = module1.generate(natural_language)
except Exception as e:
    print(f"Module 1 失败: {e}")
    # 处理错误

try:
    ascii_map = module2.generate(json_config)
except Exception as e:
    print(f"Module 2 失败: {e}")
    # 处理错误

try:
    fixed_map = module3.fix(json_config, ascii_map, errors)
except Exception as e:
    print(f"Module 3 失败: {e}")
    # 处理错误
```

---

## 最佳实践

### 1. 错误处理

```python
def safe_generate(module, *args, **kwargs):
    """安全的生成函数，带错误处理"""
    try:
        return module.generate(*args, **kwargs)
    except Exception as e:
        print(f"生成失败: {e}")
        # 记录错误
        # 返回默认值或重试
        return None
```

### 2. 重试机制

```python
def generate_with_retry(module, max_retries=3, *args, **kwargs):
    """带重试的生成函数"""
    for attempt in range(max_retries):
        try:
            return module.generate(*args, **kwargs)
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            print(f"尝试 {attempt + 1} 失败，重试...")
            time.sleep(1)  # 等待后重试
```

### 3. 日志记录

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def generate_with_logging(module, *args, **kwargs):
    """带日志的生成函数"""
    logger.info(f"开始生成，模块: {module.__class__.__name__}")
    try:
        result = module.generate(*args, **kwargs)
        logger.info("生成成功")
        return result
    except Exception as e:
        logger.error(f"生成失败: {e}")
        raise
```

---

## 性能优化建议

### 1. 缓存结果

```python
from functools import lru_cache

@lru_cache(maxsize=100)
def cached_generate(natural_language_hash, building_list_hash):
    """缓存生成结果"""
    return module1.generate(natural_language, building_list)
```

### 2. 批量处理

```python
def batch_generate(natural_languages, building_list=None):
    """批量生成"""
    results = []
    for nl in natural_languages:
        result = module1.generate(nl, building_list)
        results.append(result)
    return results
```

### 3. 异步处理

```python
import asyncio

async def async_generate(module, *args, **kwargs):
    """异步生成"""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, module.generate, *args, **kwargs)
```

---

## 测试示例

### 单元测试

```python
import unittest

class TestAIModule1(unittest.TestCase):
    def setUp(self):
        self.module = AIModule1("test-key", "gpt-4o-mini")
    
    def test_generate(self):
        result = self.module.generate("创建一个简单的地图")
        self.assertIsInstance(result, dict)
        self.assertIn('block_metadata', result)
        self.assertIn('palette', result)
```

### 集成测试

```python
def test_full_pipeline():
    """测试完整流程"""
    # Step 1
    json_config = module1.generate("测试描述")
    assert json_config is not None
    
    # Step 2
    ascii_map = module2.generate(json_config)
    assert ascii_map is not None
    
    # Step 3
    result = validator.validate(json_config, ascii_map)
    assert result['valid'] == True
    
    # Step 4
    lua_script = generator.generate(json_config, ascii_map)
    assert lua_script is not None
```

---

**文档版本**: 1.2  
**最后更新**: 2026-01-13

**更新内容**:
- AI Module 3示例更新（包含错误分类说明）
- 最大重试次数更新为10次
- 新增内部方法说明
- 新增RandomMapGenerator（Backup机制）示例