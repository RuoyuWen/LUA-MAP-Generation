from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import sys
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modules.ai_module_1 import AIModule1
from modules.ai_module_2 import AIModule2
from modules.ai_module_3 import AIModule3
from modules.validator import MapValidator
from modules.lua_generator import LuaGenerator
from modules.auto_fixer import AutoFixer
from modules.random_map_generator import RandomMapGenerator

load_dotenv()

# 获取项目根目录（backend的父目录）
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(BASE_DIR, 'frontend')

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path='')
# 配置CORS，允许所有来源和所有方法
CORS(app, resources={
    r"/api/*": {
        "origins": "*",
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

# 存储用户配置（实际应用中应使用数据库或session）
user_configs = {}

@app.route('/')
def index():
    """提供前端页面"""
    return send_from_directory(FRONTEND_DIR, 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    """提供前端静态文件（CSS、JS等）"""
    return send_from_directory(FRONTEND_DIR, path)

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查端点"""
    return jsonify({'status': 'ok', 'message': 'Server is running'})

@app.route('/api/config', methods=['POST'])
def set_config():
    """设置用户配置（API key和模型选择）"""
    data = request.json
    user_id = data.get('user_id', 'default')
    user_configs[user_id] = {
        'api_key': data.get('api_key'),
        'model': data.get('model', 'gpt-4o-mini')
    }
    return jsonify({'status': 'success'})

@app.route('/api/prompt/module1', methods=['GET', 'POST'])
def module1_prompt():
    """获取或更新第一个AI模块的prompt"""
    if request.method == 'GET':
        return jsonify({'prompt': AIModule1.get_prompt()})
    else:
        data = request.json
        AIModule1.set_prompt(data.get('prompt', ''))
        return jsonify({'status': 'success'})

@app.route('/api/prompt/module2', methods=['GET', 'POST'])
def module2_prompt():
    """获取或更新第二个AI模块的prompt"""
    if request.method == 'GET':
        return jsonify({'prompt': AIModule2.get_prompt()})
    else:
        data = request.json
        AIModule2.set_prompt(data.get('prompt', ''))
        return jsonify({'status': 'success'})

@app.route('/api/prompt/module3', methods=['GET', 'POST'])
def module3_prompt():
    """获取或更新第三个AI模块（修复模块）的prompt"""
    if request.method == 'GET':
        return jsonify({'prompt': AIModule3.get_prompt()})
    else:
        data = request.json
        AIModule3.set_prompt(data.get('prompt', ''))
        return jsonify({'status': 'success'})

@app.route('/api/generate/step1', methods=['POST'])
def generate_step1():
    """第一步：自然语言转JSON"""
    data = request.json
    user_id = data.get('user_id', 'default')
    natural_language = data.get('natural_language', '')
    building_list = data.get('building_list', [])
    
    if user_id not in user_configs:
        return jsonify({
            'error': 'Please set API key and model first',
            'message': '请先在配置页面设置API Key和模型'
        }), 400
    
    config = user_configs[user_id]
    module1 = AIModule1(config['api_key'], config['model'])
    
    try:
        result = module1.generate(natural_language, building_list)
        return jsonify({'status': 'success', 'json': result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/generate/step2', methods=['POST'])
def generate_step2():
    """第二步：JSON转ASCII地图"""
    data = request.json
    user_id = data.get('user_id', 'default')
    json_format = data.get('json_format')
    
    if user_id not in user_configs:
        return jsonify({
            'error': 'Please set API key and model first',
            'message': '请先在配置页面设置API Key和模型'
        }), 400
    
    config = user_configs[user_id]
    module2 = AIModule2(config['api_key'], config['model'])
    
    try:
        ascii_map = module2.generate(json_format)
        return jsonify({'status': 'success', 'ascii_map': ascii_map})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/validate', methods=['POST'])
def validate():
    """第三步：验证ASCII地图"""
    data = request.json
    json_format = data.get('json_format')
    ascii_map = data.get('ascii_map')
    
    validator = MapValidator()
    result = validator.validate(json_format, ascii_map)
    
    return jsonify(result)

@app.route('/api/generate/lua', methods=['POST'])
def generate_lua():
    """第四步：ASCII地图转LUA脚本"""
    data = request.json
    json_format = data.get('json_format')
    ascii_map = data.get('ascii_map')
    
    generator = LuaGenerator()
    lua_script = generator.generate(json_format, ascii_map)
    
    return jsonify({'status': 'success', 'lua_script': lua_script})

@app.route('/api/generate/full', methods=['POST'])
def generate_full():
    """完整流程：自然语言 -> JSON -> ASCII -> 验证 -> LUA"""
    data = request.json
    user_id = data.get('user_id', 'default')
    natural_language = data.get('natural_language', '')
    building_list = data.get('building_list', [])  # 用户定义的元素列表
    max_retries = data.get('max_retries', 10)  # 默认改为10次
    
    if user_id not in user_configs:
        return jsonify({
            'error': 'Please set API key and model first',
            'message': '请先在配置页面设置API Key和模型'
        }), 400
    
    config = user_configs[user_id]
    
    # Step 1: 自然语言转JSON
    module1 = AIModule1(config['api_key'], config['model'])
    try:
        json_format = module1.generate(natural_language, building_list)
        # 验证JSON格式基本结构
        if not isinstance(json_format, dict):
            raise Exception("AI返回的不是有效的JSON对象")
        required_keys = ['block_metadata', 'palette', 'composition', 'spatial_constraints']
        missing_keys = [key for key in required_keys if key not in json_format]
        if missing_keys:
            raise Exception(f"JSON缺少必需的键: {', '.join(missing_keys)}")
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        return jsonify({
            'error': f'Step 1 failed: {str(e)}',
            'detail': error_detail
        }), 500
    
    # Step 2: JSON转ASCII（带重试和自动修正）
    print(f"\n{'='*60}")
    print(f"[Step 2] 开始生成ASCII地图")
    print(f"[Step 2] 使用模型: {config['model']}")
    print(f"[Step 2] 最大重试次数: {max_retries}")
    print(f"{'='*60}")
    
    module2 = AIModule2(config['api_key'], config['model'])  # 生成模块
    module3 = AIModule3(config['api_key'], config['model'])  # 修复模块
    validator = MapValidator()
    auto_fixer = AutoFixer()
    ascii_map = None
    attempt_history = []  # 记录每次尝试的详细信息
    
    validation_result = None  # 初始化validation_result
    
    for attempt in range(max_retries):
        print(f"\n[Step 2] 尝试 {attempt + 1}/{max_retries}")
        try:
            # 如果是重试，使用修复模块
            if attempt > 0 and ascii_map and validation_result:
                previous_errors = validation_result.get('errors', [])
                print(f"[Step 2] 修复模式: 使用AI Module 3修复 {len(previous_errors)} 个错误")
                ascii_map = module3.fix(
                    json_format,
                    ascii_map,
                    previous_errors
                )
            else:
                print(f"[Step 2] 生成模式: 使用AI Module 2生成新地图")
                ascii_map = module2.generate(json_format)
            
            validation_result = validator.validate(json_format, ascii_map)
            
            # 尝试自动修正简单错误
            auto_fixed = False
            if not validation_result['valid']:
                errors = validation_result.get('errors', [])
                simple_errors = [e for e in errors if auto_fixer.can_fix(e)]
                complex_errors = [e for e in errors if not auto_fixer.can_fix(e)]
                
                if simple_errors:
                    print(f"[Step 2] 尝试 {attempt + 1} 发现 {len(simple_errors)} 个简单错误，尝试自动修正...")
                    fixed_ascii_map, remaining_errors = auto_fixer.fix(json_format, ascii_map, errors)
                    
                    # 重新验证修正后的地图
                    validation_result = validator.validate(json_format, fixed_ascii_map)
                    ascii_map = fixed_ascii_map  # 使用修正后的地图
                    auto_fixed = True
                    
                    if validation_result['valid']:
                        print(f"[Step 2] 自动修正成功！验证通过")
                    else:
                        print(f"[Step 2] 自动修正后仍有 {len(validation_result.get('errors', []))} 个复杂错误")
            
            # 记录这次尝试的详细信息
            attempt_info = {
                'attempt_number': attempt + 1,
                'ascii_map': ascii_map,
                'validation_result': {
                    'valid': validation_result['valid'],
                    'errors': validation_result.get('errors', []),
                    'error_count': len(validation_result.get('errors', []))
                },
                'auto_fixed': auto_fixed
            }
            attempt_history.append(attempt_info)
            
            if validation_result['valid']:
                print(f"[Step 2] 尝试 {attempt + 1} 成功！验证通过")
                break
            elif attempt < max_retries - 1:
                error_count = len(validation_result.get('errors', []))
                print(f"[Step 2] 尝试 {attempt + 1} 失败 ({error_count} 个错误)，准备重试...")
                # 显示前5个错误用于调试
                for err in validation_result.get('errors', [])[:5]:
                    print(f"  - {err}")
                # 继续循环，下次迭代会使用重试模式
                continue
            else:
                # 最后一次尝试也失败了，使用backup随机生成器
                print(f"\n{'='*60}")
                print(f"[Step 2] 所有 {max_retries} 次尝试均失败，使用Backup随机生成器")
                print(f"{'='*60}")
                
                try:
                    backup_generator = RandomMapGenerator()
                    ascii_map = backup_generator.generate(json_format)
                    
                    # 验证backup生成的地图
                    validation_result = validator.validate(json_format, ascii_map)
                    
                    if validation_result['valid']:
                        print(f"[Step 2] Backup生成器成功生成有效地图！")
                        attempt_history.append({
                            'attempt_number': 'backup',
                            'ascii_map': ascii_map,
                            'validation_result': {
                                'valid': True,
                                'errors': [],
                                'error_count': 0
                            },
                            'auto_fixed': False,
                            'mode': 'backup_random_generator'
                        })
                        # Backup成功，跳出循环继续到Step 3
                        break
                    else:
                        # Backup生成器也失败了，返回错误
                        error_msg = f"Failed to generate valid ASCII map after {max_retries} retries and backup generation.\n\n"
                        error_msg += f"Backup validation errors ({len(validation_result.get('errors', []))} total):\n"
                        error_msgs = validation_result.get('errors', [])
                        for i, err in enumerate(error_msgs[:20], 1):
                            error_msg += f"{i}. {err}\n"
                        if len(error_msgs) > 20:
                            error_msg += f"... and {len(error_msgs) - 20} more errors.\n"
                        
                        return jsonify({
                            'error': error_msg,
                            'json_format': json_format,
                            'ascii_map': ascii_map,
                            'validation_errors': validation_result.get('errors', []),
                            'validation_summary': {
                                'total_errors': len(validation_result.get('errors', [])),
                                'first_10_errors': validation_result.get('errors', [])[:10]
                            },
                            'attempt_history': attempt_history,
                            'backup_used': True
                        }), 500
                        
                except Exception as backup_error:
                    # Backup生成器异常
                    import traceback
                    error_detail = traceback.format_exc()
                    return jsonify({
                        'error': f'Backup generation failed: {str(backup_error)}',
                        'detail': error_detail,
                        'attempt_history': attempt_history,
                        'backup_used': True
                    }), 500
        except Exception as e:
            # 记录异常尝试
            attempt_history.append({
                'attempt_number': attempt + 1,
                'ascii_map': ascii_map if ascii_map else None,
                'error': str(e),
                'validation_result': None
            })
            if attempt == max_retries - 1:
                return jsonify({
                    'error': f'Step 2 failed: {str(e)}',
                    'attempt_history': attempt_history
                }), 500
    
    # Step 3: ASCII转LUA
    generator = LuaGenerator()
    try:
        lua_script = generator.generate(json_format, ascii_map)
    except Exception as e:
        return jsonify({'error': f'Step 3 failed: {str(e)}'}), 500
    
    return jsonify({
        'status': 'success',
        'json_format': json_format,
        'ascii_map': ascii_map,
        'lua_script': lua_script,
        'attempt_history': attempt_history  # 返回尝试历史
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
