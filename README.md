# A/B Test Analyser — E-Commerce Payment Methods

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32-red)
![Render](https://img.shields.io/badge/Deployed-Render-purple)
![Status](https://img.shields.io/badge/Status-Live-brightgreen)

## Live App
**[View the live app on Render](https://ab-test-ecommerce.onrender.com)**

---

## Project Summary
An interactive A/B test analysis tool built on real Brazilian e-commerce data
(Olist, 94,000 orders). Answers the question:

> *"Does payment method affect conversion rate and average order value —
> and is any difference statistically real or just random chance?"*git add README.md

---

## 🔍 Key Findings

| Metric | Group A (Credit Card) | Group B (Boleto) | Significant? |
|---|---|---|---|
| Conversion rate | 97.12% | 97.00% | ❌ No (p = 0.37) |
| Avg order value | R$165.86 | R$144.33 | ✅ Yes (p ≈ 0.000) |
| Annual revenue gap | — | — | R$212,913 |

**Headline finding:** Both payment methods convert equally well (~97%).
However, credit card users spend R$21.52 more per order — a statistically
significant difference worth R$213k/year.

---

## Business Recommendation
- **Don't** change the checkout flow — conversion rates are identical
- **Do** focus on increasing basket size for boleto users:
  - Show premium product recommendations at checkout
  - Introduce instalment options for boleto users
  - Target boleto users with bundle offers

---

## How It Works
Enter any A/B test results in the sidebar and the app instantly returns:
- Two-proportion Z-test (conversion rate)
- Welch's t-test (average order value)
- Cohen's d effect size
- 95% confidence intervals
- Estimated monthly and annual revenue impact
- Plain-English business recommendation

---

## Dataset
- **Source:** [Olist Brazilian E-Commerce](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) — Kaggle
- **Size:** 99,441 orders · 9 CSV files · 2016–2018

---

## Tech Stack
| Tool | Purpose |
|---|---|
| Python | Core language |
| SciPy | Statistical tests (z-test, t-test) |
| NumPy | Numerical calculations |
| Matplotlib | Charts |
| Streamlit | Web app framework |
| Render | Cloud deployment |

---

## Run Locally
```bash
git clone https://github.com/IfeoluwaAbigail03/ab-test-ecommerce.git
cd ab-test-ecommerce
pip install -r requirements.txt
streamlit run app.py
```

---

## Author
**Ifeoluwa Abigail Oyedemi**
- [LinkedIn](https://www.linkedin.com/in/ifeoluwa-oyedemi/)
-  [GitHub](https://github.com/IfeoluwaAbigail03)
