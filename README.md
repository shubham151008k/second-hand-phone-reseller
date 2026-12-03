# PhoneFair — Used Phone Price Estimator

**A fair price for every used phone.**

PhoneFair is a solo hackathon project (deadline 4 Dec 2026). Given past phone
sales — age, storage, selling price — it learns a formula that predicts a
fair price for a new listing, finds that formula in **two different ways**,
and shows whether and why they agree. Around the model sits a 20-phone
marketplace with real Dec 2026 Indian resale prices.

## The model

Learned from 30 past sales (first 24 train, last 6 test):

```
price = 28,380 − 892 × age (months) + 71 × storage (GB)
```

- **Method 1 — Normal Equation** (closed-form solution).
- **Method 2 — Gradient Descent** (5,000 steps). The two agree to under ₹1.
- **Test on 6 unseen phones:** RMSE ₹1,340, MAE ₹1,072.

Both methods minimise the same squared error — one solves it directly, the
other walks to it. Same target, same answer. Only NumPy is needed; no
scikit-learn.

## The marketplace

20 listings with **real Dec 2026 Indian resale prices** from OLX and Cashify,
shown as a range by condition (like-new / good / worn) with the source next to
each price. Fair price = middle of the observed range. Example: iPhone 13
128GB in good condition, fair ~₹30,750 (market ₹22,000–₹39,500; Cashify
refurbished Good ₹31,599).

Features: Fair Deal checker, compare two phones, price range (± ₹1,072),
price-vs-age graph, sell-your-phone form, search / filter / sort, favourites,
price alerts, contact seller, recently viewed, 20 brands with brand photos,
brand & model pricing, 4-photo galleries per phone, shareable estimate links,
live retraining when you add a sale, and a PhoneFair AI chatbot.

Honest notes: real prices are ranges, not single numbers; sellers rarely
state exact age, so there is no fake age-based price curve. The brand
adjustment (e.g. Apple +₹15,000, Samsung +₹6,000, Xiaomi baseline) is a
stated adjustment, not learned from the data.

## Repo layout

```
estimator/        Python model: estimator.py, phones.csv, README.md, build_deck.py
backend/          Tiny Gemini chatbot backend (Vercel serverless + local server)
```

- `estimator/` — run it with `cd estimator && python estimator.py`.
  It prints both methods, the comparison, and the 6-phone test results.
- `backend/` — holds the Gemini API key server-side so the chatbot works
  without anyone pasting a key. See `backend/README.md` for the Vercel
  setup. The key is never in this repo.
- The pitch deck (`hackathon-pitch.pptx`, 6 slides) and the live PhoneFair
  marketplace site are not in this push — the deck is a binary file and the
  site is hosted separately. Both are part of the project; the deck is added
  from a local checkout with regular `git`.

## Tech

Python 3 (standard library + NumPy) for the model; the marketplace is a
single-page HTML/CSS/JS app; the chatbot backend is Node with no
dependencies (uses built-in `fetch`), calling Gemini `gemini-3.5-flash-lite`.
