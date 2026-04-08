import React, { useState, useEffect } from 'react';
import Dashboard from './components/Dashboard';
import LiveTraffic from './components/LiveTraffic';
import IPReputation from './components/IPReputation';
import XAIPanel from './components/XAIPanel';
import logo from './assests/logo.png';
import Kavach from './components/Font';

// ─── Sub-components ───

function YantraBg() {
  return (
    <div className="kavach-bg">
      <svg className="yantra-svg" viewBox="0 0 400 400" fill="none">
        <g stroke="#D4A017" strokeWidth="0.5" fill="none">
          <rect x="10" y="10" width="380" height="380"/>
          <rect x="25" y="25" width="350" height="350"/>
          <circle cx="200" cy="200" r="160"/>
          <circle cx="200" cy="200" r="130"/>
          <circle cx="200" cy="200" r="100"/>
          <polygon points="200,50 350,280 50,280"/>
          <polygon points="200,60 340,270 60,270"/>
          <polygon points="200,350 50,120 350,120"/>
          <polygon points="200,340 60,130 340,130"/>
          <ellipse cx="200" cy="170" rx="15" ry="25" transform="rotate(0,200,200)"/>
          <ellipse cx="200" cy="170" rx="15" ry="25" transform="rotate(45,200,200)"/>
          <ellipse cx="200" cy="170" rx="15" ry="25" transform="rotate(90,200,200)"/>
          <ellipse cx="200" cy="170" rx="15" ry="25" transform="rotate(135,200,200)"/>
          <ellipse cx="200" cy="170" rx="15" ry="25" transform="rotate(180,200,200)"/>
          <ellipse cx="200" cy="170" rx="15" ry="25" transform="rotate(225,200,200)"/>
          <ellipse cx="200" cy="170" rx="15" ry="25" transform="rotate(270,200,200)"/>
          <ellipse cx="200" cy="170" rx="15" ry="25" transform="rotate(315,200,200)"/>
        </g>
      </svg>
    </div>
  );
}

function LogoEmblem() {
  return (
    <svg width="48" height="48" viewBox="0 0 48 48">
      <circle cx="24" cy="24" r="22" fill="none" stroke="#D4A017" strokeWidth="0.5" opacity="0.4"/>
      <circle cx="24" cy="24" r="18" fill="none" stroke="#FF6B1A" strokeWidth="0.5" opacity="0.3"/>
      <path d="M24 6 L36 12 L36 28 Q36 36 24 42 Q12 36 12 28 L12 12 Z" fill="rgba(212,160,23,0.08)" stroke="#D4A017" strokeWidth="1"/>
      <text x="24" y="28" textAnchor="middle" fontFamily="serif" fontSize="14" fill="#FF6B1A" fontWeight="bold">ॐ</text>
      <circle cx="24" cy="5" r="1.5" fill="#D4A017"/>
      <circle cx="43" cy="24" r="1.5" fill="#D4A017"/>
      <circle cx="24" cy="43" r="1.5" fill="#D4A017"/>
      <circle cx="5" cy="24" r="1.5" fill="#D4A017"/>
    </svg>
  );
}

const TABS = [
  { id:'dashboard', label:'Dashboard', title:<><span>Dashboard</span> — Agentic Vigil</> },
  { id:'traffic',   label:'Live Traffic', title:<><span>Live Traffic</span> — Garuda Eye</> },
  { id:'reputation',label:'IP Reputation', title:<><span>IP Reputation</span> — Brahmastra Registry</> },
  { id:'xai',       label:'Explainable AI', title:<><span>Explainable AI</span> — SHAP Analysis</> },
];

export default function App() {
  const [active, setActive] = useState('dashboard');
  const [time, setTime] = useState(new Date().toLocaleTimeString());

  useEffect(()=>{
    const id = setInterval(()=>setTime(new Date().toLocaleTimeString()), 1000);
    return ()=>clearInterval(id);
  },[]);

  const currentTab = TABS.find(t=>t.id===active);

  return (
    <>
      <YantraBg/>
      <div className="kavach-app">
        {/* Sidebar */}
        <div className="kavach-sidebar">
          <div className="sidebar-logo">
            <img src={logo} alt="Logo" className="logo-img" />
            <Kavach/>
            <div className="logo-sub">Agentic Defense System</div>
          </div>
          <nav className="kavach-nav">
            {TABS.map(tab=>(
              <button key={tab.id} className={`nav-item${active===tab.id?' active':''}`} onClick={()=>setActive(tab.id)}>
                <div className="nav-dot"/>
                <span>{tab.label}</span>
              </button>
            ))}
          </nav>
          <div className="sidebar-status">
            <div className="status-live">
              <div className="pulse-ring"/>
              Vajra Shield Active
            </div>
          </div>
        </div>

        {/* Main */}
        <div className="kavach-main">
          <div className="kavach-topbar">
            <div className="topbar-title">{currentTab?.title}</div>
            <div className="topbar-right">
              <div className="threat-badge">
                <div className="threat-dot"/>
                Threat: Elevated
              </div>
              <div className="sync-time">LAST SYNC: <span>{time}</span></div>
            </div>
          </div>
          <div className="kavach-content">
            {active === 'dashboard'   && <Dashboard/>}
            {active === 'traffic'     && <LiveTraffic/>}
            {active === 'reputation'  && <IPReputation/>}
            {active === 'xai'         && <XAIPanel/>}
          </div>
        </div>
      </div>
    </>
  );
}
