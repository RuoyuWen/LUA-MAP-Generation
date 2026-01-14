const API_BASE = 'http://localhost:5000/api';
let currentJsonFormat = null;
let currentAsciiMap = null;
let buildingList = []; // 存储用户定义的元素列表

// 初始化
document.addEventListener('DOMContentLoaded', () => {
    checkServerConnection();
    loadPrompts();
    setupEventListeners();
});

async function checkServerConnection() {
    try {
        const response = await fetch(`${API_BASE}/health`);
        const data = await response.json();
        if (data.status === 'ok') {
            console.log('✓ 后端服务器连接正常');
        }
    } catch (error) {
        console.error('✗ 无法连接到后端服务器:', error);
        alert('警告：无法连接到后端服务器！\n\n请确保：\n1. 后端服务器已启动（运行 python backend/app.py）\n2. 服务器运行在 http://localhost:5000\n3. 检查防火墙设置\n\n错误详情：' + error.message);
    }
}

function handleApiError(error, operation) {
    console.error(`${operation}失败:`, error);
    let errorMsg = error.message;
    if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
        errorMsg = `无法连接到后端服务器！\n\n请确保：\n1. 后端服务器已启动\n   运行: cd backend && python app.py\n2. 服务器运行在 http://localhost:5000\n3. 检查浏览器控制台获取更多信息`;
    }
    return errorMsg;
}

function setupEventListeners() {
    // 配置保存
    document.getElementById('saveConfig').addEventListener('click', saveConfig);
    
    // Building List管理
    const addBtn = document.getElementById('addBuilding');
    const loadBtn = document.getElementById('loadDefaultBuildings');
    if (addBtn) {
        addBtn.addEventListener('click', () => {
            console.log('Add button clicked');
            addBuildingItem();
        });
    } else {
        console.error('addBuilding button not found!');
    }
    if (loadBtn) {
        loadBtn.addEventListener('click', () => {
            console.log('Load default button clicked');
            loadDefaultBuildings();
        });
    } else {
        console.error('loadDefaultBuildings button not found!');
    }
    
    // Tab切换
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const tab = e.target.dataset.tab;
            switchTab(tab);
        });
    });
    
    // 结果Tab切换
    document.querySelectorAll('.result-tab-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const result = e.target.dataset.result;
            switchResultTab(result);
        });
    });
    
    // 生成按钮
    const generateFullBtn = document.getElementById('generateFull');
    if (generateFullBtn) {
        generateFullBtn.addEventListener('click', () => {
            console.log('生成完整流程按钮被点击');
            generateFull();
        });
    } else {
        console.error('generateFull button not found!');
    }
    
    const generateStep1Btn = document.getElementById('generateStep1');
    if (generateStep1Btn) {
        generateStep1Btn.addEventListener('click', generateStep1);
    }
    
    const generateStep2Btn = document.getElementById('generateStep2');
    if (generateStep2Btn) {
        generateStep2Btn.addEventListener('click', generateStep2);
    }
    
    const validateBtn = document.getElementById('validate');
    if (validateBtn) {
        validateBtn.addEventListener('click', validateMap);
    }
    
    const generateLuaBtn = document.getElementById('generateLua');
    if (generateLuaBtn) {
        generateLuaBtn.addEventListener('click', generateLua);
    }
    
    // 初始化默认building list
    loadDefaultBuildings();
}

function switchTab(tab) {
    document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(content => content.classList.remove('active'));
    
    document.querySelector(`[data-tab="${tab}"]`).classList.add('active');
    document.getElementById(`${tab}-tab`).classList.add('active');
}

function switchResultTab(result) {
    document.querySelectorAll('.result-tab-btn').forEach(btn => btn.classList.remove('active'));
    document.querySelectorAll('.result-content').forEach(content => content.classList.remove('active'));
    
    document.querySelector(`[data-result="${result}"]`).classList.add('active');
    document.getElementById(`${result}-result`).classList.add('active');
}

