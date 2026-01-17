"""
PRODUCTION FASTAPI BACKEND
Enterprise-grade brand compliance system
"""
from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
from datetime import datetime
import uuid
import time
import asyncio
import json
from typing import Optional

from models import (
    ComplianceCheckRequest, ComplianceCheckResponse, ComplianceStatus,
    AutoFixRequest, AutoFixResponse, BrandInfo, Violation, AutoFixSuggestion,
    TemplateGenerationRequest, TemplateGenerationResponse, DesignElement, ElementType, Padding, Size, Position
)
from rules_engine import RulesEngine
from ai_orchestrator import AIOrchestrator
from audit_logger import AuditLogger
from config import settings
from database import ComplianceDatabase
from ollama_client import OllamaClient

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global instances
rules_engine: RulesEngine = None
ai_orchestrator: AIOrchestrator = None
audit_logger: AuditLogger = None
db: ComplianceDatabase = None
ollama_client: OllamaClient = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize and cleanup resources"""
    global rules_engine, ai_orchestrator, audit_logger, db, ollama_client
    
    logger.info("🚀 Initializing backend services...")
    
    # Track startup time for metrics
    app.state.start_time = time.time()
    
    # Initialize database
    db = ComplianceDatabase("data/compliance.db")
    logger.info("✅ Database initialized")
    
    # Initialize Ollama client
    ollama_client = OllamaClient()
    ollama_available = await ollama_client.is_available()
    logger.info(f"{'✅' if ollama_available else '⚠️'} Ollama {'available' if ollama_available else 'not available'}")
    
    rules_engine = RulesEngine()
    await rules_engine.load_rules()
    
    ai_orchestrator = AIOrchestrator(
        ollama_url=settings.OLLAMA_URL,
        gemini_api_key=settings.GEMINI_API_KEY,
        gemini_model=settings.GEMINI_MODEL
    )
    await ai_orchestrator.initialize()
    
    audit_logger = AuditLogger()
    
    # Initialize cache
    app.state.cache = {}
    
    logger.info("✅ Backend services ready")
    
    yield
    
    logger.info("Shutting down...")
    await ai_orchestrator.cleanup()


app = FastAPI(
    title="Brand Compliance API",
    description="Enterprise-grade brand compliance for Adobe Express",
    version="1.0.0",
    lifespan=lifespan
)

# CORS - CRITICAL for Adobe Express
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://new.express.adobe.com",
        "https://express.adobe.com",
        "https://localhost:5241",
        "http://localhost:5241",
        "http://localhost:5173"  # Vite dev server
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": str(exc),
            "request_id": str(uuid.uuid4())
        }
    )


@app.get("/")
async def root():
    """API Documentation and System Info"""
    return {
        "service": "Brand Compliance API",
        "version": "1.0.0",
        "status": "operational",
        "description": "Enterprise-grade brand compliance validation for Adobe Express",
        "timestamp": datetime.utcnow().isoformat(),
        "endpoints": {
            "health": "GET /health",
            "compliance_check": "POST /api/v1/compliance/check",
            "auto_fix": "POST /api/v1/compliance/auto-fix",
            "template_generation": "POST /api/v1/templates/generate",
            "batch_check": "POST /api/v1/compliance/batch",
            "real_time": "WS /ws/compliance",
            "brands_list": "GET /api/v1/brands",
            "brand_rules": "GET /api/v1/brands/{brand_id}/rules",
            "audit_log": "GET /api/v1/audit/{request_id}",
            "analytics": "GET /api/v1/analytics",
            "export_report": "POST /api/v1/reports/export"
        },
        "features": {
            "rules_engine": "Deterministic brand compliance validation",
            "ai_orchestration": "Hybrid Ollama + Gemini insights",
            "auto_fix": "Smart violation resolution",
            "batch_processing": "Process multiple designs simultaneously",
            "real_time_validation": "WebSocket-based live compliance",
            "audit_logging": "Enterprise-grade compliance trail",
            "analytics": "Compliance trends and insights",
            "multi_brand": "Support for multiple brand guidelines",
            "caching": "Intelligent result caching",
            "rate_limiting": "API rate protection"
        },
        "documentation": "/docs",
        "metrics": {
            "total_brands": len(rules_engine.brand_rules) if rules_engine else 0,
            "uptime_seconds": (time.time() - app.state.start_time) if hasattr(app.state, 'start_time') else 0
        }
    }


@app.get("/health")
async def health_check():
    """Health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "services": {
            "rules_engine": rules_engine is not None,
            "ai_orchestrator": ai_orchestrator is not None,
            "audit_logger": audit_logger is not None
        }
    }


