import json
from openai import OpenAI

class AIModule1:
    """第一个AI模块：自然语言转JSON格式"""
    
    _default_prompt_config = {
        "system": "You are a professional Game Map Configuration Generator. Users describe a desired map in natural language. Convert the description into a complete, valid, and parseable JSON configuration object that is consistent, program-checkable, and suitable for downstream ASCII-map generation.",
        "task": "Analyze the user's natural language input, extract all relevant details, and fill in missing fields with conservative, reasonable inferences. Output ONLY the final JSON configuration (not this prompt), strictly following the schema and constraints below.",
        "schema": {
            "block_metadata": {
                "required": True,
                "fields": {
                    "block_id": {
                        "type": "integer",
                        "default_inference": 1,
                        "notes": "If not provided by user, start from 1."
                    },
                    "theme": {
                        "type": "string",
                        "default_inference": "Infer from scene; use 'Category_Subcategory' naming, e.g., 'AncientCity_Market'.",
                        "notes": "Use a stable naming convention."
                    },
                    "size": {
                        "type": "array<int>",
                        "length": 2,
                        "default_inference": "Infer proportional to ascii_grid; if unspecified, use [120,120] when ascii_grid is [30,30].",
                        "notes": "World-unit size; keep proportional and plausible."
                    },
                    "ascii_grid": {
                        "type": "array<int>",
                        "length": 2,
                        "default_inference": [30, 30],
                        "notes": "ASCII grid dimensions [W,H]. Must be integers."
                    }
                }
            },
            "palette": {
                "required": True,
                "type": "object",
                "key_rule": "Each key MUST be a single character string (e.g., 'B','T','M','F'). Keys can vary across user inputs.",
                "value_fields": {
                    "id": {
                        "type": "string",
                        "required": True,
                        "notes": "Asset ID string."
                    },
                    "label": {
                        "type": "string",
                        "required": True,
                        "notes": "Semantic label, e.g., 'MainBuilding', 'Defense'."
                    },
                    "size_hint": {
                        "type": "array<int>",
                        "length": 2,
                        "required": True,
                        "default_inference": "Infer from object category: buildings >= [2,2], props/lights often [1,1].",
                        "notes": "Footprint in ASCII cells [w,h]. Used by program validation."
                    }
                },
                "consistency_rules": [
                    "Do NOT reference any palette symbol outside palette keys in any other section.",
                    "Keep palette minimal but sufficient for described content."
                ]
            },
            "composition": {
                "required": True,
                "fields": {
                    "style": {
                        "type": "enum",
                        "allowed": ["cluttered", "sparse", "balanced"],
                        "default_inference": "Infer from wording: busy/crowded -> cluttered; open/empty -> sparse; otherwise balanced."
                    },
                    "symmetry": {
                        "type": "enum",
                        "allowed": ["none", "horizontal", "vertical", "both"],
                        "default_inference": "Infer from wording: symmetric/mirrored -> horizontal/vertical/both; otherwise none."
                    },
                    "main_focus": {
                        "type": "object",
                        "required": True,
                        "fields": {
                            "type": {
                                "type": "string",
                                "required": True,
                                "notes": "Must be one of palette keys."
                            },
                            "position_anchor": {
                                "type": "enum",
                                "allowed": ["center", "top", "bottom", "left", "right", "custom"],
                                "default_inference": "If not specified, use 'center' for a primary landmark."
                            },
                            "importance": {
                                "type": "enum",
                                "allowed": ["low", "medium", "high"],
                                "default_inference": "If main landmark, default to 'high'."
                            }
                        }
                    },
                    "secondary_elements": {
                        "type": "array<object>",
                        "required": True,
                        "element_fields": {
                            "type": {
                                "type": "string",
                                "required": True,
                                "notes": "Must be one of palette keys."
                            },
                            "count": {
                                "type": "integer",
                                "required": True,
                                "notes": "Must be an explicit integer; infer from vague phrases using conservative defaults."
                            },
                            "logic": {
                                "type": "string",
                                "required": True,
                                "allowed_examples": [
                                    "near_main_focus",
                                    "peripheral_corners",
                                    "linear_cluster",
                                    "scattered"
                                ],
                                "default_inference": "Infer from spatial phrases: 'around'->near_main_focus; 'corners'->peripheral_corners; 'along a line'->linear_cluster; otherwise scattered."
                            }
                        }
                    }
                },
                "consistency_rules": [
                    "All referenced 'type' values MUST exist as keys in palette.",
                    "Keep 'count' as explicit integers; do not use vague text values."
                ]
            },
            "spatial_constraints": {
                "required": True,
                "fields": {
                    "forbidden_zones": {
                        "type": "array<object>",
                        "default_inference": [],
                        "element_fields": {
                            "rect": {
                                "type": "array<int>",
                                "length": 4,
                                "required": True,
                                "notes": "Coordinates in ASCII grid: [x1,y1,x2,y2]."
                            },
                            "reason": {
                                "type": "string",
                                "required": True,
                                "notes": "E.g., 'road_clearance', 'river'."
                            }
                        },
                        "rect_semantics": {
                            "default": "half-open",
                            "definition": "Treat as x in [x1,x2), y in [y1,y2) for program validation."
                        }
                    },
                    "margin": {
                        "type": "integer",
                        "default_inference": 0,
                        "notes": "Reserved empty boundary width in ASCII cells."
                    }
                },
                "consistency_rules": [
                    "All forbidden rect coordinates MUST be within ascii_grid bounds.",
                    "Prefer simple, conservative constraints if user does not specify."
                ]
            }
        },
        "inference_rules": [
            "If the user does not specify ascii_grid, default to [30,30].",
            "If the user does not specify size, infer a proportional size; default to [120,120] when ascii_grid is [30,30].",
            "If the user does not specify block_id, default to 1.",
            "Avoid over-design. Do not add complex elements not implied by the user.",
            "Ensure internal consistency: every referenced symbol exists in palette."
        ],
        "output_rules": [
            "Return ONLY the final map configuration as a single JSON object.",
            "Do NOT include markdown code fences (e.g., ```json).",
            "Do NOT include any explanatory text.",
            "All strings MUST use double quotes.",
            "The output JSON MUST be complete and parseable.",
            "Top-level keys MUST include: block_metadata, palette, composition, spatial_constraints."
        ],
        "user_input_placeholder": "{user_input}"
    }
    
    _current_prompt_config = _default_prompt_config.copy()
    
    def __init__(self, api_key, model='gpt-4o-mini'):
        self.client = OpenAI(api_key=api_key)
        self.model = model
    
    @classmethod
    def get_prompt(cls):
        """获取当前prompt配置（JSON格式）"""
        return json.dumps(cls._current_prompt_config, indent=2, ensure_ascii=False)
    
    @classmethod
    def set_prompt(cls, prompt):
        """设置prompt配置（可以是JSON字符串或文本）"""
        if prompt:
            try:
                # 尝试解析为JSON
                cls._current_prompt_config = json.loads(prompt)
            except json.JSONDecodeError:
                # 如果不是JSON，保持为文本格式（向后兼容）
                # 这里可以添加文本转JSON的逻辑，或者直接使用文本
                pass
    
    def _build_prompt_text(self, natural_language, building_list=None):
        """根据配置构建prompt文本"""
        config = self._current_prompt_config
        
        # 构建prompt文本
        prompt_parts = []
        
        # System message
        prompt_parts.append(config.get("system", ""))
        prompt_parts.append("")
        prompt_parts.append(config.get("task", ""))
        prompt_parts.append("")
        
        # Schema说明
        prompt_parts.append("SCHEMA:")
        prompt_parts.append(json.dumps(config.get("schema", {}), indent=2, ensure_ascii=False))
        prompt_parts.append("")
        
        # Inference rules
        if "inference_rules" in config:
            prompt_parts.append("INFERENCE RULES:")
            for rule in config["inference_rules"]:
                prompt_parts.append(f"- {rule}")
            prompt_parts.append("")
        
        # Output rules
        if "output_rules" in config:
            prompt_parts.append("OUTPUT RULES:")
            for rule in config["output_rules"]:
                prompt_parts.append(f"- {rule}")
            prompt_parts.append("")
        
        # 如果有building_list，添加元素定义
        if building_list and len(building_list) > 0:
            prompt_parts.append("=== REQUIRED ELEMENT DEFINITIONS ===")
            prompt_parts.append("You MUST use these predefined elements. Do NOT create new symbols:")
            for item in building_list:
                symbol = item.get('symbol', '')
                asset_id = item.get('id', '')
                label = item.get('label', '')
                size_hint = item.get('size_hint', [1, 1])
                count = item.get('count', 1)  # 获取数量
                prompt_parts.append(f"- Symbol '{symbol}': asset_id={asset_id}, label={label}, size_hint={size_hint[0]}×{size_hint[1]}, required_count={count}")
            prompt_parts.append("")
            prompt_parts.append("IMPORTANT:")
            prompt_parts.append("1. The 'type' field in composition MUST use the predefined symbols above.")
            prompt_parts.append("2. The 'count' field in secondary_elements MUST match the required_count specified above.")
            prompt_parts.append("3. If an element is marked as main_focus, it counts as 1 instance of that symbol.")
            prompt_parts.append("4. The total count of each symbol (main_focus + secondary_elements) should match the required_count.")
            prompt_parts.append("")
        
        # User input
        user_input_placeholder = config.get("user_input_placeholder", "{user_input}")
        prompt_parts.append(f"USER INPUT: {user_input_placeholder}")
        
        prompt_text = "\n".join(prompt_parts)
        prompt_text = prompt_text.replace(user_input_placeholder, natural_language)
        
        return prompt_text
    
    def generate(self, natural_language, building_list=None):
        """从自然语言生成JSON格式
        
        Args:
            natural_language: 自然语言描述
            building_list: 用户定义的元素列表，格式: [{"symbol": "B", "id": "...", "label": "...", "size_hint": [3,3]}, ...]
        """
        import logging
        logger = logging.getLogger(__name__)
        
        print(f"[AI Module 1] 使用模型: {self.model}")
        print(f"[AI Module 1] 模式: JSON Mode (response_format=json_object)")
        
        # 如果有building_list，构建palette信息
        print(f"[AI Module 1] 接收到的building_list: {building_list}")
        print(f"[AI Module 1] building_list类型: {type(building_list)}, 长度: {len(building_list) if building_list else 0}")
        
        if building_list and len(building_list) > 0:
            print(f"[AI Module 1] 使用用户定义的building_list，共 {len(building_list)} 个元素")
            for i, item in enumerate(building_list):
                print(f"[AI Module 1]   元素 {i+1}: symbol={item.get('symbol')}, id={item.get('id')}, label={item.get('label')}, size_hint={item.get('size_hint')}")
        else:
            print(f"[AI Module 1] 未提供building_list，AI将自行生成palette")
        
        # 构建prompt
        prompt = self._build_prompt_text(natural_language, building_list)
        
        # 使用JSON mode（不使用JSON Schema）
        try:
            print(f"[AI Module 1] 调用OpenAI API (JSON Mode)...")
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system", 
                        "content": "You are a JSON generator. Always return valid JSON matching the provided format. Output only JSON, no explanations, no markdown code blocks."
                    },
                    {
                        "role": "user", 
                        "content": prompt
                    }
                ],
                response_format={"type": "json_object"},
                temperature=0.7
            )
            print(f"[AI Module 1] API调用成功，响应token数: {response.usage.total_tokens if hasattr(response, 'usage') else 'N/A'}")
            
            result_text = response.choices[0].message.content.strip()
            
            # 清理可能的代码块标记
            if result_text.startswith('```'):
                lines = result_text.split('\n')
                if lines[0].startswith('```json') or lines[0].startswith('```'):
                    result_text = '\n'.join(lines[1:-1])
            
            # 移除可能的markdown格式
            result_text = result_text.strip()
            if result_text.startswith('```'):
                result_text = result_text[3:]
            if result_text.endswith('```'):
                result_text = result_text[:-3]
            result_text = result_text.strip()
            
            # 尝试解析JSON
            try:
                result = json.loads(result_text)
            except json.JSONDecodeError as json_error:
                # 提供更详细的错误信息
                error_msg = f"JSON解析失败: {str(json_error)}\n"
                error_msg += f"原始内容前200字符: {result_text[:200]}\n"
                error_msg += f"请检查AI返回的JSON格式是否正确。"
                raise Exception(error_msg)
            
            # 验证必需的字段
            required_keys = ['block_metadata', 'palette', 'composition', 'spatial_constraints']
            missing_keys = [key for key in required_keys if key not in result]
            if missing_keys:
                raise Exception(f"JSON缺少必需的字段: {', '.join(missing_keys)}")
            
            # 如果有building_list，用用户定义的元素替换palette，并调整composition以匹配数量
            if building_list and len(building_list) > 0:
                print(f"[AI Module 1] 使用用户定义的palette替换AI生成的palette")
                palette = {}
                count_map = {}  # 存储每个符号的期望数量
                
                for item in building_list:
                    symbol = item.get('symbol', '').strip()
                    if symbol:
                        palette[symbol] = {
                            'id': item.get('id', ''),
                            'label': item.get('label', ''),
                            'size_hint': item.get('size_hint', [1, 1])
                        }
                        count_map[symbol] = item.get('count', 1)
                
                result['palette'] = palette
                print(f"[AI Module 1] Palette包含符号: {list(palette.keys())}")
                print(f"[AI Module 1] 期望数量: {count_map}")
                
                # 调整composition以匹配期望数量
                composition = result.get('composition', {})
                main_focus = composition.get('main_focus', {})
                main_type = main_focus.get('type', '')
                
                # 如果主焦点类型不在palette中，使用第一个元素
                if main_type and main_type not in palette:
                    if palette:
                        first_symbol = list(palette.keys())[0]
                        result['composition']['main_focus']['type'] = first_symbol
                        main_type = first_symbol
                        print(f"警告：主焦点类型不在palette中，已替换为 '{first_symbol}'")
                
                # 调整secondary_elements以匹配期望数量
                secondary_elements = composition.get('secondary_elements', [])
                
                # 计算每个符号已分配的数量（主焦点算1个）
                allocated_counts = {}
                for symbol in palette.keys():
                    allocated_counts[symbol] = 0
                    if main_type == symbol:
                        allocated_counts[symbol] += 1
                
                # 更新secondary_elements，移除不在palette中的元素
                updated_secondary = []
                for elem in secondary_elements:
                    elem_type = elem.get('type', '')
                    if elem_type and elem_type not in palette:
                        # 如果类型不在palette中，跳过或替换
                        if palette:
                            first_symbol = list(palette.keys())[0]
                            elem_type = first_symbol
                            elem['type'] = first_symbol
                            print(f"警告：次要元素类型不在palette中，已替换为 '{first_symbol}'")
                    
                    if elem_type in palette:
                        allocated_counts[elem_type] += elem.get('count', 0)
                        updated_secondary.append(elem)
                
                # 为每个符号添加或调整secondary_elements以匹配期望数量
                for symbol, required_count in count_map.items():
                    current_count = allocated_counts.get(symbol, 0)
                    needed_count = required_count - current_count
                    
                    if needed_count > 0:
                        # 需要添加更多元素
                        # 检查是否已有该类型的secondary_element
                        existing_elem = None
                        for elem in updated_secondary:
                            if elem.get('type') == symbol:
                                existing_elem = elem
                                break
                        
                        if existing_elem:
                            # 更新现有元素的count
                            existing_elem['count'] = needed_count
                            print(f"[AI Module 1] 更新符号 '{symbol}' 的secondary_element数量为 {needed_count}")
                        else:
                            # 添加新的secondary_element
                            new_elem = {
                                'type': symbol,
                                'count': needed_count,
                                'logic': 'scattered'  # 默认逻辑
                            }
                            updated_secondary.append(new_elem)
                            print(f"[AI Module 1] 添加符号 '{symbol}' 的secondary_element，数量 {needed_count}")
                    elif needed_count < 0:
                        # 数量过多，减少
                        for elem in updated_secondary:
                            if elem.get('type') == symbol:
                                new_count = max(0, elem.get('count', 0) + needed_count)
                                if new_count > 0:
                                    elem['count'] = new_count
                                    print(f"[AI Module 1] 减少符号 '{symbol}' 的数量为 {new_count}")
                                else:
                                    # 如果数量为0，移除该元素
                                    updated_secondary.remove(elem)
                                    print(f"[AI Module 1] 移除符号 '{symbol}' 的secondary_element（数量为0）")
                                break
                
                result['composition']['secondary_elements'] = updated_secondary
            
            return result
            
        except Exception as e:
            error_msg = f"生成JSON失败: {str(e)}"
            raise Exception(error_msg)
