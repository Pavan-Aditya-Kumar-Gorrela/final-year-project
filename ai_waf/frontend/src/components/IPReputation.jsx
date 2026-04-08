import React, { useState, useEffect } from 'react';

export default function IPReputation() {
  const [ips, setIps] = useState([]);

  useEffect(() => {
    const fetchIps = () => {
      fetch('http://127.0.0.1:8000/api/v1/admin/reputation')
        .then(r => r.json())
        .then(d => { if(d.length > 0) setIps(d); })
        .catch(() => {});
    };
    fetchIps();
    const interval = setInterval(fetchIps, 5000);
    return () => clearInterval(interval);
  }, []);


  const unblock = async (ip) => {
    try {
      await fetch(`http://127.0.0.1:8000/api/v1/admin/reputation/unblock/${ip}`, {method: 'POST'});
      setIps(ips.map(i => i.ip_address === ip ? {...i, is_blocked: false, score: 100.0} : i));
    } catch(e) {
      setIps(ips.map(i => i.ip_address === ip ? {...i, is_blocked: false, score: 100.0} : i));
    }
  };

  return (
    <div className="kavach-content">
      <div className="protection-banner" style={{background:'linear-gradient(135deg,rgba(139,0,0,0.15) 0%,rgba(255,107,26,0.08) 100%)',borderColor:'rgba(232,64,64,0.25)'}}>
        <div className="banner-symbol" style={{color:'var(--ruby)',textShadow:'0 0 20px rgba(232,64,64,0.4)'}}>🔺</div>
        <div className="banner-text">
          <div className="banner-title" style={{color:'#FF6060'}}>Brahmastra Registry — Hostile IP Blacklist</div>
          <div className="banner-desc">Addresses that have transgressed the Lakshmana Rekha multiple times are inscribed in the Brahmastra Registry. The Agentic Trust Paradigm scores each entity by their dharma.</div>
        </div>
        <div className="banner-metric">
          <div className="banner-metric-val" style={{color:'var(--ruby)'}}>{ips.filter(i=>i.is_blocked).length}</div>
          <div className="banner-metric-label">Blacklisted</div>
        </div>
      </div>
      
      <div className="rep-grid">
        {ips.map(d => {
          const barColor = d.score < 40 ? 'linear-gradient(90deg,#991b1b,#ef4444)' : 'linear-gradient(90deg,#065f46,#10b981)';
          return (
            <div key={d.ip_address} className={`rep-card${d.is_blocked ? ' blocked' : ''}`}>
              <div className="rep-status">
                {d.is_blocked
                  ? <span className="badge badge-block">✕ Blacklisted</span>
                  : <span className="badge badge-allow">✓ Assumed Safe</span>}
              </div>
              <div className="rep-ip">{d.ip_address}</div>
              <div className="rep-meta">Total malicious events: <span>{d.total_attacks}</span></div>
              <div className="atp-label">
                <span>Agentic Trust Paradigm</span>
                <span className="atp-value" style={{color: d.score < 40 ? '#ef4444' : '#10b981'}}>{d.score.toFixed(1)} / 100</span>
              </div>
              <div className="atp-bar"><div className="atp-fill" style={{width: `${d.score}%`, background: barColor}}/></div>
              {d.is_blocked && (
                <button className="rep-unblock-btn" onClick={() => unblock(d.ip_address)}>
                  ✦ Revoke Blacklist & Restore Trust
                </button>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
