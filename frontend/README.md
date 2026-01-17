# Brand Compliance Platform - Frontend

🎨 **AI-Powered Design Validation for Adobe Express**

Enterprise-grade React frontend with strict CSS separation, fully responsive design, and complete backend integration.

## 🚀 Quick Start

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Frontend: http://localhost:5173
# Backend: http://localhost:8000
```

## ✨ Features

### 🔍 **Compliance Check**
- Real-time design validation
- JSON element input with syntax validation
- Violation detection with severity levels
- AI-powered insights and recommendations
- **Auto-fix button** - Apply all fixes with one click
- Example data loader for testing

### 📦 **Batch Processing**
- Upload JSON files with multiple designs
- Process 10-1000+ designs simultaneously
- Aggregated results and individual reports
- Progress tracking
- Export batch results

### 🎨 **Template Generator**
- AI-generated brand-compliant templates
- 4 template types: Social Media, Presentation, Document, Marketing
- Industry-specific customization
- Download as JSON or use directly
- 100% pre-validated templates

### 📊 **Analytics Dashboard**
- Compliance trends over time
- Status distribution charts
- Top users leaderboard
- Average compliance score tracking
- Filter by time period (7/30/90 days)

## 🎨 CSS Architecture - STRICT SEPARATION

### ⚠️ **CRITICAL RULES**

```jsx
// ✅ CORRECT - Semantic class names only
<div className="compliance-checker">
  <button className="button-primary">Check</button>
</div>

// ❌ FORBIDDEN - Inline styles
<div style={{display: 'flex', gap: '16px'}}>

// ❌ FORBIDDEN - Utility classes
<div className="flex gap-4 p-6 bg-white">
```

### 📁 CSS File Structure

```
src/styles/
├── tokens.css          # Design system variables
├── reset.css           # CSS reset
├── App.css             # Main app layout
├── ComplianceChecker.css
├── ComplianceResults.css
├── Responsive.css      # Mobile-first responsive
└── Features.css        # Batch, Template, Analytics
```

### 🎨 Design Tokens

All styling uses CSS variables from `tokens.css`:

```css
/* Colors */
--color-primary: #e74c3c;
--color-success: #27ae60;
--color-warning: #f39c12;

/* Spacing */
--spacing-xs: 4px;
--spacing-sm: 8px;
--spacing-md: 12px;
/* ... up to --spacing-3xl: 48px */

/* Typography */
--font-size-xs: 0.75rem;
/* ... up to --font-size-4xl: 2.5rem */

/* Breakpoints */
--breakpoint-mobile: 640px;
--breakpoint-tablet: 768px;
--breakpoint-desktop: 1024px;
--breakpoint-wide: 1280px;
```

## 📱 Responsive Design

### Mobile First Strategy

```css
/* Mobile (default) */
.app-grid {
  display: flex;
  flex-direction: column;
}

/* Tablet */
@media (min-width: 768px) {
  .results-summary {
    grid-template-columns: repeat(2, 1fr);
  }
}

/* Desktop */
@media (min-width: 1024px) {
  .app-grid {
    display: grid;
    grid-template-columns: 1fr 400px;
  }
}
```

### Breakpoints
- **Mobile**: 320px - 767px
- **Tablet**: 768px - 1023px
- **Desktop**: 1024px - 1279px
- **Wide**: 1280px+

## 🔌 Backend Integration

### API Endpoints Connected

```javascript
// Health Check
GET /health

// Compliance
POST /api/v1/compliance/check
POST /api/v1/compliance/auto-fix
POST /api/v1/compliance/batch

// Templates
POST /api/v1/templates/generate

// Analytics
GET /api/v1/analytics?brand_id=acme-corp&days=7
```

### API Service Layer

```javascript
// src/services/api.js
import api from '../services/api';

// Check compliance
const results = await api.checkCompliance(designData);

// Apply auto-fix
const fixes = await api.applyAutoFix(designId, violations);

// Generate template
const template = await api.generateTemplate(config);
```

### React Hooks

```javascript
// src/hooks/useAPI.js
import { useBackendHealth } from './hooks/useAPI';

function Component() {
  const { isOnline, checking } = useBackendHealth();
  // Auto-refreshes every 30 seconds
}
```

## 🧩 Component Structure

```
src/
├── components/
│   ├── ComplianceChecker.jsx    # Main validation form
│   ├── ComplianceResults.jsx    # Results display + auto-fix
│   ├── BatchProcessor.jsx       # Batch operations
│   ├── TemplateGenerator.jsx    # AI template creation
│   └── AnalyticsDashboard.jsx   # Stats and charts
├── services/
│   └── api.js                   # Backend API calls
├── hooks/
│   └── useAPI.js                # Custom React hooks
└── styles/
    └── [All CSS files]
