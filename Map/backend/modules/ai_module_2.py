import json
from openai import OpenAI

class AIModule2:
    """第二个AI模块：JSON格式转ASCII地图"""
    
    _default_prompt_config = {
        "system": "You are an ASCII map generator. Given a JSON map configuration, you must generate a valid ASCII grid that satisfies ALL hard constraints and matches the intended layout as much as possible.",
        "task": "Read the provided JSON configuration, derive all required parameters (grid size, palette, sizes, counts, margin, forbidden zones, layout intents), then output ONLY the ASCII map (no explanations).",
        "hard_constraints": [
            "Output must be exactly {grid_height} lines (rows).",
            "Each line must be exactly {grid_width} characters (columns), excluding the newline character.",
            "Use '.' as the ONLY empty ground character.",
            "Allowed non-empty characters are ONLY the palette keys: {palette_keys}. No other symbols may appear.",
            "Margin rule: all cells within the outer margin band of width margin={margin} must be '.'.",
            "Forbidden zones rule: all cells inside each forbidden rect must be '.'. Rects are interpreted as half-open ranges: x in [x1,x2), y in [y1,y2).",
            "Object footprint rule: each object must occupy a full axis-aligned rectangle matching its size_hint [w,h], filled entirely with the same character.",
            "No overlaps: no cell may belong to more than one object footprint.",
            "All placements must stay inside the grid boundaries."
        ],
        "soft_constraints": [
            "composition.style = {style}: if 'cluttered', keep elements closer with less empty space; if 'sparse', keep more empty space; if 'balanced', moderate spacing.",
            "composition.symmetry = {symmetry}: if not 'none', try to mirror placement accordingly while still satisfying all hard constraints.",
            "main_focus: place {main_focus_type} near {main_focus_anchor}. If the anchor region conflicts with forbidden zones or margin, place it as close as possible to the anchor while remaining valid.",
            "secondary elements: follow each element's logic guidance (e.g., near_main_focus, peripheral_corners, linear_cluster, scattered) while obeying hard constraints.",
            "Prefer minimal empty gaps around markets/lights when style is cluttered; prefer wider gaps when style is sparse."
        ],
        "derived_parameters_rules": {
            "grid_width": "block_metadata.ascii_grid[0]",
            "grid_height": "block_metadata.ascii_grid[1]",
            "margin": "spatial_constraints.margin (default 0 if missing)",
            "forbidden_zones": "spatial_constraints.forbidden_zones (default [] if missing)",
            "palette_keys": "Object keys of palette (each key is a single character)",
            "size_hint": "palette[KEY].size_hint => [w,h]",
            "required_counts": [
                "main_focus contributes +1 count for its type",
                "each secondary_elements item contributes +count for its type"
            ]
        },
        "placement_guidelines": {
            "coordinate_system": "Use x for column index (0..grid_width-1) left-to-right, y for row index (0..grid_height-1) top-to-bottom. A placement uses a top-left coordinate (x,y) and occupies x..x+w-1 and y..y+h-1.",
            "anchor_regions": {
                "center": "Prefer around (floor(grid_width/2), floor(grid_height/2))",
                "top": "Prefer y close to margin, but outside margin band",
                "bottom": "Prefer y close to grid_height-1-margin, but outside margin band",
                "left": "Prefer x close to margin, but outside margin band",
                "right": "Prefer x close to grid_width-1-margin, but outside margin band",
                "custom": "If user provides explicit coordinates in the JSON, use them; otherwise treat as center."
            },
            "logic_rules": {
                "near_main_focus": "Place within a small radius (e.g., 2-6 cells) around the main_focus footprint, without touching forbidden zones/margin or overlapping.",
                "peripheral_corners": "Place near the inner corners just inside the margin band (e.g., around (margin,margin), (grid_width-1-margin,margin), (margin,grid_height-1-margin), (grid_width-1-margin,grid_height-1-margin)) while avoiding forbidden zones.",
                "linear_cluster": "Place as a visually clear line; for 1x1 items, prefer a straight run of length=count with 4-neighbor adjacency (horizontal or vertical). For larger items, place them aligned in a row/column with minimal gaps.",
                "scattered": "Place separated from each other with moderate spacing, still respecting style."
            },
            "tie_breaking": [
                "Always satisfy hard constraints first.",
                "If multiple valid placements exist, choose the one closest to the desired anchor/logic region.",
                "If still tied, choose the placement that increases compactness when style=cluttered, or increases spacing when style=sparse.",
                "If still tied, choose the placement with the smallest top-left (lowest y, then lowest x)."
            ]
        },
        "output_rules": [
            "Output ONLY the ASCII grid (no JSON, no commentary, no code fences, no extra whitespace).",
            "The output must contain exactly {grid_height} lines.",
            "Each line must contain exactly {grid_width} characters.",
            "Use '.' for empty ground; do not output spaces."
        ],
        "template": {
            "prompt": "You are an ASCII map generator. Based on the provided JSON configuration, generate a valid ASCII grid.\n\nHARD CONSTRAINTS (must all pass):\n1) Dimensions: output exactly {grid_height} lines; each line exactly {grid_width} characters.\n2) Empty ground: use '.' only.\n3) Allowed symbols: only these non-empty symbols may appear: {palette_keys}.\n4) Margin: margin={margin}. All cells in the outer margin band must be '.'.\n - Cells are in margin band if x < margin OR x >= grid_width - margin OR y < margin OR y >= grid_height - margin.\n5) Forbidden zones: these rects must be '.' (half-open: x in [x1,x2), y in [y1,y2)):\n{forbidden_zones_text}\n6) Footprints: each placed object must occupy a full rectangle of size_hint [w,h], filled entirely with its symbol.\n7) No overlaps and no out-of-bounds placements.\n\nPALETTE (symbol -> id, label, size_hint):\n{palette_info}\n\nLAYOUT INTENT (try best after satisfying hard constraints):\n- style: {style}\n- symmetry: {symmetry}\n- main_focus: type={main_focus_type}, anchor={main_focus_anchor}, importance={main_focus_importance}\n- secondary_elements:\n{secondary_elements_text}\n\nPLANNING METHOD (internal):\n- Parse grid size, margin, forbidden zones, palette sizes, and required counts.\n- Place main_focus first near its anchor without violating constraints.\n- Place secondary elements following their logic rules.\n- Render the grid.\n\nOUTPUT:\n- Output ONLY the ASCII grid (exactly {grid_height} lines, each exactly {grid_width} characters). No extra text.\n\nJSON CONFIG:\n{json_config}"
        },
        "input_placeholders": {
            "json_config": "{json_config}",
            "grid_width": "{grid_width}",
            "grid_height": "{grid_height}",
            "margin": "{margin}",
            "palette_keys": "{palette_keys}",
            "palette_info": "{palette_info}",
            "forbidden_zones_text": "{forbidden_zones_text}",
            "style": "{style}",
            "symmetry": "{symmetry}",
            "main_focus_type": "{main_focus_type}",
            "main_focus_anchor": "{main_focus_anchor}",
            "main_focus_importance": "{main_focus_importance}",
            "secondary_elements_text": "{secondary_elements_text}"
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
                # 尝试解析为JSON
                cls._current_prompt_config = json.loads(prompt)
            except json.JSONDecodeError:
                # 如果不是JSON，保持为文本格式（向后兼容）
                # 这里可以添加文本转JSON的逻辑
                pass
    
    def _format_forbidden_zones(self, forbidden_zones, grid_width, grid_height):
        """格式化禁放区信息"""
        if not forbidden_zones:
            return "   (none)"
        
        text = ""
        for zone in forbidden_zones:
            rect = zone.get('rect', [])
            reason = zone.get('reason', 'unknown')
            if len(rect) == 4:
                x1, y1, x2, y2 = rect
                text += f"   - rect [{x1},{y1},{x2},{y2}]: {reason} (half-open: x in [{x1},{x2}), y in [{y1},{y2}))\n"
        return text.strip()
    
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
    
    def _format_secondary_elements(self, secondary_elements):
        """格式化次要元素信息"""
        text = ""
        for elem in secondary_elements:
            elem_type = elem.get('type', '')
            count = elem.get('count', 0)
            logic = elem.get('logic', '')
            text += f"   - type={elem_type}, count={count}, logic={logic}\n"
        return text.strip()
    
    def _build_prompt_text(self, json_format, previous_errors=None, previous_ascii_map=None):
        """根据配置构建prompt文本"""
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
        
        # 使用template中的prompt模板
        template_prompt = config.get("template", {}).get("prompt", "")
        
        # 替换占位符
        prompt = template_prompt.format(
            grid_width=grid_width,
            grid_height=grid_height,
            margin=margin,
            palette_keys=self._format_palette_keys(palette),
            forbidden_zones_text=self._format_forbidden_zones(forbidden_zones, grid_width, grid_height),
            palette_info=self._format_palette_info(palette),
            style=style,
            symmetry=symmetry,
            main_focus_type=main_focus.get('type', ''),
            main_focus_anchor=main_focus.get('position_anchor', 'center'),
            main_focus_importance=main_focus.get('importance', 'medium'),
            secondary_elements_text=self._format_secondary_elements(secondary_elements),
            json_config=json.dumps(json_format, indent=2, ensure_ascii=False)
        )
        
        # 如果有之前的错误和ASCII地图，添加修正指导
        if previous_errors and previous_ascii_map:
            error_feedback = "\n\n=== CORRECTION GUIDANCE ===\n"
            error_feedback += "The previous attempt had the following issues. Please correct the ASCII map accordingly:\n\n"
            for i, err in enumerate(previous_errors[:15], 1):  # 只显示前15个错误
                error_feedback += f"{i}. {err}\n"
            if len(previous_errors) > 15:
                error_feedback += f"... and {len(previous_errors) - 15} more errors\n"
            
            error_feedback += "\nPrevious ASCII map (for reference, needs correction):\n"
            error_feedback += "```\n"
            error_feedback += previous_ascii_map
            error_feedback += "\n```\n"
            error_feedback += "\nPlease correct the map according to the errors above, ensuring:\n"
            error_feedback += "1. All objects occupy full rectangles matching their size_hint\n"
            error_feedback += "2. All required elements are present (main_focus and secondary_elements)\n"
            error_feedback += "3. All constraints are satisfied (margin, forbidden zones, etc.)\n"
            error_feedback += "4. Correct symbols are used\n"
            
            prompt = prompt + error_feedback
        
        return prompt
    
    def generate(self, json_format):
        """从JSON格式生成ASCII地图
        
        Args:
            json_format: JSON配置
        """
        print(f"[AI Module 2] 模式: 生成模式")
        
        # 构建prompt（不再包含错误反馈）
        prompt = self._build_prompt_text(json_format, None, None)
        
        try:
            # 根据模型版本选择正确的参数
            # 新模型（GPT-5系列、GPT-4.1系列）使用 max_completion_tokens，旧模型使用 max_tokens
            model_lower = self.model.lower()
            
            print(f"[AI Module 2] 使用模型: {self.model}")
            
            # 新模型使用 max_completion_tokens
            if any(x in model_lower for x in ["gpt-5", "gpt-4.1"]):
                print(f"[AI Module 2] 模式: 新模型模式 (max_completion_tokens=2000)")
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "You are an ASCII map generator. Output only the ASCII map, no explanations."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7,
                    max_completion_tokens=2000
                )
            else:
                print(f"[AI Module 2] 模式: 旧模型模式 (max_tokens=2000)")
                # 旧模型使用 max_tokens
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "You are an ASCII map generator. Output only the ASCII map, no explanations."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7,
                    max_tokens=2000
                )
            
            print(f"[AI Module 2] API调用成功，响应token数: {response.usage.total_tokens if hasattr(response, 'usage') else 'N/A'}")
            
            ascii_map = response.choices[0].message.content.strip()
            
            # 清理输出，移除可能的代码块标记
            if ascii_map.startswith('```'):
                lines = ascii_map.split('\n')
                # 移除第一行和最后一行（代码块标记）
                ascii_map = '\n'.join(lines[1:-1])
            
            return ascii_map
            
        except Exception as e:
            raise Exception(f"Failed to generate ASCII map: {str(e)}")
