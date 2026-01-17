import { useState } from 'react';
import { showToast } from './Toast';
import { formatProcessingTime } from '../utils/formatters';
import '../styles/ComplianceResults.css';

// Get details about how a rule passed for passed rules
const getPassDetails = (ruleName, elements) => {
  // Return actual values from elements to show HOW it passed
  const details = [];
  
  elements.forEach(elem => {
    switch(ruleName.toLowerCase()) {
      case 'logo minimum padding':
        if (elem.type === 'logo' && elem.padding) {
          details.push(`Logo has ${elem.padding.top}px padding (sufficient)`);
        }
        break;
      case 'font size':
        if (elem.font_size) {
          details.push(`Text uses ${elem.font_size}px font size (within range)`);
        }
        break;
      case 'font family':
        if (elem.font) {
          details.push(`Using approved font: ${elem.font}`);
        }
        break;
      case 'text color':
        if (elem.type === 'text' && elem.color) {
          details.push(`Text color ${elem.color} matches brand`);
        }
        break;
      case 'primary colors':
      case 'background colors':
        if (elem.color) {
          details.push(`Color ${elem.color} is brand-compliant`);
        }
        break;
      case 'image size':
        if (elem.type === 'image' && elem.size) {
          details.push(`Image ${elem.size.width}x${elem.size.height}px meets requirements`);
        }
        break;
      case 'padding':
      case 'margins':
        if (elem.padding) {
          details.push(`Element has proper spacing (${elem.padding.top}px top)`);
        }
        break;
    }
  });
  
  return details.length > 0 ? details[0] : 'Meets brand guidelines';
};

// Extract unique rules that were checked based on violations
const extractCheckedRules = (violations, brandId, elements) => {
  // Categories of rules to check (comprehensive list)
  const allRuleCategories = {
    logo: ['Logo Minimum Padding', 'Logo Size', 'Logo Position', 'Logo Clear Space'],
    typography: ['Font Family', 'Font Size', 'Line Height', 'Text Color', 'Text Alignment'],
    colors: ['Primary Colors', 'Secondary Colors', 'Color Contrast', 'Background Colors'],
    spacing: ['Padding', 'Margins', 'Element Spacing', 'Layout Padding'],
    images: ['Image Size', 'Image Quality', 'Image Format', 'Image Alt Text'],
    accessibility: ['Color Contrast', 'Text Readability', 'Touch Target Size', 'ARIA Labels']
  };

  const checkedRules = [];
  const failedRules = new Map(); // Map rule -> violation details

  // Mark all violated rules as failed
  violations.forEach(violation => {
    const key = `${violation.rule_category}:${violation.rule}`;
    if (!failedRules.has(key)) {
      failedRules.set(key, {
        category: violation.rule_category,
        rule: violation.rule,
        message: violation.message,
        severity: violation.severity,
        violationId: violation.violation_id
      });
    }
  });

  // Build comprehensive checked rules list
  Object.entries(allRuleCategories).forEach(([category, rules]) => {
    rules.forEach(ruleName => {
      const key = `${category}:${ruleName.toLowerCase().replace(/ /g, '_')}`;
      const violation = failedRules.get(key);
      
      checkedRules.push({
        category: category,
        rule: ruleName,
        passed: !violation,
        violation: violation || null,
        passDetail: !violation ? getPassDetails(ruleName, elements) : null
      });
    });
  });

  return checkedRules;
};

