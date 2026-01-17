"""
PRODUCTION-GRADE RULES ENGINE
Deterministic brand compliance validation
"""
import json
import re
from typing import List, Dict, Optional, Any
from datetime import datetime
import uuid
from pathlib import Path

from models import DesignElement, Violation, Severity, ElementType, AutoFixSuggestion
from config import settings


class RulesEngine:
    def __init__(self):
        self.brand_rules: Dict[str, Dict] = {}
        self.rule_cache = {}
        
    async def load_rules(self):
        """Load all brand rules from disk"""
        rules_dir = settings.RULES_DIR
        
        # Load each brand's rules
        for rule_file in rules_dir.glob("*.json"):
            brand_id = rule_file.stem
            with open(rule_file, 'r') as f:
                self.brand_rules[brand_id] = json.load(f)
        
        print(f"Loaded {len(self.brand_rules)} brand rule sets")
    
    async def get_brand_rules(self, brand_id: str) -> Optional[Dict]:
        """Get rules for a specific brand"""
        return self.brand_rules.get(brand_id)
    
    async def list_brands(self) -> List[Dict]:
        """List all available brands"""
        return [
            {
                "brand_id": brand_id,
                "name": rules.get("brand_name", brand_id),
                "version": rules.get("version", "1.0.0")
            }
            for brand_id, rules in self.brand_rules.items()
        ]
    
    async def validate(
        self,
        design_elements: List[DesignElement],
        brand_rules: Dict,
        request_id: str
    ) -> Dict[str, Any]:
        """
        AUTHORITATIVE VALIDATION
        Run all compliance rules against design elements
        """
        violations = []
        
        for element in design_elements:
            # Route to appropriate validator based on element type
            if element.type == ElementType.LOGO:
                violations.extend(self._validate_logo(element, brand_rules))
            elif element.type == ElementType.TEXT:
                violations.extend(self._validate_text(element, brand_rules))
            elif element.type == ElementType.IMAGE:
                violations.extend(self._validate_image(element, brand_rules))
            elif element.type == ElementType.SHAPE:
                violations.extend(self._validate_shape(element, brand_rules))
            elif element.type == ElementType.BACKGROUND:
                violations.extend(self._validate_background(element, brand_rules))
        
        # Also validate global layout rules
        violations.extend(self._validate_layout(design_elements, brand_rules))
        
        return {
            "violations": violations,
            "elements_checked": len(design_elements),
            "rules_evaluated": self._count_rules(brand_rules)
        }
    
    def _validate_logo(self, element: DesignElement, brand_rules: Dict) -> List[Violation]:
        """Validate logo compliance"""
        violations = []
        logo_rules = brand_rules.get("logo", {})
        
        # 1. Minimum padding check
        if element.padding and logo_rules.get("minimum_padding"):
            min_padding = logo_rules["minimum_padding"]
            
            for side in ["top", "right", "bottom", "left"]:
                current = getattr(element.padding, side)
                if current < min_padding:
                    violations.append(Violation(
                        violation_id=f"logo_padding_{side}_{uuid.uuid4().hex[:8]}",
                        element_id=element.element_id,
                        rule="logo_minimum_padding",
                        rule_category="logo",
                        severity=Severity.HIGH,
                        message=f"Logo {side} padding must be at least {min_padding}px. Current: {current}px",
                        auto_fix_available=True,
                        suggested_fixes=[AutoFixSuggestion(
                            property=f"padding.{side}",
                            current_value=current,
                            suggested_value=min_padding,
                            explanation=f"Increase {side} padding to meet brand minimum"
                        )]
                    ))
        
        # 2. Size constraints
        if element.size and logo_rules.get("size_constraints"):
            size_rules = logo_rules["size_constraints"]
            
            if "min_width" in size_rules and element.size.width < size_rules["min_width"]:
                violations.append(Violation(
                    violation_id=f"logo_width_{uuid.uuid4().hex[:8]}",
                    element_id=element.element_id,
                    rule="logo_minimum_width",
                    rule_category="logo",
                    severity=Severity.MEDIUM,
                    message=f"Logo width must be at least {size_rules['min_width']}px. Current: {element.size.width}px",
                    auto_fix_available=True,
                    suggested_fixes=[AutoFixSuggestion(
                        property="size.width",
                        current_value=element.size.width,
                        suggested_value=size_rules["min_width"],
                        explanation="Resize logo to meet minimum width requirement"
                    )]
                ))
            
            if "max_width" in size_rules and element.size.width > size_rules["max_width"]:
                violations.append(Violation(
                    violation_id=f"logo_width_{uuid.uuid4().hex[:8]}",
                    element_id=element.element_id,
                    rule="logo_maximum_width",
                    rule_category="logo",
                    severity=Severity.MEDIUM,
                    message=f"Logo width must not exceed {size_rules['max_width']}px. Current: {element.size.width}px",
                    auto_fix_available=True,
                    suggested_fixes=[AutoFixSuggestion(
                        property="size.width",
                        current_value=element.size.width,
                        suggested_value=size_rules["max_width"],
                        explanation="Resize logo to meet maximum width requirement"
                    )]
                ))
        
        # 3. Position constraints
        if element.position and logo_rules.get("allowed_positions"):
            allowed = logo_rules["allowed_positions"]
            position_valid = False
            
            for allowed_pos in allowed:
                if (abs(element.position.x - allowed_pos["x"]) < 10 and
                    abs(element.position.y - allowed_pos["y"]) < 10):
                    position_valid = True
                    break
            
            if not position_valid:
                violations.append(Violation(
                    violation_id=f"logo_position_{uuid.uuid4().hex[:8]}",
                    element_id=element.element_id,
                    rule="logo_allowed_positions",
                    rule_category="logo",
                    severity=Severity.MEDIUM,
                    message=f"Logo position ({element.position.x}, {element.position.y}) is not in allowed positions",
                    auto_fix_available=True,
                    suggested_fixes=[
                        AutoFixSuggestion(
                            property="position",
                            current_value=f"({element.position.x}, {element.position.y})",
                            suggested_value=f"({pos['x']}, {pos['y']})",
                            explanation=f"Move logo to {pos.get('name', 'allowed')} position"
                        ) for pos in allowed[:3]  # Suggest top 3
                    ]
                ))
        
        return violations
    
    def _validate_text(self, element: DesignElement, brand_rules: Dict) -> List[Violation]:
        """Validate text element compliance"""
        violations = []
        text_rules = brand_rules.get("typography", {})
        
        # 1. Font family check
        if element.font and text_rules.get("allowed_fonts"):
            allowed_fonts = text_rules["allowed_fonts"]
            if element.font not in allowed_fonts:
                violations.append(Violation(
                    violation_id=f"font_family_{uuid.uuid4().hex[:8]}",
                    element_id=element.element_id,
                    rule="typography_allowed_fonts",
                    rule_category="typography",
                    severity=Severity.CRITICAL,
                    message=f"Font '{element.font}' is not approved. Allowed fonts: {', '.join(allowed_fonts)}",
                    auto_fix_available=True,
                    suggested_fixes=[
                        AutoFixSuggestion(
                            property="font",
                            current_value=element.font,
                            suggested_value=font,
                            explanation=f"Change to approved brand font: {font}"
                        ) for font in allowed_fonts[:3]
                    ]
                ))
        
        # 2. Font size check
        if element.font_size and text_rules.get("size_scale"):
            allowed_sizes = text_rules["size_scale"]
            if element.font_size not in allowed_sizes:
                closest_size = min(allowed_sizes, key=lambda x: abs(x - element.font_size))
                violations.append(Violation(
                    violation_id=f"font_size_{uuid.uuid4().hex[:8]}",
                    element_id=element.element_id,
                    rule="typography_size_scale",
                    rule_category="typography",
                    severity=Severity.MEDIUM,
                    message=f"Font size {element.font_size}px not in approved scale: {allowed_sizes}",
                    auto_fix_available=True,
                    suggested_fixes=[AutoFixSuggestion(
                        property="font_size",
                        current_value=element.font_size,
                        suggested_value=closest_size,
                        explanation=f"Use closest approved font size: {closest_size}px"
                    )]
                ))
        
        # 3. Color check
        if element.color and brand_rules.get("colors"):
            approved_colors = brand_rules["colors"].get("palette", [])
            if element.color.upper() not in [c.upper() for c in approved_colors]:
                violations.append(Violation(
                    violation_id=f"text_color_{uuid.uuid4().hex[:8]}",
                    element_id=element.element_id,
                    rule="color_palette_compliance",
                    rule_category="color",
                    severity=Severity.CRITICAL,
                    message=f"Color {element.color} not in approved brand palette",
                    auto_fix_available=True,
                    suggested_fixes=[
                        AutoFixSuggestion(
                            property="color",
                            current_value=element.color,
                            suggested_value=color,
                            explanation=f"Use approved brand color: {color}"
                        ) for color in approved_colors[:5]
                    ]
                ))
        
        # 4. Content tone check (basic keyword detection)
        if element.content and text_rules.get("prohibited_words"):
            prohibited = text_rules["prohibited_words"]
            content_lower = element.content.lower()
            found_prohibited = [word for word in prohibited if word.lower() in content_lower]
            
            if found_prohibited:
                violations.append(Violation(
                    violation_id=f"content_tone_{uuid.uuid4().hex[:8]}",
                    element_id=element.element_id,
                    rule="content_prohibited_words",
                    rule_category="content",
                    severity=Severity.HIGH,
                    message=f"Content contains prohibited words: {', '.join(found_prohibited)}",
                    auto_fix_available=False,  # Requires AI assistance
                    suggested_fixes=[]
                ))
        
        return violations
    
    def _validate_image(self, element: DesignElement, brand_rules: Dict) -> List[Violation]:
        """Validate image element compliance"""
        violations = []
        image_rules = brand_rules.get("images", {})
        
        # Size constraints
        if element.size and image_rules.get("min_resolution"):
            min_res = image_rules["min_resolution"]
            if element.size.width < min_res["width"] or element.size.height < min_res["height"]:
                violations.append(Violation(
                    violation_id=f"image_resolution_{uuid.uuid4().hex[:8]}",
                    element_id=element.element_id,
                    rule="image_minimum_resolution",
                    rule_category="image",
                    severity=Severity.MEDIUM,
                    message=f"Image resolution too low. Minimum: {min_res['width']}x{min_res['height']}px",
                    auto_fix_available=False,
                    suggested_fixes=[]
                ))
        
        return violations
    
    def _validate_shape(self, element: DesignElement, brand_rules: Dict) -> List[Violation]:
        """Validate shape element compliance"""
        violations = []
        
        # Color validation for shapes
        if element.color and brand_rules.get("colors"):
            approved_colors = brand_rules["colors"].get("palette", [])
            if element.color.upper() not in [c.upper() for c in approved_colors]:
                violations.append(Violation(
                    violation_id=f"shape_color_{uuid.uuid4().hex[:8]}",
                    element_id=element.element_id,
                    rule="color_palette_compliance",
                    rule_category="color",
                    severity=Severity.MEDIUM,
                    message=f"Shape color {element.color} not in approved palette",
                    auto_fix_available=True,
                    suggested_fixes=[
                        AutoFixSuggestion(
                            property="color",
                            current_value=element.color,
                            suggested_value=color,
                            explanation=f"Use approved brand color: {color}"
                        ) for color in approved_colors[:3]
                    ]
                ))
        
        return violations
    
    def _validate_background(self, element: DesignElement, brand_rules: Dict) -> List[Violation]:
        """Validate background element compliance"""
        violations = []
        
        # Background color validation
        if element.color and brand_rules.get("colors"):
            allowed_bg = brand_rules["colors"].get("backgrounds", [])
            if allowed_bg and element.color.upper() not in [c.upper() for c in allowed_bg]:
                violations.append(Violation(
                    violation_id=f"bg_color_{uuid.uuid4().hex[:8]}",
                    element_id=element.element_id,
                    rule="background_color_compliance",
                    rule_category="color",
                    severity=Severity.HIGH,
                    message=f"Background color {element.color} not in approved backgrounds",
                    auto_fix_available=True,
                    suggested_fixes=[
                        AutoFixSuggestion(
                            property="color",
                            current_value=element.color,
                            suggested_value=color,
                            explanation=f"Use approved background color: {color}"
                        ) for color in allowed_bg
                    ]
                ))
        
        return violations
    
    def _validate_layout(self, elements: List[DesignElement], brand_rules: Dict) -> List[Violation]:
        """Validate overall layout rules"""
        violations = []
        layout_rules = brand_rules.get("layout", {})
        
        # Check element spacing
        if layout_rules.get("minimum_spacing"):
            min_spacing = layout_rules["minimum_spacing"]
            
            # Check spacing between all element pairs
            for i, elem1 in enumerate(elements):
                for elem2 in elements[i+1:]:
                    if elem1.position and elem2.position:
                        distance = ((elem1.position.x - elem2.position.x)**2 + 
                                  (elem1.position.y - elem2.position.y)**2)**0.5
                        
                        if distance < min_spacing:
                            violations.append(Violation(
                                violation_id=f"spacing_{uuid.uuid4().hex[:8]}",
                                element_id=f"{elem1.element_id},{elem2.element_id}",
                                rule="layout_minimum_spacing",
                                rule_category="layout",
                                severity=Severity.LOW,
                                message=f"Elements too close. Minimum spacing: {min_spacing}px, current: {distance:.1f}px",
                                auto_fix_available=True,
                                suggested_fixes=[]
                            ))
        
        return violations
    
    def _count_rules(self, brand_rules: Dict) -> int:
        """Count total number of active rules"""
        count = 0
        for category, rules in brand_rules.items():
            if isinstance(rules, dict):
                count += len(rules)
            elif isinstance(rules, list):
                count += 1
        return count
