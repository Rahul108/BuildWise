import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function App() {
  const [activeTab, setActiveTab] = useState('ai');
  const [query, setQuery] = useState('');
  const [currency, setCurrency] = useState('USD');
  const [aiResponse, setAiResponse] = useState(null);
  const [loading, setLoading] = useState(false);
  const [buildings, setBuildings] = useState([]);
  const [message, setMessage] = useState(null);

  const fetchBuildings = async () => {
    try {
      const response = await axios.get(`${API_URL}/buildings/`);
      setBuildings(response.data);
    } catch (error) {
      console.error('Error fetching buildings:', error);
    }
  };

  useEffect(() => {
    if (activeTab === 'buildings') {
      fetchBuildings();
    }
  }, [activeTab]);

  const handleAIQuery = async () => {
    if (!query.trim()) return;
    
    setLoading(true);
    setAiResponse(null);
    
    try {
      const response = await axios.post(`${API_URL}/ai/query`, { 
        query: `${query} (Currency: ${currency})`,
        currency: currency 
      });
      setAiResponse(response.data);
    } catch (error) {
      setAiResponse({
        answer: 'Error processing query: ' + error.message,
        intent: 'error'
      });
    } finally {
      setLoading(false);
    }
  };

  const handleCreateBuilding = async (e) => {
    e.preventDefault();
    const formData = new FormData(e.target);
    
    const buildingData = {
      name: formData.get('name'),
      address: formData.get('address'),
      total_floors: parseInt(formData.get('total_floors')),
      total_flats: parseInt(formData.get('total_flats'))
    };

    try {
      await axios.post(`${API_URL}/buildings/`, buildingData);
      setMessage({ type: 'success', text: 'Building created successfully!' });
      e.target.reset();
      fetchBuildings();
      setTimeout(() => setMessage(null), 3000);
    } catch (error) {
      setMessage({ type: 'error', text: 'Error creating building: ' + error.message });
    }
  };

  return (
    <div className="App">
      <div className="header">
        <h1>🏢 BuildWise</h1>
        <p>AI-Powered Building Cost & Rent Management System</p>
      </div>

      <div className="tabs">
        <button 
          className={`tab ${activeTab === 'ai' ? 'active' : ''}`}
          onClick={() => setActiveTab('ai')}
        >
          🤖 AI Assistant
        </button>
        <button 
          className={`tab ${activeTab === 'buildings' ? 'active' : ''}`}
          onClick={() => setActiveTab('buildings')}
        >
          🏢 Buildings
        </button>
        <button 
          className={`tab ${activeTab === 'about' ? 'active' : ''}`}
          onClick={() => setActiveTab('about')}
        >
          ℹ️ About
        </button>
      </div>

      <div className="content">
        {activeTab === 'ai' && (
          <div className="ai-section">
            <h2>Ask the AI Assistant</h2>
            <p style={{ color: '#666', marginBottom: '20px' }}>
              Try queries like:
              <br />• "Calculate rent for 1200 sqft with base rent 1000"
              <br />• "What is the electricity bill calculation policy?"
              <br />• "Calculate property tax for 500000 at 1.5% rate"
              <br /><br />
              <strong>Note:</strong> Please mention the currency format for financial calculations.
            </p>
            
            <div className="currency-selector" style={{ marginBottom: '20px' }}>
              <label style={{ fontWeight: 'bold', marginRight: '10px', display: 'block', marginBottom: '8px' }}>
                💰 Select Currency:
              </label>
              <select 
                value={currency}
                onChange={(e) => setCurrency(e.target.value)}
                style={{
                  padding: '10px 15px',
                  fontSize: '16px',
                  borderRadius: '5px',
                  border: '2px solid #ddd',
                  backgroundColor: 'white',
                  cursor: 'pointer',
                  width: '100%',
                  maxWidth: '300px'
                }}
              >
                <option value="USD">🇺🇸 USD - US Dollar ($)</option>
                <option value="EUR">🇪🇺 EUR - Euro (€)</option>
                <option value="GBP">🇬🇧 GBP - British Pound (£)</option>
                <option value="INR">🇮🇳 INR - Indian Rupee (₹)</option>
                <option value="BDT">🇧🇩 BDT - Bangladeshi Taka (৳)</option>
                <option value="JPY">🇯🇵 JPY - Japanese Yen (¥)</option>
                <option value="CNY">🇨🇳 CNY - Chinese Yuan (¥)</option>
                <option value="AUD">🇦🇺 AUD - Australian Dollar ($)</option>
                <option value="CAD">🇨🇦 CAD - Canadian Dollar ($)</option>
                <option value="CHF">🇨🇭 CHF - Swiss Franc (Fr)</option>
                <option value="AED">🇦🇪 AED - UAE Dirham (د.إ)</option>
              </select>
            </div>
            
            <div className="query-box">
              <textarea 
                placeholder="Enter your query here..."
                value={query}
                onChange={(e) => setQuery(e.target.value)}
              />
              <button 
                onClick={handleAIQuery} 
                disabled={loading || !query.trim()}
              >
                {loading ? 'Processing...' : 'Ask AI'}
              </button>
            </div>

            {aiResponse && (
              <div className="response">
                <h3>Response</h3>
                <div className="intent">{aiResponse.intent}</div>
                <pre>{aiResponse.answer}</pre>
                
                {aiResponse.tool_called && (
                  <div style={{ marginTop: '15px' }}>
                    <strong>Tool Called:</strong> {aiResponse.tool_called}
                  </div>
                )}
                
                {aiResponse.sources && aiResponse.sources.length > 0 && (
                  <div className="sources">
                    <h4>Sources:</h4>
                    <ul>
                      {aiResponse.sources.map((source, idx) => (
                        <li key={idx}>{source}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        {activeTab === 'buildings' && (
          <div className="form-section">
            <h2>Buildings Management</h2>
            
            {message && (
              <div className={message.type}>
                {message.text}
              </div>
            )}

            <form onSubmit={handleCreateBuilding}>
              <div className="form-group">
                <label>Building Name</label>
                <input type="text" name="name" required />
              </div>
              <div className="form-group">
                <label>Address</label>
                <input type="text" name="address" required />
              </div>
              <div className="form-group">
                <label>Total Floors</label>
                <input type="number" name="total_floors" min="1" required />
              </div>
              <div className="form-group">
                <label>Total Flats</label>
                <input type="number" name="total_flats" min="1" required />
              </div>
              <button type="submit" className="submit-btn">Create Building</button>
            </form>

            <h3 style={{ marginTop: '40px' }}>Existing Buildings</h3>
            <div className="list-section">
              {buildings.length === 0 ? (
                <p style={{ color: '#666' }}>No buildings yet. Create one above!</p>
              ) : (
                buildings.map((building) => (
                  <div key={building.id} className="card">
                    <h3>{building.name}</h3>
                    <p><span className="label">Address:</span> {building.address}</p>
                    <p><span className="label">Floors:</span> {building.total_floors}</p>
                    <p><span className="label">Flats:</span> {building.total_flats}</p>
                  </div>
                ))
              )}
            </div>
          </div>
        )}

        {activeTab === 'about' && (
          <div style={{ maxWidth: '800px', margin: '0 auto' }}>
            <h2>About BuildWise</h2>
            <p>
              BuildWise is an AI-powered Building Cost & Rent Management System designed 
              to help property managers efficiently handle:
            </p>
            <ul>
              <li>Building and flat information</li>
              <li>Tenant management</li>
              <li>Rent calculations</li>
              <li>Utility bills (electricity, gas, water)</li>
              <li>Property taxes and service charges</li>
            </ul>
            
            <h3>Technology Stack</h3>
            <ul>
              <li><strong>Backend:</strong> Python, FastAPI</li>
              <li><strong>AI/ML:</strong> PyTorch, HuggingFace Transformers, FAISS</li>
              <li><strong>Frontend:</strong> React</li>
              <li><strong>Deployment:</strong> Docker</li>
            </ul>

            <h3>Key Features</h3>
            <ul>
              <li>🤖 AI-powered query answering with RAG</li>
              <li>📊 Deterministic financial calculations</li>
              <li>🔧 Tool-calling agent architecture</li>
              <li>📚 Document retrieval for policies and rules</li>
              <li>🎯 Intent classification and routing</li>
            </ul>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