```

## 🎯 Key Features Implementation

### Auto-Fix Button

```javascript
// ComplianceResults.jsx
const handleAutoFixAll = async () => {
  const response = await fetch('http://localhost:8000/api/v1/compliance/auto-fix', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      design_id: results.design_id,
      violations: violations
    })
  });
  const data = await response.json();
  alert(`Applied ${data.applied_fixes.length} fixes!`);
};
```

### Tab Navigation

```javascript
// App.jsx
const TABS = [
  { id: 'compliance', label: '🔍 Compliance Check' },
  { id: 'batch', label: '📦 Batch Processing' },
  { id: 'template', label: '🎨 Template Generator' },
  { id: 'analytics', label: '📊 Analytics' }
];
```

### Backend Status Indicator

```javascript
// Real-time health check
const { isOnline, checking } = useBackendHealth();

<div className={isOnline ? 'status-badge-online' : 'status-badge-offline'}>
  {isOnline ? 'Backend Online' : 'Backend Offline'}
</div>
```

## 🧪 Testing

### Manual Testing Checklist

- [ ] Backend health indicator turns green
- [ ] Load example data works
- [ ] Compliance check shows results
- [ ] Violations display with severity badges
- [ ] Auto-fix button calls backend
- [ ] Batch processor accepts JSON files
- [ ] Template generator creates templates
- [ ] Analytics dashboard loads data
- [ ] Tab navigation works
- [ ] Responsive on mobile (320px)
- [ ] Responsive on tablet (768px)
- [ ] Responsive on desktop (1024px+)

### Test Data

```json
{
  "design_id": "test-001",
  "brand_id": "acme-corp",
  "user_id": "designer@example.com",
  "elements": [
    {
      "element_id": "logo-1",
      "type": "logo",
      "properties": {
        "position": "top-left",
        "padding": 20,
        "size": 100
      }
    }
  ]
}
```

## 📦 Dependencies

```json
{
  "react": "^18.2.0",
  "react-dom": "^18.2.0",
  "vite": "^5.0.8",
  "@vitejs/plugin-react": "^4.2.1"
}
```

## 🚀 Production Build

```bash
# Build optimized production bundle
npm run build

# Preview production build
npm run preview
```

## 🎨 Customization

### Change Brand Colors

Edit `src/styles/tokens.css`:

```css
:root {
  --color-primary: #YOUR_COLOR;
  --color-secondary: #YOUR_COLOR;
}
```

### Add New Component

1. Create `src/components/NewComponent.jsx`
2. Create `src/styles/NewComponent.css`
3. Use **ONLY** semantic class names
4. Import CSS in component
5. Add to App.jsx

## 📝 Code Style Guide

### Semantic Class Naming

```jsx
// Component level
<div className="analytics-dashboard">

// Section level
<div className="stats-grid">

// Element level
<div className="stat-card">

// State modifier
<button className={`tab-button ${active ? 'tab-button-active' : ''}`}>
```

### CSS Structure

```css
/* Component */
.analytics-dashboard {
  background-color: var(--color-background);
  border-radius: var(--radius-lg);
}

/* Section */
.stats-grid {
  display: grid;
  gap: var(--spacing-lg);
}

/* Element */
.stat-card {
  padding: var(--spacing-lg);
}

/* State */
.stat-card-active {
  border: 2px solid var(--color-primary);
}
```

## 🐛 Troubleshooting

### Backend Offline

1. Check backend is running: `http://localhost:8000/health`
2. Verify CORS settings in backend
3. Check browser console for errors

### Styling Issues

1. Verify all CSS files are imported
2. Check CSS variable definitions in `tokens.css`
3. Ensure NO inline styles in JSX
4. Clear browser cache

### Build Errors

```bash
# Clear cache and rebuild
rm -rf node_modules dist
npm install
npm run dev
```

## 📄 License

Enterprise project - All rights reserved.

## 🤝 Contributing

Follow the CSS separation rules strictly:
- NO inline styles
- NO utility classes in JSX
- ALL styling in CSS files
- Use CSS variables from tokens.css

---

**Built with React + Vite | Styled with Pure CSS | Powered by AI**