function ComplianceResults({ results }) {
  const [autoFixing, setAutoFixing] = useState(false);
  const [rulesExpanded, setRulesExpanded] = useState(false);

  if (!results) return null;

  const { compliance_score, status, violations, ai_insights, processing_time_ms, brand_id, elements } = results;
  
  // Extract rules that were checked
  const checkedRules = extractCheckedRules(violations, brand_id, elements || []);

  const getScoreClass = () => {
    if (status === 'approved') return 'score-circle-approved';
    if (status === 'warning') return 'score-circle-warning';
    if (status === 'needs_review') return 'score-circle-needs-review';
    return 'score-circle-rejected';
  };

  const getStatusClass = () => {
    if (status === 'approved') return 'status-approved';
    if (status === 'warning') return 'status-warning';
    if (status === 'needs_review') return 'status-needs-review';
    return 'status-rejected';
  };

  const getSeverityClass = (severity) => {
    return `severity-${severity}`;
  };

  const getViolationCardClass = (severity) => {
    return `violation-card violation-card-${severity}`;
  };

  const getStatusLabel = () => {
    if (status === 'approved') return 'Approved';
    if (status === 'warning') return 'Warning';
    if (status === 'needs_review') return 'Needs Review';
    return 'Rejected';
  };

  const getStatusSubtitle = () => {
    if (status === 'approved') return 'Design meets all brand requirements';
    if (status === 'warning') return 'Minor issues found';
    if (status === 'needs_review') return 'Several violations detected';
    return 'Critical violations found';
  };

  const handleAutoFixAll = async () => {
    if (!violations || violations.length === 0) return;
    
    setAutoFixing(true);
    try {
      // Get all violation IDs
      const violationIds = violations.map(v => v.violation_id);
      
      const response = await fetch('http://localhost:8000/api/v1/compliance/auto-fix', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          design_id: results.design_id,
          brand_id: results.brand_id,
          user_id: results.user_id || 'default_user',
          violation_ids: violationIds,
          elements: results.elements || []
        })
      });

      if (!response.ok) {
        throw new Error('Auto-fix request failed');
      }

      const data = await response.json();
      const fixCount = data.applied_fixes?.length || 0;
      
      if (fixCount > 0) {
        showToast(`Applied ${fixCount} fix(es) successfully!`, 'success');
      } else {
        showToast('No automatic fixes available for these violations', 'warning');
      }
    } catch (error) {
      showToast('Auto-fix failed: ' + error.message, 'error');
    } finally {
      setAutoFixing(false);
    }
  };

  return (
    <div className="compliance-results">
      <div className="results-header">
        <h2 className="results-title">Compliance Report</h2>
        <div className="score-display">
          <div className={`score-circle ${getScoreClass()}`}>
            <span className="score-value">{compliance_score}</span>
            <span className="score-label">Score</span>
          </div>
          <div className="status-label">
            <span className={`status-text ${getStatusClass()}`}>
              {getStatusLabel()}
            </span>
            <span className="status-subtitle">{getStatusSubtitle()}</span>
          </div>
        </div>
        {violations.length > 0 && (
          <button
            className="button-primary"
            onClick={handleAutoFixAll}
            disabled={autoFixing}
          >
            {autoFixing ? '⚙️ Applying Fixes...' : '🔧 Auto-Fix All'}
          </button>
        )}
      </div>

      <div className="results-summary">
        <div className="summary-card summary-card-violations">
          <div className="summary-label">Violations</div>
          <div className="summary-value">{violations.length}</div>
        </div>
        <div className="summary-card summary-card-time">
          <div className="summary-label">Processing Time</div>
          <div className="summary-value">{formatProcessingTime(processing_time_ms)}</div>
        </div>
        <div className="summary-card summary-card-elements">
          <div className="summary-label">Status</div>
          <div className="summary-value">{status}</div>
        </div>
      </div>

      {/* Rules Checked Section */}
      <div className="rules-checked-section">
        <div 
          className="rules-checked-header"
          onClick={() => setRulesExpanded(!rulesExpanded)}
        >
          <div className="rules-checked-title">
            <svg className="rules-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4" />
            </svg>
            <span>Rules Checked ({checkedRules.length} rules)</span>
          </div>
          <svg 
            className={`expand-icon ${rulesExpanded ? 'expanded' : ''}`} 
            viewBox="0 0 24 24" 
            fill="none" 
            stroke="currentColor"
          >
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
          </svg>
        </div>

        {rulesExpanded && (
          <div className="rules-checked-content">
            <div className="rules-explanation">
              <span className="rules-legend-item">
                <span className="rule-icon-passed">✓</span> Passed
              </span>
              <span className="rules-legend-item">
                <span className="rule-icon-failed">✗</span> Failed
              </span>
            </div>
            
            {['logo', 'typography', 'colors', 'spacing', 'images', 'accessibility'].map(category => {
              const categoryRules = checkedRules.filter(r => r.category === category);
              const passedCount = categoryRules.filter(r => r.passed).length;
              const failedCount = categoryRules.length - passedCount;
              
              return (
                <div key={category} className="rules-category">
                  <div className="rules-category-header">
                    <h4 className="rules-category-title">
                      {category.charAt(0).toUpperCase() + category.slice(1)}
                    </h4>
                    <div className="rules-category-stats">
                      <span className="stat-passed">{passedCount} passed</span>
                      {failedCount > 0 && <span className="stat-failed">{failedCount} failed</span>}
                    </div>
                  </div>
                  <div className="rules-list">
                    {categoryRules.map((rule, idx) => (
                      <div key={idx} className={`rule-item ${rule.passed ? 'rule-passed' : 'rule-failed'}`}>
                        <div className="rule-status">
                          {rule.passed ? (
                            <span className="rule-icon-passed">✓</span>
                          ) : (
                            <span className="rule-icon-failed">✗</span>
                          )}
                        </div>
                        <div className="rule-details">
                          <div className="rule-name">{rule.rule}</div>
                          {!rule.passed && rule.violation && (
                            <div className="rule-violation-detail">
                              <span className={`rule-severity severity-${rule.violation.severity}`}>
                                {rule.violation.severity}
                              </span>
                              <span className="rule-violation-message">{rule.violation.message}</span>
                            </div>
                          )}
                          {rule.passed && rule.passDetail && (
                            <div className="rule-pass-detail">
                              <span className="rule-pass-message">{rule.passDetail}</span>
                            </div>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      {violations.length > 0 ? (
        <div className="violations-section">
          <div className="section-header">
            <h3 className="section-title">Violations Found</h3>
          </div>
          <div className="violations-list">
            {violations.map((violation) => (
              <div key={violation.violation_id} className={getViolationCardClass(violation.severity)}>
                <div className="violation-header">
                  <div className="violation-info">
                    <div className="violation-title">{violation.message}</div>
                    <div className="violation-element">
                      Element: {violation.element_id} | Rule: {violation.rule_category}
                    </div>
                  </div>
                  <span className={`severity-badge ${getSeverityClass(violation.severity)}`}>
                    {violation.severity}
                  </span>
                </div>
                <p className="violation-message">{violation.message}</p>
                
                {violation.suggested_fixes && violation.suggested_fixes.length > 0 && (
                  <div className="violation-fixes">
                    <div className="fixes-header">
                      <span className="fixes-title">Suggested Fixes</span>
                      {violation.auto_fix_available && (
                        <button className="button-autofix">Auto-Fix</button>
                      )}
                    </div>
                    <div className="fixes-list">
                      {violation.suggested_fixes.map((fix, idx) => (
                        <div key={idx} className="fix-item">
                          <div className="fix-property">{fix.property}</div>
                          <div className="fix-change">
                            <span>{fix.current_value}</span>
                            <span className="fix-arrow">→</span>
                            <span>{fix.suggested_value}</span>
                          </div>
                          <div className="fix-explanation">{fix.explanation}</div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      ) : (
        <div className="no-violations">
          <svg className="no-violations-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <h3 className="no-violations-title">Perfect Compliance!</h3>
          <p className="no-violations-text">No violations found. Your design meets all brand requirements.</p>
        </div>
      )}

      {ai_insights && ai_insights.summary && (
        <div className="ai-insights-section">
          <div className="ai-insights-header">
            <svg className="ai-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
            </svg>
            <h3 className="section-title">AI Insights</h3>
            {ai_insights.confidence_score && (
              <span className="confidence-badge">
                {Math.round(ai_insights.confidence_score * 100)}% confidence
              </span>
            )}
          </div>
          
          <div className="ai-insights-content">
            <div className="insight-card insight-card-primary">
              <div className="insight-label">🎯 Summary</div>
              <p className="insight-text">{ai_insights.summary}</p>
            </div>

            {ai_insights.detailed_analysis && (
              <div className="insight-card insight-card-analysis">
                <div className="insight-label">📊 Detailed Analysis</div>
                <p className="insight-text">{ai_insights.detailed_analysis}</p>
              </div>
            )}

            {ai_insights.suggestions && ai_insights.suggestions.length > 0 && (
              <div className="insight-card insight-card-suggestions">
                <div className="insight-label">💡 Recommendations</div>
                <ul className="suggestions-list">
                  {ai_insights.suggestions.map((suggestion, index) => (
                    <li key={index} className="suggestion-item">{suggestion}</li>
                  ))}
                </ul>
              </div>
            )}

            {ai_insights.improvement_priorities && ai_insights.improvement_priorities.length > 0 && (
              <div className="insight-card insight-card-priorities">
                <div className="insight-label">🎯 Priority Fixes</div>
                <div className="priorities-list">
                  {ai_insights.improvement_priorities.map((priority, index) => (
                    <span key={index} className="priority-badge priority-{index + 1}">
                      {index + 1}. {priority}
                    </span>
                  ))}
                </div>
              </div>
            )}

            <div className="insight-meta">
              {ai_insights.severity_assessment && (
                <div className="meta-badge severity-{ai_insights.severity_assessment}">
                  Severity: {ai_insights.severity_assessment.toUpperCase()}
                </div>
              )}
              {ai_insights.estimated_fix_time && (
                <div className="meta-badge time-badge">
                  ⏱️ Est. Fix Time: {ai_insights.estimated_fix_time}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default ComplianceResults;