async function saveConfig() {
    const apiKey = document.getElementById('apiKey').value;
    const model = document.getElementById('model').value;
    
    if (!apiKey) {
        alert('请输入API Key');
        return;
    }
    
    showLoading();
    try {
        const response = await fetch(`${API_BASE}/config`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                user_id: 'default',
                api_key: apiKey,
                model: model
            })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP错误: ${response.status} ${response.statusText}`);
        }
        
        const data = await response.json();
        if (data.status === 'success') {
            alert('配置已保存');
        } else {
            alert('保存失败: ' + (data.error || '未知错误'));
        }
    } catch (error) {
        console.error('保存配置失败:', error);
        alert('保存失败: ' + error.message + '\n\n请检查后端服务器是否正在运行。');
    } finally {
        hideLoading();
    }
}

async function loadPrompts() {
    try {
        const [prompt1, prompt2] = await Promise.all([
            fetch(`${API_BASE}/prompt/module1`).then(r => {
                if (!r.ok) throw new Error(`HTTP ${r.status}`);
                return r.json();
            }),
            fetch(`${API_BASE}/prompt/module2`).then(r => {
                if (!r.ok) throw new Error(`HTTP ${r.status}`);
                return r.json();
            })
        ]);
        
        // Prompt现在是JSON格式，格式化显示
        const prompt1Text = prompt1.prompt || '';
        const prompt2Text = prompt2.prompt || '';
        
        try {
            // 尝试格式化JSON
            const prompt1Json = JSON.parse(prompt1Text);
            document.getElementById('promptModule1').value = JSON.stringify(prompt1Json, null, 2);
        } catch (e) {
            // 如果不是JSON，直接显示
            document.getElementById('promptModule1').value = prompt1Text;
        }
        
        try {
            const prompt2Json = JSON.parse(prompt2Text);
            document.getElementById('promptModule2').value = JSON.stringify(prompt2Json, null, 2);
        } catch (e) {
            document.getElementById('promptModule2').value = prompt2Text;
        }
    } catch (error) {
        console.error('加载prompt失败:', error);
        // 不显示alert，因为这是后台加载，不影响主要功能
    }
}

function addBuildingItem() {
    console.log('addBuildingItem called');
    const item = {
        symbol: '',
        id: '',
        label: '',
        size_hint: [1, 1],
        count: 1
    };
    buildingList.push(item);
    renderBuildingList();
}

function removeBuildingItem(index) {
    buildingList.splice(index, 1);
    renderBuildingList();
}

function loadDefaultBuildings() {
    console.log('loadDefaultBuildings called');
    buildingList = [
        { symbol: 'B', id: 'Build_Build3', label: 'MainBuilding', size_hint: [3, 3], count: 1 },
        { symbol: 'T', id: 'Prop_Tower', label: 'Defense', size_hint: [1, 1], count: 2 },
        { symbol: 'M', id: 'Prop_Market', label: 'Shop', size_hint: [2, 1], count: 5 },
        { symbol: 'F', id: 'Prop_Fires', label: 'Light', size_hint: [1, 1], count: 4 }
    ];
    renderBuildingList();
}

function renderBuildingList() {
    console.log('renderBuildingList called, buildingList length:', buildingList.length);
    const container = document.getElementById('buildingList');
    if (!container) {
        console.error('buildingList container not found!');
        return;
    }
    
    container.innerHTML = '';
    
    buildingList.forEach((item, index) => {
        const div = document.createElement('div');
        div.className = 'building-item';
        div.innerHTML = `
            <div class="building-item-grid">
                <div class="building-item-field">
                    <label>符号 (单个字符):</label>
                    <input type="text" maxlength="1" class="building-symbol" value="${item.symbol || ''}" 
                           onchange="updateBuilding(${index}, 'symbol', this.value)">
                </div>
                <div class="building-item-field">
                    <label>资产ID:</label>
                    <input type="text" class="building-id" value="${item.id || ''}" 
                           onchange="updateBuilding(${index}, 'id', this.value)">
                </div>
                <div class="building-item-field">
                    <label>标签:</label>
                    <input type="text" class="building-label" value="${item.label || ''}" 
                           onchange="updateBuilding(${index}, 'label', this.value)">
                </div>
                <div class="building-item-field">
                    <label>尺寸 [宽,高]:</label>
                    <div class="size-inputs">
                        <input type="number" min="1" class="size-input" value="${item.size_hint ? item.size_hint[0] : 1}" 
                               onchange="updateBuildingSize(${index}, 0, this.value)" placeholder="宽">
                        <span>×</span>
                        <input type="number" min="1" class="size-input" value="${item.size_hint ? item.size_hint[1] : 1}" 
                               onchange="updateBuildingSize(${index}, 1, this.value)" placeholder="高">
                    </div>
                </div>
                <div class="building-item-field">
                    <label>数量:</label>
                    <input type="number" min="0" class="building-count" value="${item.count !== undefined ? item.count : 1}" 
                           onchange="updateBuilding(${index}, 'count', parseInt(this.value) || 0)" placeholder="数量">
                </div>
                <div class="building-item-field">
                    <button class="btn btn-secondary btn-small" onclick="removeBuildingItem(${index})">删除</button>
                </div>
            </div>
        `;
        container.appendChild(div);
    });
}

function updateBuilding(index, field, value) {
    if (buildingList[index]) {
        buildingList[index][field] = value;
    }
}

function updateBuildingSize(index, dimension, value) {
    if (buildingList[index] && buildingList[index].size_hint) {
        buildingList[index].size_hint[dimension] = parseInt(value) || 1;
    } else if (buildingList[index]) {
        buildingList[index].size_hint = [1, 1];
        buildingList[index].size_hint[dimension] = parseInt(value) || 1;
    }
}

async function savePrompt(module) {
    const promptText = document.getElementById(`promptModule${module === 'module1' ? '1' : '2'}`).value;
    
    showLoading();
    try {
        const response = await fetch(`${API_BASE}/prompt/${module}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ prompt: promptText })
        });
        
        if (!response.ok) {
            const errorText = await response.text();
            throw new Error(`HTTP错误 ${response.status}: ${errorText || response.statusText}`);
        }
        
        const data = await response.json();
        if (data.status === 'success') {
            alert('Prompt已保存');
        } else {
            alert('保存失败: ' + (data.error || '未知错误'));
        }
    } catch (error) {
        alert('保存失败: ' + handleApiError(error, 'Prompt保存'));
    } finally {
        hideLoading();
    }
}

