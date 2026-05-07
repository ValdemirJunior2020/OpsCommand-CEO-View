// /client/src/services/googleSheetApi.js

const GOOGLE_SHEET_API_URL = import.meta.env.VITE_GOOGLE_SHEET_API_URL;

export async function fetchGoogleSheetData(action = "getAllCore") {
  if (!GOOGLE_SHEET_API_URL) {
    throw new Error("Missing VITE_GOOGLE_SHEET_API_URL in /client/.env");
  }

  const url = `${GOOGLE_SHEET_API_URL}?action=${action}`;

  const response = await fetch(url);

  if (!response.ok) {
    throw new Error(`Google Sheet API failed with status ${response.status}`);
  }

  const json = await response.json();

  // IMPORTANT:
  // Your API is returning success:false but still has real data.
  // So we only fail if there is no usable data.
  if (!json.data && !json.rows) {
    throw new Error(json.error || "Google Sheet API returned no usable data.");
  }

  return json;
}

export async function fetchCoreData() {
  const json = await fetchGoogleSheetData("getAllCore");

  return {
    success: true,
    appName: json.app_name || "OpsCommand CEO View",
    source: json.source || "Google Sheet / Apps Script",
    data: json.data || {},
    meta: json.meta || {},
    generatedAt: json.generated_at || new Date().toISOString(),
  };
}