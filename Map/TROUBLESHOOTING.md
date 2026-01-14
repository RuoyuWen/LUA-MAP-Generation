# 故障排除指南

## "Failed to fetch" 错误

如果遇到 "Failed to fetch" 或 "无法连接到后端服务器" 错误，请按以下步骤排查：

### 1. 检查后端服务器是否运行

**Windows:**
```bash
# 打开命令提示符或PowerShell
cd backend
python app.py
```

**Linux/Mac:**
```bash
cd backend
python3 app.py
```

你应该看到类似这样的输出：
```
 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

### 2. 检查端口是否被占用

如果5000端口被占用，你会看到错误：
```
OSError: [Errno 48] Address already in use
```

**解决方案：**
- 关闭占用5000端口的其他程序
- 或修改 `backend/app.py` 中的端口号：
  ```python
  app.run(debug=True, port=5001)  # 改为其他端口
  ```
  然后修改 `frontend/app.js` 中的API地址：
  ```javascript
  const API_BASE = 'http://localhost:5001/api';
  ```

### 3. 检查防火墙设置

确保防火墙允许本地5000端口的连接。

**Windows:**
- 打开"Windows Defender 防火墙"
- 检查是否阻止了Python或Flask

**Linux:**
```bash
# 检查防火墙状态
sudo ufw status
# 如果需要，允许5000端口
sudo ufw allow 5000
```

### 4. 检查浏览器控制台

1. 打开浏览器开发者工具（F12）
2. 切换到"Console"标签
3. 查看是否有CORS错误或其他错误信息

### 5. 使用本地服务器打开前端

**不要直接用 `file://` 打开HTML文件**，这会导致CORS问题。

**正确方式：**

**方式1：使用Python内置服务器**
```bash
cd frontend
python -m http.server 8000
```
然后访问 `http://localhost:8000`

**方式2：使用Node.js http-server**
```bash
npm install -g http-server
cd frontend
http-server -p 8000
```

**方式3：使用VS Code Live Server插件**
- 安装"Live Server"插件
- 右键点击 `index.html` -> "Open with Live Server"

### 6. 检查API地址配置

确保 `frontend/app.js` 中的API地址正确：
```javascript
const API_BASE = 'http://localhost:5000/api';
```

如果后端运行在其他地址或端口，需要相应修改。

### 7. 测试后端连接

在浏览器中直接访问：
```
http://localhost:5000/api/health
```

应该返回：
```json
{"status": "ok", "message": "Server is running"}
```

如果无法访问，说明后端服务器没有正常运行。

### 8. 检查Python依赖

确保所有依赖已安装：
```bash
pip install -r requirements.txt
```

检查关键依赖：
- flask
- flask-cors
- openai

### 9. 常见错误和解决方案

#### 错误：ModuleNotFoundError: No module named 'flask'
**解决：** `pip install flask flask-cors`

#### 错误：ImportError: cannot import name 'AIModule1'
**解决：** 确保在 `backend` 目录下运行 `python app.py`

#### 错误：CORS policy blocked
**解决：** 确保使用本地服务器打开前端，不要直接用 `file://` 打开

#### 错误：Connection refused
**解决：** 检查后端服务器是否正在运行

### 10. 调试步骤

1. **检查后端日志**
   - 查看运行 `python app.py` 的终端窗口
   - 查看是否有错误信息

2. **检查网络请求**
   - 打开浏览器开发者工具（F12）
   - 切换到"Network"标签
   - 尝试执行操作，查看请求是否发送
   - 查看请求的状态码和响应

3. **测试API端点**
   ```bash
   # 测试健康检查
   curl http://localhost:5000/api/health
   
   # 测试配置保存（需要先设置API Key）
   curl -X POST http://localhost:5000/api/config \
     -H "Content-Type: application/json" \
     -d '{"user_id":"test","api_key":"test","model":"gpt-4o-mini"}'
   ```

### 11. 仍然无法解决？

如果以上步骤都无法解决问题，请：

1. 检查Python版本（需要3.8+）：
   ```bash
   python --version
   ```

2. 重新安装依赖：
   ```bash
   pip uninstall flask flask-cors openai python-dotenv
   pip install -r requirements.txt
   ```

3. 检查系统日志（Linux/Mac）：
   ```bash
   journalctl -xe
   ```

4. 提供以下信息以便进一步诊断：
   - 操作系统版本
   - Python版本
   - 错误完整信息（包括浏览器控制台和终端输出）
   - 后端服务器启动日志

## 其他常见问题

### API Key错误
- 确保API Key格式正确（以 `sk-` 开头）
- 检查API Key是否有效且有余额
- 确保已保存配置

### 生成超时
- 检查网络连接
- 尝试使用更快的模型（如gpt-4o-mini）
- 增加超时时间（需要修改代码）

### 地图验证失败
- 查看验证结果中的具体错误
- 调整自然语言描述
- 尝试重新生成
