import { FlaskConical, WandSparkles } from 'lucide-react';

const initialForm = {
  brand_name: 'LuminaCo',
  product_name: 'Glow Bottle',
  product_description:
    'A reusable smart water bottle that reminds busy students and young professionals to drink water during the day. It has a clean design and soft LED reminders.',
  target_audience: 'Students and young professionals who want healthier daily habits',
  campaign_goal: 'Increase product awareness and online sales',
  tone: 'Modern, friendly and motivating',
  platform: 'Instagram',
  language: 'English',
  special_offer: '15% launch discount for the first week',
  key_benefits: 'Hydration reminders, premium design, daily habit support, reusable and eco-friendly',
  desired_visual_style: 'Premium modern social ad with gradients and clean typography',
  competitor_or_reference: 'Apple-style cleanliness mixed with a youthful wellness brand',
  generation_strategy: 'Balanced',
  // Advanced video controls - Expanded initial value to support extended baseline matching
  video_duration: 30,
  video_fps: 12,
};

function GeneratorForm({ form, setForm, loading, loadingMode, onGenerate, onExperiment }) {
  const update = (event) => {
    const { name, value } = event.target;
    const parsedValue = (name === 'video_duration' || name === 'video_fps') ? Number(value) : value;
    setForm((current) => ({ ...current, [name]: parsedValue }));
  };

  const resetDemo = () => setForm(initialForm);

  return (
    <section id="generator" className="panel generator-panel">
      <div className="section-heading">
        <p className="eyebrow">Research Input Brief</p>
        <h2>Generate one campaign or run a prompt experiment</h2>
        <p>
          Use single generation for a normal campaign, or run the A/B experiment to compare AIDA, PAS, and benefit-focused prompt strategies. Goal and Tone now directly guide the image prompt, visual mood, layout, colors, and CTA direction.
        </p>
      </div>

      <form className="generator-form" onSubmit={onGenerate}>
        <div className="form-grid two-columns">
          <label>
            Brand name
            <input name="brand_name" value={form.brand_name} onChange={update} required />
          </label>
          <label>
            Product name
            <input name="product_name" value={form.product_name} onChange={update} required />
          </label>
        </div>

        <label>
          Product description
          <textarea name="product_description" value={form.product_description} onChange={update} rows="4" required />
        </label>

        <div className="form-grid two-columns">
          <label>
            Target audience
            <textarea name="target_audience" value={form.target_audience} onChange={update} rows="3" required />
          </label>
          <label>
            Key benefits
            <textarea name="key_benefits" value={form.key_benefits} onChange={update} rows="3" />
          </label>
        </div>

        <div className="form-grid two-columns">
          <label>
            Special offer
            <textarea name="special_offer" value={form.special_offer} onChange={update} rows="3" />
          </label>
          <label>
            Desired visual style
            <textarea name="desired_visual_style" value={form.desired_visual_style} onChange={update} rows="3" />
          </label>
        </div>

        <label>
          Competitor or reference style (optional)
          <input name="competitor_or_reference" value={form.competitor_or_reference} onChange={update} />
        </label>

        <div className="form-grid four-columns">
          <label>
            Strategy for single generation
            <select name="generation_strategy" value={form.generation_strategy} onChange={update}>
              <option>Balanced</option>
              <option>AIDA</option>
              <option>PAS</option>
              <option>Benefit-Focused</option>
              <option>Trust-Focused</option>
            </select>
          </label>
          <label>
            Goal
            <select name="campaign_goal" value={form.campaign_goal} onChange={update}>
              <option>Increase product awareness and online sales</option>
              <option>Generate leads</option>
              <option>Launch a new product</option>
              <option>Improve brand trust</option>
              <option>Promote a discount campaign</option>
            </select>
          </label>
          <label>
            Tone
            <select name="tone" value={form.tone} onChange={update}>
              <option>Modern, friendly and motivating</option>
              <option>Professional and trustworthy</option>
              <option>Luxury and elegant</option>
              <option>Funny and casual</option>
              <option>Emotional and storytelling</option>
            </select>
          </label>
          <label>
            Platform
            <select name="platform" value={form.platform} onChange={update}>
              <option>Instagram</option>
              <option>LinkedIn</option>
              <option>TikTok</option>
              <option>Facebook</option>
              <option>Email Campaign</option>
            </select>
          </label>
        </div>

        {/* Video Control Sliders - Max upper boundary scaled out from 12s to 60s */}
        <div className="form-grid two-columns">
          <label>
            Target Video Duration: {form.video_duration} Seconds
            <input type="range" name="video_duration" min="2" max="60" value={form.video_duration} onChange={update} style={{ cursor: 'pointer' }} />
          </label>
          <label>
            Video Framerate: {form.video_fps} FPS
            <input type="range" name="video_fps" min="8" max="24" value={form.video_fps} onChange={update} style={{ cursor: 'pointer' }} />
          </label>
        </div>

        <div className="form-grid two-columns">
          <label>
            Language
            <select name="language" value={form.language} onChange={update}>
              <option>English</option>
              <option>German</option>
              <option>Simple English</option>
            </select>
          </label>
          <div className="research-info-box">
            <strong>Smart visual logic:</strong> the selected Goal controls the ad purpose, and the selected Tone controls mood, colors, typography, lighting, and style.
          </div>
        </div>

        <div className="form-actions">
          <button type="button" className="secondary-button" onClick={resetDemo} disabled={loading}>
            Reset demo data
          </button>
          <button type="button" className="secondary-button experiment-button" onClick={onExperiment} disabled={loading}>
            <FlaskConical size={18} />
            {loading && loadingMode === 'experiment' ? 'Running experiment...' : 'Run A/B prompt experiment'}
          </button>
          <button type="submit" className="primary-button" disabled={loading}>
            <WandSparkles size={18} />
            {loading && loadingMode === 'single' ? 'Generating campaign...' : 'Generate one campaign'}
          </button>
        </div>
      </form>
    </section>
  );
}

export { initialForm };
export default GeneratorForm;