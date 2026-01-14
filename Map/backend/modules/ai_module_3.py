import json
from openai import OpenAI

class AIModule3:
    """第三个AI模块：修复ASCII地图错误（专门用于修正）"""
    
    _default_prompt_config = {
        "system": "You are an ASCII map error fixer. Your task is to fix specific errors in an existing ASCII map while preserving as much of the original layout as possible.",
        "task": "Given an ASCII map with validation errors, fix ONLY the reported errors without changing parts of the map that are already correct. Output ONLY the corrected ASCII map.",
        "fixing_guidelines": {
            "preserve_correct_parts": "Keep all correct placements unchanged. Only modify cells that have errors.",
            "fix_dimensions": "If dimensions are wrong, adjust to match exactly {grid_height} lines × {grid_width} characters.",
            "fix_margin": "Ensure all margin cells (x < {margin} OR x >= {grid_width_margin_start} OR y < {margin} OR y >= {grid_height_margin_start}) are '.'",
            "fix_forbidden_zones": "Ensure all forbidden zone cells are '.'",
            "fix_invalid_symbols": "Replace invalid symbols with '.' or correct symbols from palette: {palette_keys}",
            "fix_object_footprints": "Ensure each object occupies exactly its size_hint rectangle, all cells filled with the same symbol",
            "add_missing_elements": "If elements are missing, add them following the layout requirements",
            "adjust_counts": "If element counts are wrong, add or remove elements to match required counts"
        },
        "error_categories": {
            "dimension_errors": "Fix map dimensions to exactly {grid_height} lines × {grid_width} characters",
            "margin_errors": "Replace non-'.' symbols in margin areas with '.'",
            "forbidden_zone_errors": "Replace non-'.' symbols in forbidden zones with '.'",
            "invalid_symbol_errors": "Replace invalid symbols with valid ones from palette",
            "footprint_errors": "Ensure objects occupy complete rectangles matching their size_hint",
            "missing_element_errors": "Add missing required elements",
            "count_errors": "Adjust element counts to match requirements"
        },
        "template": {
            "prompt": "Fix the errors in this ASCII map.\n\nREQUIREMENTS:\n- Size: {grid_height} lines × {grid_width} characters (exact)\n- Margin: {margin} cells (x<{margin} OR x>={grid_width_margin_start} OR y<{margin} OR y>={grid_height_margin_start} must be '.')\n- Forbidden zones: {forbidden_zones_text}\n- Valid symbols: {palette_keys}\n- Symbol sizes: {palette_sizes}\n\nREQUIRED ELEMENTS:\n- Main focus: {main_focus_type} (1 instance)\n- Secondary: {secondary_elements_summary}\n\nCURRENT MAP:\n{current_ascii_map}\n\nERRORS ({error_count} total):\n{errors_list}\n\nFIXING RULES:\n1. Fix dimension errors: adjust to exactly {grid_height}×{grid_width}\n2. Fix margin/forbidden zone errors: replace non-'.' with '.'\n3. Fix invalid symbols: replace with valid symbols from {palette_keys}\n4. Fix footprint errors: ensure objects are complete {palette_sizes} rectangles\n5. Fix missing elements: add required elements\n6. Fix count errors: adjust counts to match requirements\n7. Preserve all correct cells unchanged\n\nOutput ONLY the corrected map ({grid_height} lines × {grid_width} chars):"
        },
        "input_placeholders": {
            "grid_width": "{grid_width}",
            "grid_height": "{grid_height}",
            "margin": "{margin}",
            "grid_width_margin_start": "{grid_width_margin_start}",
            "grid_height_margin_start": "{grid_height_margin_start}",
            "palette_keys": "{palette_keys}",
            "palette_sizes": "{palette_sizes}",
            "forbidden_zones_text": "{forbidden_zones_text}",
            "main_focus_type": "{main_focus_type}",
            "secondary_elements_summary": "{secondary_elements_summary}",
            "current_ascii_map": "{current_ascii_map}",
            "errors_list": "{errors_list}",
            "error_count": "{error_count}"
        }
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
        """设置prompt配置（可以是JSON字符串）"""
        if prompt:
            try:
                cls._current_prompt_config = json.loads(prompt)
            except json.JSONDecodeError:
                pass
    
    def _format_forbidden_zones(self, forbidden_zones, grid_width=None, grid_height=None):
        """格式化禁放区信息（简化版）"""
        if not forbidden_zones:
            return "none"
        
        zones = []
        for zone in forbidden_zones:
            rect = zone.get('rect', [])
            if len(rect) == 4:
                x1, y1, x2, y2 = rect
                zones.append(f"[{x1},{y1},{x2},{y2})")
        return ", ".join(zones) if zones else "none"
    
    def _format_palette_info(self, palette):
        """格式化调色板信息"""
        text = ""
        for symbol, info in palette.items():
            size_hint = info.get('size_hint', [1, 1])
            label = info.get('label', '')
            asset_id = info.get('id', '')
            text += f"   - '{symbol}': id={asset_id}, label={label}, size_hint=[{size_hint[0]},{size_hint[1]}]\n"
        return text.strip()
    
    def _format_palette_keys(self, palette):
        """格式化调色板键列表"""
        keys = list(palette.keys())
        return ", ".join([f"'{k}'" for k in keys])
    
    def _format_palette_sizes(self, palette):
        """格式化调色板尺寸信息（简化版，只显示尺寸）"""
        sizes = []
        for symbol, info in palette.items():
            size_hint = info.get('size_hint', [1, 1])
            sizes.append(f"'{symbol}':{size_hint[0]}×{size_hint[1]}")
        return ", ".join(sizes)
    
    def _format_secondary_elements(self, secondary_elements):
        """格式化次要元素信息"""
        text = ""
        for elem in secondary_elements:
            elem_type = elem.get('type', '')
            count = elem.get('count', 0)
            logic = elem.get('logic', '')
            text += f"   - type={elem_type}, count={count}, logic={logic}\n"
        return text.strip()
    
    def _format_secondary_elements_summary(self, secondary_elements):
        """格式化次要元素摘要（简化版，只显示类型和数量）"""
        summary = []
        for elem in secondary_elements:
            elem_type = elem.get('type', '')
            count = elem.get('count', 0)
            summary.append(f"{elem_type}×{count}")
        return ", ".join(summary) if summary else "none"
    
    def _categorize_errors(self, errors):
        """将错误按类型分类"""
        categories = {
            "dimension": [],
            "margin": [],
            "forbidden_zone": [],
            "invalid_symbol": [],
            "footprint": [],
            "missing_element": [],
            "count": [],
            "other": []
        }
        
        for err in errors:
            err_lower = err.lower()
            if "高度不匹配" in err or "宽度不匹配" in err or "dimension" in err_lower:
                categories["dimension"].append(err)
            elif "边界留白" in err or "margin" in err_lower:
                categories["margin"].append(err)
            elif "禁放区" in err or "forbidden" in err_lower:
                categories["forbidden_zone"].append(err)
            elif "无效符号" in err or "invalid" in err_lower:
                categories["invalid_symbol"].append(err)
            elif "不完整" in err or "footprint" in err_lower or "占用" in err:
                categories["footprint"].append(err)
            elif "未找到" in err or "missing" in err_lower or "缺少" in err:
                categories["missing_element"].append(err)
            elif "数量" in err or "count" in err_lower:
                categories["count"].append(err)
            else:
                categories["other"].append(err)
        
        return categories
    
    def _format_errors_by_category(self, errors):
        """按类别格式化错误（优化版）"""
        categories = self._categorize_errors(errors)
        
        text = ""
        category_names = {
            "dimension": "DIMENSION ERRORS",
            "margin": "MARGIN ERRORS",
            "forbidden_zone": "FORBIDDEN ZONE ERRORS",
            "invalid_symbol": "INVALID SYMBOL ERRORS",
            "footprint": "FOOTPRINT ERRORS",
            "missing_element": "MISSING ELEMENT ERRORS",
            "count": "COUNT ERRORS",
            "other": "OTHER ERRORS"
        }
        
        for cat, name in category_names.items():
            if categories[cat]:
                text += f"\n{name} ({len(categories[cat])}):\n"
                for i, err in enumerate(categories[cat][:10], 1):  # 每类最多10个
                    text += f"  {i}. {err}\n"
                if len(categories[cat]) > 10:
                    text += f"  ... and {len(categories[cat]) - 10} more\n"
        
        return text.strip()
    
    def _format_errors(self, errors):
        """格式化错误列表（保留以兼容）"""
        return self._format_errors_by_category(errors)
    
    def _build_prompt_text(self, json_format, current_ascii_map, errors):
        """根据配置构建修复prompt文本"""
        config = self._current_prompt_config
        
        # 提取关键信息
        block_metadata = json_format.get('block_metadata', {})
        ascii_grid = block_metadata.get('ascii_grid', [30, 30])
        grid_width = ascii_grid[0]
        grid_height = ascii_grid[1]
        
        spatial_constraints = json_format.get('spatial_constraints', {})
        margin = spatial_constraints.get('margin', 0)
        forbidden_zones = spatial_constraints.get('forbidden_zones', [])
        
        palette = json_format.get('palette', {})
        composition = json_format.get('composition', {})
        style = composition.get('style', 'balanced')
        symmetry = composition.get('symmetry', 'none')
        main_focus = composition.get('main_focus', {})
        secondary_elements = composition.get('secondary_elements', [])
        
        # 计算边界值
        grid_width_margin_start = grid_width - margin
        grid_height_margin_start = grid_height - margin
        
        # 使用template中的prompt模板
        template_prompt = config.get("template", {}).get("prompt", "")
        
        # 替换占位符
        prompt = template_prompt.format(
            grid_width=grid_width,
            grid_height=grid_height,
            margin=margin,
            grid_width_margin_start=grid_width_margin_start,
            grid_height_margin_start=grid_height_margin_start,
            palette_keys=self._format_palette_keys(palette),
            palette_sizes=self._format_palette_sizes(palette),
            forbidden_zones_text=self._format_forbidden_zones(forbidden_zones, grid_width, grid_height),
            main_focus_type=main_focus.get('type', ''),
            secondary_elements_summary=self._format_secondary_elements_summary(secondary_elements),
            current_ascii_map=current_ascii_map,
            errors_list=self._format_errors_by_category(errors),
            error_count=len(errors)
        )
        
        return prompt
    
    def fix(self, json_format, current_ascii_map, errors):
        """修复ASCII地图中的错误
        
        Args:
            json_format: JSON配置
            current_ascii_map: 当前有错误的ASCII地图
            errors: 错误列表
        """
        print(f"[AI Module 3] 修复模式: 修复 {len(errors)} 个错误")
        print(f"[AI Module 3] 使用模型: {self.model}")
        
        # 构建prompt
        prompt = self._build_prompt_text(json_format, current_ascii_map, errors)
        
        try:
            # 根据模型版本选择正确的参数
            model_lower = self.model.lower()
            
            # 新模型使用 max_completion_tokens
            if any(x in model_lower for x in ["gpt-5", "gpt-4.1"]):
                print(f"[AI Module 3] 模式: 新模型模式 (max_completion_tokens=2000)")
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "You are an ASCII map error fixer. Output only the corrected ASCII map, no explanations, no code fences."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.3,  # 较低的温度，更专注于修复
                    max_completion_tokens=2000
                )
            else:
                print(f"[AI Module 3] 模式: 旧模型模式 (max_tokens=2000)")
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "You are an ASCII map error fixer. Output only the corrected ASCII map, no explanations, no code fences."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.3,  # 较低的温度，更专注于修复
                    max_tokens=2000
                )
            
            print(f"[AI Module 3] API调用成功，响应token数: {response.usage.total_tokens if hasattr(response, 'usage') else 'N/A'}")
            
            fixed_map = response.choices[0].message.content.strip()
            
            # 清理输出，移除可能的代码块标记
            if fixed_map.startswith('```'):
                lines = fixed_map.split('\n')
                # 移除第一行和最后一行（代码块标记）
                fixed_map = '\n'.join(lines[1:-1])
            
            return fixed_map
            
        except Exception as e:
            raise Exception(f"Failed to fix ASCII map: {str(e)}")
