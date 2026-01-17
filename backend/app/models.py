from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from enum import Enum

class ElementType(str, Enum):
    LOGO = "logo"
    TEXT = "text"
    IMAGE = "image"
    SHAPE = "shape"
    BACKGROUND = "background"
    BUTTON = "button"

class Severity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class ComplianceStatus(str, Enum):
    APPROVED = "approved"
    WARNING = "warning"
    NEEDS_REVIEW = "needs_review"
    REJECTED = "rejected"

class Position(BaseModel):
    x: float
    y: float

class Size(BaseModel):
    width: float
    height: float

class Padding(BaseModel):
    top: float
    right: float
    bottom: float
    left: float

class DesignElement(BaseModel):
    element_id: str
    type: ElementType
    position: Optional[Position] = None
    size: Optional[Size] = None
    padding: Optional[Padding] = None
    font: Optional[str] = None
    font_size: Optional[int] = None
    color: Optional[str] = None
    content: Optional[str] = None
    properties: Optional[Dict[str, Any]] = None

class ComplianceCheckRequest(BaseModel):
    design_id: str
    brand_id: str
    user_id: str
    elements: List[DesignElement]
    context: Optional[Dict[str, Any]] = None

class AutoFixSuggestion(BaseModel):
    property: str
    current_value: Any
    suggested_value: Any
    explanation: str

class Violation(BaseModel):
    violation_id: str
    element_id: str
    rule: str
    rule_category: str
    severity: Severity
    message: str
    auto_fix_available: bool = False
    suggested_fixes: List[AutoFixSuggestion] = Field(default_factory=list)
    ai_explanation: Optional[str] = None

class AIInsights(BaseModel):
    summary: str
    suggestions: List[str] = Field(default_factory=list)
    severity_assessment: str = "medium"
    confidence_score: float = 0.0
    detailed_analysis: Optional[str] = None
    improvement_priorities: List[str] = Field(default_factory=list)
    estimated_fix_time: Optional[str] = None
    tone_analysis: Optional[str] = None
    tone_score: Optional[float] = None
    content_improvements: List[str] = Field(default_factory=list)
    alternative_suggestions: List[str] = Field(default_factory=list)
    brand_voice_match: Optional[float] = None

class ComplianceCheckResponse(BaseModel):
    request_id: str
    design_id: str
    brand_id: str
    user_id: str
    compliance_score: int
    status: ComplianceStatus
    violations: List[Violation]
    elements: List[DesignElement] = Field(default_factory=list)  # Include elements for auto-fix
    ai_insights: Optional[AIInsights] = None
    processing_time_ms: float
    timestamp: str
    audit_log_id: str

class AutoFixRequest(BaseModel):
    design_id: str
    brand_id: str
    user_id: str
    violation_ids: List[str]
    elements: List[DesignElement]

class AutoFixResponse(BaseModel):
    request_id: str
    design_id: str
    fixed_elements: List[DesignElement]
    applied_fixes: List[Dict[str, Any]]
    remaining_violations: List[Violation]
    success: bool
    timestamp: str

class BrandInfo(BaseModel):
    brand_id: str
    name: str
    description: Optional[str] = None
    version: str
    created_at: str
    updated_at: str

class TemplateGenerationRequest(BaseModel):
    brand_id: str
    user_id: str
    template_type: str
    industry: Optional[str] = None
    requirements: Optional[Dict[str, Any]] = None

class TemplateGenerationResponse(BaseModel):
    template_id: str
    brand_id: str
    template_type: str
    industry: str
    elements: List[DesignElement]
    compliance_score: int
    ollama_powered: bool = False
    metadata: Optional[Dict[str, Any]] = None
    timestamp: str
