# 如何启动服务器

## 快速启动（Windows）

### 方法1：使用启动脚本
双击 `start.bat` 文件

### 方法2：手动启动
1. 打开命令提示符（CMD）或PowerShell
2. 进入项目目录：
   ```bash
   cd D:\测试\Lua\Map
   ```
3. 安装依赖（如果还没安装）：
   ```bash
   pip install -r requirements.txt
   ```
4. 启动后端：
   ```bash
   cd backend
   python app.py
   ```

## 快速启动（Linux/Mac）

### 方法1：使用启动脚本
```bash
chmod +x start.sh
./start.sh
```

### 方法2：手动启动
```bash
pip install -r requirements.txt
cd backend
python app.py
```

## 验证服务器是否启动成功

启动后，你应该看到类似这样的输出：
```
 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

## 然后打开前端

### 重要：不要直接双击 index.html！

**正确方式：**

1. **使用Python内置服务器（推荐）**
   ```bash
   # 打开新的终端窗口
   cd frontend
   python -m http.server 8000
   ```
   然后访问：`http://localhost:8000`

2. **或使用VS Code Live Server**
   - 安装"Live Server"插件
   - 右键点击 `frontend/index.html`
   - 选择"Open with Live Server"

## 常见问题

### 问题：端口5000已被占用
**解决：**
- 关闭占用5000端口的程序
- 或修改端口（见下方）

### 问题：找不到python命令
**解决：**
- Windows: 尝试使用 `py` 或 `python3`
- Linux/Mac: 尝试使用 `python3`

### 问题：ModuleNotFoundError
**解决：**
```bash
pip install flask flask-cors openai python-dotenv
```

## 修改端口（如果需要）

如果5000端口被占用，可以修改：

1. 编辑 `backend/app.py`，找到最后一行：
   ```python
   app.run(debug=True, port=5000)
   ```
   改为：
   ```python
   app.run(debug=True, port=5001)  # 或其他端口
   ```

2. 编辑 `frontend/app.js`，找到第一行：
   ```javascript
   const API_BASE = 'http://localhost:5000/api';
   ```
   改为：
   ```javascript
   const API_BASE = 'http://localhost:5001/api';
   ```
