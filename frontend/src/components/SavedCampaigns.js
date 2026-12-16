import { Archive, Clock } from 'lucide-react';

function SavedCampaigns({ campaigns }) {
  return (
    <section className="panel saved-panel">
      <div className="section-heading compact-heading">
        <p className="eyebrow">Local History</p>
        <h2>Saved campaign packages</h2>
        <p>For now campaigns are stored in a local JSON file. Later, this part can be moved to Supabase.</p>
      </div>

      <div className="saved-list">
        {campaigns.length === 0 ? (
          <div className="saved-empty">
            <Archive size={28} />
            <p>No saved campaigns yet.</p>
          </div>
        ) : (
          campaigns.slice(0, 5).map((campaign) => (
            <article className="saved-item" key={campaign.id}>
              <div>
                <h3>{campaign.campaign_title}</h3>
                <p>{campaign.input?.brand_name} · {campaign.input?.product_name}</p>
              </div>
              <span><Clock size={14} /> {new Date(campaign.created_at).toLocaleDateString()}</span>
            </article>
          ))
        )}
      </div>
    </section>
  );
}

export default SavedCampaigns;
