import { BarChart3, Sparkles } from 'lucide-react';

function Header() {
  return (
    <header className="topbar">
      <div className="brand-lockup">
        <div className="logo-mark">
          <Sparkles size={22} />
        </div>
        <div>
          <p className="eyebrow">Bachelor Thesis Prototype</p>
          <h1>AI Marketing Content Assistant</h1>
        </div>
      </div>
      <div className="status-pill">
        <BarChart3 size={16} />
        Campaign intelligence dashboard
      </div>
    </header>
  );
}

export default Header;
