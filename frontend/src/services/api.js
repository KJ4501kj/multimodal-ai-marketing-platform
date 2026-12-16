const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000';

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    },
    ...options,
  });

  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || `Request failed with status ${response.status}`);
  }

  return response.json();
}

export function getAssetUrl(path) {
  if (!path) return '';
  if (path.startsWith('http://') || path.startsWith('https://')) return path;
  return `${API_BASE_URL}${path}`;
}

export async function generateCampaign(payload) {
  return request('/api/generate-campaign', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export async function generateExperiment(payload) {
  return request('/api/generate-experiment', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export async function saveCampaign(campaign) {
  return request('/api/save-campaign', {
    method: 'POST',
    body: JSON.stringify({ campaign }),
  });
}

export async function fetchCampaigns() {
  return request('/api/campaigns');
}

export async function submitFeedback(payload) {
  return request('/api/feedback', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}