function syncBuildingListFromDOM() {
    // 从DOM读取最新的buildingList数据
    const updatedList = [];
    const buildingItems = document.querySelectorAll('.building-item');
    
    console.log('找到的building-item数量:', buildingItems.length);
    
    buildingItems.forEach((itemDiv, index) => {
        const symbolInput = itemDiv.querySelector('.building-symbol');
        const idInput = itemDiv.querySelector('.building-id');
        const labelInput = itemDiv.querySelector('.building-label');
        const sizeInputs = itemDiv.querySelectorAll('.size-input');
        const countInput = itemDiv.querySelector('.building-count');
        
        const symbol = symbolInput?.value?.trim() || '';
        const id = idInput?.value?.trim() || '';
        const label = labelInput?.value?.trim() || '';
        const size_hint_w = parseInt(sizeInputs[0]?.value) || 1;
        const size_hint_h = parseInt(sizeInputs[1]?.value) || 1;
        const count = parseInt(countInput?.value) || 1;
        
        console.log(`元素 ${index + 1}: symbol="${symbol}", id="${id}", label="${label}", size=[${size_hint_w},${size_hint_h}], count=${count}`);
        
        if (symbol && id && label) {
            updatedList.push({ 
                symbol, 
                id, 
                label, 
                size_hint: [size_hint_w, size_hint_h],
                count: count
            });
        } else {
            console.log(`元素 ${index + 1} 不完整，跳过`);
        }
    });
    
    return updatedList;
}

