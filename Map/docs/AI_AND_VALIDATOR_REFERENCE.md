# AI模式与验证器参考文档

本文档详细说明了系统中所有AI模式的提示词、输入输出，以及所有验证器的代码位置、输入输出。

---

## 第一部分：AI模式说明

系统中包含3个AI模块，每个模块都调用AI API来完成特定任务。

---

### AI Module 1: 自然语言转JSON配置

**模块位置**: `backend/modules/ai_module_1.py`  
**类名**: `AIModule1`  
**主要方法**: `generate(natural_language, building_list=None)`

#### 提示词（Prompt）

提示词由系统提示和用户提示两部分组成：

**系统提示（System Message）**:
```
You are a JSON generator. Always return valid JSON matching the provided format. Output only JSON, no explanations, no markdown code blocks.
```

**用户提示（User Message）**:
提示词基于 `_default_prompt_config` 配置构建，包含以下部分：

1. **System描述**: 
   - "You are a professional Game Map Configuration Generator. Users describe a desired map in natural language. Convert the description into a complete, valid, and parseable JSON configuration object that is consistent, program-checkable, and suitable for downstream ASCII-map generation."

2. **任务说明**: 
   - 分析用户输入，提取所有相关细节，用合理的推断填充缺失字段

3. **Schema定义**: 
   - `block_metadata`: 包含 block_id, theme, size, ascii_grid
   - `palette`: 符号到资产信息的映射（id, label, size_hint）
   - `composition`: 包含 style, symmetry, main_focus, secondary_elements
   - `spatial_constraints`: 包含 forbidden_zones, margin

4. **推理规则（Inference Rules）**:
   - 如果用户未指定 ascii_grid，默认为 [30,30]
   - 如果用户未指定 size，根据 ascii_grid 推断比例
   - 如果用户未指定 block_id，默认为 1
   - 避免过度设计，不添加用户未暗示的复杂元素

5. **输出规则（Output Rules）**:
   - 只返回最终的JSON对象
   - 不使用markdown代码块
   - 不使用解释性文本
   - 所有字符串使用双引号
   - 必须包含顶层键：block_metadata, palette, composition, spatial_constraints

6. **用户定义元素（如果提供building_list）**:
   - 显示必需的元素定义
   - 要求AI使用预定义的符号，不创建新符号
   - 要求数量匹配

**完整提示词示例**（查看代码位置：`backend/modules/ai_module_1.py` 第210-268行的 `_build_prompt_text` 方法）

#### 输入（Input）

- **natural_language** (str): 用户的自然语言描述，例如 "创建一个30x30的古代城市市场，中心有一个主建筑，周围有4个小摊位"
- **building_list** (list, 可选): 用户定义的元素列表，格式：
  ```python
  [
      {
          "symbol": "B",      # 符号（单个字符）
          "id": "building_1", # 资产ID
          "label": "主建筑",   # 标签
          "size_hint": [3, 3], # 尺寸提示 [宽, 高]
          "count": 1          # 期望数量（可选）
      },
      ...
  ]
  ```

#### 输出（Output）

- **返回值** (dict): JSON配置对象，包含以下结构：
  ```python
  {
      "block_metadata": {
          "block_id": 1,
          "theme": "AncientCity_Market",
          "size": [120, 120],
          "ascii_grid": [30, 30]
      },
      "palette": {
          "B": {
              "id": "building_1",
              "label": "主建筑",
              "size_hint": [3, 3]
          },
          "T": {
              "id": "stall_1",
              "label": "摊位",
              "size_hint": [1, 1]
          }
      },
      "composition": {
          "style": "balanced",
          "symmetry": "none",
          "main_focus": {
              "type": "B",
              "position_anchor": "center",
              "importance": "high"
          },
          "secondary_elements": [
              {
                  "type": "T",
                  "count": 4,
                  "logic": "near_main_focus"
              }
          ]
      },
      "spatial_constraints": {
          "forbidden_zones": [],
          "margin": 2
      }
  }
  ```

#### API调用参数

- **模型**: 用户配置的模型（默认 gpt-5.1）
- **response_format**: `{"type": "json_object"}` （JSON模式）
- **temperature**: 0.7

---

### AI Module 2: JSON转ASCII地图（生成模式）

