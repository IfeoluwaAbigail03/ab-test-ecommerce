import streamlit as st
import numpy as np
from scipy.stats import norm, ttest_ind_from_stats
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

# ── Page config ──────────────────────────────────────────────────────────
st.set_page_config(
    page_title="A/B Test Analyser",
    page_icon="🧪",
    layout="wide"
)

st.title("🧪 A/B Test Analyser")
st.markdown("**Do payment methods affect e-commerce revenue?** Enter your test results below.")
st.divider()

# ── Sidebar inputs ────────────────────────────────────────────────────────
st.sidebar.header("Enter Your Test Data")
st.sidebar.subheader("Group A (Control)")
n_a   = st.sidebar.number_input("Total visitors / orders", value=74259, key="n_a")
conv_a = st.sidebar.number_input("Conversions (delivered)", value=72122, key="conv_a")
aov_a  = st.sidebar.number_input("Avg order value (R$)", value=165.86, key="aov_a")
std_a  = st.sidebar.number_input("Std dev of order value", value=221.89, key="std_a")

st.sidebar.subheader("Group B (Treatment)")
n_b    = st.sidebar.number_input("Total visitors / orders", value=19784, key="n_b")
conv_b = st.sidebar.number_input("Conversions (delivered)", value=19191, key="conv_b")
aov_b  = st.sidebar.number_input("Avg order value (R$)", value=144.33, key="aov_b")
std_b  = st.sidebar.number_input("Std dev of order value", value=212.95, key="std_b")

confidence = st.sidebar.selectbox("Confidence level", [0.95, 0.99, 0.90], index=0)
alpha = 1 - confidence

# ── Calculations ──────────────────────────────────────────────────────────
p_a = conv_a / n_a
p_b = conv_b / n_b
p_pool = (conv_a + conv_b) / (n_a + n_b)

# Z-test for conversion rate
se_conv = np.sqrt(p_pool * (1 - p_pool) * (1/n_a + 1/n_b))
z_stat  = (p_a - p_b) / se_conv
p_conv  = 2 * (1 - norm.cdf(abs(z_stat)))
z_crit  = norm.ppf(1 - alpha/2)
ci_low  = (p_a - p_b) - z_crit * se_conv
ci_high = (p_a - p_b) + z_crit * se_conv

# T-test for AOV
t_stat, p_aov = ttest_ind_from_stats(
    mean1=aov_a, std1=std_a, nobs1=n_a,
    mean2=aov_b, std2=std_b, nobs2=n_b,
    equal_var=False
)
aov_diff = aov_a - aov_b
se_aov   = np.sqrt(std_a**2/n_a + std_b**2/n_b)
ci_aov_low  = aov_diff - z_crit * se_aov
ci_aov_high = aov_diff + z_crit * se_aov

# Cohen's d
pooled_std = np.sqrt((std_a**2 + std_b**2) / 2)
cohens_d   = aov_diff / pooled_std

# Revenue impact
monthly_b_orders = n_b / 24
monthly_gap      = monthly_b_orders * aov_diff
annual_gap       = monthly_gap * 12

# ── KPI cards ─────────────────────────────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)
col1.metric("Group A conversion", f"{p_a*100:.2f}%")
col2.metric("Group B conversion", f"{p_b*100:.2f}%", f"{(p_a-p_b)*100:+.2f}%")
col3.metric("Group A avg order",  f"R${aov_a:.2f}")
col4.metric("Group B avg order",  f"R${aov_b:.2f}", f"R${aov_diff:+.2f}")

st.divider()

# ── Test results ──────────────────────────────────────────────────────────
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Test 1 — Conversion Rate (Z-test)")
    sig_conv = p_conv < alpha
    if sig_conv:
        st.success(f"✅ SIGNIFICANT — p = {p_conv:.4f}")
    else:
        st.error(f"❌ NOT SIGNIFICANT — p = {p_conv:.4f}")
    st.write(f"**Z-statistic:** {z_stat:.4f}")
    st.write(f"**{int(confidence*100)}% CI on difference:** ({ci_low*100:.3f}%, {ci_high*100:.3f}%)")
    if not sig_conv:
        st.info("The conversion rate gap could be random chance. Don't change your checkout flow based on this.")

