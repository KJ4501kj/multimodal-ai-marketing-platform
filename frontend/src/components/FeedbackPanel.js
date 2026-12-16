import { useState } from 'react';
import { MessageSquareText, Send } from 'lucide-react';
import { submitFeedback } from '../services/api';

function FeedbackPanel({ campaign }) {
  const [rating, setRating] = useState('5');
  const [text, setText] = useState('');
  const [status, setStatus] = useState('');

  if (!campaign) return null;

  async function handleSubmit(event) {
    event.preventDefault();
    setStatus('Saving feedback...');

    try {
      await submitFeedback({
        campaign_id: campaign.id,
        user_rating: Number(rating),
        feedback_text: text,
        prompt_strategy: campaign.prompt_strategy,
      });
      setStatus('Feedback saved locally. You can use this later for thesis evaluation.');
      setText('');
    } catch (err) {
      setStatus('Could not save feedback. Please check the backend terminal.');
    }
  }

  return (
    <section className="panel feedback-panel reveal-up">
      <div className="card-title-row">
        <MessageSquareText size={21} />
        <h3>Human Feedback for Thesis Evaluation</h3>
      </div>
      <p className="feedback-intro">
        Save a simple human rating for the selected campaign. Later, you can compare human ratings with AI evaluation scores.
      </p>
      <form className="feedback-form" onSubmit={handleSubmit}>
        <label>
          Overall human rating
          <select value={rating} onChange={(event) => setRating(event.target.value)}>
            <option value="5">5 - Very good</option>
            <option value="4">4 - Good</option>
            <option value="3">3 - Average</option>
            <option value="2">2 - Weak</option>
            <option value="1">1 - Poor</option>
          </select>
        </label>
        <label>
          Feedback note
          <textarea
            value={text}
            onChange={(event) => setText(event.target.value)}
            placeholder="Example: The headline is strong, but the visual could be more product-focused."
            rows="3"
          />
        </label>
        <button className="primary-button" type="submit">
          <Send size={18} /> Save feedback
        </button>
      </form>
      {status && <div className="note-box">{status}</div>}
    </section>
  );
}

export default FeedbackPanel;
