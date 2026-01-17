import { useState } from 'react';
import { useBackendHealth } from './hooks/useAPI';
import ComplianceChecker from './components/ComplianceChecker';
import ComplianceResults from './components/ComplianceResults';
import BatchProcessor from './components/BatchProcessor';
import TemplateGenerator from './components/TemplateGenerator';
import AnalyticsDashboard from './components/AnalyticsDashboard';
import RuleManager from './components/RuleManager';
import Toast from './components/Toast';
import './styles/tokens.css';
import './styles/reset.css';
import './styles/App.css';
import './styles/Responsive.css';
import './styles/Features.css';
import './styles/TemplateGenerator.css';
import './styles/RuleManager.css';
import './styles/ComplianceChecker.css';
import './styles/Toast.css';

const TABS = [
  { id: 'compliance', label: '🔍 Compliance Check', desc: 'Validate designs' },
  { id: 'batch', label: '📦 Batch Processing', desc: 'Multiple designs' },
  { id: 'template', label: '🎨 AI Templates', desc: 'Ollama powered' },
  { id: 'rules', label: '🛡️ Rule Manager', desc: 'Create rules' },
  { id: 'analytics', label: '📊 Analytics', desc: 'Real-time data' }
];

function App() {
  const [results, setResults] = useState(null);
  const [activeTab, setActiveTab] = useState('compliance');
  const { isOnline, checking } = useBackendHealth();

  const handleCheckComplete = (checkResults) => {
    setResults(checkResults);
  };

  const handleBatchComplete = (batchResults) => {
    console.log('Batch processing complete:', batchResults);
  };

  const handleTemplateGenerated = (template) => {
    console.log('Template generated:', template);
  };

  const renderTabContent = () => {
    switch (activeTab) {
      case 'compliance':
        return (
          <>
            <ComplianceChecker onResultsReceived={handleCheckComplete} />
            {results && <ComplianceResults results={results} />}
          </>
        );
      case 'batch':
        return <BatchProcessor onComplete={handleBatchComplete} />;
      case 'template':
        return <TemplateGenerator onTemplateGenerated={handleTemplateGenerated} />;
      case 'rules':
        return <RuleManager />;
      case 'analytics':
        return <AnalyticsDashboard />;
      default:
        return null;
    }
  };

  return (
    <div className="app-container">
      <header className="app-header">
        <div className="header-content">
          <div className="header-title">
            <svg className="header-logo" viewBox="0 0 24 24" fill="none" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
            </svg>
            <div className="header-text">
              <h1>Brand Compliance Validator</h1>
              <p>AI-powered design validation for Adobe Express</p>
            </div>
          </div>
          <div className="header-actions">
            {checking ? (
              <div className="status-badge">
                <div className="spinner" />
                <span>Connecting...</span>
              </div>
            ) : (
              <div className={isOnline ? 'status-badge status-badge-online' : 'status-badge status-badge-offline'}>
                <span className={isOnline ? 'status-dot status-dot-online' : 'status-dot status-dot-offline'} />
                <span>{isOnline ? 'Backend Online' : 'Backend Offline'}</span>
              </div>
            )}
          </div>
        </div>
      </header>

      <main className="app-main">
        <nav className="tab-navigation">
          {TABS.map((tab) => (
            <button
              key={tab.id}
              className={`tab-button ${activeTab === tab.id ? 'tab-button-active' : ''}`}
              onClick={() => setActiveTab(tab.id)}
            >
              <div className="tab-content">
                <span className="tab-emoji">{tab.label.split(' ')[0]}</span>
                <div className="tab-text">
                  <div className="tab-title">{tab.label.split(' ').slice(1).join(' ')}</div>
                  <div className="tab-desc">{tab.desc}</div>
                </div>
              </div>
            </button>
          ))}
        </nav>

        <div className="app-grid">
          <div className="main-content">
            {renderTabContent()}
          </div>

          <aside className="sidebar-content">
            <div className="compliance-checker">
              <div className="checker-header">
                <h3>
                  {activeTab === 'compliance' && '🔍 Compliance Check'}
                  {activeTab === 'batch' && '📦 Batch Processing'}
                  {activeTab === 'template' && '🎨 Template Generator'}
                  {activeTab === 'analytics' && '📊 Analytics Dashboard'}
                </h3>
              </div>
              <div className="insight-text">
                {activeTab === 'compliance' && (
                  <>
                    <p><strong>Step 1:</strong> Enter your design elements in JSON format</p>
                    <p><strong>Step 2:</strong> Click "Check Compliance"</p>
                    <p><strong>Step 3:</strong> Review violations and apply auto-fixes</p>
                  </>
                )}
                {activeTab === 'batch' && (
                  <>
                    <p><strong>Batch Mode:</strong> Upload a JSON file with multiple designs</p>
                    <p>Process all designs simultaneously</p>
                    <p>Get aggregated results and individual reports</p>
                  </>
                )}
                {activeTab === 'template' && (
                  <>
                    <p><strong>🤖 Ollama AI:</strong> Advanced template generation</p>
                    <p>Powered by local Ollama (llama3.2)</p>
                    <p>Download as JSON or use directly</p>
                    <p>100% brand-compliant designs</p>
                  </>
                )}
                {activeTab === 'rules' && (
                  <>
                    <p><strong>Rule Creation:</strong> Define custom compliance rules</p>
                    <p>Set severity levels (critical/high/medium/low)</p>
                    <p>Enable/disable rules dynamically</p>
                    <p>Not just checking - CREATING compliance!</p>
                  </>
                )}
                {activeTab === 'analytics' && (
                  <>
                    <p><strong>Real Data:</strong> SQLite database analytics</p>
                    <p>View status distribution charts</p>
                    <p>Identify top users and trends</p>
                    <p>Track compliance over time</p>
                  </>
                )}
              </div>
            </div>

            {activeTab === 'compliance' && (
              <div className="compliance-checker">
                <div className="checker-header">
                  <h3>Supported Elements</h3>
                </div>
                <ul className="insight-text">
                  <li>• Logo (position, padding, size)</li>
                  <li>• Text (font, size, color, content)</li>
                  <li>• Image (resolution)</li>
                  <li>• Shape (colors)</li>
                  <li>• Background (colors)</li>
                  <li>• Layout (spacing)</li>
                </ul>
              </div>
            )}
          </aside>
        </div>
      </main>
      <Toast />
    </div>
  );
}

export default App;
