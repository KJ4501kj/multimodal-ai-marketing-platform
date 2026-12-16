import { useEffect, useState } from 'react';
import Header from './components/Header';
import Hero from './components/Hero';
import GeneratorForm, { initialForm } from './components/GeneratorForm';
import ResultDashboard from './components/ResultDashboard';
import SavedCampaigns from './components/SavedCampaigns';
import ExperimentDashboard from './components/ExperimentDashboard';
import FeedbackPanel from './components/FeedbackPanel';
import AuthPage from './components/AuthPage';
import { fetchCampaigns, generateCampaign, generateExperiment, saveCampaign } from './services/api';

function App() {
  const [authed, setAuthed] = useState(false);
  const [form, setForm] = useState(initialForm);
  const [campaign, setCampaign] = useState(null);
  const [experiment, setExperiment] = useState(null);
  const [campaigns, setCampaigns] = useState([]);
  const [loading, setLoading] = useState(false);
  const [loadingMode, setLoadingMode] = useState('');
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    loadSavedCampaigns();
  }, []);

  async function loadSavedCampaigns() {
    try {
      const data = await fetchCampaigns();
      setCampaigns(data.campaigns || []);
    } catch (err) {
      setCampaigns([]);
    }
  }

  function scrollToResults() {
    window.setTimeout(() => {
      document.querySelector('.results-layout, .experiment-panel')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 150);
  }

  async function handleGenerate(event) {
    event.preventDefault();
    setLoading(true);
    setLoadingMode('single');
    setError('');
    setSaved(false);
    setExperiment(null);

    try {
      const generated = await generateCampaign(form);
      setCampaign(generated);
      scrollToResults();
    } catch (err) {
      setError('Could not generate campaign. Please check if the backend is running on port 8000.');
    } finally {
      setLoading(false);
      setLoadingMode('');
    }
  }

  async function handleExperiment() {
    setLoading(true);
    setLoadingMode('experiment');
    setError('');
    setSaved(false);

    try {
      const generatedExperiment = await generateExperiment(form);
      setExperiment(generatedExperiment);
      const winner = generatedExperiment.variants?.find((item) => item.id === generatedExperiment.winner_id) || generatedExperiment.variants?.[0];
      setCampaign(winner || null);
      scrollToResults();
    } catch (err) {
      setError('Could not run prompt experiment. Please check if the backend is running on port 8000.');
    } finally {
      setLoading(false);
      setLoadingMode('');
    }
  }

  function handleSelectVariant(variant) {
    setCampaign(variant);
    setSaved(false);
    document.querySelector('.results-layout')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  async function handleSave() {
    if (!campaign) return;
    try {
      await saveCampaign(campaign);
      setSaved(true);
      await loadSavedCampaigns();
    } catch (err) {
      setError('Could not save campaign locally. Please check the backend terminal.');
    }
  }

  if (!authed) {
    return <AuthPage onAuth={() => setAuthed(true)} />;
  }

  return (
    <main className="app-shell">
      <div className="animated-bg" />
      <Header />
      <Hero />

      {error && <div className="error-banner">{error}</div>}

      <div className="main-grid">
        <GeneratorForm
          form={form}
          setForm={setForm}
          loading={loading}
          loadingMode={loadingMode}
          onGenerate={handleGenerate}
          onExperiment={handleExperiment}
        />
        <SavedCampaigns campaigns={campaigns} />
      </div>

      <ExperimentDashboard experiment={experiment} selectedCampaignId={campaign?.id} onSelectVariant={handleSelectVariant} />
      <ResultDashboard campaign={campaign} onSave={handleSave} saved={saved} />
      <FeedbackPanel campaign={campaign} />

      <footer className="footer-note">
        Built for a bachelor thesis prototype: AI-based generation, prompt strategy comparison, and evaluation of marketing content packages.
      </footer>
    </main>
  );
}

export default App;
