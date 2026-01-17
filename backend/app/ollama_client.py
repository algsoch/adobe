import aiohttp
import json
from typing import Dict, List, Optional
import asyncio

class OllamaClient:
    """Client for Ollama API - Advanced template generation and AI insights"""
    
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url
        self.model = "llama3.1:8b"  # Use available Ollama model
    
    async def is_available(self) -> bool:
        """Check if Ollama is running"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.base_url}/api/tags", timeout=aiohttp.ClientTimeout(total=2)) as response:
                    return response.status == 200
        except:
            return False
    
    async def generate_insights(self, 
                                design_elements: List[Dict], 
                                violations: List[Dict],
                                brand_rules: Dict) -> Dict:
        """Generate enhanced AI insights for compliance check using Ollama"""
        
        violations_summary = "\n".join([f"- {v.get('rule_name', 'Unknown')}: {v.get('message', 'No message')}" for v in violations])
        
        prompt = f"""You are an expert brand compliance advisor. Analyze this design thoroughly and provide detailed, actionable insights.

Design has {len(design_elements)} elements and {len(violations)} violations.

Violations:
{violations_summary}

Brand Guidelines Summary:
- Primary Colors: {brand_rules.get('rules', {}).get('colors', {}).get('primary_colors', 'Not specified')}
- Typography: {brand_rules.get('rules', {}).get('typography', {}).get('allowed_fonts', 'Not specified')}
- Image Requirements: {brand_rules.get('rules', {}).get('images', {}).get('min_resolution_width', 'Not specified')}x{brand_rules.get('rules', {}).get('images', {}).get('min_resolution_height', 'Not specified')}

Provide a comprehensive JSON response:
{{
    "summary": "2-3 sentence overview of main compliance issues and their impact on brand consistency",
    "suggestions": ["specific action 1", "specific action 2", "specific action 3", "specific action 4"],
    "severity": "low|medium|high|critical",
    "confidence": 0.85,
    "detailed_analysis": "Detailed paragraph explaining the root causes and business impact",
    "priorities": ["highest priority fix", "medium priority", "lowest priority"],
    "fix_time": "Estimated time to fix (e.g., '10 minutes', '1 hour')"
}}

Be specific, actionable, and business-focused."""

        try:
            async with aiohttp.ClientSession() as session:
                payload = {
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "format": "json",
                    "options": {
                        "temperature": 0.7,
                        "num_predict": 800
                    }
                }
                
                async with session.post(
                    f"{self.base_url}/api/generate",
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=45)
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        response_text = result.get("response", "{}")
                        try:
                            insights = json.loads(response_text)
                            return insights
                        except json.JSONDecodeError:
                            return {
                                "summary": "Design has compliance issues that need attention. Review violations to ensure brand consistency.",
                                "suggestions": ["Fix image resolution to meet minimum requirements", "Update typography to match brand fonts", "Adjust color palette to use approved brand colors"],
                                "severity": "medium",
                                "confidence": 0.75,
                                "detailed_analysis": "The design contains several violations that impact brand consistency. Addressing these issues will ensure the final output aligns with brand guidelines.",
                                "priorities": ["Image resolution", "Typography", "Colors"],
                                "fix_time": "15-30 minutes"
                            }
        except Exception as e:
            return {
                "summary": "Unable to generate AI insights. Please review violations manually.",
                "suggestions": ["Review each violation carefully", "Consult brand guidelines", "Make necessary adjustments"],
                "severity": "unknown",
                "confidence": 0.0
            }
    
    async def generate_template(self, 
                               brand_guidelines: Dict,
                               template_type: str,
                               industry: str,
                               additional_requirements: Optional[str] = None) -> Dict:
        """Generate advanced template using Ollama"""
        
        # Build detailed prompt for Ollama
        prompt = self._build_template_prompt(brand_guidelines, template_type, industry, additional_requirements)
        
        try:
            async with aiohttp.ClientSession() as session:
                payload = {
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "format": "json",
                    "options": {
                        "temperature": 0.8,
                        "top_p": 0.9,
                        "num_predict": 2000
                    }
                }
                
                async with session.post(
                    f"{self.base_url}/api/generate",
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=60)
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        return self._parse_ollama_response(result['response'], template_type)
                    else:
                        return self._generate_fallback_template(template_type, brand_guidelines)
        except Exception as e:
            print(f"Ollama generation failed: {e}")
            return self._generate_fallback_template(template_type, brand_guidelines)
    
    def _build_template_prompt(self, brand_guidelines: Dict, 
                              template_type: str, 
                              industry: str,
                              additional_requirements: Optional[str]) -> str:
        """Build comprehensive prompt for Ollama"""
        
        prompt = f"""You are an expert brand compliance designer. Generate a complete, production-ready design template.

BRAND GUIDELINES:
- Colors: Primary {brand_guidelines.get('colors', {}).get('primary', ['#e74c3c'])}, Secondary {brand_guidelines.get('colors', {}).get('secondary', ['#2c3e50'])}
- Typography: Fonts {brand_guidelines.get('typography', {}).get('allowed_fonts', ['Arial', 'Helvetica'])}
- Logo: Position {brand_guidelines.get('logo', {}).get('position', 'top-left')}, Min padding {brand_guidelines.get('logo', {}).get('min_padding', 20)}px
- Spacing: Min {brand_guidelines.get('spacing', {}).get('min_spacing', 16)}px

TEMPLATE TYPE: {template_type}
INDUSTRY: {industry}

{f'ADDITIONAL REQUIREMENTS: {additional_requirements}' if additional_requirements else ''}

