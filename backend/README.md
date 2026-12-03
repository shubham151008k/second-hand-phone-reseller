# PhoneFair chatbot backend

A tiny backend for the PhoneFair AI chatbot. It holds your Gemini API key
**server-side** and answers chat questions through Gemini, so nobody using the
website ever has to paste a key — and the key never appears in the website's
code, where anyone could copy it.

## How it works

- The website's chatbot sends `POST /api/chat` with `{ message, context }`.
- This backend adds a system prompt about PhoneFair, calls Gemini
  (`gemini-3.5-flash-lite`), and returns `{ reply }`.
- The key comes only from the environment variable `GEMINI_API_KEY`.
  It is never in any file here.

## Option A — Deploy on Vercel (recommended, free)

You already use Vercel for the OJT demo, so this is the same flow.

1. From this folder, run:
   ```bash
   npm i -g vercel
   vercel
   ```
   (First run asks a few questions; accept the defaults.)
2. In the Vercel dashboard, open this project → **Settings →
   Environment Variables** → add:
   - Name: `GEMINI_API_KEY`
   - Value: your Gemini API key from Google AI Studio
3. Redeploy (Vercel does this when you save the variable, or run
   `vercel --prod` again).
4. Your backend is live at `https://<your-project>.vercel.app`.
   Test it:
   ```bash
   curl -X POST https://<your-project>.vercel.app/api/chat \
     -H "Content-Type: application/json" \
     -d '{"message":"What is a fair price for an iPhone 13?"}'
   ```
5. On the PhoneFair site, open the chatbot → Settings → **Backend URL**
   and paste `https://<your-project>.vercel.app`. From then on, the
   chatbot uses the backend — no key needed from anyone viewing the site.

## Option B — Run locally (for testing)

```bash
GEMINI_API_KEY=your_key_here node server.js
```

Then in another terminal:

```bash
curl -X POST http://localhost:3000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"What is a fair price for an iPhone 13?"}'
```

## Files

- `api/chat.js` — the Vercel serverless function (`POST /api/chat`).
- `server.js` — the same logic as a plain Node server for local testing.
- `vercel.json` — Vercel function settings.
- `.env.example` — the only variable you need (`GEMINI_API_KEY`).
- `package.json` — no dependencies at all (uses Node's built-in `fetch`).

## Security notes

- Never put the real key in a file, a screenshot, or the website's code.
  Anyone who can read it can spend it.
- If a key ever leaks, delete it in Google AI Studio and make a new one —
  do not just stop using it.