with col_right:
    st.subheader("Test 2 — Avg Order Value (Welch's t-test)")
    sig_aov = p_aov < alpha
    if sig_aov:
        st.success(f"✅ SIGNIFICANT — p = {p_aov:.6f}")
    else:
        st.error(f"❌ NOT SIGNIFICANT — p = {p_aov:.4f}")
    st.write(f"**T-statistic:** {t_stat:.4f}")
    st.write(f"**{int(confidence*100)}% CI on difference:** (R${ci_aov_low:.2f}, R${ci_aov_high:.2f})")
    st.write(f"**Cohen's d (effect size):** {cohens_d:.4f}")

st.divider()

# ── Business recommendation ───────────────────────────────────────────────
st.subheader("💼 Business Recommendation")
col_r1, col_r2, col_r3 = st.columns(3)
col_r1.metric("Est. monthly revenue gap", f"R${monthly_gap:,.0f}")
col_r2.metric("Est. annual revenue gap",  f"R${annual_gap:,.0f}")
col_r3.metric("Effect size (Cohen's d)",  f"{cohens_d:.3f} — {'small' if cohens_d < 0.2 else 'medium' if cohens_d < 0.5 else 'large'}")

if sig_aov and not sig_conv:
    st.warning("""
    **Finding:** Conversion rates are equal — both payment methods get customers to checkout at the same rate.
    However, Group A users spend significantly more per order.

    **Recommendation:** Don't change the checkout flow. Instead, focus on increasing average order value
    for Group B users — show premium product recommendations, bundle offers, or introduce instalment options.
    """)

# ── Charts ────────────────────────────────────────────────────────────────
st.divider()
st.subheader("📊 Visual Summary")

fig, axes = plt.subplots(1, 3, figsize=(15, 4))
colors = ['#1D9E75', '#378ADD']
labels = ['Group B\n(Boleto)', 'Group A\n(Credit Card)']

axes[0].bar(labels, [p_b*100, p_a*100], color=colors, width=0.5)
axes[0].set_title('Conversion Rate (%)', fontweight='bold')
axes[0].set_ylim(94, 100)
axes[0].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{x:.1f}%'))
for i, v in enumerate([p_b*100, p_a*100]):
    axes[0].text(i, v+0.05, f'{v:.2f}%', ha='center', fontweight='bold', fontsize=10)
sig_label_conv = f"p={p_conv:.3f} {'✓ SIG' if sig_conv else '✗ NOT SIG'}"
axes[0].text(0.5, 0.05, sig_label_conv, transform=axes[0].transAxes,
             ha='center', fontsize=9, color='#0F6E56' if sig_conv else '#A32D2D', style='italic')

axes[1].bar(labels, [aov_b, aov_a], color=colors, width=0.5)
axes[1].set_title('Avg Order Value (R$)', fontweight='bold')
axes[1].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'R${x:.0f}'))
for i, v in enumerate([aov_b, aov_a]):
    axes[1].text(i, v+1, f'R${v:.2f}', ha='center', fontweight='bold', fontsize=10)
sig_label_aov = f"p={p_aov:.4f} {'✓ SIG' if sig_aov else '✗ NOT SIG'}"
axes[1].text(0.5, 0.05, sig_label_aov, transform=axes[1].transAxes,
             ha='center', fontsize=9, color='#0F6E56' if sig_aov else '#A32D2D', style='italic')

axes[2].barh(['Monthly', 'Annual'], [monthly_gap, annual_gap],
             color=['#EF9F27', '#D85A30'], height=0.4)
axes[2].set_title('Revenue Gap (R$)', fontweight='bold')
axes[2].xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'R${x/1000:.0f}k'))
for i, v in enumerate([monthly_gap, annual_gap]):
    axes[2].text(v + 200, i, f'R${v:,.0f}', va='center', fontsize=9, fontweight='bold')

plt.tight_layout()
st.pyplot(fig)

st.caption("Built with Python · scipy · pandas · Streamlit · Olist Dataset (Kaggle)")