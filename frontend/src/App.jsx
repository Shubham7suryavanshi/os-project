import { useState } from 'react';
import './index.css';

function App() {
  const [workload, setWorkload] = useState('mixed');
  const [processes, setProcesses] = useState(6);
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);

  const runSimulation = async () => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/simulate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ workload_type: workload, processes: parseInt(processes) }),
      });
      const data = await response.json();
      setResults(data.results);
    } catch (error) {
      console.error('Failed to run simulation', error);
      alert('Failed to connect to the backend API. Make sure uvicorn is running on port 8000!');
    }
    setLoading(false);
  };

  // Helper to extract the adaptive result specifically
  const adaptiveResult = results?.find(r => r.type === 'adaptive');

  return (
    <div className="dashboard-container">
      <header className="header">
        <div className="header-content">
          <h1>Adaptive Round Robin <span className="highlight">Scheduler</span></h1>
          <p>Real-time OS simulation visualizing dynamic time quantum adaptations.</p>
        </div>
      </header>

      <main className="main-content">
        <section className="control-panel glass-panel">
          <h2>Simulation Settings</h2>
          <div className="form-group">
            <label>Workload Type</label>
            <select value={workload} onChange={(e) => setWorkload(e.target.value)}>
              <option value="mixed">Mixed (I/O & CPU Bound)</option>
              <option value="cpu-bound">CPU Bound (Heavy Compute)</option>
              <option value="io-bound">I/O Bound (Light Burst)</option>
            </select>
          </div>
          
          <div className="form-group">
            <label>Number of Processes</label>
            <input 
              type="number" 
              min="2" 
              max="20" 
              value={processes} 
              onChange={(e) => setProcesses(e.target.value)} 
            />
          </div>

          <button 
            className={`action-btn ${loading ? 'loading' : ''}`}
            onClick={runSimulation}
            disabled={loading}
          >
            {loading ? 'Simulating...' : 'Run Simulation'}
          </button>
        </section>

        {results && (
          <div className="results-container">
            <section className="metrics-dashboard">
              {results.map((res, idx) => (
                <div key={idx} className="metric-card glass-panel">
                  <h3>
                    {res.type === 'classic' && idx === 0 ? 'Classic RR (Small Q)' : 
                     res.type === 'classic' && idx === 1 ? 'Classic RR (Large Q)' : 
                     'Adaptive Round Robin'}
                  </h3>
                  <div className="metric-stats">
                    <div className="stat">
                      <span className="value">{res.avg_wt.toFixed(1)}</span>
                      <span className="label">Avg Waiting Time</span>
                    </div>
                    <div className="stat">
                      <span className="value">{res.avg_tat.toFixed(1)}</span>
                      <span className="label">Avg Turnaround</span>
                    </div>
                    <div className="stat highlight-stat">
                      <span className="value">{res.context_switches}</span>
                      <span className="label">Context Switches</span>
                    </div>
                  </div>
                </div>
              ))}
            </section>

            {adaptiveResult && (
              <section className="gantt-container glass-panel">
                <h2>Adaptive Gantt Timeline</h2>
                <div className="gantt-chart">
                  {/* Find the absolute max end time to normalize widths */}
                  {(() => {
                    const maxTime = Math.max(...adaptiveResult.logs.map(l => l.end_time));
                    // Get unique PIDs for the Y axis
                    const uniquePids = [...new Set(adaptiveResult.logs.map(l => l.pid))].sort((a,b)=>a-b);
                    
                    return (
                      <div className="gantt-grid">
                        <div className="y-axis">
                          {uniquePids.map(pid => (
                            <div key={pid} className="y-label">P{pid}</div>
                          ))}
                        </div>
                        <div className="timeline-area">
                          {uniquePids.map(pid => (
                            <div key={`track-${pid}`} className="process-track">
                              {adaptiveResult.logs
                                .filter(log => log.pid === pid)
                                .map((log, lidx) => (
                                  <div 
                                    key={lidx} 
                                    className="gantt-bar tooltip" 
                                    style={{
                                      left: `${(log.start_time / maxTime) * 100}%`,
                                      width: `${(log.duration / maxTime) * 100}%`,
                                      backgroundColor: `hsl(${(pid * 60) % 360}, 70%, 55%)`
                                    }}
                                  >
                                    <span className="quantum-badge">{log.quantum_used}</span>
                                    <span className="tooltiptext">
                                      Start: {log.start_time} | End: {log.end_time} | Used: {log.duration}
                                    </span>
                                  </div>
                              ))}
                            </div>
                          ))}
                          
                          {/* Timeline markers */}
                          <div className="x-axis">
                            {[0, 0.25, 0.5, 0.75, 1].map(frac => (
                              <span key={frac} style={{left: `${frac * 100}%`}}>
                                {Math.round(maxTime * frac)}
                              </span>
                            ))}
                          </div>
                        </div>
                      </div>
                    );
                  })()}
                </div>
              </section>
            )}
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
