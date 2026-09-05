import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";
const OCR_SERVICE_URL = import.meta.env.VITE_OCR_SERVICE_URL || "http://localhost:8001";

const backendClient = axios.create({ baseURL: API_BASE_URL });
const ocrClient = axios.create({ baseURL: OCR_SERVICE_URL });

export async function runOcr(file) {
  const formData = new FormData();
  formData.append("file", file);
  const { data } = await ocrClient.post("/api/ocr", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data.extracted_text;
}

export async function evaluateEssay(text) {
  const { data } = await backendClient.post("/api/evaluate", { text });
  return data;
}

export async function downloadReport(text, scores, feedback) {
  const response = await backendClient.post(
    "/api/report",
    { text, scores, feedback },
    { responseType: "blob" }
  );
  const url = window.URL.createObjectURL(new Blob([response.data]));
  const link = document.createElement("a");
  link.href = url;
  link.setAttribute("download", "essay_evaluation_report.pdf");
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.URL.revokeObjectURL(url);
}

/**
 * Fire-and-forget "wake up" pings for both Render free-tier services.
 * Free services spin down after ~15 min idle and take 30-60s to cold-start.
 * Calling this once when the page loads means both are likely warm by the
 * time the user finishes uploading - instead of eating that delay later.
 * Intentionally swallows errors: if a ping fails, the real request will
 * just cold-start normally.
 */
export function wakeServices() {
  backendClient.get("/api/health").catch(() => {});
  ocrClient.get("/health").catch(() => {});
}

export function extractErrorMessage(error) {
  if (error?.response?.data) {
    const data = error.response.data;
    if (data instanceof Blob) return "Something went wrong generating the report.";
    if (typeof data === "string") return data;
    if (data.detail) return data.detail;
  }
  return error?.message || "Something went wrong. Please try again.";
}