**模块位置**: `backend/modules/ai_module_2.py`  
**类名**: `AIModule2`  
**主要方法**: `generate(json_format)`

#### 提示词（Prompt）

**系统提示（System Message）**:
```
You are an ASCII map generator. Output only the ASCII map, no explanations.
```

**用户提示（User Message）**:
提示词基于 `_default_prompt_config` 配置构建，使用模板 `template.prompt`，包含：

1. **硬约束（Hard Constraints）**:
   - 输出必须恰好 {grid_height} 行
   - 每行必须恰好 {grid_width} 个字符
   - 使用 '.' 作为唯一的空地面字符
   - 允许的非空字符只能是调色板键：{palette_keys}
   - 边界留白规则：margin={margin} 的所有外层单元格必须是 '.'
   - 禁放区规则：所有禁放区内的单元格必须是 '.'
   - 对象占用规则：每个对象必须完整占用其 size_hint 指定的矩形
   - 无重叠和无越界

2. **布局意图（Layout Intent）**:
   - style: {style} (cluttered/sparse/balanced)
   - symmetry: {symmetry} (none/horizontal/vertical/both)
   - main_focus: type={main_focus_type}, anchor={main_focus_anchor}
   - secondary_elements: 每个元素的类型、数量、逻辑

3. **调色板信息（Palette Info）**:
   - 每个符号的 id, label, size_hint

4. **禁放区信息（Forbidden Zones）**:
   - 每个禁放区的矩形坐标和原因

5. **完整JSON配置**:
   - 完整的JSON配置对象（用于参考）

**完整提示词示例**（查看代码位置：`backend/modules/ai_module_2.py` 第151-213行的 `_build_prompt_text` 方法）

#### 输入（Input）

- **json_format** (dict): JSON配置对象，格式与AI Module 1的输出相同

#### 输出（Output）

- **返回值** (str): ASCII地图字符串，例如：
  ```
  ..............................
  ..............................
  ...........TTT...............
  ...........TBT...............
  ...........TTT...............
  ..............................
  ..............................
  ```
  - 每行恰好 {grid_width} 个字符
  - 总共恰好 {grid_height} 行
  - 使用 '.' 表示空地
  - 使用调色板中的符号表示对象

#### API调用参数

- **模型**: 用户配置的模型（默认 gpt-5.1）
- **temperature**: 0.7
- **max_tokens** 或 **max_completion_tokens**: 2000（根据模型版本选择）

---

### AI Module 3: ASCII地图修复

**模块位置**: `backend/modules/ai_module_3.py`  
**类名**: `AIModule3`  
**主要方法**: `fix(json_format, current_ascii_map, errors)`

#### 提示词（Prompt）

**系统提示（System Message）**:
```
You are an ASCII map error fixer. Output only the corrected ASCII map, no explanations, no code fences.
```

**用户提示（User Message）**:
提示词基于 `_default_prompt_config` 配置构建，使用模板 `template.prompt`，包含：

1. **要求（Requirements）**:
   - 尺寸：{grid_height} 行 × {grid_width} 字符（精确）
   - 边界留白：{margin} 个单元格
   - 禁放区：{forbidden_zones_text}
   - 有效符号：{palette_keys}
   - 符号尺寸：{palette_sizes}

2. **必需元素（Required Elements）**:
   - 主焦点：{main_focus_type} (1个实例)
   - 次要元素：{secondary_elements_summary}

3. **当前地图（Current Map）**:
   - 显示当前有错误的ASCII地图

4. **错误列表（Errors）**:
   - 按类别分组的错误（维度错误、边界留白错误、禁放区错误、无效符号错误、占用错误、缺失元素错误、数量错误等）
   - 每类最多显示10个错误

5. **修复规则（Fixing Rules）**:
   - 修复维度错误：调整为恰好 {grid_height}×{grid_width}
   - 修复边界留白/禁放区错误：将非 '.' 替换为 '.'
   - 修复无效符号：替换为有效符号
   - 修复占用错误：确保对象是完整的矩形
   - 修复缺失元素：添加必需元素
   - 修复数量错误：调整数量以匹配要求
   - 保留所有正确的单元格不变

**完整提示词示例**（查看代码位置：`backend/modules/ai_module_3.py` 第188-233行的 `_build_prompt_text` 方法）

#### 输入（Input）