async function generateFull() {
    const naturalLanguage = document.getElementById('naturalLanguage').value;
    
    if (!naturalLanguage.trim()) {
        alert('请输入自然语言描述');
        return;
    }
    
    // 检查是否设置了API key和模型
    const apiKey = document.getElementById('apiKey')?.value?.trim();
    const model = document.getElementById('model')?.value?.trim();
    if (!apiKey || !model) {
        alert('请先设置API Key和模型！\n\n请在"配置"标签页中填写API Key并选择模型，然后点击"保存配置"。');
        // 切换到配置标签
        const configTab = document.querySelector('[data-tab="config"]');
        if (configTab) {
            configTab.click();
        }
        return;
    }
    
    // 从DOM同步最新的buildingList
    const currentBuildingList = syncBuildingListFromDOM();
    console.log('当前buildingList:', currentBuildingList);
    
    if (currentBuildingList.length === 0) {
        alert('请至少定义一个元素（符号、资产ID、标签都必须填写）');
        return;
    }
    
    showLoading();
    try {
        const response = await fetch(`${API_BASE}/generate/full`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                user_id: 'default',
                natural_language: naturalLanguage,
                building_list: currentBuildingList,
                max_retries: 10
            })
        });
        
        if (!response.ok) {
            let errorText = await response.text();
            try {
                const errorJson = JSON.parse(errorText);
                errorText = errorJson.error || errorText;
                if (errorJson.detail) {
                    errorText += '\n\n详细信息:\n' + errorJson.detail;
                }
            } catch (e) {
                // 如果不是JSON，直接使用文本
            }
            throw new Error(`HTTP错误 ${response.status}: ${errorText || response.statusText}`);
        }
        
        const data = await response.json();
        
        if (data.status === 'success') {
            currentJsonFormat = data.json_format;
            currentAsciiMap = data.ascii_map;
            
            displayJson(data.json_format);
            displayAscii(data.ascii_map);
            displayLua(data.lua_script);
            displayValidation({ valid: true, errors: [] });
            
            // 显示调试信息（尝试历史）
            if (data.attempt_history && data.attempt_history.length > 0) {
                displayDebugInfo(data.attempt_history, data.json_format);
            }
            
            alert('生成成功！');
        } else {
            let errorMsg = data.error || '未知错误';
            if (data.detail) {
                errorMsg += '\n\n详细信息:\n' + data.detail;
            }
            
            // 如果有验证错误，显示详细信息
            if (data.validation_errors && data.validation_errors.length > 0) {
                errorMsg += '\n\n验证错误 (' + data.validation_errors.length + ' 个):\n';
                const errorsToShow = data.validation_errors.slice(0, 10);
                errorsToShow.forEach((err, idx) => {
                    errorMsg += (idx + 1) + '. ' + err + '\n';
                });
                if (data.validation_errors.length > 10) {
                    errorMsg += '... 还有 ' + (data.validation_errors.length - 10) + ' 个错误\n';
                }
                
            // 显示验证结果
            displayValidation({ valid: false, errors: data.validation_errors });
            
            // 显示调试信息（尝试历史）
            if (data.attempt_history && data.attempt_history.length > 0) {
                displayDebugInfo(data.attempt_history, data.json_format);
            }
        }
        
        alert('生成失败: ' + errorMsg);
            if (data.json_format) {
                displayJson(data.json_format);
            }
            if (data.ascii_map) {
                displayAscii(data.ascii_map);
            }
        }
    } catch (error) {
        console.error('生成失败:', error);
        let errorMsg = error.message;
        
        if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
            errorMsg = '无法连接到后端服务器！\n\n请确保：\n1. 后端服务器已启动\n   运行: cd backend && python app.py\n2. 服务器运行在 http://localhost:5000\n3. 检查浏览器控制台获取更多信息';
        } else if (error.message.includes('400') && error.message.includes('API key')) {
            errorMsg = '请先设置API Key和模型！\n\n请在"配置"标签页中填写API Key并选择模型，然后点击"保存配置"。';
            // 切换到配置标签
            const configTab = document.querySelector('[data-tab="config"]');
            if (configTab) {
                configTab.click();
            }
        } else if (error.message.includes('400')) {
            errorMsg = '请求错误 (400): ' + error.message + '\n\n请检查：\n1. 是否已设置API Key和模型\n2. 是否填写了自然语言描述\n3. 是否定义了至少一个元素';
        }
        
        alert('生成失败: ' + errorMsg);
    } finally {
        hideLoading();
    }
}

