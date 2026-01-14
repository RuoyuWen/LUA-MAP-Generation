# 地图生成系统

一个基于AI的地图生成系统，能够将自然语言描述转换为游戏地图配置，并生成ASCII地图和LUA脚本。

## 功能特性

- 🎯 **自然语言理解**: 将用户的自然语言描述转换为结构化JSON配置
- 🗺️ **ASCII地图生成**: 根据JSON配置生成ASCII艺术地图
- ✅ **智能验证**: 自动验证地图是否符合规范
- 🔧 **自动修正**: 自动修正简单错误，AI修复复杂错误
- 📜 **LUA脚本生成**: 将验证通过的地图转换为游戏可用的LUA脚本

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动后端

```bash
cd backend
python app.py
```

后端将在 `http://localhost:5000` 启动

### 3. 打开前端

直接用浏览器打开 `frontend/index.html`

### 4. 使用步骤

1. 在"配置"标签页设置API Key和模型
2. 在"元素定义"区域定义地图元素
3. 在"生成"标签页输入自然语言描述
4. 点击"生成完整流程"

## 系统架构

```
自然语言 → [AI Module 1] → JSON配置
                ↓
         [AI Module 2] → ASCII地图
                ↓
         [验证 & 修正] → 验证通过
                ↓
         [LuaGenerator] → LUA脚本
```

## 模块说明

### AI Module 1: 自然语言转JSON
- **职责**: 将自然语言描述转换为JSON配置
- **模型推荐**: `gpt-4o`, `gpt-4o-mini`

### AI Module 2: JSON转ASCII（生成）
- **职责**: 根据JSON配置生成ASCII地图
- **模型推荐**: `gpt-4o`, `gpt-4o-mini`

### AI Module 3: ASCII修复
- **职责**: 修复ASCII地图中的错误
- **模型推荐**: `gpt-4o`, `gpt-4o-mini`

### MapValidator: 地图验证器
- **职责**: 验证地图是否符合规范

### AutoFixer: 自动修正器
- **职责**: 自动修正简单错误

### LuaGenerator: LUA脚本生成器
- **职责**: 生成LUA脚本

## 文档

- [完整技术文档](docs/TECHNICAL_DOCUMENTATION.md)
- [API快速参考](docs/API_QUICK_REFERENCE.md)

## 技术栈

- **后端**: Flask, OpenAI API
- **前端**: HTML, CSS, JavaScript
- **AI模型**: GPT-4o, GPT-5系列

## 许可证

MIT License