- **json_format** (dict): JSON配置对象
- **current_ascii_map** (str): 当前有错误的ASCII地图字符串
- **errors** (list): 错误列表，每个错误是一个字符串，例如：
  ```python
  [
      "地图高度不匹配：期望 30 行，实际 28 行",
      "边界留白区域 (0, 0) 应该是 '.'，但发现 'B'",
      "符号 'B' 的对象在 (10, 10) 附近不完整：期望 3×3，实际 2×3"
  ]
  ```

#### 输出（Output）

- **返回值** (str): 修复后的ASCII地图字符串，格式与AI Module 2的输出相同

#### API调用参数

- **模型**: 用户配置的模型（默认 gpt-5.1）
- **temperature**: 0.3（较低温度，更专注于修复）
- **max_tokens** 或 **max_completion_tokens**: 2000（根据模型版本选择）

---

## 第二部分：验证器说明

系统中包含1个主要验证器，用于验证ASCII地图是否符合JSON配置的要求。

---

### MapValidator: 地图验证器

**模块位置**: `backend/modules/validator.py`  
**类名**: `MapValidator`  
**主要方法**: `validate(json_format, ascii_map)`

#### 代码位置索引

验证器的主要验证逻辑分布在以下位置：

1. **尺寸验证**（第14-38行）
   - 检查地图高度是否匹配
   - 检查每行宽度是否匹配
   - 位置：`backend/modules/validator.py` 第14-38行

2. **边界留白验证**（第40-51行）
   - 检查边界留白区域是否都是 '.'
   - 位置：`backend/modules/validator.py` 第40-51行

3. **禁放区验证**（第53-64行）
   - 检查禁放区内的单元格是否都是 '.'
   - 位置：`backend/modules/validator.py` 第53-64行

4. **符号有效性验证**（第66-75行）
   - 检查所有符号是否都在调色板中或为 '.'
   - 位置：`backend/modules/validator.py` 第66-75行

5. **对象完整性验证**（第77-142行）
   - 识别每个对象的连通组件
   - 检查每个对象是否完整占用其 size_hint 指定的矩形
   - 检查矩形内是否都是同一符号
   - 位置：`backend/modules/validator.py` 第77-142行

6. **布局要求验证**（第144-174行）
   - 检查主焦点元素是否存在
   - 检查次要元素数量是否满足要求
   - 位置：`backend/modules/validator.py` 第144-174行

#### 输入（Input）

- **json_format** (dict): JSON配置对象，格式与AI Module 1的输出相同
- **ascii_map** (str): ASCII地图字符串，格式与AI Module 2的输出相同

#### 输出（Output）

- **返回值** (dict): 验证结果字典，格式：
  ```python
  {
      "valid": bool,      # 是否通过验证
      "errors": list      # 错误列表，每个错误是一个字符串
  }
  ```

**示例输出**：
```python
{
    "valid": False,
    "errors": [
        "地图高度不匹配：期望 30 行，实际 28 行",
        "边界留白区域 (0, 0) 应该是 '.'，但发现 'B'",
        "符号 'B' 的对象在 (10, 10) 附近不完整：期望 3×3，实际 2×3",
        "未找到主焦点元素 'B'",
        "次要元素 'T' 数量不足：期望至少 4 个，实际 2 个"
    ]
}
```

#### 验证算法说明

1. **尺寸验证算法**:
   - 将ASCII地图按行分割
   - 移除空行和尾随空格
   - 检查行数是否等于 `ascii_grid[1]`
   - 检查每行长度是否等于 `ascii_grid[0]`
   - 如果高度不匹配，立即返回（不继续检查宽度）

2. **边界留白验证算法**:
   - 遍历所有单元格 (x, y)
   - 检查是否在边界留白区域：`x < margin OR x >= width - margin OR y < margin OR y >= height - margin`
   - 如果在边界留白区域且不是 '.'，记录错误

3. **禁放区验证算法**:
   - 遍历所有禁放区
   - 对于每个禁放区矩形 [x1, y1, x2, y2)，遍历其内的所有单元格
   - 检查单元格是否在边界内
   - 如果不是 '.'，记录错误
   - 注意：矩形使用半开区间 [x1, x2), [y1, y2)