Generate a JSON design with these elements:
1. Logo element (position, size, padding)
2. Headline text (font, size, color, content)
3. Subheadline text
4. Body text (2-3 paragraphs)
5. Call-to-action button
6. Background (color or gradient)
7. Decorative shapes/images
8. Footer text

Make it PROFESSIONAL, MODERN, and 100% BRAND-COMPLIANT.

Output ONLY valid JSON in this format:
{{
  "elements": [
    {{"element_id": "logo-1", "type": "logo", "properties": {{"position": "top-left", "padding": 30, "size": 100}}}},
    {{"element_id": "headline-1", "type": "text", "properties": {{"font": "Arial", "size": 48, "color": "#e74c3c", "content": "Your Headline", "weight": "bold"}}}},
    {{"element_id": "body-1", "type": "text", "properties": {{"font": "Arial", "size": 16, "color": "#2c3e50", "content": "Body text here"}}}},
    {{"element_id": "cta-1", "type": "button", "properties": {{"text": "Get Started", "bg_color": "#e74c3c", "text_color": "#ffffff", "size": "large"}}}},
    {{"element_id": "bg-1", "type": "background", "properties": {{"color": "#ffffff"}}}},
    {{"element_id": "shape-1", "type": "shape", "properties": {{"type": "rectangle", "color": "#f8f9fa", "width": 300, "height": 200}}}}
  ],
  "metadata": {{
    "template_name": "Professional {template_type.title()} Design",
    "description": "Brand-compliant template for {industry}",
    "dimensions": {{"width": 1920, "height": 1080}}
  }}
}}"""
        
        return prompt
    
    def _parse_ollama_response(self, response_text: str, template_type: str) -> Dict:
        """Parse Ollama JSON response"""
        try:
            # Extract JSON from response (Ollama might add extra text)
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1
            
            if json_start >= 0 and json_end > json_start:
                json_str = response_text[json_start:json_end]
                parsed = json.loads(json_str)
                
                # Validate structure
                if 'elements' in parsed and isinstance(parsed['elements'], list):
                    return parsed
        except json.JSONDecodeError:
            pass
        
        # Fallback to simple template if parsing fails
        return self._generate_fallback_template(template_type, {})
    
    def _generate_fallback_template(self, template_type: str, brand_guidelines: Dict) -> Dict:
        """Generate basic template if Ollama fails"""
        
        colors = brand_guidelines.get('colors', {})
        primary = colors.get('primary', ['#e74c3c'])[0] if colors.get('primary') else '#e74c3c'
        secondary = colors.get('secondary', ['#2c3e50'])[0] if colors.get('secondary') else '#2c3e50'
        
        typography = brand_guidelines.get('typography', {})
        font = typography.get('allowed_fonts', ['Arial'])[0] if typography.get('allowed_fonts') else 'Arial'
        
        elements = [
            {
                "element_id": "logo-1",
                "type": "logo",
                "properties": {
                    "position": "top-left",
                    "padding": 30,
                    "size": 100
                }
            },
            {
                "element_id": "headline-1",
                "type": "text",
                "properties": {
                    "font": font,
                    "size": 48,
                    "color": primary,
                    "content": f"Professional {template_type.replace('-', ' ').title()}",
                    "weight": "bold",
                    "alignment": "center"
                }
            },
            {
                "element_id": "subheadline-1",
                "type": "text",
                "properties": {
                    "font": font,
                    "size": 24,
                    "color": secondary,
                    "content": "Crafted with precision for your brand",
                    "weight": "normal",
                    "alignment": "center"
                }
            },
            {
                "element_id": "body-1",
                "type": "text",
                "properties": {
                    "font": font,
                    "size": 16,
                    "color": secondary,
                    "content": "This template follows all brand guidelines and is ready for immediate use. Every element has been carefully designed to maintain consistency and professionalism.",
                    "line_height": 1.6
                }
            },
            {
                "element_id": "cta-1",
                "type": "button",
                "properties": {
                    "text": "Get Started",
                    "bg_color": primary,
                    "text_color": "#ffffff",
                    "size": "large",
                    "font": font
                }
            },
            {
                "element_id": "bg-1",
                "type": "background",
                "properties": {
                    "color": "#ffffff"
                }
            }
        ]
        
        return {
            "elements": elements,
            "metadata": {
                "template_name": f"Brand-Compliant {template_type.title()}",
                "description": f"Professional template generated with brand guidelines",
                "dimensions": {"width": 1920, "height": 1080}
            }
        }
    
    async def improve_design(self, 
                           design_elements: List[Dict],
                           violations: List[Dict],
                           brand_guidelines: Dict) -> Dict:
        """Use Ollama to suggest improvements for a design"""
        
        prompt = f"""You are a brand compliance expert. Analyze this design and suggest improvements.

CURRENT DESIGN:
{json.dumps(design_elements, indent=2)}

VIOLATIONS FOUND:
{json.dumps(violations, indent=2)}

BRAND GUIDELINES:
{json.dumps(brand_guidelines, indent=2)}

Provide specific, actionable improvements to fix all violations and enhance the design.
Return JSON with:
{{
  "improvements": [
    {{"element_id": "...", "property": "...", "current": "...", "suggested": "...", "reason": "..."}}
  ],
  "overall_recommendations": "..."
}}"""
        
        try:
            async with aiohttp.ClientSession() as session:
                payload = {
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "format": "json"
                }
                
                async with session.post(
                    f"{self.base_url}/api/generate",
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        return json.loads(result['response'])
        except:
            pass
        
        return {"improvements": [], "overall_recommendations": "Unable to generate AI improvements"}
