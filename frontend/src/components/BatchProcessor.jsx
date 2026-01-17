import { useState } from 'react';
import { showToast } from './Toast';
import api from '../services/api';
import '../styles/Features.css';
import '../styles/BatchProcessor.css';

function BatchProcessor({ onComplete }) {
  const [designs, setDesigns] = useState([]);
  const [processing, setProcessing] = useState(false);
  const [progress, setProgress] = useState(0);
  const [results, setResults] = useState(null);
  const [dragActive, setDragActive] = useState(false);

  const handleFileUpload = (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = (event) => {
      try {
        const data = JSON.parse(event.target.result);
        if (Array.isArray(data)) {
          setDesigns(data);
        } else {
          showToast('File must contain an array of designs', 'error');
        }
      } catch (err) {
        showToast('Invalid JSON file', 'error');
      }
    };
    reader.readAsText(file);
  };

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const file = e.dataTransfer.files[0];
      if (file.type === "application/json") {
        const reader = new FileReader();
        reader.onload = (event) => {
          try {
            const data = JSON.parse(event.target.result);
            if (Array.isArray(data)) {
              setDesigns(data);
            } else {
              showToast('File must contain an array of designs', 'error');
            }
          } catch (error) {
            showToast('Invalid JSON file', 'error');
          }
        };
        reader.readAsText(file);
      } else {
        showToast('Please upload a JSON file', 'error');
      }
    }
  };

  const addDesign = () => {
    const newDesign = {
      design_id: `design_${Date.now()}`,
      brand_id: 'acme-corp',
      user_id: 'batch-user',
      elements: [
        { type: 'text', properties: { content: 'Sample Text', color: '#2C3E50', font: 'Arial' } },
        { type: 'logo', properties: { x: 10, y: 10 } }
      ]
    };
    setDesigns([...designs, newDesign]);
  };

  const removeDesign = (index) => {
    setDesigns(designs.filter((_, i) => i !== index));
  };

  const processBatch = async () => {
    if (designs.length === 0) {
      showToast('Please add at least one design', 'warning');
      return;
    }

    setProcessing(true);
    setProgress(0);

    try {
      const response = await fetch('http://localhost:8000/api/v1/compliance/batch', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(designs)
      });

      const data = await response.json();
      setResults(data);
      setProgress(100);
      
      if (onComplete) {
        onComplete(data);
      }
    } catch (error) {
      showToast('Batch processing failed: ' + error.message, 'error');
    } finally {
      setProcessing(false);
    }
  };

  return (
    <div className="batch-processor">
      <div className="batch-hero">
        <div className="hero-content">
          <h1>📦 Batch Processing</h1>
          <p>Validate multiple designs simultaneously with AI-powered compliance checking</p>
          <div className="hero-stats">
            <div className="hero-stat">
              <span className="stat-number">{designs.length}</span>
              <span className="stat-label">Designs Loaded</span>
            </div>
            <div className="hero-stat">
              <span className="stat-number">{results?.successful || 0}</span>
              <span className="stat-label">Processed</span>
            </div>
            <div className="hero-stat">
              <span className="stat-number">{processing ? `${progress}%` : 'Ready'}</span>
              <span className="stat-label">Status</span>
            </div>
          </div>
        </div>
      </div>

      <div 
        className={`batch-upload-zone ${dragActive ? 'drag-active' : ''}`}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        onClick={() => document.getElementById('batch-upload').click()}
      >
        <div className="upload-content">
          <svg className="upload-icon" width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
          </svg>
          <h3>Drop JSON file here</h3>
          <p>or click to browse</p>
          <div className="upload-hint">
            <span>📄 Supports: .json files with design arrays</span>
          </div>
          <button 
            className="upload-trigger"
            type="button"
            onClick={(e) => {
              e.stopPropagation();
              document.getElementById('batch-upload').click();
            }}
          >
            📁 Upload File
          </button>
        </div>
        <input
          type="file"
          accept=".json"
          onChange={handleFileUpload}
          style={{ display: 'none' }}
          id="batch-upload"
        />
      </div>

      {designs.length === 0 && (
        <div className="batch-empty-state">
          <div className="empty-icon">📭</div>
          <h3>No Designs Yet</h3>
          <p>Upload a JSON file or create a new design to get started</p>
          <button className="button-primary" onClick={addDesign}>
            ➕ Create Sample Design
          </button>
        </div>
      )}

      {designs.length > 0 && (
        <>
          <div className="batch-designs-grid">
            {designs.map((design, idx) => (
              <div key={idx} className="batch-design-card">
                <div className="design-card-header">
                  <span className="design-number">#{idx + 1}</span>
                  <button
                    className="delete-card-btn"
                    onClick={() => removeDesign(idx)}
                    title="Remove design"
                  >
                    ✕
                  </button>
                </div>
                <div className="design-card-body">
                  <div className="design-icon">🎨</div>
                  <h4 className="design-id">{design.design_id}</h4>
                  <div className="design-meta">
                    <span className="meta-badge">
                      <span className="badge-icon">📐</span>
                      {design.elements?.length || 0} elements
                    </span>
                    <span className="meta-badge">
                      <span className="badge-icon">🏷️</span>
                      {design.brand_id}
                    </span>
                  </div>
                </div>
                <div className="design-card-footer">
                  <span className="design-status">Ready</span>
                </div>
              </div>
            ))}
            
            <div className="batch-design-card add-card" onClick={addDesign}>
              <div className="add-card-content">
                <div className="add-icon">➕</div>
                <span>Add Design</span>
              </div>
            </div>
          </div>

          <div className="batch-actions">
            <button
              className="button-secondary"
              onClick={() => setDesigns([])}
              disabled={processing}
            >
              🗑️ Clear All
            </button>
            <button
              className="button-primary batch-process-btn"
              onClick={processBatch}
              disabled={processing}
            >
              {processing ? (
                <>
                  <div className="btn-spinner"></div>
                  Processing...
                </>
              ) : (
                <>
                  ⚡ Process {designs.length} Design{designs.length !== 1 ? 's' : ''}
                </>
              )}
            </button>
          </div>
        </>
      )}

      {processing && (
        <div className="batch-progress-card">
          <div className="progress-header">
            <span className="progress-label">🔄 Processing Batch</span>
            <span className="progress-percentage">{progress}%</span>
          </div>
          <div className="progress-bar">
            <div className="progress-fill" style={{ width: `${progress}%` }} />
          </div>
          <p className="progress-status">Validating designs against brand compliance rules...</p>
        </div>
      )}

      {results && (
        <div className="batch-results-section">
          <div className="results-hero">
            <div className="results-icon">✅</div>
            <h2>Batch Processing Complete!</h2>
            <p>All designs have been validated</p>
          </div>
          
          <div className="results-stats-grid">
            <div className="result-stat-card">
              <div className="stat-icon">📊</div>
              <div className="stat-content">
                <div className="stat-value">{results.total_requests}</div>
                <div className="stat-label">Total Processed</div>
              </div>
            </div>
            <div className="result-stat-card success">
              <div className="stat-icon">✔️</div>
              <div className="stat-content">
                <div className="stat-value">{results.successful}</div>
                <div className="stat-label">Successful</div>
              </div>
            </div>
            <div className="result-stat-card error">
              <div className="stat-icon">❌</div>
              <div className="stat-content">
                <div className="stat-value">{results.failed}</div>
                <div className="stat-label">Failed</div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default BatchProcessor;
