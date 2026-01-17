import { useState } from 'react';
import { showToast } from './Toast';
import '../styles/TemplateGenerator.css';

const TemplateGenerator = () => {
  const [formData, setFormData] = useState({
    templateType: 'social_media',
    industry: 'technology',
    brandName: '',
    primaryColor: '#1a73e8',
    secondaryColor: '#34a853',
    useCase: '',
    targetAudience: ''
  });
  
  const [generatedTemplate, setGeneratedTemplate] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const templateTypes = [
    { value: 'social_media', label: '📱 Social Media', desc: 'Instagram, Facebook, Twitter posts' },
    { value: 'presentation', label: '📊 Presentation', desc: 'Slide decks and presentations' },
    { value: 'document', label: '📄 Document', desc: 'Reports and documents' },
    { value: 'marketing', label: '🎯 Marketing', desc: 'Flyers, banners, ads' },
    { value: 'website', label: '🌐 Website', desc: 'Web pages and landing pages' },
    { value: 'email', label: '✉️ Email', desc: 'Email templates and newsletters' }
  ];

  const industries = [
    { value: 'technology', label: '💻 Technology', desc: 'Software, IT, SaaS' },
    { value: 'healthcare', label: '🏥 Healthcare', desc: 'Medical, wellness, pharma' },
    { value: 'finance', label: '💰 Finance', desc: 'Banking, fintech, insurance' },
    { value: 'retail', label: '🛍️ Retail', desc: 'E-commerce, stores' },
    { value: 'education', label: '📚 Education', desc: 'Schools, e-learning' },
    { value: 'food', label: '🍔 Food & Beverage', desc: 'Restaurants, food tech' }
  ];

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const params = new URLSearchParams({
        brand_id: 'acme-corp',
        template_type: formData.templateType,
        industry: formData.industry,
        user_id: 'web-user'
      });
      
      if (formData.brandName || formData.useCase || formData.targetAudience) {
        params.append('requirements', 
          `Brand: ${formData.brandName || 'Generic'}, Colors: ${formData.primaryColor}, ${formData.secondaryColor}, Use: ${formData.useCase || 'N/A'}, Audience: ${formData.targetAudience || 'General'}`
        );
      }

      const response = await fetch(`http://localhost:8000/api/v1/templates/generate-advanced?${params.toString()}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
      });

      if (!response.ok) {
        const errorData = await response.text();
        throw new Error(`Failed: ${response.statusText}`);
      }

      const data = await response.json();
      setGeneratedTemplate(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleUseTemplate = () => {
    if (!generatedTemplate) return;
    
    // Download as JSON
    const blob = new Blob([JSON.stringify(generatedTemplate, null, 2)], { 
      type: 'application/json' 
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `template-${generatedTemplate.template_id}.json`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);

    showToast('Template downloaded! You can now use it in your design tool.', 'success');
  };

  return (
    <div className="template-generator-container">
      <div className="template-hero">
        <h1>🤖 AI Template Generator</h1>
        <p>Create professional, brand-compliant design templates in seconds</p>
        {generatedTemplate?.ollama_powered && (
          <div className="ai-badge">⚡ Powered by Ollama AI</div>
        )}
      </div>

      <div className="template-content">
        <div className="template-form-section">
          <form onSubmit={handleSubmit} className="template-form">
            <div className="form-section">
              <h3>📋 Template Type</h3>
              <div className="card-grid">
                {templateTypes.map(type => (
                  <div
                    key={type.value}
                    className={`selection-card ${formData.templateType === type.value ? 'selected' : ''}`}
                    onClick={() => setFormData({...formData, templateType: type.value})}
                  >
                    <div className="card-label">{type.label}</div>
                    <div className="card-desc">{type.desc}</div>
                  </div>
                ))}
              </div>
            </div>

            <div className="form-section">
              <h3>🏢 Industry</h3>
              <div className="card-grid">
                {industries.map(ind => (
                  <div
                    key={ind.value}
                    className={`selection-card ${formData.industry === ind.value ? 'selected' : ''}`}
                    onClick={() => setFormData({...formData, industry: ind.value})}
                  >
                    <div className="card-label">{ind.label}</div>
                    <div className="card-desc">{ind.desc}</div>
                  </div>
                ))}
              </div>
            </div>

            <div className="form-section">
              <h3>🎨 Brand Details</h3>
              <div className="form-row">
                <div className="form-group">
                  <label>Brand Name</label>
                  <input
                    type="text"
                    value={formData.brandName}
                    onChange={(e) => setFormData({...formData, brandName: e.target.value})}
                    placeholder="e.g., Acme Corp"
                  />
                </div>
                
                <div className="form-group">
                  <label>Primary Color</label>
                  <div className="color-input-wrapper">
                    <input
                      type="color"
                      value={formData.primaryColor}
                      onChange={(e) => setFormData({...formData, primaryColor: e.target.value})}
                    />
                    <input
                      type="text"
                      value={formData.primaryColor}
                      onChange={(e) => setFormData({...formData, primaryColor: e.target.value})}
                      className="color-hex"
                    />
                  </div>
                </div>

                <div className="form-group">
                  <label>Secondary Color</label>
                  <div className="color-input-wrapper">
                    <input
                      type="color"
                      value={formData.secondaryColor}
                      onChange={(e) => setFormData({...formData, secondaryColor: e.target.value})}
                    />
                    <input
                      type="text"
                      value={formData.secondaryColor}
                      onChange={(e) => setFormData({...formData, secondaryColor: e.target.value})}
                      className="color-hex"
                    />
                  </div>
                </div>
              </div>
            </div>

            <div className="form-section">
              <h3>📝 Additional Details (Optional)</h3>
              <div className="form-row">
                <div className="form-group">
                  <label>Use Case</label>
                  <input
                    type="text"
                    value={formData.useCase}
                    onChange={(e) => setFormData({...formData, useCase: e.target.value})}
                    placeholder="e.g., Product launch campaign"
                  />
                </div>
                
                <div className="form-group">
                  <label>Target Audience</label>
                  <input
                    type="text"
                    value={formData.targetAudience}
                    onChange={(e) => setFormData({...formData, targetAudience: e.target.value})}
                    placeholder="e.g., Young professionals 25-35"
                  />
                </div>
              </div>
            </div>

            <button type="submit" className="generate-btn" disabled={loading}>
              {loading ? '⏳ Generating...' : '✨ Generate Template'}
            </button>

            {error && <div className="error-message">❌ {error}</div>}
          </form>
        </div>

        {generatedTemplate && (
          <div className="template-preview-section">
            <div className="preview-card">
              <div className="preview-header">
                <h3>✨ Generated Template</h3>
                {generatedTemplate.ollama_powered && (
                  <span className="ai-badge small">🤖 AI Generated</span>
                )}
              </div>

              <div className="template-meta">
                <div className="meta-item">
                  <span className="meta-label">Template ID:</span>
                  <span className="meta-value">{generatedTemplate.template_id}</span>
                </div>
                <div className="meta-item">
                  <span className="meta-label">Type:</span>
                  <span className="meta-value">{generatedTemplate.template_type}</span>
                </div>
                <div className="meta-item">
                  <span className="meta-label">Industry:</span>
                  <span className="meta-value">{generatedTemplate.industry}</span>
                </div>
                <div className="meta-item">
                  <span className="meta-label">Elements:</span>
                  <span className="meta-value">{generatedTemplate.elements?.length || 0}</span>
                </div>
                <div className="meta-item">
                  <span className="meta-label">Compliance:</span>
                  <span className="meta-value">
                    {generatedTemplate.compliance_score}/100
                    {generatedTemplate.compliance_score >= 90 && ' ✅'}
                  </span>
                </div>
              </div>

              {generatedTemplate.metadata && (
                <div className="template-description">
                  <h4>{generatedTemplate.metadata.template_name}</h4>
                  <p>{generatedTemplate.metadata.description}</p>
                </div>
              )}

              <div className="template-elements">
                <h4>📐 Design Elements</h4>
                <div className="elements-list">
                  {generatedTemplate.elements?.map((element, index) => (
                    <div key={index} className="element-card">
                      <div className="element-type">{element.type}</div>
                      <div className="element-details">
                        {element.content && <div className="element-content">{element.content}</div>}
                        {element.style && (
                          <div className="element-style">
                            {Object.entries(element.style).map(([key, value]) => (
                              <span key={key} className="style-tag">
                                {key}: {JSON.stringify(value)}
                              </span>
                            ))}
                          </div>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              <div className="template-actions">
                <button onClick={handleUseTemplate} className="use-template-btn">
                  💾 Download Template
                </button>
                <button 
                  onClick={() => {
                    navigator.clipboard.writeText(JSON.stringify(generatedTemplate, null, 2));
                    showToast('Copied to clipboard!', 'success');
                  }}
                  className="copy-btn"
                >
                  📋 Copy JSON
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default TemplateGenerator;
