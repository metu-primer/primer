const API_BASE_URL = '/api';

export const searchImages = async (params) => {
  const response = await fetch(`${API_BASE_URL}/predict`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      query: params.query,
      url: [params.folderPath],
      k: params.k,
      selectedIndex: params.selectedIndex,
      selectedDevice: params.selectedDevice,
      threshold: params.threshold,
      language: params.language || 'en',
    }),
  });

  if (!response.ok) {
    throw new Error(`Search failed: ${response.statusText}`);
  }

  return response.json();
};

export const getSettings = async () => {
  const response = await fetch(`${API_BASE_URL}/settings`);

  if (!response.ok) {
    throw new Error(`Failed to get settings: ${response.statusText}`);
  }

  return response.json();
};

export const saveSettings = async (settings) => {
  const response = await fetch(`${API_BASE_URL}/settings`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(settings),
  });

  if (!response.ok) {
    throw new Error(`Failed to save settings: ${response.statusText}`);
  }

  return response.json();
};
