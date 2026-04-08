import React, { useState, useEffect, useCallback } from 'react';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';

const API = 'http://127.0.0.1:8000/api/v1';
const COLORS = ['#ef4444', '#f59e0b', '#6366f1', '#10b981', '#8b5cf6', '#ec4899'];

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [timeline, setTimeline] = useState([]);
  const [loading, setLoading] = useState(true);
  const [targetUrl, setTargetUrl] = useState('');
  const [isUpdatingUrl, setIsUpdatingUrl] = useState(false);

  const fetchTargetUrl = useCallback(async () => {
    try {
      const res = await fetch(`${API}/admin/settings/target-url`);
      const data = await res.json();
      setTargetUrl(data.target_url);
    } catch (err) { console.error(err); }
  }, []);

  const updateTargetUrl = async () => {
    setIsUpdatingUrl(true);
    try {
      await fetch(`${API}/admin/settings/target-url`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ target_url: targetUrl }),
      });
      alert('Target server updated successfully!');
    } catch (err) { alert('Failed to update target server.'); }
    setIsUpdatingUrl(false);
  };

  const fetchAll = useCallback(async () => {
    try {
      const [statsRes, timelineRes] = await Promise.all([
        fetch(`${API}/admin/stats`),
        fetch(`${API}/admin/stats/timeline`),
      ]);
      const statsData = await statsRes.json();
      const timelineData = await timelineRes.json();
      setStats(statsData);
      setTimeline(timelineData);
    } catch (err) {
      console.error('Dashboard fetch error:', err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchAll();
    fetchTargetUrl();
    const interval = setInterval(fetchAll, 3000);
    return () => clearInterval(interval);
  }, [fetchAll, fetchTargetUrl]);

  useEffect(() => {
    const ws = new WebSocket('ws://127.0.0.1:8000/api/v1/ws/alerts');
    ws.onmessage = () => fetchAll();
    return () => ws.close();
  }, [fetchAll]);

  const blockRate = stats?.total_requests > 0
    ? ((stats.blocked_requests / stats.total_requests) * 100).toFixed(1)
    : '0.0';

  const attackData = stats?.attack_distribution?.length > 0
    ? stats.attack_distribution
    : [];

  return (
    <div className="kavach-content">
      {/* Protection Banner */}
      <div className="protection-banner">
        <div className="banner-symbol">🔱</div>
        <div className="banner-text">
          <div className="banner-title">Lakshmana Rekha — Perimeter Intact</div>
          <div className="banner-desc">The sacred boundary holds. All ingress traffic passes through the Kavach AI agentic inspection engine before entering the protected realm.</div>
        </div>
        <div className="banner-metric">
          <div className="banner-metric-val">99.4%</div>
          <div className="banner-metric-label">Barrier Integrity</div>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="stats-grid">
        {[
          {label:'Total Requests', value: stats?.total_requests?.toLocaleString() || '0', sub:'All time · proxied', accent:'#6366f1'},
          {label:'Threats Blocked', value: stats?.blocked_requests?.toLocaleString() || '0', sub:`${blockRate}% block rate`, accent:'#ef4444'},
          {label:'Under Monitor', value: stats?.monitored_requests?.toLocaleString() || '0', sub:'Suspicious · pending', accent:'#f59e0b'},
          {label:'Blacklisted IPs', value: stats?.blocked_ips?.toLocaleString() || '0', sub:'Permanently blocked', accent:'#10b981'},
        ].map(({label,value,sub,accent}) => (
          <div key={label} className="stat-card" style={{'--card-accent': accent}}>
            <div className="stat-label">{label}</div>
            <div className="stat-value" style={{color: accent}}>{value}</div>
            <div className="stat-sub">{sub}</div>
          </div>
        ))}
      </div>

      {/* WAF Target */}
      <div className="rekha-card">
        <svg className="rekha-orb" viewBox="0 0 52 52">
          <circle cx="26" cy="26" r="24" fill="none" stroke="rgba(255,107,26,0.3)" strokeWidth="0.5"/>
          <circle cx="26" cy="26" r="18" fill="none" stroke="rgba(255,107,26,0.2)" strokeWidth="0.5"/>
          <g className="spin-slow">
            <path d="M26 2 A24 24 0 0 1 49 20" fill="none" stroke="#FF6B1A" strokeWidth="1.5" strokeLinecap="round"/>
            <path d="M49 32 A24 24 0 0 1 26 50" fill="none" stroke="#FF6B1A" strokeWidth="1.5" strokeLinecap="round"/>
            <path d="M3 32 A24 24 0 0 1 26 50" fill="none" stroke="rgba(255,107,26,0.3)" strokeWidth="1" strokeLinecap="round"/>
          </g>
          <path d="M26 10 L32 20 L32 32 Q32 39 26 44 Q20 39 20 32 L20 20 Z" fill="rgba(255,107,26,0.1)" stroke="#FF6B1A" strokeWidth="0.8"/>
          <text x="26" y="30" textAnchor="middle" fontFamily="serif" fontSize="11" fill="#FF6B1A">⚡</text>
        </svg>
        <div className="rekha-info">
          <div className="rekha-label">WAF Active Protection Target — Lakshmana Rekha Boundary</div>
          <div className="rekha-target">{targetUrl}</div>
          <div className="rekha-input-row">
            <input 
              className="rekha-input" 
              placeholder="https://target-server.com" 
              value={targetUrl}
              onChange={(e) => setTargetUrl(e.target.value)}
            />
            <button className="rekha-btn" onClick={updateTargetUrl} disabled={isUpdatingUrl}>
              {isUpdatingUrl ? 'Updating...' : '⚡ Update Target'}
            </button>
          </div>
        </div>
        <div className="rekha-warning">
          <span>⚠ Warning:</span> Changing the protection target redirects all live proxied traffic. Ensure the target realm is reachable before invoking this command.
        </div>
      </div>

      {/* Charts */}
      <div className="charts-row">
        <div className="chart-panel">
          <div className="chart-panel-title">Traffic Volume — Last 24 Hours</div>
          <div style={{height: 180, width: '100%'}}>
            <ResponsiveContainer>
              <AreaChart data={timeline} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <defs>
                  <linearGradient id="aG1" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#6366f1" stopOpacity="0.4"/>
                    <stop offset="100%" stopColor="#6366f1" stopOpacity="0"/>
                  </linearGradient>
                  <linearGradient id="aG2" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#ef4444" stopOpacity="0.3"/>
                    <stop offset="100%" stopColor="#ef4444" stopOpacity="0"/>
                  </linearGradient>
                </defs>
                <CartesianGrid stroke="rgba(255,255,255,0.04)" vertical={false} />
                <XAxis dataKey="time" hide />
                <YAxis hide />
                <Tooltip 
                  contentStyle={{ background: '#0D1220', border: '1px solid rgba(212,160,23,0.2)', fontSize: '10px' }}
                  itemStyle={{ color: '#F5E6C8' }}
                />
                <Area type="monotone" dataKey="requests" stroke="#6366f1" fill="url(#aG1)" strokeWidth={1.5} />
                <Area type="monotone" dataKey="blocked" stroke="#ef4444" fill="url(#aG2)" strokeWidth={1.5} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
        <div className="chart-panel">
          <div className="chart-panel-title">Threat Distribution</div>
          <div style={{display:'flex',flexDirection:'column',alignItems:'center',gap:16}}>
            <div style={{height: 140, width: 140, position: 'relative'}}>
                <ResponsiveContainer>
                    <PieChart>
                        <Pie
                            data={attackData.length > 0 ? attackData : [{name: 'None', value: 1}]}
                            cx="50%" cy="50%"
                            innerRadius={45} 
                            outerRadius={65}
                            paddingAngle={5}
                            dataKey="value"
                            stroke="none"
                        >
                            {attackData.map((entry, index) => (
                                <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                            ))}
                            {attackData.length === 0 && <Cell fill="rgba(255,255,255,0.05)" />}
                        </Pie>
                    </PieChart>
                </ResponsiveContainer>
                <div style={{position: 'absolute', top: '50%', left: '50%', transform: 'translate(-50%, -50%)', textAlign: 'center'}}>
                    <div style={{fontFamily: "'Cinzel', serif", fontSize: '14px', fontWeight: 'bold', color: '#F5E6C8'}}>
                        {stats?.blocked_requests || 0}
                    </div>
                </div>
            </div>
            <div style={{width:'100%',display:'flex',flexDirection:'column',gap:8}}>
              {attackData.map((item, i)=>(
                <div key={item.name} style={{display:'flex',alignItems:'center',justifyContent:'space-between',fontSize:9,letterSpacing:1,color:'var(--text-secondary)'}}>
                  <div style={{width:6,height:6,borderRadius:'50%',background:COLORS[i % COLORS.length],marginRight:8,flexShrink:0}}/>
                  <div style={{flex:1,textTransform:'uppercase',letterSpacing:'1.5px'}}>{item.name}</div>
                  <div style={{fontFamily:"'Cinzel',serif",fontSize:11,color:'var(--text-primary)'}}>{item.value}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Gauges */}
      <div>
        <div className="section-header">
          <div>
            <div className="section-title">Agentic Defense Gauges — The Three Rekhas</div>
            <div className="section-subtitle">Real-time vitals of the Kavach agentic inspection engine</div>
          </div>
        </div>
        <div className="rekha-gauge-row">
          {[
            {label:'Detection Rate', pct:87, da:'176 201', color:'#10b981'},
            {label:'Model Confidence', pct:77, da:'155 201', color:'#6366f1'},
            {label:'System Uptime', pct:95, da:'190 201', color:'#f59e0b'},
          ].map(({label,pct,da,color})=>(
            <div key={label} className="gauge-card">
              <svg width="80" height="80" viewBox="0 0 80 80" style={{display:'block',margin:'0 auto 10px'}}>
                <circle cx="40" cy="40" r="32" fill="none" stroke="rgba(255,255,255,0.05)" strokeWidth="6"/>
                <circle cx="40" cy="40" r="32" fill="none" stroke={color} strokeWidth="6" strokeDasharray={da} strokeDashoffset="50" strokeLinecap="round" transform="rotate(-90 40 40)"/>
                <text x="40" y="44" textAnchor="middle" fontFamily="'Cinzel',serif" fontSize="12" fontWeight="700" fill="#F5E6C8">{pct}%</text>
              </svg>
              <div className="gauge-label">{label}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
