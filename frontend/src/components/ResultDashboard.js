import {
  CalendarDays,
  CheckCircle2,
  Copy,
  Image,
  Lightbulb,
  Mail,
  Save,
  Sparkles,
  Target,
  Video,
} from 'lucide-react';
import ScoreMeter from './ScoreMeter';
import { getAssetUrl } from '../services/api';

const handleDownload = async (url, filename) => {
  try {
    const response = await fetch(url);
    const blob = await response.blob();
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  } catch (error) {
    console.error("Download failed", error);
  }
};

function ResultDashboard({ campaign, onSave, saved }) {
  if (!campaign) {
    return (
      <section className="empty-state panel">
        <div className="empty-icon"><Sparkles size={32} /></div>
        <h2>Your generated campaign will appear here</h2>
        <p>Fill the brief and click generate to create content, ad creatives, and research notes.</p>
      </section>
    );
  }

  const evaluation = campaign.evaluation || {};
  const research = campaign.research_notes || {};
  const assets = campaign.creative_assets || {};
  const copyToClipboard = (text) => navigator.clipboard?.writeText(text || '');

  return (
    <section className="results-layout">
      <div className="panel results-hero-card reveal-up">
        <div>
          <p className="eyebrow">Generated Campaign</p>
          <div className="title-with-badge">
            <h2>{campaign.campaign_title}</h2>
            <span className="strategy-badge">{campaign.prompt_strategy || 'Balanced'}</span>
          </div>
          <p>{campaign.positioning_statement}</p>
          {campaign.input && (
            <div className="selection-summary">
              <span><strong>Goal</strong>{campaign.input.campaign_goal}</span>
              <span><strong>Tone</strong>{campaign.input.tone}</span>
              <span><strong>Platform</strong>{campaign.input.platform}</span>
            </div>
          )}
          {campaign.note && <div className="note-box">{campaign.note}</div>}
        </div>
        <button className="save-button" onClick={onSave} disabled={saved}>
          {saved ? <CheckCircle2 size={18} /> : <Save size={18} />}
          {saved ? 'Saved locally' : 'Save campaign'}
        </button>
      </div>

      <div className="results-grid upgraded-grid">
        <article className="panel output-card reveal-up full-span-two">
          <div className="card-title-row">
            <Image size={21} />
            <h3>Generated Advertising Creatives</h3>
          </div>
          <div className="creative-assets-grid">
            {assets.square_ad_url && (
              <div className="asset-card">
                <img src={getAssetUrl(assets.square_ad_url)} alt="Square ad" className="creative-image" />
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '10px' }}>
                  <p style={{ margin: 0 }}>Square layout</p>
                  <button onClick={() => handleDownload(getAssetUrl(assets.square_ad_url), 'square-ad.png')} className="secondary-button" style={{ padding: '6px 12px', fontSize: '12px' }}>
                    Download
                  </button>
                </div>
              </div>
            )}
            {assets.portrait_post_url && (
              <div className="asset-card">
                <img src={getAssetUrl(assets.portrait_post_url)} alt="Portrait post" className="creative-image" />
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '10px' }}>
                  <p style={{ margin: 0 }}>Portrait layout</p>
                  <button onClick={() => handleDownload(getAssetUrl(assets.portrait_post_url), 'portrait-ad.png')} className="secondary-button" style={{ padding: '6px 12px', fontSize: '12px' }}>
                    Download
                  </button>
                </div>
              </div>
            )}
            {assets.video_url && (
              <div className="asset-card" style={{ gridColumn: '1 / -1' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' }}>
                  <Video size={18} color="#facc15" />
                  <h4 style={{ margin: 0 }}>Auto-Generated Video Storyboard</h4>
                </div>
                {/* Replaced img tag with a proper HTML5 video tag for LTX-Video mp4 support */}
                <video 
                  src={getAssetUrl(assets.video_url)} 
                  autoPlay 
                  loop 
                  muted 
                  playsInline 
                  className="creative-image" 
                  style={{ maxHeight: '400px', objectFit: 'contain', width: '100%', backgroundColor: '#0f172a', borderRadius: '18px' }} 
                />
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '10px' }}>
                  <p style={{ margin: 0 }}>LTX AI Video (MP4)</p>
                  <button onClick={() => handleDownload(getAssetUrl(assets.video_url), 'video-ad.mp4')} className="secondary-button" style={{ padding: '6px 12px', fontSize: '12px' }}>
                    Download Video
                  </button>
                </div>
              </div>
            )}
          </div>
          <div className="sub-grid two-mini-cards">
            <div className="mini-card">
              <h4>Image idea</h4>
              <p>{campaign.image_idea}</p>
            </div>
            <div className="mini-card">
              <h4>Design direction</h4>
              <p>{campaign.design_direction}</p>
            </div>
          </div>
          <h4>Image prompt</h4>
          <p className="prompt-box">{campaign.image_prompt}</p>
        </article>

        <article className="panel output-card reveal-up">
          <div className="card-title-row">
            <Target size={21} />
            <h3>Advertising Copy</h3>
            <button onClick={() => copyToClipboard([campaign.ad_headline, campaign.ad_subheadline, campaign.ad_body, campaign.call_to_action].join('\n'))}><Copy size={16} /></button>
          </div>
          <h4>{campaign.ad_headline}</h4>
          <p className="ad-subheadline">{campaign.ad_subheadline}</p>
          <p>{campaign.ad_body}</p>
          <div className="overlay-list">
            {(campaign.image_overlay_text || []).map((item, index) => <span key={index}>{item}</span>)}
          </div>
          <div className="cta-pill">{campaign.call_to_action}</div>
        </article>

        <article className="panel output-card reveal-up">
          <div className="card-title-row">
            <Sparkles size={21} />
            <h3>Social Content</h3>
            <button onClick={() => copyToClipboard(campaign.social_caption)}><Copy size={16} /></button>
          </div>
          <h4>{campaign.social_hook}</h4>
          <p className="social-short">{campaign.social_post_short}</p>
          <p>{campaign.social_caption}</p>
          <div className="tag-list">
            {(campaign.hashtags || []).map((tag) => <span key={tag}>{tag}</span>)}
          </div>
        </article>

        <article className="panel output-card large-card reveal-up">
          <div className="card-title-row">
            <Mail size={21} />
            <h3>Sales Email</h3>
            <button onClick={() => copyToClipboard(campaign.sales_email_body)}><Copy size={16} /></button>
          </div>
          <h4>{campaign.sales_email_subject}</h4>
          <p className="preserve-lines">{campaign.sales_email_body}</p>
        </article>

        <article className="panel output-card reveal-up">
          <div className="card-title-row">
            <Video size={21} />
            <h3>Video Storyboard</h3>
          </div>
          <ol className="storyboard-list">
            {(campaign.video_storyboard || []).map((scene, index) => <li key={index}>{scene}</li>)}
          </ol>
        </article>

        <article className="panel output-card reveal-up">
          <div className="card-title-row">
            <CalendarDays size={21} />
            <h3>Content Calendar</h3>
          </div>
          <ul className="calendar-list">
            {(campaign.content_calendar || []).map((item, index) => <li key={index}>{item}</li>)}
          </ul>
        </article>

        <article className="panel output-card score-card reveal-up">
          <div className="score-circle">
            <span>{evaluation.overall || 0}</span>
            <small>Overall</small>
          </div>
          <ScoreMeter label="Relevance" value={evaluation.relevance} />
          <ScoreMeter label="Creativity" value={evaluation.creativity} />
          <ScoreMeter label="Clarity" value={evaluation.clarity} />
          <ScoreMeter label="Brand fit" value={evaluation.brand_fit} />
          <ScoreMeter label="Conversion" value={evaluation.conversion_potential} />
          <ScoreMeter label="Ethical safety" value={evaluation.ethical_safety} />
        </article>
      </div>

      <article className="panel output-card full-width reveal-up">
        <div className="card-title-row">
          <Lightbulb size={21} />
          <h3>Research Notes</h3>
        </div>
        <div className="research-grid">
          <div className="tip-card"><strong>Generation approach</strong><p>{research.generation_approach}</p></div>
          <div className="tip-card"><strong>Persuasion framework</strong><p>{research.persuasion_framework}</p></div>
          <div className="tip-card"><strong>Why this should work</strong><p>{research.why_this_should_work}</p></div>
          <div className="tip-card"><strong>Testing recommendation</strong><p>{research.testing_recommendation}</p></div>
          <div className="tip-card"><strong>Risks and limitations</strong><p>{research.risks_and_limitations}</p></div>
        </div>
      </article>

      <article className="panel output-card full-width reveal-up">
        <h3>Improvement Tips</h3>
        <div className="tips-grid">
          {(campaign.improvement_tips || []).map((tip, index) => <div key={index} className="tip-card">{tip}</div>)}
        </div>
      </article>
    </section>
  );
}

export default ResultDashboard;