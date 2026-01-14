# 项目结构说明

## 目录结构

```
Map/
├── backend/                 # 后端服务器
│   ├── __init__.py
│   ├── app.py              # Flask主应用，API路由
│   └── modules/            # 核心功能模块
│       ├── __init__.py
│       ├── ai_module_1.py  # AI模块1：自然语言→JSON
│       ├── ai_module_2.py  # AI模块2：JSON→ASCII地图
│       ├── validator.py    # 验证器：验证ASCII地图
│       └── lua_generator.py # Lua生成器：ASCII→Lua脚本
│
├── frontend/               # 前端界面
│   ├── index.html         # 主页面
│   ├── styles.css         # 样式文件
│   └── app.js             # 前端逻辑
│
├── requirements.txt        # Python依赖
├── package.json           # Node.js配置（可选）
├── README.md              # 完整文档
├── QUICKSTART.md          # 快速开始指南
├── start.bat              # Windows启动脚本
└── start.sh               # Linux/Mac启动脚本
```

## 核心模块说明

### 1. AI模块1 (ai_module_1.py)
- **功能**: 将自然语言转换为标准JSON格式
- **技术**: OpenAI API + JSON Schema模式
- **输入**: 自然语言描述
- **输出**: JSON配置对象

### 2. AI模块2 (ai_module_2.py)
- **功能**: 根据JSON配置生成ASCII艺术地图
- **技术**: OpenAI API
- **输入**: JSON配置对象
- **输出**: ASCII地图字符串

### 3. 验证器 (validator.py)
- **功能**: 验证ASCII地图是否符合JSON规范
- **检查项**:
  - 地图尺寸
  - 边界留白
  - 禁放区
  - 符号有效性
  - 对象完整性
  - 布局要求
- **输出**: 验证结果（通过/失败 + 错误列表）

### 4. Lua生成器 (lua_generator.py)
- **功能**: 将ASCII地图转换为Lua脚本
- **输入**: JSON配置 + ASCII地图
- **输出**: 可执行的Lua脚本

## API端点

### 配置相关
- `POST /api/config` - 设置API Key和模型
- `GET/POST /api/prompt/module1` - 获取/更新模块1的prompt
- `GET/POST /api/prompt/module2` - 获取/更新模块2的prompt

### 生成相关
- `POST /api/generate/full` - 完整流程（推荐）
- `POST /api/generate/step1` - 步骤1：自然语言→JSON
- `POST /api/generate/step2` - 步骤2：JSON→ASCII
- `POST /api/validate` - 步骤3：验证
- `POST /api/generate/lua` - 步骤4：生成Lua

## 数据流

```
用户输入（自然语言）
    ↓
[AI模块1] → JSON格式
    ↓
[AI模块2] → ASCII地图
    ↓
[验证器] → 验证结果
    ↓ (如果通过)
[Lua生成器] → Lua脚本
```

## 关键技术

1. **JSON Schema验证**: 使用OpenAI的JSON Schema模式确保输出格式正确
2. **自动重试机制**: ASCII地图生成失败时自动重试（最多3次）
3. **连通组件检测**: 用于识别和验证地图中的对象
4. **坐标转换**: ASCII网格坐标到实际游戏坐标的转换

## 扩展建议

1. **数据库存储**: 可以添加数据库存储用户配置和历史记录
2. **用户认证**: 添加用户登录和权限管理
3. **批量处理**: 支持批量生成多个地图
4. **模板系统**: 预定义的地图模板
5. **可视化预览**: 将ASCII地图转换为图形化预览
