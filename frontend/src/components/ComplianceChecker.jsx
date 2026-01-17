import { useState } from 'react';
import api from '../services/api';
import '../styles/ComplianceChecker.css';

function ComplianceChecker({ onResultsReceived }) {
  const [brandId, setBrandId] = useState('acme-corp');
  const [userId, setUserId] = useState('');
  const [elements, setElements] = useState([]);
  const [showElementForm, setShowElementForm] = useState(false);
  const [currentElement, setCurrentElement] = useState({
    type: 'text',
    font: 'Helvetica',
    font_size: 16,
    color: '#000000',
    content: ''
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const elementTypes = [
    { value: 'text', label: '📝 Text', icon: '📝' },
    { value: 'logo', label: '🎨 Logo', icon: '🎨' },
    { value: 'image', label: '🖼️ Image', icon: '🖼️' },
    { value: 'button', label: '🔘 Button', icon: '🔘' },
    { value: 'shape', label: '🔷 Shape', icon: '🔷' }
  ];

  const commonFonts = [
    'Helvetica', 'Arial', 'Roboto', 'Open Sans', 'Lato', 
    'Montserrat', 'Georgia', 'Times New Roman', 'Courier New'
  ];

  const handleAddElement = () => {
    const newElement = {
      element_id: `element_${Date.now()}`,
      type: currentElement.type,
      ...(currentElement.type === 'text' && {
        font: currentElement.font,
        font_size: parseInt(currentElement.font_size),
        color: currentElement.color,
        content: currentElement.content
      }),
      ...(currentElement.type === 'logo' && {
        position: { x: parseInt(currentElement.x || 0), y: parseInt(currentElement.y || 0) },
        size: { 
          width: parseInt(currentElement.width || 100), 
          height: parseInt(currentElement.height || 100) 
        }
      }),
      ...(currentElement.type === 'image' && {
        position: { x: parseInt(currentElement.x || 0), y: parseInt(currentElement.y || 0) },
        size: { 
          width: parseInt(currentElement.width || 200), 
          height: parseInt(currentElement.height || 150) 
        },
        alt_text: currentElement.alt_text || ''
      }),
      ...(currentElement.type === 'button' && {
        text: currentElement.text || 'Click me',
        background_color: currentElement.background_color || '#1a73e8',
        text_color: currentElement.text_color || '#ffffff',
        width: parseInt(currentElement.width || 120),
        height: parseInt(currentElement.height || 44)
      }),
      ...(currentElement.type === 'shape' && {
        shape_type: currentElement.shape_type || 'rectangle',
        fill_color: currentElement.fill_color || '#cccccc',
        width: parseInt(currentElement.width || 100),
        height: parseInt(currentElement.height || 100)
      })
    };

    setElements([...elements, newElement]);
    setShowElementForm(false);
    setCurrentElement({
      type: 'text',
      font: 'Helvetica',
      font_size: 16,
      color: '#000000',
      content: ''
    });
  };

  const handleRemoveElement = (index) => {
    setElements(elements.filter((_, i) => i !== index));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (elements.length === 0) {
      setError('Please add at least one design element');
      return;
    }

    setError(null);
    setLoading(true);

    try {
      const result = await api.checkCompliance({
        design_id: `design_${Date.now()}`,
        brand_id: brandId,
        user_id: userId || 'web-user',
        elements
      });

      onResultsReceived(result);
    } catch (err) {
      setError(err.message || 'Failed to check compliance');
    } finally {
      setLoading(false);
    }
  };

  const loadExample = () => {
    setUserId('demo-user');
    setElements([
      {
        element_id: 'text_1',
        type: 'text',
        font: 'Helvetica',
        font_size: 24,
        color: '#E74C3C',
        content: 'Welcome to our professional services'
      },
      {
        element_id: 'logo_1',
        type: 'logo',
        position: { x: 50, y: 50 },
        size: { width: 150, height: 75 }
      },
      {
        element_id: 'button_1',
        type: 'button',
        text: 'Get Started',
        background_color: '#1a73e8',
        text_color: '#ffffff',
        width: 120,
        height: 44
      }
    ]);
  };

  const renderElementFields = () => {
    switch (currentElement.type) {
      case 'text':
        return (
          <>
            <div className="form-group">
              <label>Content *</label>
              <input
                type="text"
                value={currentElement.content || ''}
                onChange={(e) => setCurrentElement({...currentElement, content: e.target.value})}
                placeholder="Enter text content"
                required
              />
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Font</label>
                <select
                  value={currentElement.font || 'Helvetica'}
                  onChange={(e) => setCurrentElement({...currentElement, font: e.target.value})}
                >
                  {commonFonts.map(font => (
                    <option key={font} value={font}>{font}</option>
                  ))}
                </select>
              </div>
              <div className="form-group">
                <label>Font Size (px)</label>
                <input
                  type="number"
                  value={currentElement.font_size || 16}
                  onChange={(e) => setCurrentElement({...currentElement, font_size: e.target.value})}
                  min="8"
                  max="100"
                />
              </div>
              <div className="form-group">
                <label>Color</label>
                <input
                  type="color"
                  value={currentElement.color || '#000000'}
                  onChange={(e) => setCurrentElement({...currentElement, color: e.target.value})}
                />
              </div>
            </div>
          </>
        );
      
      case 'logo':
        return (
          <div className="form-row">
            <div className="form-group">
              <label>Width (px)</label>
              <input
                type="number"
                value={currentElement.width || 100}
                onChange={(e) => setCurrentElement({...currentElement, width: e.target.value})}
                min="10"
              />
            </div>
            <div className="form-group">
              <label>Height (px)</label>
              <input
                type="number"
                value={currentElement.height || 100}
                onChange={(e) => setCurrentElement({...currentElement, height: e.target.value})}
                min="10"
              />
            </div>
            <div className="form-group">
              <label>X Position</label>
              <input
                type="number"
                value={currentElement.x || 0}
                onChange={(e) => setCurrentElement({...currentElement, x: e.target.value})}
              />
            </div>
            <div className="form-group">
              <label>Y Position</label>
              <input
                type="number"
                value={currentElement.y || 0}
                onChange={(e) => setCurrentElement({...currentElement, y: e.target.value})}
              />
            </div>
          </div>
        );
      
      case 'image':
        return (
          <>
            <div className="form-group">
              <label>Alt Text *</label>
              <input
                type="text"
                value={currentElement.alt_text || ''}
                onChange={(e) => setCurrentElement({...currentElement, alt_text: e.target.value})}
                placeholder="Describe the image"
                required
              />
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Width (px)</label>
                <input
                  type="number"
                  value={currentElement.width || 200}
                  onChange={(e) => setCurrentElement({...currentElement, width: e.target.value})}
                />
              </div>
              <div className="form-group">
                <label>Height (px)</label>
                <input
                  type="number"
                  value={currentElement.height || 150}
                  onChange={(e) => setCurrentElement({...currentElement, height: e.target.value})}
                />
              </div>
            </div>
          </>
        );
      
      case 'button':
        return (
          <>
            <div className="form-group">
              <label>Button Text *</label>
              <input
                type="text"
                value={currentElement.text || ''}
                onChange={(e) => setCurrentElement({...currentElement, text: e.target.value})}
                placeholder="Enter button text"
                required
              />
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Background Color</label>
                <input
                  type="color"
                  value={currentElement.background_color || '#1a73e8'}
                  onChange={(e) => setCurrentElement({...currentElement, background_color: e.target.value})}
                />
              </div>
              <div className="form-group">
                <label>Text Color</label>
                <input
                  type="color"
                  value={currentElement.text_color || '#ffffff'}
                  onChange={(e) => setCurrentElement({...currentElement, text_color: e.target.value})}
                />
              </div>
              <div className="form-group">
                <label>Width (px)</label>
                <input
                  type="number"
                  value={currentElement.width || 120}
                  onChange={(e) => setCurrentElement({...currentElement, width: e.target.value})}
                />
              </div>
            </div>
          </>
        );
      
      case 'shape':
        return (
          <div className="form-row">
            <div className="form-group">
              <label>Shape Type</label>
              <select
                value={currentElement.shape_type || 'rectangle'}
                onChange={(e) => setCurrentElement({...currentElement, shape_type: e.target.value})}
              >
                <option value="rectangle">Rectangle</option>
                <option value="circle">Circle</option>
                <option value="triangle">Triangle</option>
              </select>
            </div>
            <div className="form-group">
              <label>Fill Color</label>
              <input
                type="color"
                value={currentElement.fill_color || '#cccccc'}
                onChange={(e) => setCurrentElement({...currentElement, fill_color: e.target.value})}
              />
            </div>
            <div className="form-group">
              <label>Width (px)</label>
              <input
                type="number"
                value={currentElement.width || 100}
                onChange={(e) => setCurrentElement({...currentElement, width: e.target.value})}
              />
            </div>
            <div className="form-group">
              <label>Height (px)</label>
              <input
                type="number"
                value={currentElement.height || 100}
                onChange={(e) => setCurrentElement({...currentElement, height: e.target.value})}
              />
            </div>
          </div>
        );
      
      default:
        return null;
    }
  };

  return (
    <div className="compliance-checker">
      <div className="checker-header">
        <h2>🔍 Design Compliance Check</h2>
        <p>Build your design visually - no code required!</p>
      </div>

      <form className="checker-form" onSubmit={handleSubmit}>
        <div className="form-section">
          <h3>📋 Basic Information</h3>
          <div className="form-row">
            <div className="form-group">
              <label htmlFor="brand-id">Brand *</label>
              <select
                id="brand-id"
                value={brandId}
                onChange={(e) => setBrandId(e.target.value)}
                required
              >
                <option value="acme-corp">Acme Corporation</option>
              </select>
            </div>

            <div className="form-group">
              <label htmlFor="user-id">User ID (Optional)</label>
              <input
                id="user-id"
                type="text"
                value={userId}
                onChange={(e) => setUserId(e.target.value)}
                placeholder="e.g., john@example.com"
              />
            </div>
          </div>
        </div>

        <div className="form-section">
          <div className="section-header">
            <h3>🎨 Design Elements ({elements.length})</h3>
            <button
              type="button"
              className="add-element-btn"
              onClick={() => setShowElementForm(!showElementForm)}
            >
              {showElementForm ? '✕ Cancel' : '➕ Add Element'}
            </button>
          </div>

          {showElementForm && (
            <div className="element-form">
              <div className="form-group">
                <label>Element Type</label>
                <div className="element-type-grid">
                  {elementTypes.map(type => (
                    <div
                      key={type.value}
                      className={`element-type-card ${currentElement.type === type.value ? 'selected' : ''}`}
                      onClick={() => setCurrentElement({...currentElement, type: type.value})}
                    >
                      <span className="element-icon">{type.icon}</span>
                      <span>{type.label}</span>
                    </div>
                  ))}
                </div>
              </div>

              {renderElementFields()}

              <button
                type="button"
                className="add-btn"
                onClick={handleAddElement}
              >
                ✅ Add {currentElement.type.charAt(0).toUpperCase() + currentElement.type.slice(1)}
              </button>
            </div>
          )}

          {elements.length > 0 && (
            <div className="elements-list">
              {elements.map((element, index) => (
                <div key={index} className="element-card">
                  <div className="element-header">
                    <span className="element-type-badge">
                      {elementTypes.find(t => t.value === element.type)?.icon} {element.type}
                    </span>
                    <button
                      type="button"
                      className="remove-btn"
                      onClick={() => handleRemoveElement(index)}
                    >
                      🗑️
                    </button>
                  </div>
                  <div className="element-preview">
                    {element.type === 'text' && (
                      <div>
                        <strong>"{element.content}"</strong> • {element.font} • {element.font_size}px • {element.color}
                      </div>
                    )}
                    {element.type === 'logo' && (
                      <div>
                        {element.size.width}×{element.size.height}px • Position: ({element.position.x}, {element.position.y})
                      </div>
                    )}
                    {element.type === 'image' && (
                      <div>
                        {element.size.width}×{element.size.height}px • Alt: "{element.alt_text}"
                      </div>
                    )}
                    {element.type === 'button' && (
                      <div>
                        "{element.text}" • {element.width}×{element.height}px • BG: {element.background_color}
                      </div>
                    )}
                    {element.type === 'shape' && (
                      <div>
                        {element.shape_type} • {element.width}×{element.height}px • {element.fill_color}
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}

          {elements.length === 0 && !showElementForm && (
            <div className="empty-state">
              <p>No elements added yet. Click "➕ Add Element" to start building your design!</p>
            </div>
          )}
        </div>

        {error && (
          <div className="error-message">❌ {error}</div>
        )}

        <div className="form-actions">
          <button
            type="button"
            className="button-secondary"
            onClick={loadExample}
            disabled={loading}
          >
            📄 Load Example
          </button>
          <button
            type="submit"
            className="button-primary"
            disabled={loading || elements.length === 0}
          >
            {loading ? '⏳ Checking...' : '✅ Check Compliance'}
          </button>
        </div>
      </form>
    </div>
  );
}

export default ComplianceChecker;
