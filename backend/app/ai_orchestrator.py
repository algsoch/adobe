"""
AI ORCHESTRATOR - Hybrid Ollama + Gemini
Advisory insights ONLY, never authoritative
"""
import asyncio
import aiohttp
from typing import List, Dict, Optional, Any
import json

from models import DesignElement, Violation, AIInsights
from config import settings


class AIOrchestrator:
    def __init__(self, ollama_url: str, gemini_api_key: str, gemini_model: str = "gemini-1.5-flash"):
        self.ollama_url = ollama_url
        self.gemini_api_key = gemini_api_key
        self.gemini_model = gemini_model
        self.gemini_base_url = "https://generativelanguage.googleapis.com/v1beta"
        self.session = None
        self.ollama_available = False
        self.gemini_available = bool(gemini_api_key)
        
    async def initialize(self):
        """Initialize HTTP session and check AI service availability"""
        self.session = aiohttp.ClientSession()
        
        # Test Ollama connection
        try:
            async with self.session.get(f"{self.ollama_url}/api/tags", timeout=aiohttp.ClientTimeout(total=5)) as resp:
                if resp.status == 200:
                    self.ollama_available = True
                    print("✓ Ollama connected")
        except:
            print("✗ Ollama not available (will skip local AI)")
        
        if self.gemini_available:
            print(f"✓ Gemini API key configured (model: {self.gemini_model})")
        else:
            print("✗ Gemini API key not configured")
    
    async def cleanup(self):
        """Cleanup resources"""
        if self.session:
            await self.session.close()
    
    async def get_insights(
        self,
        design_elements: List[DesignElement],
        violations: List[Violation],
        brand_rules: Dict,
        request_id: str
    ) -> AIInsights:
        """
        Get AI insights - ADVISORY ONLY
        Combines Ollama (deterministic) + Gemini (creative)
        """
        
        # Run both AI providers in parallel
        tasks = []
        
        if self.ollama_available:
            tasks.append(self._get_ollama_insights(design_elements, violations, brand_rules))
        
        if self.gemini_available:
            tasks.append(self._get_gemini_insights(design_elements, violations, brand_rules))
        
        if not tasks:
            # No AI available, return empty insights
            return AIInsights()
        
        # Wait for all AI calls (with timeout)
        try:
            results = await asyncio.wait_for(
                asyncio.gather(*tasks, return_exceptions=True),
                timeout=10.0  # 10 second timeout
            )
            
            # Merge insights from both providers
            return self._merge_insights(results)
            
        except asyncio.TimeoutError:
            print(f"[{request_id}] AI insights timed out")
            return AIInsights()
        except Exception as e:
            print(f"[{request_id}] AI insights failed: {e}")
            return AIInsights()
    
    async def _get_ollama_insights(
        self,
        elements: List[DesignElement],
        violations: List[Violation],
        brand_rules: Dict
    ) -> Dict:
        """Get deterministic insights from local Ollama"""
        
        # Extract text content for tone analysis
        text_content = [e.content for e in elements if e.content]
        
        if not text_content:
            return {"source": "ollama", "insights": {}}
        
        prompt = f"""Analyze the following text for brand compliance:

Text: {' '.join(text_content)}

Brand Voice Guidelines: {brand_rules.get('brand_voice', 'Professional, friendly, trustworthy')}

Provide a brief tone analysis (1-2 sentences) and rate how well it matches the brand voice (0-100)."""
        
        try:
            async with self.session.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": settings.OLLAMA_MODEL,
                    "prompt": prompt,
                    "stream": False
                },
                timeout=aiohttp.ClientTimeout(total=8)
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    response_text = data.get("response", "")
                    
                    return {
                        "source": "ollama",
                        "insights": {
                            "tone_analysis": response_text,
                            "tone_score": self._extract_score(response_text)
                        }
                    }
        except Exception as e:
            print(f"Ollama request failed: {e}")
        
        return {"source": "ollama", "insights": {}}
    
    async def _get_gemini_insights(
        self,
        elements: List[DesignElement],
        violations: List[Violation],
        brand_rules: Dict
    ) -> Dict:
        """Get creative insights from Gemini API"""
        
        text_elements = [e for e in elements if e.content]
        
        if not text_elements:
            return {"source": "gemini", "insights": {}}
        
        # Build prompt
        text_content = " ".join([e.content for e in text_elements])
        brand_voice = brand_rules.get("brand_voice", "Professional and trustworthy")
        
        prompt = f"""Analyze this content for brand compliance:

Content: "{text_content}"

Brand Voice Guidelines: {brand_voice}

Provide:
1. Brief tone analysis (1-2 sentences)
2. Content improvements (if any)
3. Brand voice match score (0-100)

Keep response concise and actionable."""
        
        try:
            url = f"{self.gemini_base_url}/models/{self.gemini_model}:generateContent?key={self.gemini_api_key}"
            
            payload = {
                "contents": [{
                    "parts": [{"text": prompt}]
                }],
                "generationConfig": {
                    "temperature": 0.7,
                    "maxOutputTokens": 500
                }
            }
            
            async with self.session.post(url, json=payload, timeout=aiohttp.ClientTimeout(total=8)) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    response_text = data["candidates"][0]["content"]["parts"][0]["text"]
                    
                    # Parse response
                    improvements = []
                    if "improvement" in response_text.lower():
                        # Extract improvement suggestions
                        lines = response_text.split("\n")
                        improvements = [line.strip() for line in lines if line.strip() and ("•" in line or "-" in line)][:3]
                    
                    # Extract score
                    import re
                    score_match = re.search(r'(\d+)/100|(\d+)%|score[:\s]+(\d+)', response_text, re.IGNORECASE)
                    brand_voice_match = float(score_match.group(1) or score_match.group(2) or score_match.group(3)) if score_match else 75.0
                    
                    return {
                        "source": "gemini",
                        "insights": {
                            "tone_analysis": response_text[:200],
                            "content_improvements": improvements,
                            "brand_voice_match": brand_voice_match
                        }
                    }
                else:
                    error_text = await resp.text()
                    print(f"Gemini API error {resp.status}: {error_text[:100]}")
        
        except Exception as e:
            print(f"Gemini request failed: {e}")
        
        return {"source": "gemini", "insights": {}}
    
    def _merge_insights(self, results: List[Dict]) -> AIInsights:
        """Merge insights from multiple AI providers"""
        
        merged = AIInsights()
        
        for result in results:
            if isinstance(result, Exception):
                continue
            
            insights = result.get("insights", {})
            
            if "tone_analysis" in insights and not merged.tone_analysis:
                merged.tone_analysis = insights["tone_analysis"]
            
            if "tone_score" in insights and not merged.tone_score:
                merged.tone_score = insights["tone_score"]
            
            if "content_improvements" in insights:
                merged.content_improvements.extend(insights["content_improvements"])
            
            if "alternative_suggestions" in insights:
                merged.alternative_suggestions.extend(insights["alternative_suggestions"])
            
            if "brand_voice_match" in insights and not merged.brand_voice_match:
                merged.brand_voice_match = insights["brand_voice_match"]
        
        return merged
    
    def _extract_score(self, text: str) -> Optional[float]:
        """Extract numeric score from text response"""
        import re
        # Look for patterns like "85/100", "score: 85", "85%"
        patterns = [
            r'(\d+)/100',
            r'score:\s*(\d+)',
            r'(\d+)%',
            r'(\d+)\s*out of'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return float(match.group(1))
        
        return None