async function generateStep1() {
    const naturalLanguage = document.getElementById('naturalLanguage').value;
    
    if (!naturalLanguage.trim()) {
        alert('请输入自然语言描述');
        return;
    }
    
    // 从DOM同步最新的buildingList
    const currentBuildingList = syncBuildingListFromDOM();
    console.log('当前buildingList:', currentBuildingList);
    
    if (currentBuildingList.length === 0) {
        alert('请至少定义一个元素（符号、资产ID、标签都必须填写）');
        return;
    }
    
    showLoading();
    try {
        const response = await fetch(`${API_BASE}/generate/step1`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                user_id: 'default',
                natural_language: naturalLanguage,
                building_list: currentBuildingList
            })
        });
        
        if (!response.ok) {
            const errorText = await response.text();
            throw new Error(`HTTP错误 ${response.status}: ${errorText || response.statusText}`);
        }
        
        const data = await response.json();
        
        if (data.status === 'success') {
            currentJsonFormat = data.json;
            displayJson(data.json);
            switchResultTab('json');
            alert('JSON生成成功！');
        } else {
            alert('生成失败: ' + (data.error || '未知错误'));
        }
    } catch (error) {
        alert('生成失败: ' + handleApiError(error, 'JSON生成'));
    } finally {
        hideLoading();
    }
}

async function generateStep2() {
    if (!currentJsonFormat) {
        alert('请先生成JSON格式');
        return;
    }
    
    showLoading();
    try {
        const response = await fetch(`${API_BASE}/generate/step2`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                user_id: 'default',
                json_format: currentJsonFormat
            })
        });
        
        if (!response.ok) {
            const errorText = await response.text();
            throw new Error(`HTTP错误 ${response.status}: ${errorText || response.statusText}`);
        }
        
        const data = await response.json();
        
        if (data.status === 'success') {
            currentAsciiMap = data.ascii_map;
            displayAscii(data.ascii_map);
            switchResultTab('ascii');
            alert('ASCII地图生成成功！');
        } else {
            alert('生成失败: ' + (data.error || '未知错误'));
        }
    } catch (error) {
        alert('生成失败: ' + handleApiError(error, 'ASCII地图生成'));
    } finally {
        hideLoading();
    }
}

async function validateMap() {
    if (!currentJsonFormat || !currentAsciiMap) {
        alert('请先生成JSON和ASCII地图');
        return;
    }
    
    showLoading();
    try {
        const response = await fetch(`${API_BASE}/validate`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                json_format: currentJsonFormat,
                ascii_map: currentAsciiMap
            })
        });
        
        if (!response.ok) {
            const errorText = await response.text();
            throw new Error(`HTTP错误 ${response.status}: ${errorText || response.statusText}`);
        }
        
        const data = await response.json();
        displayValidation(data);
        switchResultTab('validation');
    } catch (error) {
        alert('验证失败: ' + handleApiError(error, '地图验证'));
    } finally {
        hideLoading();
    }
}

async function generateLua() {
    if (!currentJsonFormat || !currentAsciiMap) {
        alert('请先生成JSON和ASCII地图');
        return;
    }
    
    showLoading();
    try {
        const response = await fetch(`${API_BASE}/generate/lua`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                json_format: currentJsonFormat,
                ascii_map: currentAsciiMap
            })
        });
        
        if (!response.ok) {
            const errorText = await response.text();
            throw new Error(`HTTP错误 ${response.status}: ${errorText || response.statusText}`);
        }
        
        const data = await response.json();
        
        if (data.status === 'success') {
            displayLua(data.lua_script);
            switchResultTab('lua');
            alert('Lua脚本生成成功！');
        } else {
            alert('生成失败: ' + (data.error || '未知错误'));
        }
    } catch (error) {
        alert('生成失败: ' + handleApiError(error, 'Lua脚本生成'));
    } finally {
        hideLoading();
    }
}

