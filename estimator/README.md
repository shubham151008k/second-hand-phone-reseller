# Used Phone Price Estimator

Predict a second-hand phone's fair price from its age and storage.

## The formula we learn

```
price = 28,380 - 892 x age_months + 71 x storage_gb
```

- Every extra month of age drops the price by about **Rs 892**
- Every extra GB of storage adds about **Rs 71**
- A new phone (0 months, 0 GB in the formula) starts near Rs 28,380

Example: 12 months old, 128 GB → **Rs 26,783**

## The two methods (this is the key part)

| | Method 1: Normal Equation | Method 2: Gradient Descent |
|---|---|---|
| How it works | One direct maths formula: `w = (X^T X)^-1 X^T y` | Starts at 0, takes 5000 small steps downhill to reduce error |
| Speed | Instant, exact | Slower, step-by-step |
| Needs | Matrix inverse | Learning rate (0.05 here) + scaling |

**Result — they agree:**
- Normal Equation: `price = 28379.96 - 892.41 x age + 71.19 x storage`
- Gradient Descent: `price = 28379.96 - 892.41 x age + 71.19 x storage`
- Difference: less than 1 paisa. Test error (6 unseen phones): RMSE Rs 1,340, MAE Rs 1,072 — identical for both.

**Why they agree:** both minimise the same error — the sum of squared differences between predicted and actual prices. One solves that minimisation directly, the other walks to it. Same target, same answer.

## How to run

```bash
python estimator.py
python estimator.py --age 12 --storage 128
python estimator.py --age 6 --storage 256
```

Needs only Python + numpy (`pip install numpy`). No sklearn needed.

## Files

- `phones.csv` — 30 past sales (age, storage, price). First 24 train, last 6 test.
- `estimator.py` — reads the CSV, learns both ways, compares, predicts.

## One-line answers for judges

- *What did you build?* A program that learns a price formula from past phone sales.
- *Why two methods?* To check the answer — if two different maths routes give the same formula, we can trust it.
- *Why do they agree?* Both minimise the same squared error, so they land on the same best line.
- *What if they disagreed?* That would mean a bug, bad scaling, or gradient descent not run long enough.
- *Limitation?* Only age and storage are used — brand, condition and battery health would make it better, but the problem only gives these two.
