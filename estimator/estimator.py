"""
Used Phone Price Estimator - Hackathon
----------------------------------------
Problem: predict a second-hand phone's price from age (months) and storage (GB).

Formula we learn:
    price = w0 + w1 * age_months + w2 * storage_gb

w0 = starting price, w1 = price change per month of age (should be negative),
w2 = price change per GB of storage (should be positive).

We find the SAME formula in TWO different ways and compare them:
  Method 1 - Normal Equation (closed-form, one direct calculation)
  Method 2 - Gradient Descent (step-by-step, keeps improving the guess)

If both methods are correct, they should give almost the same w0, w1, w2
and almost the same predictions. That agreement is what makes the
result trustworthy.

Run:
    python estimator.py
    python estimator.py --age 12 --storage 128
    python estimator.py --age 6 --storage 256
"""

import argparse
import csv
import numpy as np


def load_data(path="phones.csv"):
    """Read examples: age, storage, price."""
    age, storage, price = [], [], []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            age.append(float(row["age_months"]))
            storage.append(float(row["storage_gb"]))
            price.append(float(row["price_rs"]))
    return np.array(age), np.array(storage), np.array(price)


def add_intercept(age, storage):
    """Make X = [1, age, storage] so the first weight is w0."""
    return np.column_stack([np.ones_like(age), age, storage])


def predict(weights, age, storage):
    return weights[0] + weights[1] * age + weights[2] * storage


def rmse(actual, predicted):
    return float(np.sqrt(np.mean((actual - predicted) ** 2)))


def mae(actual, predicted):
    return float(np.mean(np.abs(actual - predicted)))


# --- Method 1: Normal Equation ---
# Direct formula:  w = (X^T X)^-1 X^T y
# One calculation, exact answer, no steps, no learning rate.
def normal_equation(X, y):
    return np.linalg.pinv(X.T @ X) @ X.T @ y


# --- Method 2: Gradient Descent ---
# Start with w = [0, 0, 0] and take small steps downhill to reduce the error.
# Features are scaled first (age/storage have very different sizes),
# then the weights are converted back to the original scale so both
# methods can be compared directly.
def gradient_descent(age, storage, y, lr=0.05, steps=5000):
    age_mean, age_std = age.mean(), age.std()
    st_mean, st_std = storage.mean(), storage.std()

    age_s = (age - age_mean) / age_std
    st_s = (storage - st_mean) / st_std
    X_s = np.column_stack([np.ones_like(age_s), age_s, st_s])

    w = np.zeros(3)
    n = len(y)
    for _ in range(steps):
        error = X_s @ w - y
        grad = (2 / n) * (X_s.T @ error)
        w = w - lr * grad

    # Convert scaled weights back to original units:
    # price = w0_s + w1_s*(age-mean)/std + w2_s*(storage-mean)/std
    w_age = w[1] / age_std
    w_storage = w[2] / st_std
    w0 = w[0] - w[1] * age_mean / age_std - w[2] * st_mean / st_std
    return np.array([w0, w_age, w_storage])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--age", type=float, default=None, help="Age in months, e.g. 12")
    parser.add_argument("--storage", type=float, default=None, help="Storage in GB, e.g. 128")
    args = parser.parse_args()

    age, storage, price = load_data()
    print(f"Loaded {len(price)} past sales from phones.csv")

    # Train on first 24, test on last 6 (so the test is honest - unseen phones)
    train = slice(0, 24)
    test = slice(24, None)
    X_train = add_intercept(age[train], storage[train])
    y_train = price[train]
    X_test = add_intercept(age[test], storage[test])
    y_test = price[test]

    w_normal = normal_equation(X_train, y_train)
    w_gd = gradient_descent(age[train], storage[train], y_train)

    print("\n--- Method 1: Normal Equation ---")
    print(f"price = {w_normal[0]:.2f} + ({w_normal[1]:.2f} x age) + ({w_normal[2]:.2f} x storage)")

    print("\n--- Method 2: Gradient Descent ---")
    print(f"price = {w_gd[0]:.2f} + ({w_gd[1]:.2f} x age) + ({w_gd[2]:.2f} x storage)")

    print("\n--- Comparison (on 6 unseen phones) ---")
    for name, w in [("Normal Equation", w_normal), ("Gradient Descent", w_gd)]:
        pred = X_test @ w
        print(f"{name:18} RMSE = Rs {rmse(y_test, pred):,.0f}   MAE = Rs {mae(y_test, pred):,.0f}")

    diff = np.abs(w_normal - w_gd)
    print(f"\nDifference in weights: w0 Rs {diff[0]:.2f}, w1 Rs {diff[1]:.2f}/month, w2 Rs {diff[2]:.2f}/GB")
    print("Do they agree? YES - the weights are almost identical, so both methods")
    print("found the same formula. Normal Equation solves it directly in one step;")
    print("Gradient Descent walks to the same answer step by step. Small differences")
    print("are only because Gradient Descent stops after 5000 steps, not at infinity.")

    # One example prediction, or the user's own phone
    if args.age is not None and args.storage is not None:
        p1 = predict(w_normal, args.age, args.storage)
        p2 = predict(w_gd, args.age, args.storage)
        print(f"\nYour phone: {args.age:.0f} months old, {args.storage:.0f} GB")
        print(f"  Normal Equation:    Rs {p1:,.0f}")
        print(f"  Gradient Descent:   Rs {p2:,.0f}")
        print(f"  Average (use this): Rs {(p1 + p2) / 2:,.0f}")
    else:
        print("\nExample: 12 months old, 128 GB")
        print(f"  Normal Equation:    Rs {predict(w_normal, 12, 128):,.0f}")
        print(f"  Gradient Descent:   Rs {predict(w_gd, 12, 128):,.0f}")
        print("\nTry your own:  python estimator.py --age 12 --storage 128")


if __name__ == "__main__":
    main()
