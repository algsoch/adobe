# 🚀 Brand Compliance Backend - Complete Integration Guide

## For Frontend Developers (No Backend Knowledge Required)

---

## 📋 Table of Contents

1. [What This Backend Does](#what-this-backend-does)
2. [Quick Start](#quick-start)
3. [API Endpoints Reference](#api-endpoints-reference)
4. [Integration Examples](#integration-examples)
5. [Data Models](#data-models)
6. [Error Handling](#error-handling)
7. [WebSocket Integration](#websocket-integration)
8. [Common Use Cases](#common-use-cases)
9. [Testing](#testing)
10. [Troubleshooting](#troubleshooting)

---

## 🎯 What This Backend Does

This backend validates designs against brand guidelines and provides:

✅ **Brand Compliance Checking** - Validates logos, fonts, colors, spacing, content
✅ **AI-Powered Insights** - Tone analysis and content suggestions (Gemini AI)
✅ **Auto-Fix Suggestions** - Smart recommendations to fix violations
✅ **Batch Processing** - Check multiple designs simultaneously
✅ **Real-Time Validation** - WebSocket for live feedback
✅ **Analytics** - Track compliance trends and user activity
✅ **Template Generation** - Create brand-compliant designs

**Backend URL:** `http://localhost:8000` (development)

---

## 🚦 Quick Start

### Prerequisites
```bash
# Backend should already be running. Check with:
curl http://localhost:8000/health

# Expected response:
# {"status":"healthy","timestamp":"...","services":{...}}
```

### Your First API Call

```javascript
// Simple compliance check
const response = await fetch('http://localhost:8000/api/v1/compliance/check', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    design_id: 'my-design-123',
    brand_id: 'acme-corp',
    user_id: 'current-user-id',
    elements: [
      {
        element_id: 'text_1',
        type: 'text',
        font: 'Helvetica',
        font_size: 24,
        color: '#E74C3C',
        content: 'Welcome to our product'
      }
    ]
  })
});

const result = await response.json();
console.log('Compliance Score:', result.compliance_score);
console.log('Status:', result.status); // 'approved', 'warning', 'needs_review', 'rejected'
console.log('Violations:', result.violations);
```

---

## 📡 API Endpoints Reference

### 1. **Health Check**
```
GET /health
```
**Purpose:** Check if backend is running
**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2026-01-16T...",
  "services": {
    "rules_engine": true,
    "ai_orchestrator": true,
    "audit_logger": true
  }
}
```

---

### 2. **Compliance Check** (MAIN ENDPOINT)
```
POST /api/v1/compliance/check
```

**Purpose:** Validate a design against brand rules

**Request Body:**
```json
{
  "design_id": "unique-design-id",
  "brand_id": "acme-corp",
  "user_id": "designer-email-or-id",
  "elements": [
    {
      "element_id": "unique-element-id",
      "type": "logo | text | image | shape | background",
      
      // For logos:
      "position": {"x": 50, "y": 50},
      "size": {"width": 150, "height": 75},
      "padding": {"top": 20, "right": 20, "bottom": 20, "left": 20},
      
      // For text:
      "font": "Helvetica",
      "font_size": 24,
      "color": "#E74C3C",
      "content": "Your text content here",
      
      // Optional:
      "properties": {}  // Any custom properties
    }
  ]
}
```

**Response:**
```json
{
  "request_id": "abc-123-...",
  "design_id": "unique-design-id",
  "brand_id": "acme-corp",
  "compliance_score": 85,  // 0-100
  "status": "approved",  // or "warning", "needs_review", "rejected"
  "violations": [
    {
      "violation_id": "v1",
      "element_id": "text_1",
      "rule": "typography_allowed_fonts",
      "rule_category": "typography",
      "severity": "critical",  // or "high", "medium", "low"
      "message": "Font 'Comic Sans' is not approved...",
      "auto_fix_available": true,
      "suggested_fixes": [
        {
          "property": "font",
          "current_value": "Comic Sans",
          "suggested_value": "Helvetica",
          "explanation": "Change to approved brand font"
        }
      ]
    }
  ],
  "ai_insights": {
    "tone_analysis": "Professional and engaging...",
    "tone_score": 85.0,
    "content_improvements": ["Consider...", "..."],
    "brand_voice_match": 90.0
  },
  "processing_time_ms": 125.5,
  "timestamp": "2026-01-16T...",
  "audit_log_id": "audit_..."
}
```

---

### 3. **Auto-Fix Violations**
```
POST /api/v1/compliance/auto-fix
```

**Purpose:** Automatically apply suggested fixes

**Request:**
```json
{
  "design_id": "unique-design-id",
  "brand_id": "acme-corp",
  "user_id": "designer-id",
  "violation_ids": ["v1", "v2", "v3"],  // Which violations to fix
  "elements": [/* same as compliance check */]
}
```

**Response:**
```json
{
  "request_id": "...",
  "design_id": "...",
  "fixed_elements": [/* updated elements with fixes applied */],
  "applied_fixes": [
    {
      "violation_id": "v1",
      "element_id": "text_1",
      "property": "font",
      "old_value": "Comic Sans",
      "new_value": "Helvetica"
    }
  ],
  "remaining_violations": [/* violations that couldn't be auto-fixed */],
  "success": true,
  "timestamp": "..."
}
```

---

### 4. **Batch Processing**
```
POST /api/v1/compliance/batch
```

**Purpose:** Check multiple designs at once

**Request:** Array of compliance check requests
```json
[
  { "design_id": "d1", "brand_id": "acme-corp", "user_id": "u1", "elements": [...] },
  { "design_id": "d2", "brand_id": "acme-corp", "user_id": "u1", "elements": [...] },
  // ... up to 100 designs
]
```

**Response:**
```json
{
  "batch_id": "...",
  "total_requests": 10,
  "successful": 9,
  "failed": 1,
  "results": [/* array of compliance responses */],
  "errors": [/* any errors */],
  "processing_time_ms": 1250.5,
  "timestamp": "..."
}
```

---

### 5. **Generate Templates**
```
POST /api/v1/templates/generate
```

**Purpose:** Create brand-compliant templates

**Request:**
```json
{
  "brand_id": "acme-corp",
  "user_id": "designer-id",
  "template_type": "social-media" | "presentation" | "document",
  "industry": "technology" | "healthcare" | "finance",  // optional
  "requirements": {}  // optional custom requirements
}
```

**Response:**
```json
{
  "request_id": "...",
  "template_id": "template_abc123",
  "brand_id": "acme-corp",
  "elements": [/* pre-built compliant elements */],
  "compliance_score": 100,
  "timestamp": "..."
}
```

---

### 6. **Get Analytics**
```
GET /api/v1/analytics?brand_id=acme-corp&days=7
```

**Purpose:** Get compliance trends and statistics

**Response:**
```json
{
  "period_days": 7,
  "brand_id": "acme-corp",
  "summary": {
    "total_checks": 150,
    "average_compliance_score": 82.5,
    "total_violations": 45,
    "average_violations_per_check": 0.3
  },
  "status_distribution": {
    "approved": 120,
    "warning": 20,
    "needs_review": 8,
    "rejected": 2
  },
  "top_users": [
    {"user_id": "user1", "checks": 50},
    {"user_id": "user2", "checks": 35}
  ],
  "compliance_trend": "improving"
}
```

---

### 7. **Export Reports**
```
POST /api/v1/reports/export
```

**Purpose:** Generate compliance reports

**Request:**
```json
{
  "brand_id": "acme-corp",
  "start_date": "2026-01-01",  // optional
  "end_date": "2026-01-31",    // optional
  "format": "json"  // or "csv"
}
```

---

### 8. **List Brands**
```
GET /api/v1/brands
```

**Response:**
```json
{
  "brands": [
    {
      "brand_id": "acme-corp",
      "name": "Acme Corporation",
      "version": "2.1.0"
    }
  ]
}
```

---

### 9. **Get Brand Rules**
```
GET /api/v1/brands/{brand_id}/rules
```

**Purpose:** Get detailed brand guidelines

**Response:** Full brand configuration (fonts, colors, spacing, etc.)

---

## 💻 Integration Examples

### React Integration

```jsx
import { useState } from 'react';

function ComplianceChecker() {
  const [compliance, setCompliance] = useState(null);
  const [loading, setLoading] = useState(false);

  const checkCompliance = async (designElements) => {
    setLoading(true);
    
    try {
      const response = await fetch('http://localhost:8000/api/v1/compliance/check', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          design_id: `design_${Date.now()}`,
          brand_id: 'acme-corp',
          user_id: 'current-user',
          elements: designElements
        })
      });
      
      const data = await response.json();
      setCompliance(data);
      
      // Show results to user
      if (data.status === 'approved') {
        alert(`✅ Design approved! Score: ${data.compliance_score}/100`);
      } else if (data.status === 'rejected') {
        alert(`❌ Design rejected. ${data.violations.length} critical issues found.`);
      }
      
    } catch (error) {
      console.error('Compliance check failed:', error);
      alert('Failed to check compliance. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      {loading && <p>Checking compliance...</p>}
      {compliance && (
        <div className="compliance-result">
          <h3>Compliance Score: {compliance.compliance_score}/100</h3>
          <p>Status: {compliance.status}</p>
          
          {compliance.violations.length > 0 && (
            <div className="violations">
              <h4>Violations Found:</h4>
              {compliance.violations.map(v => (
                <div key={v.violation_id} className="violation">
                  <strong>{v.severity.toUpperCase()}</strong>: {v.message}
                  {v.auto_fix_available && (
                    <button onClick={() => applyAutoFix(v.violation_id)}>
                      Auto-Fix
                    </button>
                  )}
                </div>
              ))}
            </div>
          )}
          
          {compliance.ai_insights && (
            <div className="ai-insights">
              <h4>AI Insights:</h4>
              <p>{compliance.ai_insights.tone_analysis}</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
```

---

### Real-Time WebSocket Integration

```javascript
// Connect to WebSocket for real-time validation
const ws = new WebSocket('ws://localhost:8000/ws/compliance');

ws.onopen = () => {
  console.log('Connected to compliance service');
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  
  if (data.type === 'compliance_result') {
    // Update UI with compliance results
    updateComplianceUI(data.data);
  } else if (data.type === 'error') {
    console.error('Compliance error:', data.message);
  }
};

// Send design for validation
function checkDesignRealtime(designElements) {
  ws.send(JSON.stringify({
    design_id: `design_${Date.now()}`,
    brand_id: 'acme-corp',
    user_id: 'current-user',
    elements: designElements
  }));
}

// User types/edits -> send update
document.getElementById('design-editor').addEventListener('input', () => {
  const elements = getDesignElements();  // Your function
  checkDesignRealtime(elements);
});
```

---

## 📦 Data Models

### Element Types

```typescript
type ElementType = 'logo' | 'text' | 'image' | 'shape' | 'background';

type Severity = 'critical' | 'high' | 'medium' | 'low';

type ComplianceStatus = 'approved' | 'warning' | 'needs_review' | 'rejected';

interface DesignElement {
  element_id: string;
  type: ElementType;
  position?: { x: number; y: number };
  size?: { width: number; height: number };
  padding?: { top: number; right: number; bottom: number; left: number };
  font?: string;
  font_size?: number;
  color?: string;
  content?: string;
  properties?: Record<string, any>;
}
```

---

## ⚠️ Error Handling

### HTTP Status Codes

| Code | Meaning | Action |
|------|---------|--------|
| 200 | Success | Process response data |
| 400 | Bad Request | Check request format |
| 404 | Not Found | Brand ID invalid or resource missing |
| 422 | Validation Error | Missing required fields |
| 500 | Server Error | Retry request, contact backend team |

### Error Response Format

```json
{
  "error": "Error type",
  "message": "Human-readable error message",
  "request_id": "for debugging"
}
```

### Example Error Handling

```javascript
try {
  const response = await fetch(url, options);
  
  if (!response.ok) {
    if (response.status === 404) {
      alert('Brand not found. Please check brand ID.');
    } else if (response.status === 422) {
      alert('Invalid request format. Check your data.');
    } else {
      alert('Server error. Please try again later.');
    }
    return;
  }
  
  const data = await response.json();
  // Process data...
  
} catch (error) {
  console.error('Network error:', error);
  alert('Cannot connect to backend. Check if server is running.');
}
```

---

## 🎨 Common Use Cases

### Use Case 1: Validate On Save

```javascript
async function saveDesign(design) {
  // Check compliance before saving
  const compliance = await checkCompliance(design.elements);
  
  if (compliance.status === 'rejected') {
    const confirm = window.confirm(
      `Design has ${compliance.violations.length} critical violations. Save anyway?`
    );
    if (!confirm) return;
  }
  
  // Save design...
  await saveToDatabase(design, compliance.compliance_score);
}
```

### Use Case 2: Auto-Fix Workflow

```javascript
async function autoFixAllViolations(design) {
  // Get violations
  const check = await checkCompliance(design.elements);
  
  // Get fixable violation IDs
  const fixableIds = check.violations
    .filter(v => v.auto_fix_available)
    .map(v => v.violation_id);
  
  if (fixableIds.length === 0) {
    alert('No auto-fixable violations');
    return;
  }
  
  // Apply fixes
  const fixed = await applyAutoFix(design, fixableIds);
  
  // Update design with fixed elements
  design.elements = fixed.fixed_elements;
  
  alert(`Fixed ${fixed.applied_fixes.length} violations!`);
}
```

### Use Case 3: Generate Starting Template

```javascript
async function createNewDesign() {
  const template = await fetch('http://localhost:8000/api/v1/templates/generate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      brand_id: 'acme-corp',
      user_id: 'current-user',
      template_type: 'social-media',
      industry: 'technology'
    })
  }).then(r => r.json());
  
  // Load template into editor
  editor.loadElements(template.elements);
}
```

---

## 🧪 Testing

Run the comprehensive test suite:

```bash
cd backend
python3 test_all_features.py
```

This tests all 11 features with edge cases.

---

## 🐛 Troubleshooting

### Backend Not Responding

```bash
# Check if running
curl http://localhost:8000/health

# If not running, start it:
cd backend/app
python3 main.py
```

### CORS Errors

Backend is configured for:
- `http://localhost:5173` (Vite)
- `http://localhost:5241` (Adobe Express dev)
- Adobe Express production domains

If you need different origin, edit `backend/app/main.py`:
```python
allow_origins=[
    "http://your-frontend-url:port",
    # ...
]
```

### Slow Response Times

- First request may be slow (AI initialization)
- Subsequent requests should be <200ms
- Batch processing is faster for multiple designs

---

## 📞 Support

**Backend Status:** Check `http://localhost:8000/` for system info

**Interactive Docs:** Visit `http://localhost:8000/docs` for API playground

**Test Suite:** Run `python3 test_all_features.py` to verify all features

---

## ✅ Integration Checklist

- [ ] Backend is running (`/health` returns 200)
- [ ] Can call `/api/v1/compliance/check` successfully
- [ ] Handle all compliance statuses (approved, warning, needs_review, rejected)
- [ ] Display violations with severity indicators
- [ ] Implement auto-fix button for fixable violations
- [ ] Show AI insights when available
- [ ] Handle errors gracefully (network, validation, server errors)
- [ ] Test with real design data
- [ ] Optimize for performance (debounce real-time checks)
- [ ] Add loading states for async operations

---

**Ready to integrate!** 🚀

All endpoints are production-ready and handle edge cases properly.
