import React, { useState, useEffect } from 'react';

export default function LiveTraffic() {
  const [logs, setLogs] = useState([]);
  
  useEffect(() => {
    fetch('http://127.0.0.1:8000/api/v1/admin/logs?limit=50')
      .then(r => r.json())
      .then(d => { if(d.length > 0) setLogs(d); })
      .catch(()=>{});
      
    // Socket connect
    const ws = new WebSocket('ws://127.0.0.1:8000/api/v1/ws/alerts');
    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        const newLog = {
          id: Date.now(),
          timestamp: new Date().toISOString(),
          ip_address: data.ip,
          method: 'WAF',
          path: data.attack_type || 'Malicious Signature',
          action_taken: data.action,
          
        };
        setLogs(prev => [newLog, ...prev].slice(0, 50));
      } catch(e) {}
    };
    return () => ws.close();
  }, []);

  return (
    <div className="kavach-content">
      <div className="protection-banner" style={{background:'linear-gradient(135deg,rgba(0,184,148,0.08) 0%,rgba(91,106,223,0.06) 100%)',borderColor:'rgba(0,184,148,0.2)'}}>
        <div className="banner-symbol" style={{color:'var(--emerald)',textShadow:'0 0 20px rgba(0,184,148,0.4)'}}>⚡</div>
        <div className="banner-text">
          <div className="banner-title" style={{color:'var(--emerald)'}}>Garuda Eye — Real-time Inspection Stream</div>
          <div className="banner-desc">The omniscient Garuda surveys every packet. Each request passes through the agentic neural inspection engine before reaching the sacred inner realm.</div>
        </div>
        <div className="banner-metric">
          <div className="banner-metric-val" style={{color:'var(--emerald)'}}>{logs.length}</div>
          <div className="banner-metric-label">Latest Logs</div>
        </div>
      </div>
      
      <div className="traffic-panel">
        <div className="traffic-header">
          <div className="traffic-title">Real-time Inspection Logs</div>
          <div style={{display:'flex',alignItems:'center',gap:8,fontSize:9,color:'var(--emerald)',letterSpacing:1}}>
            <div className="pulse-ring"/>
            LIVE STREAM
          </div>
        </div>
        <table className="traffic-table">
          <thead>
            <tr>
              {['Time','IP Address','Request','Verdict'].map(h=><th key={h}>{h}</th>)}
            </tr>
          </thead>
          <tbody>
            {logs.map(log => {
              const confPct = (log.confidence * 100).toFixed(1);
              const confColor = log.confidence > 0.7 ? '#ef4444' : log.confidence > 0.4 ? '#f59e0b' : '#10b981';
              const action = log.action_taken || 'ALLOW';
              const badgeCls = action === 'BLOCK' ? 'badge-block' : action === 'MONITOR' ? 'badge-monitor' : 'badge-allow';
              const badgeIcon = action === 'BLOCK' ? '✕' : action === 'MONITOR' ? '◈' : '✓';
              
              return (
                <tr key={log.id}>
                  <td>{new Date(log.timestamp).toLocaleTimeString()}</td>
                  <td className="td-ip">{log.ip_address}</td>
                  <td>
                    <span style={{color: log.method === 'POST' ? '#6366f1' : '#10b981', fontWeight: 500, marginRight: 6}}>{log.method}</span>
                    <span style={{fontSize: 9, color: 'var(--text-dim)'}}>{log.path?.substring(0, 35)}{log.path?.length > 35 ? '…' : ''}</span>
                  </td>
                
                  <td><span className={`badge ${badgeCls}`}>{badgeIcon} {action}</span></td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
