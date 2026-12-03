// PhoneFair AI chatbot backend — plain Node server (for local use or any host).
// Run:  GEMINI_API_KEY=your_key node server.js
// Then POST http://localhost:3000/api/chat  { message: "..." }
// The key is read ONLY from the environment. It is never written in this file.

import http from "http";

const GEMINI_MODEL = "gemini-3.5-flash-lite";
const GEMINI_URL = `https://generativelanguage.googleapis.com/v1beta/models/${GEMINI_MODEL}:generateContent`;

const SYSTEM_PROMPT = `You are PhoneFair AI, the helpful assistant for PhoneFair, a used-phone price estimator marketplace in India.
PhoneFair learns the fair price of a used phone from 30 past sales with the formula: price = 28380 - 892 x age (months) + 71 x storage (GB), found two ways (Normal Equation and Gradient Descent, 5000 steps) that agree to under Rs 1. Test accuracy on 6 unseen phones: RMSE Rs 1,340, MAE Rs 1,072.
Listings use real Dec 2026 Indian resale prices from OLX and Cashify, shown as a range by condition (like-new / good / worn). Brand adjustments are stated, not learned (e.g. Apple +Rs 15,000, Samsung +Rs 6,000, Xiaomi baseline).
Answer briefly and plainly, in simple words. Never invent a price you were not given; if you do not know a price, say so and suggest using the estimator.`;

const PORT = process.env.PORT || 3000;

const server = http.createServer(async (req, res) => {
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.setHeader("Access-Control-Allow-Methods", "POST, OPTIONS");
  res.setHeader("Access-Control-Allow-Headers", "Content-Type");

  if (req.method === "OPTIONS") return res.writeHead(204).end();
  if (req.url !== "/api/chat" || req.method !== "POST") {
    res.writeHead(404, { "Content-Type": "application/json" });
    return res.end(JSON.stringify({ error: "Use POST /api/chat with { message }." }));
  }

  let body = "";
  req.on("data", (c) => (body += c));
  req.on("end", async () => {
    let parsed = {};
    try {
      parsed = JSON.parse(body || "{}");
    } catch {
      res.writeHead(400, { "Content-Type": "application/json" });
      return res.end(JSON.stringify({ error: "Bad JSON." }));
    }

    const apiKey = process.env.GEMINI_API_KEY;
    if (!apiKey) {
      res.writeHead(500, { "Content-Type": "application/json" });
      return res.end(JSON.stringify({ error: "Server is missing GEMINI_API_KEY." }));
    }
    const message = parsed.message;
    if (!message || typeof message !== "string") {
      res.writeHead(400, { "Content-Type": "application/json" });
      return res.end(JSON.stringify({ error: "Send { message } as a string." }));
    }

    const prompt = parsed.context
      ? `${SYSTEM_PROMPT}\n\nSite context:\n${parsed.context}\n\nUser question: ${message}`
      : `${SYSTEM_PROMPT}\n\nUser question: ${message}`;

    try {
      const r = await fetch(`${GEMINI_URL}?key=${apiKey}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ contents: [{ parts: [{ text: prompt }] }] }),
      });
      const data = await r.json();
      if (!r.ok) {
        res.writeHead(502, { "Content-Type": "application/json" });
        return res.end(JSON.stringify({ error: data?.error?.message || "Gemini request failed." }));
      }
      const reply = (data?.candidates?.[0]?.content?.parts || [])
        .map((p) => p.text || "")
        .join("")
        .trim();
      res.writeHead(200, { "Content-Type": "application/json" });
      return res.end(JSON.stringify({ reply: reply || "Sorry, I could not answer that." }));
    } catch {
      res.writeHead(502, { "Content-Type": "application/json" });
      return res.end(JSON.stringify({ error: "Could not reach Gemini. Try again." }));
    }
  });
});

server.listen(PORT, () => console.log(`PhoneFair chatbot backend on http://localhost:${PORT}`));