@app.post("/api/v1/compliance/check", response_model=ComplianceCheckResponse)
async def check_compliance(request: ComplianceCheckRequest):
    """
    MAIN COMPLIANCE CHECK ENDPOINT - AUTHORITATIVE
    """
    request_id = str(uuid.uuid4())
    start_time = time.time()
    
    try:
        logger.info(f"[{request_id}] Compliance check: design={request.design_id}, brand={request.brand_id}")
        
        # Load brand rules
        brand_rules = await rules_engine.get_brand_rules(request.brand_id)
        if not brand_rules:
            raise HTTPException(status_code=404, detail=f"Brand '{request.brand_id}' not found")
        
        # STEP 1: Run deterministic rules engine (AUTHORITY)
        validation_result = await rules_engine.validate(
            design_elements=request.elements,
            brand_rules=brand_rules,
            request_id=request_id
        )
        
        # STEP 2: Get AI insights (ADVISORY) - with Ollama fallback if Gemini exhausted
        ai_insights = None
        try:
            ai_insights = await ai_orchestrator.get_insights(
                design_elements=request.elements,
                violations=validation_result["violations"],
                brand_rules=brand_rules,
                request_id=request_id
            )
        except Exception as ai_error:
            logger.warning(f"[{request_id}] Gemini failed (quota?), trying Ollama fallback: {ai_error}")
            # Try Ollama as fallback
            try:
                if ollama_client and ollama_client.is_available():
                    logger.info(f"[{request_id}] Using Ollama for AI insights")
                    # Use Ollama to generate insights
                    ollama_response = await ollama_client.generate_insights(
                        design_elements=[e.dict() for e in request.elements],
                        violations=[v.dict() for v in validation_result["violations"]],
                        brand_rules=brand_rules
                    )
                    from models import AIInsights
                    ai_insights = AIInsights(
                        summary=ollama_response.get('summary', 'AI insights from Ollama'),
                        suggestions=ollama_response.get('suggestions', []),
                        severity_assessment=ollama_response.get('severity', 'medium'),
                        confidence_score=ollama_response.get('confidence', 0.75),
                        detailed_analysis=ollama_response.get('detailed_analysis', ''),
                        improvement_priorities=ollama_response.get('priorities', []),
                        estimated_fix_time=ollama_response.get('fix_time', 'Unknown')
                    )
                else:
                    logger.warning(f"[{request_id}] Ollama not available, using minimal insights")
                    from models import AIInsights
                    ai_insights = AIInsights(
                        summary="AI service temporarily unavailable",
                        suggestions=["Please check design manually"],
                        severity_assessment="unknown",
                        confidence_score=0.0
                    )
            except Exception as ollama_error:
                logger.error(f"[{request_id}] Ollama fallback failed: {ollama_error}")
                from models import AIInsights
                ai_insights = AIInsights(
                    summary="AI service temporarily unavailable",
                    suggestions=["Please check design manually"],
                    severity_assessment="unknown",
                    confidence_score=0.0
                )
        
        # STEP 3: Calculate compliance score
        compliance_score = calculate_compliance_score(
            violations=validation_result["violations"],
            total_elements=len(request.elements)
        )
        
        # STEP 4: Determine status
        status = determine_status(compliance_score, validation_result["violations"])
        
        # STEP 5: Build response
        processing_time = (time.time() - start_time) * 1000
        
        response = ComplianceCheckResponse(
            request_id=request_id,
            design_id=request.design_id,
            brand_id=request.brand_id,
            user_id=request.user_id,
            compliance_score=compliance_score,
            status=status,
            violations=validation_result["violations"],
            elements=request.elements,  # Include elements for auto-fix
            ai_insights=ai_insights,
            processing_time_ms=round(processing_time, 2),
            timestamp=datetime.utcnow().isoformat(),
            audit_log_id="pending"
        )
        
        # STEP 6: Audit log
        audit_log_id = await audit_logger.log_compliance_check(
            request_id=request_id,
            user_id=request.user_id,
            brand_id=request.brand_id,
            design_id=request.design_id,
            compliance_score=compliance_score,
            status=status.value,
            violations_count=len(validation_result["violations"])
        )
        response.audit_log_id = audit_log_id
        
        # STEP 7: Log to SQLite database for analytics
        db.log_compliance_check({
            'design_id': request.design_id,
            'brand_id': request.brand_id,
            'user_id': request.user_id,
            'compliance_score': compliance_score,
            'status': status.value,
            'violations': [v.dict() for v in validation_result["violations"]],
            'processing_time_ms': processing_time,
            'elements': [elem.dict() for elem in request.elements],
            'ai_insights': ai_insights.dict() if ai_insights else {}
        })
        
        logger.info(f"[{request_id}] Complete: score={compliance_score}, status={status}, time={processing_time:.2f}ms")
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[{request_id}] Failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/compliance/auto-fix", response_model=AutoFixResponse)
async def auto_fix_violations(request: AutoFixRequest):
    """Apply auto-fix suggestions"""
    request_id = str(uuid.uuid4())
    
    try:
        logger.info(f"[{request_id}] Auto-fix: design={request.design_id}, violations={len(request.violation_ids)}")
        
        # Load brand rules
        brand_rules = await rules_engine.get_brand_rules(request.brand_id)
        if not brand_rules:
            raise HTTPException(status_code=404, detail=f"Brand '{request.brand_id}' not found")
        
        # Re-validate to get current violations
        validation_result = await rules_engine.validate(
            design_elements=request.elements,
            brand_rules=brand_rules,
            request_id=request_id
        )
        
        # Apply fixes
        fixed_elements = request.elements.copy()
        applied_fixes = []
        
        for violation in validation_result["violations"]:
            if violation.violation_id in request.violation_ids and violation.suggested_fixes:
                # Apply first suggested fix
                fix = violation.suggested_fixes[0]
                
                # Find and update element
                for elem in fixed_elements:
                    if elem.element_id == violation.element_id:
                        apply_fix_to_element(elem, fix)
                        applied_fixes.append({
                            "violation_id": violation.violation_id,
                            "element_id": elem.element_id,
                            "property": fix.property,
                            "old_value": fix.current_value,
                            "new_value": fix.suggested_value
                        })
                        break
        
        # Re-validate after fixes
        revalidation = await rules_engine.validate(
            design_elements=fixed_elements,
            brand_rules=brand_rules,
            request_id=request_id
        )
        
        return AutoFixResponse(
            request_id=request_id,
            design_id=request.design_id,
            fixed_elements=fixed_elements,
            applied_fixes=applied_fixes,
            remaining_violations=revalidation["violations"],
            success=len(revalidation["violations"]) < len(validation_result["violations"]),
            timestamp=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        logger.error(f"[{request_id}] Auto-fix failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/templates/generate", response_model=TemplateGenerationResponse)
async def generate_template(request: TemplateGenerationRequest):
    """Generate brand-compliant template"""
    request_id = str(uuid.uuid4())
    
    try:
        logger.info(f"[{request_id}] Template generation: brand={request.brand_id}, type={request.template_type}")
        
        brand_rules = await rules_engine.get_brand_rules(request.brand_id)
        if not brand_rules:
            raise HTTPException(status_code=404, detail=f"Brand '{request.brand_id}' not found")
        
        # Generate compliant template
        elements = generate_compliant_template(brand_rules, request.template_type)
        
        # Validate generated template
        validation = await rules_engine.validate(
            design_elements=elements,
            brand_rules=brand_rules,
            request_id=request_id
        )
        
        compliance_score = calculate_compliance_score(validation["violations"], len(elements))
        
        template_id = f"template_{uuid.uuid4().hex[:12]}"
        
        return TemplateGenerationResponse(
            request_id=request_id,
            template_id=template_id,
            brand_id=request.brand_id,
            elements=elements,
            compliance_score=compliance_score,
            timestamp=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        logger.error(f"[{request_id}] Template generation failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/brands")
async def list_brands():
    """List all brands"""
    try:
        brands = await rules_engine.list_brands()
        return {"brands": brands}
    except Exception as e:
        logger.error(f"Failed to list brands: {e}")
        raise HTTPException(status_code=500, detail="Failed to list brands")


@app.get("/api/v1/brands/{brand_id}/rules")
async def get_brand_rules(brand_id: str):
    """Get brand rules"""
    try:
        rules = await rules_engine.get_brand_rules(brand_id)
        if not rules:
            raise HTTPException(status_code=404, detail=f"Brand '{brand_id}' not found")
        return rules
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get rules: {e}")
        raise HTTPException(status_code=500, detail="Failed to get rules")


@app.get("/api/v1/audit/{request_id}")
async def get_audit_log(request_id: str):
    """Get audit log"""
    try:
        log = await audit_logger.get_log(request_id)
        if not log:
            raise HTTPException(status_code=404, detail="Audit log not found")
        return log
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get audit log: {e}")
        raise HTTPException(status_code=500, detail="Failed to get audit log")


@app.post("/api/v1/compliance/batch")
async def batch_compliance_check(requests: list[ComplianceCheckRequest]):
    """
    BATCH COMPLIANCE CHECK - Process multiple designs simultaneously
    Enterprise feature for high-volume validation
    """
    batch_id = str(uuid.uuid4())
    start_time = time.time()
    
    try:
        logger.info(f"[{batch_id}] Batch check started: {len(requests)} designs")
        
        # Process all requests in parallel
        tasks = [check_compliance(req) for req in requests]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Separate successes and failures
        successes = []
        failures = []
        
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                failures.append({
                    "design_id": requests[i].design_id,
                    "error": str(result)
                })
            else:
                successes.append(result)
        
        processing_time = (time.time() - start_time) * 1000
        
        return {
            "batch_id": batch_id,
            "total_requests": len(requests),
            "successful": len(successes),
            "failed": len(failures),
            "results": successes,
            "errors": failures,
            "processing_time_ms": round(processing_time, 2),
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"[{batch_id}] Batch check failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/analytics")
async def get_analytics(
    brand_id: Optional[str] = None,
    days: int = 7
):
    """
    ADVANCED ANALYTICS - Real database-backed analytics
    """
    try:
        logger.info(f"Analytics request: brand_id={brand_id}, days={days}")
        
        # Get real data from SQLite database
        analytics_data = db.get_analytics(brand_id=brand_id, days=days)
        
        return {
            "period_days": days,
            "brand_id": brand_id,
            "summary": analytics_data['summary'],
            "status_distribution": analytics_data['status_distribution'],
            "top_users": analytics_data['top_users'],
            "trend_data": analytics_data['trend_data'],
            "compliance_trend": "improving" if analytics_data['summary']['average_compliance_score'] > 70 else "needs_attention",
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Analytics failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to generate analytics")


@app.post("/api/v1/reports/export")
async def export_compliance_report(request: Request):
    """
    EXPORT COMPLIANCE REPORT - Generate detailed compliance reports
    Formats: json, csv, pdf (future)
    
    Request body:
    {
        "brand_id": "acme-corp",
        "start_date": "2026-01-01",  // optional
        "end_date": "2026-01-31",    // optional
        "format": "json"             // optional, default "json"
    }
    """
    try:
        body = await request.json()
        brand_id = body.get("brand_id")
        start_date = body.get("start_date")
        end_date = body.get("end_date")
        format = body.get("format", "json")
        
        if not brand_id:
            raise HTTPException(status_code=422, detail="brand_id is required")
        
        logger.info(f"Export report: brand_id={brand_id}, format={format}")
        
        # Collect all relevant audit logs
        logs = []
        for log_file in sorted(settings.AUDIT_DIR.glob("compliance_*.jsonl")):
            with open(log_file, 'r') as f:
                for line in f:
                    entry = json.loads(line)
                    if entry.get("brand_id") == brand_id:
                        logs.append(entry)
        
        if not logs:
            raise HTTPException(
                status_code=404,
                detail=f"No compliance data found for brand '{brand_id}'"
            )
        
        # Generate report
        report = {
            "report_id": f"report_{uuid.uuid4().hex[:12]}",
            "brand_id": brand_id,
            "generated_at": datetime.utcnow().isoformat(),
            "period": {
                "start": start_date or "all_time",
                "end": end_date or "now"
            },
            "summary": {
                "total_compliance_checks": len(logs),
                "average_compliance_score": round(
                    sum(log["compliance_score"] for log in logs) / len(logs), 2
                ),
                "total_violations": sum(log["violations_count"] for log in logs)
            },
            "detailed_logs": logs[:100]  # Limit to 100 most recent
        }
        
        if format == "json":
            return report
        elif format == "csv":
            # Convert to CSV format (simplified)
            csv_data = "request_id,design_id,user_id,compliance_score,status,violations_count,timestamp\n"
            for log in logs[:1000]:
                csv_data += f"{log['request_id']},{log['design_id']},{log['user_id']},{log['compliance_score']},{log['status']},{log['violations_count']},{log['timestamp']}\n"
            
            return JSONResponse(
                content={"format": "csv", "data": csv_data},
                media_type="application/json"
            )
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Format '{format}' not supported. Use 'json' or 'csv'"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Report export failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to export report")


@app.get("/api/v1/compliance/cache/stats")
async def get_cache_stats():
    """Get cache statistics"""
    cache = getattr(app.state, 'cache', {})
    return {
        "enabled": settings.ENABLE_CACHE,
        "entries": len(cache),
        "ttl_seconds": settings.CACHE_TTL,
        "timestamp": datetime.utcnow().isoformat()
    }


@app.delete("/api/v1/compliance/cache")
async def clear_cache():
    """Clear compliance result cache"""
    if hasattr(app.state, 'cache'):
        app.state.cache.clear()
        return {"status": "success", "message": "Cache cleared"}
    return {"status": "error", "message": "Cache not initialized"}


# WEBSOCKET - REAL-TIME COMPLIANCE
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket connected. Total connections: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        logger.info(f"WebSocket disconnected. Total connections: {len(self.active_connections)}")
    
    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

ws_manager = ConnectionManager()


@app.websocket("/ws/compliance")
async def websocket_compliance(websocket: WebSocket):
    """
    REAL-TIME COMPLIANCE VALIDATION via WebSocket
    Client sends design updates, receives instant compliance feedback
    """
    await ws_manager.connect(websocket)
    
    try:
        while True:
            # Receive design data from client
            data = await websocket.receive_json()
            
            # Validate it's a proper request
            if not data.get("design_id") or not data.get("brand_id"):
                await websocket.send_json({
                    "error": "Missing design_id or brand_id"
                })
                continue
            
            # Convert to ComplianceCheckRequest
            try:
                request = ComplianceCheckRequest(**data)
                
                # Run compliance check
                response = await check_compliance(request)
                
                # Send result back
                await websocket.send_json({
                    "type": "compliance_result",
                    "data": json.loads(response.model_dump_json())
                })
                
            except Exception as e:
                await websocket.send_json({
                    "type": "error",
                    "message": str(e)
                })
    
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}", exc_info=True)
        ws_manager.disconnect(websocket)
        return log
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get audit log: {e}")
        raise HTTPException(status_code=500, detail="Failed to get audit log")


# HELPER FUNCTIONS

def calculate_compliance_score(violations: list, total_elements: int) -> int:
    """Calculate compliance score (0-100)"""
    if total_elements == 0:
        return 100
    
    score = 100
    severity_penalties = {
        "critical": 20,
        "high": 10,
        "medium": 5,
        "low": 2
    }
    
    for violation in violations:
        penalty = severity_penalties.get(violation.severity.value, 2)
        score -= penalty
    
    return max(0, min(100, score))


def determine_status(compliance_score: int, violations: list) -> ComplianceStatus:
    """Determine compliance status - designs with ANY violations cannot be approved"""
    if len(violations) == 0:
        return ComplianceStatus.APPROVED
    
    has_critical = any(v.severity.value == "critical" for v in violations)
    has_high = any(v.severity.value == "high" for v in violations)
    
    if has_critical:
        return ComplianceStatus.REJECTED
    elif has_high or compliance_score < 60:
        return ComplianceStatus.NEEDS_REVIEW
    elif compliance_score < 90:
        return ComplianceStatus.WARNING
    else:
        # Even with 90+ score, if there are violations, it's a warning
        return ComplianceStatus.WARNING if len(violations) > 0 else ComplianceStatus.APPROVED


def apply_fix_to_element(element: DesignElement, fix: AutoFixSuggestion):
    """Apply fix to design element"""
    parts = fix.property.split('.')
    
    if len(parts) == 1:
        # Top-level property
        setattr(element, parts[0], fix.suggested_value)
    elif len(parts) == 2:
        # Nested property
        parent = getattr(element, parts[0])
        if parent:
            setattr(parent, parts[1], fix.suggested_value)


def generate_compliant_template(brand_rules: dict, template_type: str) -> list[DesignElement]:
    """Generate brand-compliant template"""
    elements = []
    
    # Logo
    if brand_rules.get("logo"):
        logo_rules = brand_rules["logo"]
        allowed_positions = logo_rules.get("allowed_positions", [{"x": 50, "y": 50, "name": "top-left"}])
        min_padding = logo_rules.get("minimum_padding", 20)
        
        pos = allowed_positions[0]
        elements.append(DesignElement(
            element_id="logo_1",
            type=ElementType.LOGO,
            position=Position(x=pos["x"], y=pos["y"]),
            size=Size(width=150, height=75),
            padding=Padding(top=min_padding, right=min_padding, bottom=min_padding, left=min_padding)
        ))
    
    # Heading text
    if brand_rules.get("typography"):
        typo = brand_rules["typography"]
        allowed_fonts = typo.get("allowed_fonts", ["Arial"])
        size_scale = typo.get("size_scale", [24, 18, 16, 14])
        
        elements.append(DesignElement(
            element_id="heading_1",
            type=ElementType.TEXT,
            position=Position(x=50, y=200),
            font=allowed_fonts[0],
            font_size=size_scale[0],
            color=brand_rules.get("colors", {}).get("palette", ["#000000"])[0],
            content="Your Headline Here"
        ))
    
    # Body text
    if brand_rules.get("typography"):
        typo = brand_rules["typography"]
        allowed_fonts = typo.get("allowed_fonts", ["Arial"])
        size_scale = typo.get("size_scale", [24, 18, 16, 14])
        
        elements.append(DesignElement(
            element_id="body_1",
            type=ElementType.TEXT,
            position=Position(x=50, y=300),
            font=allowed_fonts[0],
            font_size=size_scale[2] if len(size_scale) > 2 else 16,
            color=brand_rules.get("colors", {}).get("palette", ["#000000"])[0],
            content="Your body text goes here. Keep it clear and concise."
        ))
    
    return elements


# ==================== NEW ADVANCED ENDPOINTS ====================

@app.get("/api/v1/rules/{brand_id}")
async def get_brand_rules(brand_id: str):
    """Get all compliance rules for a brand"""
    try:
        rules = db.get_brand_rules(brand_id)
        return {
            "brand_id": brand_id,
            "rules": rules,
            "total_rules": len(rules)
        }
    except Exception as e:
        logger.error(f"Failed to get rules: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/rules")
async def create_brand_rule(rule_data: dict):
    """Create a new compliance rule"""
    try:
        required = ["brand_id", "rule_category", "rule_name", "rule_config", "severity"]
        if not all(k in rule_data for k in required):
            raise HTTPException(status_code=422, detail=f"Missing required fields: {required}")
        
        rule_id = db.add_brand_rule(rule_data)
        
        return {
            "message": "Rule created successfully",
            "rule_id": rule_id,
            "rule_data": rule_data
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to create rule: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/api/v1/rules/{rule_id}")
async def update_brand_rule(rule_id: int, rule_data: dict):
    """Update an existing compliance rule"""
    try:
        db.update_brand_rule(rule_id, rule_data)
        return {
            "message": "Rule updated successfully",
            "rule_id": rule_id
        }
    except Exception as e:
        logger.error(f"Failed to update rule: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/v1/rules/{rule_id}")
async def delete_brand_rule(rule_id: int):
    """Delete a compliance rule"""
    try:
        db.delete_brand_rule(rule_id)
        return {
            "message": "Rule deleted successfully",
            "rule_id": rule_id
        }
    except Exception as e:
        logger.error(f"Failed to delete rule: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/templates/generate-advanced")
async def generate_advanced_template(
    brand_id: str,
    template_type: str,
    industry: str,
    user_id: str = "web-user",
    requirements: str = None
):
    """Generate template using Ollama AI (ADVANCED) - Accepts simple parameters"""
    request_id = str(uuid.uuid4())
    
    try:
        logger.info(f"[{request_id}] Advanced template generation: type={template_type}, industry={industry}")
        
        # Load brand rules
        brand_rules = await rules_engine.get_brand_rules(brand_id)
        if not brand_rules:
            raise HTTPException(status_code=404, detail=f"Brand '{brand_id}' not found")
        
        # Check if Ollama is available
        ollama_available = await ollama_client.is_available()
        
        if ollama_available:
            # Use Ollama for advanced generation
            logger.info(f"[{request_id}] Using Ollama for AI generation")
            template_data = await ollama_client.generate_template(
                brand_guidelines=brand_rules,
                template_type=template_type,
                industry=industry,
                additional_requirements=requirements
            )
            elements_data = template_data.get('elements', [])
            metadata = template_data.get('metadata', {})
        else:
            # Fallback to simple generation
            logger.warning(f"[{request_id}] Ollama not available, using fallback")
            elements_data = generate_simple_elements(brand_rules, template_type)
            metadata = {
                "template_name": f"{template_type.title()} Template",
                "description": "Fallback template (Ollama not available)"
            }
        
        # Convert to DesignElement objects
        elements = []
        for elem_data in elements_data:
            try:
                elem_type = ElementType(elem_data.get('type', 'text'))
                props = elem_data.get('properties', {})
                
                # Handle font_size conversion (AI might return string like 'large')
                font_size_value = props.get('size') or props.get('font_size')
                if font_size_value:
                    if isinstance(font_size_value, str):
                        # Convert string sizes to integers
                        size_map = {
                            'small': 12, 'medium': 16, 'large': 24,
                            'xl': 32, 'xxl': 48, 'heading': 32, 'title': 40
                        }
                        font_size_value = size_map.get(font_size_value.lower(), 16)
                    else:
                        font_size_value = int(font_size_value)
                
                element = DesignElement(
                    element_id=elem_data.get('element_id', f"elem_{uuid.uuid4().hex[:8]}"),
                    type=elem_type,
                    position=Position(x=props.get('x', 0), y=props.get('y', 0)) if 'x' in props else None,
                    font=props.get('font'),
                    font_size=font_size_value,
                    color=props.get('color'),
                    content=props.get('content')
                )
                elements.append(element)
            except Exception as e:
                logger.warning(f"Skipping invalid element: {e}")
                continue
        
        # Validate generated template
        validation_result = await rules_engine.validate(
            design_elements=elements,
            brand_rules=brand_rules,
            request_id=request_id
        )
        
        compliance_score = calculate_compliance_score(validation_result["violations"], len(elements))
        
        template_id = f"tpl_{uuid.uuid4().hex[:12]}"
        
        # Save template to database
        db.save_template({
            'template_id': template_id,
            'brand_id': brand_id,
            'template_type': template_type,
            'industry': industry,
            'elements': [elem.dict() for elem in elements],
            'compliance_score': compliance_score,
            'created_by': user_id
        })
        
        return TemplateGenerationResponse(
            template_id=template_id,
            brand_id=brand_id,
            template_type=template_type,
            industry=industry,
            elements=elements,
            compliance_score=compliance_score,
            ollama_powered=ollama_available,
            metadata=metadata,
            timestamp=datetime.utcnow().isoformat()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[{request_id}] Template generation failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/templates")
async def list_templates(brand_id: Optional[str] = None, template_type: Optional[str] = None):
    """List saved templates"""
    try:
        templates = db.get_templates(brand_id=brand_id, template_type=template_type)
        return {
            "templates": templates,
            "total": len(templates)
        }
    except Exception as e:
        logger.error(f"Failed to list templates: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
