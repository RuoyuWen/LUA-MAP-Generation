# 地图生成系统技术文档

## 目录
1. [系统概述](#系统概述)
2. [系统架构](#系统架构)
3. [模块详细说明](#模块详细说明)
4. [API接口文档](#api接口文档)
5. [Prompt配置](#prompt配置)
6. [工作流程](#工作流程)
7. [模型推荐](#模型推荐)
8. [部署指南](#部署指南)

---

## 系统概述

本系统是一个基于AI的地图生成系统，能够将自然语言描述转换为游戏地图配置，并生成ASCII地图和LUA脚本。

### 核心功能
- **自然语言转JSON配置**：将用户的自然语言描述转换为结构化的JSON配置
- **JSON转ASCII地图**：根据JSON配置生成ASCII艺术地图
- **地图验证与自动修正**：验证地图是否符合规范，自动修正简单错误
- **AI辅助修复**：使用专门的AI模块修复复杂错误
- **ASCII转LUA脚本**：将验证通过的地图转换为游戏可用的LUA脚本

---

## 系统架构

```
用户输入（自然语言）
    ↓
[AI Module 1] 自然语言 → JSON配置
    ↓
[JSON配置]
    ↓
[AI Module 2] JSON → ASCII地图（生成）
    ↓
[MapValidator] 验证地图
    ↓
[AutoFixer] 自动修正简单错误（可选）
    ↓
[AI Module 3] 修复复杂错误（如需要）
    ↓
[验证通过]
    ↓
[LuaGenerator] ASCII → LUA脚本
    ↓
输出LUA脚本
```

---

## 模块详细说明

### 1. AI Module 1: 自然语言转JSON配置

**模块名称**: `AIModule1`  
**文件位置**: `backend/modules/ai_module_1.py`  
**职责**: 将用户的自然语言描述转换为结构化的JSON配置

#### 何时调用
- 用户输入自然语言描述后
- 需要生成地图配置时
- 作为完整流程的第一步

#### 如何调用

```python
from modules.ai_module_1 import AIModule1

# 初始化
module1 = AIModule1(api_key="your-api-key", model="gpt-4o")

# 生成JSON配置
json_config = module1.generate(
    natural_language="创建一个古代城市市场，中心有一个3x3的主建筑，周围有5个商店，4个火把，2个防御塔",
    building_list=[
        {
            "symbol": "B",
            "id": "Build_Build3",
            "label": "MainBuilding",
            "size_hint": [3, 3]
        },
        # ... 更多元素
    ]
)
```

#### 输入参数
- `natural_language` (str): 用户的自然语言描述
- `building_list` (list, 可选): 用户预定义的元素列表

#### 输出格式
```json
{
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
        "secondary_elements": [...]
    },
    "spatial_constraints": {
        "forbidden_zones": [],
        "margin": 2
    }
}
```

#### Prompt配置
Prompt使用JSON格式配置，包含：
- `system`: 系统角色描述
- `task`: 任务描述
- `schema`: JSON结构定义
- `inference_rules`: 推理规则
- `output_rules`: 输出规则

**获取Prompt**:
```python
prompt_config = AIModule1.get_prompt()  # 返回JSON字符串
```

**设置Prompt**:
```python
AIModule1.set_prompt(json_prompt_string)
```

#### 模型推荐
- **推荐**: `gpt-4o`, `gpt-4o-mini`
- **备选**: `gpt-5.1`, `gpt-5.2`, `gpt-4.1`
- **原因**: 需要理解自然语言并生成结构化JSON，需要较强的推理能力

---

### 2. AI Module 2: JSON转ASCII地图（生成）

**模块名称**: `AIModule2`  
**文件位置**: `backend/modules/ai_module_2.py`  
**职责**: 根据JSON配置生成ASCII地图

#### 何时调用
- 首次生成ASCII地图时
- 需要从零开始创建地图时
- **不用于修复错误**（修复由Module 3负责）

#### 如何调用

```python
from modules.ai_module_2 import AIModule2

# 初始化
module2 = AIModule2(api_key="your-api-key", model="gpt-4o")

# 生成ASCII地图
ascii_map = module2.generate(json_config)
```

#### 输入参数
- `json_format` (dict): JSON配置对象

#### 输出格式
```
......................
......................
....BBBBBBBBBBBB....
....BBBBBBBBBBBB....
....BBBBBBBBBBBB....
......................
......................
```

#### Prompt配置
Prompt使用JSON格式配置，包含：
- `system`: 系统角色描述
- `task`: 任务描述
- `hard_constraints`: 硬约束条件
- `soft_constraints`: 软约束条件
- `template`: Prompt模板

**关键约束**:
- 地图尺寸必须精确匹配
- 边界留白必须遵守
- 禁放区不能有非空地符号
- 对象必须完整占用其size_hint矩形

#### 模型推荐
- **推荐**: `gpt-4o`, `gpt-4o-mini`
- **备选**: `gpt-5.1`, `gpt-5.2`
- **原因**: 需要精确生成符合约束的ASCII地图，需要较强的空间理解能力

---

### 3. AI Module 3: ASCII地图错误修复

**模块名称**: `AIModule3`  
**文件位置**: `backend/modules/ai_module_3.py`  
**职责**: 修复ASCII地图中的错误

#### 何时调用
- 地图验证失败后
- 自动修正无法解决的复杂错误
- 需要保留现有布局并修正错误时

#### 如何调用

```python
from modules.ai_module_3 import AIModule3

# 初始化
module3 = AIModule3(api_key="your-api-key", model="gpt-4o")

# 修复地图
fixed_map = module3.fix(
    json_config,
    current_ascii_map,
    errors=["错误1", "错误2", ...]
)
```

#### 输入参数
- `json_format` (dict): JSON配置对象
- `current_ascii_map` (str): 当前有错误的ASCII地图
- `errors` (list): 错误列表

#### 输出格式
修正后的ASCII地图字符串

#### Prompt配置优化
Prompt经过优化，采用简化的信息结构：

**优化特点**:
- **简化信息**: 只包含修复必需的信息（尺寸、边界、符号、符号尺寸）
- **错误分类**: 自动将错误按类型分组（dimension, margin, forbidden_zone, invalid_symbol, footprint, missing_element, count）
- **针对性修复规则**: 针对每类错误提供具体的修复方法
- **Token优化**: 相比原版本减少约40-50%的token使用

**Prompt结构**:
```
REQUIREMENTS (精简版)
  - 尺寸、边界、禁放区、符号、符号尺寸

REQUIRED ELEMENTS (摘要)
  - 主焦点: B (1 instance)
  - 次要: T×2, M×5, F×4

CURRENT MAP
  - ASCII地图

ERRORS (按类别分组)
  - DIMENSION ERRORS (2)
  - MARGIN ERRORS (5)
  - ...

FIXING RULES (7条具体规则)
  - 针对每类错误的修复方法
```

**内部方法**:
- `_format_palette_sizes()`: 格式化调色板尺寸（简化版，如 `'B':3×3`）
- `_format_secondary_elements_summary()`: 格式化次要元素摘要（如 `T×2, M×5`）
- `_categorize_errors()`: 将错误按类型分类
- `_format_errors_by_category()`: 按类别格式化错误，每类最多显示10个

**修复策略**:
- 优先保留现有布局
- 只修改有错误的单元格
- 确保修正后满足所有约束
- 针对不同错误类型采用相应修复方法

#### 模型推荐
- **推荐**: `gpt-4o`, `gpt-4o-mini`
- **备选**: `gpt-5.1`
- **原因**: 修复需要精确性，使用较低温度（0.3）确保稳定性

---

### 4. MapValidator: 地图验证器

**模块名称**: `MapValidator`  
**文件位置**: `backend/modules/validator.py`  
**职责**: 验证ASCII地图是否符合JSON配置的要求

#### 何时调用
- 每次生成或修复地图后
- 需要检查地图是否符合规范时

#### 如何调用

```python
from modules.validator import MapValidator

# 初始化
validator = MapValidator()

# 验证地图
result = validator.validate(json_config, ascii_map)

# 结果格式
{
    "valid": True/False,
    "errors": ["错误1", "错误2", ...]
}
```

#### 验证项目
1. **尺寸检查**: 地图行数和列数是否匹配
2. **边界留白**: 边界区域是否都是'.'
3. **禁放区**: 禁放区是否没有非空地符号
4. **符号有效性**: 所有符号是否在palette中
5. **对象完整性**: 对象是否完整占用其size_hint矩形
6. **布局要求**: 主焦点和次要元素是否存在且数量正确

#### 错误分类

**自动修正错误**（AutoFixer处理）:
- 地图尺寸不匹配
- 边界留白区域有非空地符号
- 禁放区有非空地符号
- 无效符号

**AI修复错误**（Module 3处理）:
- 缺少元素（主焦点或次要元素未找到）
- 元素数量不足
- 对象不完整（footprint错误）
- 其他复杂布局问题

**错误分类机制**（Module 3内部）:
Module 3会自动将错误按以下类型分类：
- `dimension`: 尺寸相关错误
- `margin`: 边界留白错误
- `forbidden_zone`: 禁放区错误
- `invalid_symbol`: 无效符号错误
- `footprint`: 对象完整性错误
- `missing_element`: 缺少元素错误
- `count`: 数量错误
- `other`: 其他错误

每类错误最多显示10个，便于AI理解和修复。

---

### 5. AutoFixer: 自动修正器

**模块名称**: `AutoFixer`  
**文件位置**: `backend/modules/auto_fixer.py`  
**职责**: 自动修正简单错误，无需AI

#### 何时调用
- 验证发现简单错误时
- 在调用AI修复之前

#### 如何调用

```python
from modules.auto_fixer import AutoFixer

# 初始化
fixer = AutoFixer()

# 判断是否可以自动修正
can_fix = fixer.can_fix("地图高度不匹配：期望 30 行，实际 25 行")

# 自动修正
fixed_map, remaining_errors = fixer.fix(json_config, ascii_map, errors)
```

#### 可修正的错误类型
- 地图尺寸不匹配
- 边界留白区域有非空地符号
- 禁放区有非空地符号
- 无效符号

#### 修正策略
- 自动调整地图尺寸
- 将边界和禁放区的非空地符号替换为'.'
- 将无效符号替换为'.'

---

### 6. RandomMapGenerator: 随机地图生成器（Backup）

**模块名称**: `RandomMapGenerator`  
**文件位置**: `backend/modules/random_map_generator.py`  
**职责**: 作为最后的backup机制，当AI生成失败时随机生成ASCII地图

#### 何时调用
- 所有AI重试（默认10次）均失败后
- 需要保证系统始终能生成有效地图时
- 作为最后的fallback机制

#### 如何调用

```python
from modules.random_map_generator import RandomMapGenerator

# 初始化（可选：设置随机种子）
generator = RandomMapGenerator(seed=42)  # 固定种子用于测试
# 或
generator = RandomMapGenerator()  # 使用系统时间作为种子

# 生成ASCII地图
ascii_map = generator.generate(json_config)
```

#### 输入参数
- `json_format` (dict): JSON配置对象

#### 输出格式
随机生成的ASCII地图字符串，满足所有约束条件

#### 生成策略

**约束遵守**:
- ✅ 地图尺寸精确匹配 `ascii_grid`
- ✅ 边界留白区域（margin）保持为 '.'
- ✅ 禁放区（forbidden zones）保持为空
- ✅ 元素完整占用其 `size_hint` 矩形
- ✅ 无重叠放置

**元素放置**:
- 主焦点元素优先放置（priority=1）
- 次要元素按 `count` 要求放置（priority=2）
- 随机选择可用位置
- 确保元素数量正确

**随机性**:
- 使用随机种子（默认系统时间）
- 每次生成结果不同
- 可设置固定种子用于测试

#### 使用场景

1. **AI生成失败**: 当所有AI重试都失败时自动调用
2. **保证可用性**: 确保系统始终能生成有效地图
3. **快速原型**: 需要快速生成符合约束的地图时

#### 注意事项

- Backup生成器生成的地图布局是随机的，可能不如AI生成的地图美观
- 如果可用空间不足，可能无法放置所有要求的元素
- 建议优先使用AI生成，backup仅作为最后的保障

---

### 7. LuaGenerator: LUA脚本生成器

**模块名称**: `LuaGenerator`  
**文件位置**: `backend/modules/lua_generator.py`  
**职责**: 将验证通过的ASCII地图转换为LUA脚本

#### 何时调用
- 地图验证通过后
- 需要生成游戏可用的LUA脚本时

#### 如何调用

```python
from modules.lua_generator import LuaGenerator

# 初始化
generator = LuaGenerator()

# 生成LUA脚本
lua_script = generator.generate(json_config, ascii_map)
```

#### 输出格式
LUA脚本，包含：
- 地图元数据
- 对象放置信息
- 坐标和尺寸信息

---

## API接口文档

### 基础URL
```
http://localhost:5000/api
```

### 1. 健康检查

**端点**: `GET /api/health`

**响应**:
```json
{
    "status": "ok",
    "message": "Server is running"
}
```

---

### 2. 配置管理

**端点**: `POST /api/config`

**请求体**:
```json
{
    "user_id": "default",
    "api_key": "sk-...",
    "model": "gpt-4o"
}
```

**响应**:
```json
{
    "status": "success"
}
```

---

### 3. Prompt管理

#### 3.1 Module 1 Prompt

**端点**: `GET /api/prompt/module1`  
**端点**: `POST /api/prompt/module1`

**GET响应**:
```json
{
    "prompt": "{JSON格式的prompt配置}"
}
```

**POST请求体**:
```json
{
    "prompt": "{JSON格式的prompt配置}"
}
```

#### 3.2 Module 2 Prompt

**端点**: `GET /api/prompt/module2`  
**端点**: `POST /api/prompt/module2`

用法同Module 1

#### 3.3 Module 3 Prompt

**端点**: `GET /api/prompt/module3`  
**端点**: `POST /api/prompt/module3`

用法同Module 1

---

### 4. 生成接口

#### 4.1 完整流程

**端点**: `POST /api/generate/full`

**请求体**:
```json
{
    "user_id": "default",
    "natural_language": "创建一个古代城市市场...",
    "building_list": [
        {
            "symbol": "B",
            "id": "Build_Build3",
            "label": "MainBuilding",
            "size_hint": [3, 3],
            "count": 1
        }
    ],
    "max_retries": 10
}
```

**响应**:
```json
{
    "status": "success",
    "json_format": {...},
    "ascii_map": "...",
    "lua_script": "...",
    "attempt_history": [
        {
            "attempt_number": 1,
            "ascii_map": "...",
            "validation_result": {
                "valid": false,
                "errors": [...],
                "error_count": 5
            },
            "auto_fixed": true,
            "mode": "generate"
        }
    ]
}
```

#### 4.2 步骤1: 生成JSON

**端点**: `POST /api/generate/step1`

**请求体**:
```json
{
    "user_id": "default",
    "natural_language": "...",
    "building_list": [...]
}
```

**响应**:
```json
{
    "status": "success",
    "json": {...}
}
```

#### 4.3 步骤2: 生成ASCII

**端点**: `POST /api/generate/step2`

**请求体**:
```json
{
    "user_id": "default",
    "json_format": {...}
}
```

**响应**:
```json
{
    "status": "success",
    "ascii_map": "..."
}
```

---

## Prompt配置

### Module 1 Prompt结构

```json
{
    "system": "You are a professional Game Map Configuration Generator...",
    "task": "Analyze the user's natural language input...",
    "schema": {
        "block_metadata": {...},
        "palette": {...},
        "composition": {...},
        "spatial_constraints": {...}
    },
    "inference_rules": [...],
    "output_rules": [...],
    "user_input_placeholder": "{user_input}"
}
```

### Module 2 Prompt结构

```json
{
    "system": "You are an ASCII map generator...",
    "task": "Read the provided JSON configuration...",
    "hard_constraints": [...],
    "soft_constraints": [...],
    "template": {
        "prompt": "You are an ASCII map generator..."
    }
}
```

### Module 3 Prompt结构（优化版）

```json
{
    "system": "You are an ASCII map error fixer...",
    "task": "Given an ASCII map with validation errors...",
    "fixing_guidelines": {...},
    "error_categories": {...},
    "template": {
        "prompt": "Fix the errors in this ASCII map.\n\nREQUIREMENTS:\n- Size: {grid_height} lines × {grid_width} characters (exact)\n- Margin: {margin} cells...\n- Valid symbols: {palette_keys}\n- Symbol sizes: {palette_sizes}\n\nREQUIRED ELEMENTS:\n- Main focus: {main_focus_type} (1 instance)\n- Secondary: {secondary_elements_summary}\n\nCURRENT MAP:\n{current_ascii_map}\n\nERRORS ({error_count} total):\n{errors_list}\n\nFIXING RULES:\n1. Fix dimension errors...\n2. Fix margin/forbidden zone errors...\n..."
    }
}
```

**优化特点**:
- 简化的信息结构，只包含修复必需的信息
- 错误按类别分组显示，便于AI理解
- 针对性的修复规则，提高修复成功率
- Token使用减少约40-50%

---

## 工作流程

### 完整流程

```
1. 用户输入自然语言描述
   ↓
2. AI Module 1: 生成JSON配置
   ↓
3. AI Module 2: 生成ASCII地图
   ↓
4. MapValidator: 验证地图
   ↓
5. 如果验证失败:
   a. AutoFixer: 自动修正简单错误
   b. 如果仍有错误: AI Module 3 修复
   c. 重新验证
   d. 重复步骤5（最多10次）
   ↓
6. 如果所有AI重试失败:
   a. RandomMapGenerator: 使用backup随机生成器
   b. 验证生成的地图
   ↓
7. 验证通过
   ↓
8. LuaGenerator: 生成LUA脚本
   ↓
9. 返回结果
```

### 错误处理流程

```
验证失败
   ↓
分类错误（简单/复杂）
   ↓
简单错误 → AutoFixer自动修正
   ↓
仍有复杂错误 → AI Module 3修复
   ↓
重新验证
   ↓
成功或达到最大重试次数（10次）
   ↓
如果所有AI重试失败 → RandomMapGenerator（Backup）
   ↓
验证backup生成的地图
   ↓
成功或返回错误
```

---

## 模型推荐

### 总体推荐

| 模块 | 推荐模型 | 备选模型 | 原因 |
|------|---------|---------|------|
| Module 1 | gpt-4o | gpt-4o-mini, gpt-5.1 | 需要理解自然语言并生成结构化JSON |
| Module 2 | gpt-4o | gpt-4o-mini, gpt-5.1 | 需要精确生成符合约束的ASCII地图 |
| Module 3 | gpt-4o | gpt-4o-mini | 修复需要精确性，使用低温度 |

### 模型选择建议

1. **预算优先**: 所有模块使用 `gpt-4o-mini`
2. **质量优先**: 所有模块使用 `gpt-4o` 或 `gpt-5.1`
3. **平衡方案**: Module 1和2使用 `gpt-4o`，Module 3使用 `gpt-4o-mini`

### 模型参数

#### Module 1
- `temperature`: 0.7
- `response_format`: `{"type": "json_object"}`

#### Module 2
- `temperature`: 0.7
- `max_tokens` / `max_completion_tokens`: 2000

#### Module 3
- `temperature`: 0.3（较低，更专注修复）
- `max_tokens` / `max_completion_tokens`: 2000
- **Prompt优化**: 简化信息结构，错误分类显示，Token使用减少40-50%

---

## 部署指南

### 环境要求

- Python 3.8+
- Flask 3.0.0
- flask-cors 4.0.0
- openai >= 1.40.0
- httpx == 0.27.2

### 安装步骤

1. **安装依赖**
```bash
pip install -r requirements.txt
```

2. **配置环境变量**（可选）
```bash
# .env文件
OPENAI_API_KEY=your-api-key
```

3. **启动后端服务器**
```bash
cd backend
python app.py
```

4. **启动前端**
```bash
# 使用任何HTTP服务器，或直接用浏览器打开index.html
```

### 目录结构

```
project/
├── backend/
│   ├── app.py                 # Flask主应用
│   ├── modules/
│   │   ├── ai_module_1.py     # 自然语言→JSON
│   │   ├── ai_module_2.py     # JSON→ASCII（生成）
│   │   ├── ai_module_3.py     # ASCII修复
│   │   ├── validator.py       # 地图验证
│   │   ├── auto_fixer.py      # 自动修正
│   │   ├── random_map_generator.py  # Backup随机生成器
│   │   └── lua_generator.py   # LUA生成
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── app.js
│   └── styles.css
└── docs/
    └── TECHNICAL_DOCUMENTATION.md
```

---

## 关键设计决策

### 1. 模块分离
- **生成和修复分离**: Module 2负责生成，Module 3负责修复
- **优势**: 职责清晰，prompt可以针对性优化

### 2. 自动修正优先
- **简单错误自动修正**: 减少AI调用，提高效率
- **复杂错误AI修复**: 保留AI的灵活性

### 3. Backup机制
- **RandomMapGenerator**: 当所有AI重试失败时，使用随机生成器保证系统可用性
- **保证输出**: 确保系统始终能生成有效的地图和LUA脚本
- **随机性**: 每次生成结果不同，具有一定随机性

### 4. 重试机制与Backup
- **最大重试10次**: 提高成功率，平衡成本
- **记录尝试历史**: 便于调试和分析
- **错误分类处理**: 简单错误自动修正，复杂错误AI修复
- **Backup机制**: 所有AI重试失败后，自动使用RandomMapGenerator保证输出

### 5. Prompt配置
- **JSON格式**: 便于管理和调整
- **模板化**: 支持动态替换参数

### 6. Backup机制
- **RandomMapGenerator**: 纯Python实现，无需AI调用
- **保证可用性**: 确保系统始终能生成有效地图
- **随机性**: 每次生成结果不同

---

## 扩展建议

### 1. 添加缓存
- 缓存常见配置的生成结果
- 减少重复的AI调用

### 2. 批量处理
- 支持批量生成多个地图
- 提高处理效率

### 3. 自定义验证规则
- 允许用户自定义验证规则
- 支持特定游戏的约束

### 4. 可视化预览
- 添加ASCII地图的可视化预览
- 支持交互式编辑

---

## 常见问题

### Q: 为什么需要三个AI模块？
A: 职责分离。Module 1处理自然语言理解，Module 2专注生成，Module 3专注修复，每个模块可以独立优化。

### Q: 自动修正和AI修复的区别？
A: 自动修正处理简单、规则明确的错误（如尺寸、边界），AI修复处理复杂、需要理解上下文的错误（如布局、元素缺失）。

### Q: 如何选择合适的模型？
A: 根据预算和质量要求。预算优先用mini模型，质量优先用标准模型，平衡方案可以混合使用。

### Q: Prompt可以自定义吗？
A: 可以。通过API接口可以获取和设置每个模块的prompt配置。

---

## 联系与支持

如有问题或建议，请参考代码注释或提交Issue。

---

**文档版本**: 1.2  
**最后更新**: 2026-01-13

**更新内容**:
- AI Module 3 Prompt优化说明
- 错误分类机制详细说明
- 最大重试次数更新为10次
- Token优化说明
- 新增RandomMapGenerator（Backup机制）说明