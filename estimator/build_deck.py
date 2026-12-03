"""Rebuild hackathon-pitch.pptx (PhoneFair version) with python-pptx.

Same build approach as the original deck: 13.333 x 7.5 in slides, blank
layout, plain text boxes at fixed positions, default formatting.
Content matches the final PhoneFair site (Dec 2026).

Numbers are verified against estimator.py / phones.csv:
  price = 28,380 - 892 x age (months) + 71 x storage (GB)
  Normal Equation and Gradient Descent (5,000 steps) agree to under Rs 1.
  Test on last 6 sales: RMSE Rs 1,340, MAE Rs 1,072 (identical, both methods).
  Worst test miss Rs 2,524 (29 mo, 256 GB); best miss Rs 126 (25 mo, 64 GB).
Run:  python3 build_deck.py
"""
from pptx import Presentation
from pptx.util import Inches

OUT = "hackathon-pitch.pptx"


def add_text(slide, x, y, w, h, lines):
    """lines: list of paragraphs; each paragraph is a str or a list of runs."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    for i, para in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        runs = [para] if isinstance(para, str) else para
        for text in runs:
            p.add_run().text = text
    return box


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # --- Slide 1: cover -------------------------------------------------
    s = prs.slides.add_slide(blank)
    add_text(s, 0.8, 0.5, 11.0, 0.5, ["HACKATHON  •  SOLO  •  4 DEC 2026"])
    add_text(s, 0.8, 1.3, 11.5, 1.6, ["PhoneFair"])
    add_text(s, 0.8, 3.6, 11.0, 0.8,
             ["A fair price for every used phone. What should a second-hand "
              "phone sell for? Let the computer learn it from past sales."])
    add_text(s, 0.8, 5.0, 11.0, 0.5,
             ["Shubham Kumar  •  Python + NumPy  •  Live demo: estimator.py + PhoneFair site"])
    add_text(s, 0.8, 6.5, 11.0, 0.4,
             ["price = 28,380 − 892 × age + 71 × storage"])

    # --- Slide 2: problem -----------------------------------------------
    s = prs.slides.add_slide(blank)
    add_text(s, 0.8, 0.5, 11.0, 0.6, ["The problem"])
    add_text(s, 0.8, 1.6, 11.5, 4.5, [
        "Anyone buying or selling a second-hand phone wonders: what is a fair price?",
        "Sellers guess too high, buyers offer too low — no trusted number on either side.",
        "Age and storage are the two facts every listing has. Use them.",
        "Goal: learn a formula from past sales that predicts the price of a new "
        "listing — and turn it into a real marketplace: PhoneFair.",
    ])

    # --- Slide 3: formula + brand pricing -------------------------------
    s = prs.slides.add_slide(blank)
    add_text(s, 0.8, 0.5, 11.0, 0.6, ["What the computer learned"])
    add_text(s, 0.8, 1.5, 11.5, 1.0,
             ["price  =  28,380  −  892 × age (months)  +  71 × storage (GB)"])
    add_text(s, 0.8, 2.8, 11.5, 3.5, [
        "Every extra month of age → ₹892 less.",
        "Every extra GB of storage → ₹71 more.",
        "Example: 12 months old, 128 GB → ₹26,783.",
        "Example: 6 months old, 256 GB → ₹41,250.",
        "Brand & model, fairly: 20 companies to pick from. Apple +₹15,000, "
        "Samsung +₹6,000, Xiaomi ₹0, Tecno/Infinix −₹3,500. Model tier adds "
        "more: Ultra/Pro Max +₹3,500, Pro/Plus/Max +₹2,500, Lite/Mini/SE/FE "
        "−₹1,500 — shown as its own line in the price breakdown.",
        "Honest note: the brand adjustment is stated, not learned — the 30 "
        "sales only record age and storage.",
    ])

    # --- Slide 4: two methods -------------------------------------------
    s = prs.slides.add_slide(blank)
    add_text(s, 0.8, 0.5, 11.0, 0.6,
             ["Found in two different ways — and they agree"])
    add_text(s, 0.8, 1.5, 5.8, 4.5, [
        "Method 1 — Normal Equation",
        "One direct formula: w = (XᵀX)⁻¹ Xᵀy. Instant, exact.",
        "price = 28,380 − 892 × age + 71 × storage",
    ])
    add_text(s, 7.0, 1.5, 5.5, 4.5, [
        "Method 2 — Gradient Descent",
        "Starts at zero, takes 5,000 small steps downhill to cut the error.",
        "price = 28,380 − 892 × age + 71 × storage",
    ])
    add_text(s, 0.8, 5.3, 11.5, 1.0,
             ["Difference: less than ₹1.  Why they agree: both minimise the same "
              "squared error — one solves it directly, the other walks to it. "
              "Add your own sale and both methods retrain live — the formula, "
              "chart and every price update."])

    # --- Slide 5: results on unseen phones ------------------------------
    s = prs.slides.add_slide(blank)
    add_text(s, 0.8, 0.5, 11.0, 0.6,
             ["Does it work on phones it has never seen?"])
    add_text(s, 0.8, 1.3, 11.5, 0.6,
             ["Trained on 24 sales, tested on the last 6.  RMSE ₹1,340  •  "
              "MAE ₹1,072 — identical for both methods."])
    add_text(s, 0.8, 2.2, 11.5, 4.5, [
        "21 mo, 128 GB — actual ₹20,100, predicted ₹18,752",
        "33 mo, 128 GB — actual ₹8,900, predicted ₹8,043",
        "17 mo, 256 GB — actual ₹30,100, predicted ₹31,433",
        "25 mo, 64 GB — actual ₹10,500, predicted ₹10,626  (miss only ₹126)",
        "29 mo, 256 GB — actual ₹18,200, predicted ₹20,724  (worst miss: ₹2,524)",
        "35 mo, 128 GB — actual ₹6,500, predicted ₹6,258",
    ])

    # --- Slide 6: live demo + limits ------------------------------------
    s = prs.slides.add_slide(blank)
    add_text(s, 0.8, 0.5, 11.0, 0.6, ["Live demo — PhoneFair"])
    add_text(s, 0.8, 1.5, 11.5, 4.0, [
        "1. Price a phone: move the age slider, pick a company and model — "
        "fair price, price range and the price-vs-age graph update live.",
        "2. Fair Deal checker: type the seller's asking price — Good deal / "
        "Fair / Overpriced by ₹X.",
        "3. Compare two phones side by side — the better deal is named.",
        "4. Marketplace: 12 phones for sale, with real photos per company and "
        "condition — search, filter, sort, favourites, price alerts, contact "
        "seller, recently viewed.",
        "5. Sell your phone: it lists with its fair price and verdict. Add a "
        "sale and both methods retrain live. Share any estimate as a link.",
        "Limits, honestly: the brand adjustment is stated, not learned from "
        "the data. Favourites, price alerts and recently viewed last only "
        "while the page is open. Gallery side/top/bottom views match the "
        "condition, not the brand.",
        "Run:  python estimator.py  —  or  python estimator.py --age 12 --storage 128",
    ])
    add_text(s, 0.8, 6.3, 11.0, 0.6, ["Thank you"])

    prs.save(OUT)
    print(f"Saved {OUT}: {len(prs.slides._sldIdLst)} slides")


if __name__ == "__main__":
    build()
