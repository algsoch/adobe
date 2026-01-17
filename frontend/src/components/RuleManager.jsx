import { useState, useEffect } from 'react';
import { showToast } from './Toast';
import '../styles/RuleManager.css';

const RuleManager = () => {
  const [rules, setRules] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [selectedCategory, setSelectedCategory] = useState(null);
  const [loading, setLoading] = useState(false);
  const [loadingRules, setLoadingRules] = useState(true);
  const [error, setError] = useState('');

  const categories = [
    { 
      id: 'logo', 
      label: '🎨 Logo', 
      icon: '🎨',
      fields: [
        { name: 'min_width', label: 'Minimum Width (px)', type: 'number', default: 100 },
        { name: 'min_height', label: 'Minimum Height (px)', type: 'number', default: 100 },
        { name: 'max_width', label: 'Maximum Width (px)', type: 'number', default: 500 },
        { name: 'max_height', label: 'Maximum Height (px)', type: 'number', default: 500 },
        { name: 'required_formats', label: 'Required Formats (comma-separated)', type: 'text', default: 'png,svg,jpg' },
        { name: 'maintain_aspect_ratio', label: 'Maintain Aspect Ratio', type: 'checkbox', default: true }
      ]
    },
    { 
      id: 'typography', 
      label: '✍️ Typography',
      icon: '✍️',
      fields: [
        { name: 'min_font_size', label: 'Minimum Font Size (px)', type: 'number', default: 12 },
        { name: 'max_font_size', label: 'Maximum Font Size (px)', type: 'number', default: 72 },
        { name: 'allowed_fonts', label: 'Allowed Fonts (comma-separated)', type: 'text', default: 'Arial,Helvetica,Roboto' },
        { name: 'line_height_min', label: 'Minimum Line Height', type: 'number', step: '0.1', default: 1.2 },
        { name: 'letter_spacing', label: 'Letter Spacing (px)', type: 'number', default: 0 }
      ]
    },
    { 
      id: 'colors', 
      label: '🎨 Colors',
      icon: '🎨',
      fields: [
        { name: 'primary_colors', label: 'Primary Colors (comma-separated hex)', type: 'text', default: '#1a73e8,#34a853' },
        { name: 'accent_colors', label: 'Accent Colors (comma-separated hex)', type: 'text', default: '#fbbc04,#ea4335' },
        { name: 'min_contrast_ratio', label: 'Minimum Contrast Ratio', type: 'number', step: '0.1', default: 4.5 },
        { name: 'allow_gradients', label: 'Allow Gradients', type: 'checkbox', default: true },
        { name: 'max_colors_per_design', label: 'Max Colors Per Design', type: 'number', default: 5 }
      ]
    },
    { 
      id: 'spacing', 
      label: '📏 Spacing & Layout',
      icon: '📏',
      fields: [
        { name: 'min_margin', label: 'Minimum Margin (px)', type: 'number', default: 16 },
        { name: 'min_padding', label: 'Minimum Padding (px)', type: 'number', default: 8 },
        { name: 'grid_columns', label: 'Grid Columns', type: 'number', default: 12 },
        { name: 'gutter_size', label: 'Gutter Size (px)', type: 'number', default: 20 },
        { name: 'max_content_width', label: 'Max Content Width (px)', type: 'number', default: 1200 }
      ]
    },
    { 
      id: 'images', 
      label: '🖼️ Images & Media',
      icon: '🖼️',
      fields: [
        { name: 'max_file_size_mb', label: 'Max File Size (MB)', type: 'number', default: 5 },
        { name: 'allowed_formats', label: 'Allowed Formats (comma-separated)', type: 'text', default: 'jpg,png,webp,svg' },
        { name: 'min_resolution_width', label: 'Min Resolution Width (px)', type: 'number', default: 800 },
        { name: 'min_resolution_height', label: 'Min Resolution Height (px)', type: 'number', default: 600 },
        { name: 'require_alt_text', label: 'Require Alt Text', type: 'checkbox', default: true }
      ]
    },
    { 
      id: 'accessibility', 
      label: '♿ Accessibility',
      icon: '♿',
      fields: [
        { name: 'wcag_level', label: 'WCAG Level', type: 'select', options: ['A', 'AA', 'AAA'], default: 'AA' },
        { name: 'min_touch_target_size', label: 'Min Touch Target Size (px)', type: 'number', default: 44 },
        { name: 'require_focus_indicators', label: 'Require Focus Indicators', type: 'checkbox', default: true },
        { name: 'require_aria_labels', label: 'Require ARIA Labels', type: 'checkbox', default: true },
        { name: 'max_animation_duration', label: 'Max Animation Duration (s)', type: 'number', default: 5 }
      ]
    }
  ];

  const [formData, setFormData] = useState({
    ruleName: '',
    severity: 'medium',
    config: {}
  });

  useEffect(() => {
    fetchRules();
  }, []);

  const fetchRules = async () => {
    try {
      setLoadingRules(true);
      const response = await fetch('http://localhost:8000/api/v1/rules/acme-corp');
      if (response.ok) {
        const data = await response.json();
        setRules(data.rules || []);
      }
    } catch (err) {
      console.error('Failed to fetch rules:', err);
      setError('Failed to load rules. Please try again.');
    } finally {
      setLoadingRules(false);
    }
  };

  const handleCategorySelect = (category) => {
    setSelectedCategory(category);
    setShowForm(true);
    
    // Initialize config with default values
    const defaultConfig = {};
    category.fields.forEach(field => {
      defaultConfig[field.name] = field.default;
    });
    
    setFormData({
      ruleName: '',
      severity: 'medium',
      config: defaultConfig
    });
  };

  const handleFieldChange = (fieldName, value) => {
    setFormData(prev => ({
      ...prev,
      config: {
        ...prev.config,
        [fieldName]: value
      }
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const response = await fetch('http://localhost:8000/api/v1/rules', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          brand_id: 'acme-corp',
          rule_category: selectedCategory.id,
          rule_name: formData.ruleName,
          rule_config: formData.config,
          severity: formData.severity,
          enabled: true
        })
      });

      if (response.ok) {
        await fetchRules();
        setShowForm(false);
        setSelectedCategory(null);
        setFormData({ ruleName: '', severity: 'medium', config: {} });
        showToast('Rule created successfully!', 'success');
      } else {
        throw new Error('Failed to create rule');
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (ruleId) => {
    if (!confirm('Delete this rule?')) return;

    try {
      const response = await fetch(`http://localhost:8000/api/v1/rules/${ruleId}`, {
        method: 'DELETE'
      });

      if (response.ok) {
        await fetchRules();
        showToast('Rule deleted successfully!', 'success');
      }
    } catch (err) {
      console.error('Failed to delete:', err);
    }
  };

  const toggleRule = async (rule) => {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/rules/${rule.id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ...rule,
          enabled: !rule.enabled
        })
      });

      if (response.ok) {
        await fetchRules();
      }
    } catch (err) {
      console.error('Failed to toggle:', err);
    }
  };

  return (
    <div className="rule-manager-container">
      <div className="rule-hero">
        <h1>🛡️ Compliance Rule Manager</h1>
        <p>Create and manage custom compliance rules for your brand</p>
        <div className="hero-stats">
          <div className="stat-card">
            <div className="stat-number">{rules.length}</div>
            <div className="stat-label">Total Rules</div>
          </div>
          <div className="stat-card">
            <div className="stat-number">{rules.filter(r => r.enabled).length}</div>
            <div className="stat-label">Active Rules</div>
          </div>
          <div className="stat-card">
            <div className="stat-number">{categories.length}</div>
            <div className="stat-label">Categories</div>
          </div>
        </div>
      </div>

      {!showForm && !selectedCategory && (
        <div className="category-selection">
          <h2>Select Rule Category</h2>
          <div className="category-grid">
            {categories.map(category => (
              <div
                key={category.id}
                className="category-card"
                onClick={() => handleCategorySelect(category)}
              >
                <div className="category-icon">{category.icon}</div>
                <div className="category-label">{category.label}</div>
                <div className="category-count">
                  {rules.filter(r => r.rule_category === category.id).length} rules
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {showForm && selectedCategory && (
        <div className="rule-form-container">
          <div className="form-header">
            <h2>{selectedCategory.icon} Create {selectedCategory.label} Rule</h2>
            <button onClick={() => { setShowForm(false); setSelectedCategory(null); }} className="close-btn">
              ✕
            </button>
          </div>

          <form onSubmit={handleSubmit} className="advanced-rule-form">
            <div className="form-section">
              <h3>📝 Rule Details</h3>
              <div className="form-group">
                <label>Rule Name *</label>
                <input
                  type="text"
                  value={formData.ruleName}
                  onChange={(e) => setFormData({...formData, ruleName: e.target.value})}
                  placeholder={`e.g., Minimum ${selectedCategory.label.replace(/[^\w\s]/gi, '')} size`}
                  required
                />
              </div>

              <div className="form-group">
                <label>Severity Level *</label>
                <div className="severity-options">
                  {['low', 'medium', 'high', 'critical'].map(level => (
                    <div
                      key={level}
                      className={`severity-option ${formData.severity === level ? 'selected' : ''}`}
                      onClick={() => setFormData({...formData, severity: level})}
                    >
                      <span className={`severity-badge ${level}`}>
                        {level === 'low' && '🟢'}
                        {level === 'medium' && '🟡'}
                        {level === 'high' && '🟠'}
                        {level === 'critical' && '🔴'}
                      </span>
                      {level.charAt(0).toUpperCase() + level.slice(1)}
                    </div>
                  ))}
                </div>
              </div>
            </div>

            <div className="form-section">
              <h3>⚙️ Rule Configuration</h3>
              <p className="section-desc">Configure the specific parameters for this {selectedCategory.label} rule</p>
              
              <div className="config-fields">
                {selectedCategory.fields.map(field => (
                  <div key={field.name} className="form-group">
                    <label>{field.label}</label>
                    {field.type === 'checkbox' ? (
                      <div className="checkbox-wrapper">
                        <input
                          type="checkbox"
                          checked={formData.config[field.name] || false}
                          onChange={(e) => handleFieldChange(field.name, e.target.checked)}
                        />
                        <span>Yes</span>
                      </div>
                    ) : field.type === 'select' ? (
                      <select
                        value={formData.config[field.name] || field.default}
                        onChange={(e) => handleFieldChange(field.name, e.target.value)}
                      >
                        {field.options.map(opt => (
                          <option key={opt} value={opt}>{opt}</option>
                        ))}
                      </select>
                    ) : (
                      <input
                        type={field.type}
                        step={field.step}
                        value={formData.config[field.name] || ''}
                        onChange={(e) => handleFieldChange(field.name, field.type === 'number' ? parseFloat(e.target.value) : e.target.value)}
                        placeholder={`Enter ${field.label.toLowerCase()}`}
                      />
                    )}
                  </div>
                ))}
              </div>
            </div>

            {error && <div className="error-message">❌ {error}</div>}

            <div className="form-actions">
              <button type="button" onClick={() => { setShowForm(false); setSelectedCategory(null); }} className="cancel-btn">
                Cancel
              </button>
              <button type="submit" className="submit-btn" disabled={loading}>
                {loading ? '⏳ Creating...' : '✅ Create Rule'}
              </button>
            </div>
          </form>
        </div>
      )}

      <div className="rules-list-section">
        <h2>📋 Existing Rules</h2>
        
        {loadingRules ? (
          <div className="loading-state">
            <div className="spinner"></div>
            <p>Loading rules...</p>
          </div>
        ) : rules.length === 0 ? (
          <div className="empty-state">
            <div className="empty-icon">📭</div>
            <h3>No Rules Yet</h3>
            <p>Get started by creating your first compliance rule above!</p>
          </div>
        ) : (
          <div className="rules-list">
            {rules.map(rule => (
              <div key={rule.id} className={`rule-card ${!rule.enabled ? 'disabled' : ''}`}>
                <div className="rule-header">
                  <div className="rule-title">
                    <span className="rule-category-icon">
                      {categories.find(c => c.id === rule.rule_category)?.icon || '📌'}
                    </span>
                    <span className="rule-name">{rule.rule_name}</span>
                    <span className={`severity-badge ${rule.severity}`}>
                      {rule.severity}
                    </span>
                  </div>
                  <div className="rule-actions">
                    <button onClick={() => toggleRule(rule)} className="toggle-btn">
                      {rule.enabled ? '✓' : '✕'}
                    </button>
                    <button onClick={() => handleDelete(rule.id)} className="delete-btn">
                      🗑️
                    </button>
                  </div>
                </div>
                <div className="rule-config">
                  {Object.entries(rule.rule_config || {}).map(([key, value]) => (
                    <span key={key} className="config-tag">
                      {key}: {JSON.stringify(value)}
                    </span>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default RuleManager;
