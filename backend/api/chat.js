// PhoneFair AI chatbot backend — Vercel Serverless Function.
// The Gemini API key lives ONLY as an environment variable (GEMINI_API_KEY)
// set in the Vercel dashboard. It is never in this code and never sent to the browser.
// POST /api/chat  { message: string, context?: string }
// -> { reply: string }
//
// Deploy: `vercel` from this folder, then set GEMINI_API_KEY in
// Vercel Dashboard -> Project -> Settings -> Environment Variables.

const GEMINI_MODEL = "gemini-3.5-flash-lite";
const GEMINI_URL = `https://generativelanguage.googleapis.com/v1beta/models/${GEMINI_MODEL}:generateContent`;

const SYSTEM_PROMPT = `You are PhoneFair AI, the helpful assistant for PhoneFair, a used-phone price estimator marketplace in India.
PhoneFair learns the fair price of a used phone from 30 past sales with the formula: price = 28380 - 892 x age (months) + 71 x storage (GB), found two ways (Normal Equation and Gradient Descent, 5000 steps) that agree to under Rs 1. Test accuracy on 6 unseen phones: RMSE Rs 1,340, MAE Rs 1,072.
Listings use real Dec 2026 Indian resale prices from OLX and Cashify, shown as a range by condition (like-new / good / worn). Brand adjustments are stated, not learned (e.g. Apple +Rs 15,000, Samsung +Rs 6,000, Xiaomi baseline).
Answer briefly and plainly, in simple words. Never invent a price you were not given; if you do not know a price, say so and suggest using the estimator.`;

export default async function handler(req, res) {
  // Allow the PhoneFair site (and local testing) to call this endpoint.
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.setHeader("Access-Control-Allow-Methods", "POST, OPTIONS");
  res.setHeader("Access-Control-Allow-Headers", "Content-Type");

  if (req.method === "OPTIONS") return res.status(204).end();
  if (req.method !== "POST") {
    return res.status(405).json({ error: "Use POST with { message }." });
  }

  const apiKey = process.env.GEMINI_API_KEY;
  if (!apiKey) {
    return res.status(500).json({ error: "Server is missing GEMINI_API_KEY." });
  }

  const { message, context } = req.body || {};
  if (!message || typeof message !== "string") {
    return res.status(400).json({ error: "Send { message } as a string." });
  }

  const prompt = context
    ? `${SYSTEM_PROMPT}\n\nSite context:\n${context}\n\nUser question: ${message}`
    : `${SYSTEM_PROMPT}\n\nUser question: ${message}`;

  try {
    const r = await fetch(`${GEMINI_URL}?key=${apiKey}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        contents: [{ parts: [{ text: prompt }] }],
      }),
    });
    const data = await r.json();
    if (!r.ok) {
      return res.status(502).json({
        error: data?.error?.message || "Gemini request failed.",
      });
    }
    const reply = data?.candidates?.[0]?.content?.parts
      ?.map((p) => p.text || "")
      .join("")
      .trim();
    return res.status(200).json({ reply: reply || "Sorry, I could not answer that." });
  } catch (e) {
    return res.status(502).json({ error: "Could not reach Gemini. Try again." });
  }
}
