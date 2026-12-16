import { ArrowRight, Image, Mail, Megaphone, SearchCheck, Video } from 'lucide-react';

const cards = [
  { icon: Megaphone, title: 'Ad copy', text: 'Headlines, subheadlines, CTA, and social post copy.' },
  { icon: Image, title: 'Graphic posts', text: 'Auto-rendered creative previews for square and portrait formats.' },
  { icon: Mail, title: 'Sales content', text: 'Sales email and product messaging ready for testing.' },
  { icon: SearchCheck, title: 'Research notes', text: 'AI rationale, persuasion framework, and testing suggestions.' },
  { icon: Video, title: 'Storyboard', text: 'Simple ad-video concept for cross-channel promotion.' },
];

function Hero() {
  return (
    <section className="hero-section">
      <div className="hero-copy">
        <div className="glow-tag">AI + Marketing + Visual Ad Generation</div>
        <h2>Generate research-ready content, ad copy, and graphical post previews.</h2>
        <p>
          This upgraded thesis prototype is focused on the core research question: how AI can generate better marketing content,
          persuasive ad structures, and visually usable post concepts from a structured business brief.
        </p>
        <a href="#generator" className="hero-button">
          Start generating <ArrowRight size={18} />
        </a>
      </div>

      <div className="hero-visual" aria-label="Animated marketing dashboard preview">
        <div className="orb orb-one" />
        <div className="orb orb-two" />
        <div className="dashboard-card main-creative-card">
          <div className="creative-topline" />
          <div className="creative-product">
            <span>AD</span>
          </div>
          <div className="metric-row">
            <span>Ad quality</span>
            <strong>91%</strong>
          </div>
          <div className="metric-row">
            <span>Conversion score</span>
            <strong>87%</strong>
          </div>
        </div>
        <div className="floating-card floating-left">Square + Portrait Creative</div>
        <div className="floating-card floating-right">Research notes ready</div>
      </div>

      <div className="feature-grid feature-grid-five">
        {cards.map(({ icon: Icon, title, text }) => (
          <article className="feature-card" key={title}>
            <Icon size={22} />
            <h3>{title}</h3>
            <p>{text}</p>
          </article>
        ))}
      </div>
    </section>
  );
}

export default Hero;