function displayJson(json) {
    document.getElementById('jsonOutput').textContent = JSON.stringify(json, null, 2);
}

function displayAscii(ascii) {
    document.getElementById('asciiOutput').textContent = ascii;
}

function displayLua(lua) {
    document.getElementById('luaOutput').textContent = lua;
}

function displayValidation(validation) {
    const output = document.getElementById('validationOutput');
    
    if (validation.valid) {
        output.innerHTML = '<div class="validation-success">✓ 验证通过！地图符合所有约束条件。</div>';
    } else {
        let html = '<div class="validation-error">✗ 验证失败，发现以下问题：</div><ul class="validation-error-list">';
        validation.errors.forEach(error => {
            html += `<li>${error}</li>`;
        });
        html += '</ul>';
        output.innerHTML = html;
    }
}

function copyToClipboard(elementId) {
    const text = document.getElementById(elementId).textContent;
    navigator.clipboard.writeText(text).then(() => {
        alert('已复制到剪贴板');
    }).catch(err => {
        alert('复制失败: ' + err.message);
    });
}

function displayDebugInfo(attemptHistory, jsonFormat) {
    const output = document.getElementById('debugOutput');
    
    if (!attemptHistory || attemptHistory.length === 0) {
        output.innerHTML = '<p>暂无调试信息</p>';
        return;
    }
    
    let html = '<h3>生成尝试历史</h3>';
    html += `<p>共进行了 ${attemptHistory.length} 次尝试</p>`;
    
    attemptHistory.forEach((attempt, index) => {
        const isSuccess = attempt.validation_result && attempt.validation_result.valid;
        const statusClass = isSuccess ? 'success' : 'failed';
        const statusText = isSuccess ? '✓ 成功' : '✗ 失败';
        
        html += `<div class="attempt-item">`;
        html += `<div class="attempt-header" onclick="toggleAttempt(${index})">`;
        html += `<span>尝试 ${attempt.attempt_number}: ${statusText}</span>`;
        html += `<span class="attempt-status ${statusClass}">${statusText}</span>`;
        html += `</div>`;
        
        html += `<div class="attempt-content" id="attempt-${index}">`;
        
        if (attempt.error) {
            html += `<div class="attempt-section">`;
            html += `<h4>错误信息</h4>`;
            html += `<pre>${escapeHtml(attempt.error)}</pre>`;
            html += `</div>`;
        }
        
        if (attempt.validation_result) {
            html += `<div class="attempt-section">`;
            html += `<h4>验证结果</h4>`;
            html += `<p>状态: ${attempt.validation_result.valid ? '通过' : '失败'}</p>`;
            html += `<p>错误数量: ${attempt.validation_result.error_count}</p>`;
            
            if (attempt.validation_result.errors && attempt.validation_result.errors.length > 0) {
                html += `<h4>验证错误</h4>`;
                html += `<ul class="attempt-errors">`;
                attempt.validation_result.errors.slice(0, 20).forEach(err => {
                    html += `<li>${escapeHtml(err)}</li>`;
                });
                if (attempt.validation_result.errors.length > 20) {
                    html += `<li>... 还有 ${attempt.validation_result.errors.length - 20} 个错误</li>`;
                }
                html += `</ul>`;
            }
            html += `</div>`;
        }
        
        if (attempt.ascii_map) {
            html += `<div class="attempt-section">`;
            html += `<h4>生成的ASCII地图</h4>`;
            html += `<pre class="ascii-output">${escapeHtml(attempt.ascii_map)}</pre>`;
            html += `</div>`;
        }
        
        html += `</div>`;
        html += `</div>`;
    });
    
    output.innerHTML = html;
}

function toggleAttempt(index) {
    const content = document.getElementById(`attempt-${index}`);
    if (content) {
        content.classList.toggle('expanded');
    }
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function showLoading() {
    document.getElementById('loading').classList.remove('hidden');
}

function hideLoading() {
    document.getElementById('loading').classList.add('hidden');
}
