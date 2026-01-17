/**
 * API Service - Backend Communication
 * All API calls to compliance backend
 */

const API_BASE_URL = 'http://localhost:8000';

class ComplianceAPI {
  async checkHealth() {
    const response = await fetch(`${API_BASE_URL}/health`);
    if (!response.ok) throw new Error('Backend not reachable');
    return response.json();
  }

  async checkCompliance(designData) {
    const response = await fetch(`${API_BASE_URL}/api/v1/compliance/check`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(designData)
    });
    
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.message || 'Compliance check failed');
    }
    
    return response.json();
  }

  async applyAutoFix(fixData) {
    const response = await fetch(`${API_BASE_URL}/api/v1/compliance/auto-fix`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(fixData)
    });
    
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.message || 'Auto-fix failed');
    }
    
    return response.json();
  }

  async getBrands() {
    const response = await fetch(`${API_BASE_URL}/api/v1/brands`);
    if (!response.ok) throw new Error('Failed to load brands');
    return response.json();
  }

  async generateTemplate(templateData) {
    const response = await fetch(`${API_BASE_URL}/api/v1/templates/generate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(templateData)
    });
    
    if (!response.ok) throw new Error('Template generation failed');
    return response.json();
  }
}

export default new ComplianceAPI();
