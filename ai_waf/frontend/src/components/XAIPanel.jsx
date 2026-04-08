import React, { useState, useEffect } from 'react';

const API = 'http://127.0.0.1:8000/api/v1';

export default function XAIPanel() {
  const [explanations, setExplanations] = useState([]);
  const [selectedId, setSelectedId] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch(`${API}/admin/explanations`)
      .then(r => r.json())
      .then(data => {
        setExplanations(data);
        if (data.length > 0) setSelectedId(data[0].id);
        setLoading(false);
      })
      .catch(err => {
        console.error('Failed to fetch explanations:', err);
        setLoading(false);
      });
  }, []);

  const selected = explanations.find(e => e.id === selectedId);
  const entries = selected ? Object.entries(selected.feature_importance).sort((a,b)=>Math.abs(b[1])-Math.abs(a[1])) : [];
  const maxVal = entries.length > 0 ? Math.max(...entries.map(e=>Math.abs(e[1]))) : 1;

  if (loading) {
    return (
      <div className="kavach-content">
        <div className="text-gray-400 text-center py-20 animate-pulse font-mono">
          Tracing neural dharmic paths...
        </div>
      </div>
    );
  }

  if (explanations.length === 0) {
    return (
      <div className="kavach-content">
        <div className="xai-hero">
           <div className="xai-title">No Explanations Available</div>
           <p className="xai-desc">The Kavach engine generates SHAP insights once malicious traffic is detected and analyzed. The registry is currently clear.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="kavach-content">
      <div className="xai-hero">
        <div className="xai-brain">
          <svg width="56" height="56" viewBox="0 0 56 56" style={{flexShrink:0}}>
            <circle cx="28" cy="28" r="26" fill="rgba(91,106,223,0.12)" stroke="rgba(91,106,223,0.3)" strokeWidth="0.5"/>
            <circle cx="28" cy="28" r="14" fill="none" stroke="rgba(91,106,223,0.4)" strokeWidth="0.5"/>
            <g stroke="#5B6ADF" strokeWidth="1" fill="none" opacity="0.7">
              <path d="M28 14 C22 18 20 24 22 28 C24 32 30 34 28 42"/>
              <path d="M14 28 C18 22 24 20 28 22 C32 24 34 30 42 28"/>
              <path d="M20 20 C24 22 26 26 28 28 C30 30 34 32 36 36"/>
            </g>
            <circle cx="28" cy="28" r="3" fill="#5B6ADF"/>
            {[[22,22],[34,22],[22,34],[34,34]].map(([cx,cy])=><circle key={`${cx}${cy}`} cx={cx} cy={cy} r="1.5" fill="#5B6ADF" opacity="0.6"/>)}
            {[[28,6],[50,28],[28,50],[6,28]].map(([cx,cy])=><circle key={`d${cx}${cy}`} cx={cx} cy={cy} r="2" fill="#D4A017"/>)}
          </svg>
          <div>
            <div className="xai-title">SHAP xAI — Decision Logic Transparency</div>
            <div className="xai-desc">The Kavach Agentic Engine reveals its inner wisdom. Each blocked request receives a SHAP analysis — illuminating which features of the incoming packet tipped the scales from Dharma to Adharma.</div>
            <div className="xai-quote">"Just as Hanuman carried the Sanjeevani mountain — taking only what was needed — the XAI module extracts only the most decisive features, no more, no less."</div>
            {selected && (
              <div className="xai-quote">
                "{selected.summary}"
              </div>
            )}
          </div>
        </div>
      </div>

      <div className="xai-tabs">
        {explanations.map(e=>(
          <button key={e.id} className="xai-tab-btn" onClick={()=>setSelectedId(e.id)} style={{border:`1px solid ${selectedId===e.id?'rgba(91,106,223,0.5)':'rgba(212,160,23,0.15)'}`,background:selectedId===e.id?'rgba(91,106,223,0.1)':'var(--dark-panel)'}}>
            <div style={{fontSize:8,letterSpacing:'1.5px',color:'var(--text-dim)',textTransform:'uppercase',marginBottom:4}}>{new Date(e.timestamp).toLocaleTimeString()}</div>
            <div style={{fontFamily:"'IBM Plex Mono',monospace",fontSize:10,color:'var(--text-primary)'}}>{e.ip_address}</div>
            <div style={{fontSize:8,color: (e.confidence || 0) > 0.9 ? '#ef4444' : '#f59e0b', fontWeight:500,marginTop:2,letterSpacing:1}}>{e.attack_type}</div>
          </button>
        ))}
      </div>

      {selected && (
        <div className="shap-panel">
          <div className="shap-title">Feature Contribution Matrix — {selected.ip_address}</div>
          {entries.map(([feat,val])=>{
            const pct=(Math.abs(val)/maxVal)*45;
            const isPos=val>0;
            return (
              <div key={feat} className="shap-row">
                <div className="shap-feature">{feat.replace(/_/g,' ')}</div>
                <div className="shap-bar-area">
                  <div className="shap-zero"/>
                  <div className="shap-bar" style={isPos?{left:'50%',width:`${pct}%`,background:'#ef4444'}:{right:'50%',width:`${pct}%`,background:'#6366f1'}}/>
                </div>
                <div className="shap-val">{val>0?'+':''}{val.toFixed(4)}</div>
              </div>
            );
          })}
          <div className="shap-legend">
            <div className="shap-legend-item"><div className="shap-legend-swatch" style={{background:'#ef4444'}}/><span>Positive SHAP → increases malicious probability</span></div>
            <div className="shap-legend-item"><div className="shap-legend-swatch" style={{background:'#6366f1'}}/><span>Negative SHAP → increases benign probability</span></div>
          </div>
        </div>
      )}
    </div>
  );
}
