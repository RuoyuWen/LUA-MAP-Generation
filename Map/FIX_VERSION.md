# 修复版本兼容性问题

## 问题
遇到错误：`TypeError: Client.__init__() got an unexpected keyword argument 'proxies'`

这是 `httpx` 和 `openai` 库版本不兼容导致的。

## 解决方法

### 步骤1：卸载旧版本
```bash
pip uninstall openai httpx -y
```

### 步骤2：安装兼容版本
```bash
pip install -r requirements.txt
```

或者手动安装：
```bash
pip install openai>=1.40.0
pip install "httpx>=0.27.0,<0.28.0"
pip install flask==3.0.0 flask-cors==4.0.0 python-dotenv==1.0.0
```

### 步骤3：验证安装
```bash
python -c "import openai; print(openai.__version__)"
python -c "import httpx; print(httpx.__version__)"
```

应该看到：
- openai 版本 >= 1.40.0
- httpx 版本 >= 0.27.0 且 < 0.28.0

### 步骤4：重新启动服务器
```bash
cd backend
python app.py
```

## 如果仍有问题

### 方法1：使用最新稳定版本
```bash
pip install --upgrade openai httpx
```

### 方法2：检查Python版本
确保使用Python 3.8+：
```bash
python --version
```

### 方法3：清理并重新安装
```bash
pip uninstall openai httpx flask flask-cors python-dotenv -y
pip install -r requirements.txt
```
