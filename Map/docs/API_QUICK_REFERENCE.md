# API 快速参考

## 基础信息

**Base URL**: `http://localhost:5000/api`

**Content-Type**: `application/json`

---

## 端点列表

### 配置管理

#### 设置配置
```http
POST /api/config
Content-Type: application/json

{
    "user_id": "default",
    "api_key": "sk-...",
    "model": "gpt-4o"
}
```

#### 健康检查
```http
GET /api/health
```

---

### Prompt管理

#### Module 1 Prompt
```http
GET /api/prompt/module1
POST /api/prompt/module1
```

#### Module 2 Prompt
```http
GET /api/prompt/module2
POST /api/prompt/module2
```

#### Module 3 Prompt
```http
GET /api/prompt/module3
POST /api/prompt/module3
```

**POST请求体**:
```json
{
    "prompt": "{JSON格式的prompt配置}"
}
```

---

### 生成接口

#### 完整流程
```http
POST /api/generate/full
Content-Type: application/json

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

#### 步骤1: 生成JSON
```http
POST /api/generate/step1
Content-Type: application/json

{
    "user_id": "default",
    "natural_language": "...",
    "building_list": [...]
}
```

#### 步骤2: 生成ASCII
```http
POST /api/generate/step2
Content-Type: application/json

{
    "user_id": "default",
    "json_format": {...}
}
```

---

## 响应格式

### 成功响应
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
            "validation_result": {...},
            "auto_fixed": false,
            "mode": "generate"
        },
        {
            "attempt_number": "backup",
            "ascii_map": "...",
            "validation_result": {...},
            "auto_fixed": false,
            "mode": "backup_random_generator"
        }
    ]
}
```

**注意**: 如果使用了backup生成器，`attempt_history`中会包含`attempt_number: "backup"`的记录，`mode`为`"backup_random_generator"`。

### 错误响应
```json
{
    "error": "错误信息",
    "detail": "详细错误信息（可选）"
}
```

---

## 状态码

- `200`: 成功
- `400`: 请求错误（如未设置API key）
- `500`: 服务器错误

---

**文档版本**: 1.2  
**最后更新**: 2026-01-13

**更新内容**:
- 最大重试次数更新为10次
- 新增Backup机制说明（RandomMapGenerator）
- 更新响应格式说明（包含backup记录）