4. **符号有效性验证算法**:
   - 从调色板中提取所有有效符号
   - 添加 '.' 到有效符号集合
   - 遍历所有单元格，检查符号是否在有效符号集合中

5. **对象完整性验证算法**:
   - 使用BFS（广度优先搜索）识别每个符号的连通组件
   - 对于每个连通组件（对象）：
     - 计算边界框（最小/最大x和y坐标）
     - 检查实际尺寸是否等于 size_hint
     - 检查边界框内的所有单元格是否都是该符号
   - 如果尺寸不匹配或矩形内有不一致符号，记录错误

6. **布局要求验证算法**:
   - 主焦点验证：遍历所有单元格，查找主焦点符号
   - 次要元素数量验证：
     - 对于每个次要元素类型，统计地图中该符号的出现次数
     - 检查实际数量是否大于等于期望数量

#### 调用位置

验证器在以下位置被调用：

1. **独立验证API**（`backend/app.py` 第123-133行）
   - 路由：`/api/validate`
   - 用途：用户手动验证地图

2. **完整流程API**（`backend/app.py` 第192-273行）
   - 路由：`/api/generate/full`
   - 用途：在生成流程中自动验证
   - 每次生成或修复后都会调用验证器

---

## 相关模块

### AutoFixer: 自动修正器

虽然AutoFixer不是验证器，但它与验证器配合使用，用于自动修正简单错误。

**模块位置**: `backend/modules/auto_fixer.py`  
**类名**: `AutoFixer`  
**主要方法**: `fix(json_format, ascii_map, errors)`

#### 代码位置索引

1. **尺寸修正**（第51-77行）
   - 修正地图高度和宽度
   - 位置：`backend/modules/auto_fixer.py` 第51-77行

2. **边界留白修正**（第79-92行）
   - 将边界留白区域的非 '.' 符号替换为 '.'
   - 位置：`backend/modules/auto_fixer.py` 第79-92行

3. **禁放区修正**（第94-110行）
   - 将禁放区内的非 '.' 符号替换为 '.'
   - 位置：`backend/modules/auto_fixer.py` 第94-110行

4. **无效符号修正**（第112-123行）
   - 将无效符号替换为 '.'
   - 位置：`backend/modules/auto_fixer.py` 第112-123行

#### 输入（Input）

- **json_format** (dict): JSON配置对象
- **ascii_map** (str): 有错误的ASCII地图字符串
- **errors** (list): 错误列表

#### 输出（Output）

- **返回值** (tuple): `(fixed_ascii_map, remaining_errors)`
  - `fixed_ascii_map` (str): 修正后的ASCII地图
  - `remaining_errors` (list): 无法自动修正的复杂错误列表

---

## 总结

### AI模式总结

| 模块 | 功能 | 输入 | 输出 | 提示词位置 |
|------|------|------|------|-----------|
| AI Module 1 | 自然语言转JSON | 自然语言描述 + building_list | JSON配置 | `ai_module_1.py` 第210-268行 |
| AI Module 2 | JSON转ASCII（生成） | JSON配置 | ASCII地图 | `ai_module_2.py` 第151-213行 |
| AI Module 3 | ASCII修复 | JSON配置 + ASCII地图 + 错误列表 | 修复后的ASCII地图 | `ai_module_3.py` 第188-233行 |

### 验证器总结

| 验证器 | 功能 | 输入 | 输出 | 代码位置 |
|--------|------|------|------|----------|
| MapValidator | 验证地图 | JSON配置 + ASCII地图 | 验证结果（valid + errors） | `validator.py` 第6-179行 |

### 自动修正器总结

| 模块 | 功能 | 输入 | 输出 | 代码位置 |
|------|------|------|------|----------|
| AutoFixer | 自动修正简单错误 | JSON配置 + ASCII地图 + 错误列表 | 修正后的地图 + 剩余错误 | `auto_fixer.py` 第18-130行 |

---

## 查看完整代码

要查看完整的提示词构建逻辑和验证算法，请参考以下文件：

- **AI Module 1**: `backend/modules/ai_module_1.py`
- **AI Module 2**: `backend/modules/ai_module_2.py`
- **AI Module 3**: `backend/modules/ai_module_3.py`
- **MapValidator**: `backend/modules/validator.py`
- **AutoFixer**: `backend/modules/auto_fixer.py`
