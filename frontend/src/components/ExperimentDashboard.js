import { Award, BarChart3, FlaskConical } from 'lucide-react';

function VariantCard({ variant, selected, winner, onSelect }) {
  const score = variant.evaluation?.overall || 0;
  return (
    <article className={`variant-card ${selected ? 'selected' : ''}`}>
      <div className="variant-topline">
        <span className="strategy-badge">{variant.prompt_strategy}</span>
        {winner && <span className="winner-badge"><Award size={14} /> Winner</span>}
      </div>
      <h3>{variant.ad_headline}</h3>
      <p>{variant.ad_subheadline}</p>
      <div className="mini-score-row">
        <span>Overall AI score</span>
        <strong>{score}%</strong>
      </div>
      <div className="score-track compact-track">
        <div className="score-fill" style={{ width: `${score}%` }} />
      </div>
      <div className="variant-metrics">
        <span>Creativity {variant.evaluation?.creativity || 0}%</span>
        <span>Conversion {variant.evaluation?.conversion_potential || 0}%</span>
        <span>Ethics {variant.evaluation?.ethical_safety || 0}%</span>
      </div>
      <button className="variant-button" onClick={() => onSelect(variant)}>
        Preview this variant
      </button>
    </article>
  );
}

function ExperimentDashboard({ experiment, selectedCampaignId, onSelectVariant }) {
  if (!experiment) return null;

  return (
    <section className="panel experiment-panel reveal-up">
      <div className="experiment-header">
        <div>
          <p className="eyebrow">Prompt Strategy Experiment</p>
          <h2>A/B comparison of AI-generated marketing variants</h2>
          <p>{experiment.methodology_note}</p>
        </div>
        <div className="experiment-winner-card">
          <FlaskConical size={20} />
          <span>Best strategy</span>
          <strong>{experiment.winner_strategy}</strong>
        </div>
      </div>

      <div className="comparison-summary">
        <BarChart3 size={20} />
        <p>{experiment.comparison_summary}</p>
      </div>

      <div className="variant-grid">
        {(experiment.variants || []).map((variant) => (
          <VariantCard
            key={variant.id}
            variant={variant}
            selected={selectedCampaignId === variant.id}
            winner={experiment.winner_id === variant.id}
            onSelect={onSelectVariant}
          />
        ))}
      </div>
    </section>
  );
}

export default ExperimentDashboard;
