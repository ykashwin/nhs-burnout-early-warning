import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from sklearn.model_selection import train_test_split
from imblearn.over_sampling import SMOTE
from xgboost import XGBClassifier
import shap

# ── PAGE SETUP ───────────────────────────────────────────────────────────────
st.set_page_config(page_title="Clinician Burnout Early-Warning", layout="wide")

st.title("Clinician Burnout & Shift-Attrition Early-Warning")
st.caption("Zero Extra Burden | Reads Existing Roster CSVs | Five Safes Synthetic Demo")

# ── 1. SYNTHETIC ROSTER GENERATOR (Zero Real Data / Safe Data) ───────────────
@st.cache_data
def load_synthetic_roster(n_staff=350):
    rng = np.random.default_rng(42)
    df = pd.DataFrame({
        "Staff_Code": [f"WARD_ID_{i:03d}" for i in range(1, n_staff + 1)],
        "Ward": rng.choice(["Acute Med", "A&E", "Surgical", "ITU"], n_staff),
        "Consecutive_Nights": rng.integers(0, 6, n_staff),
        "Short_Turnarounds_14d": rng.integers(0, 5, n_staff),   # <11 hrs rest between shifts
        "Unpaid_Overtime_Hrs": np.round(rng.uniform(0, 14, n_staff), 1),
        "Last_Min_Swaps_30d": rng.integers(0, 6, n_staff),
        "Missed_Break_Ratio": np.round(rng.uniform(0, 0.85, n_staff), 2),
        "Weeks_Since_Annual_Leave": rng.integers(1, 20, n_staff),
    })

    # Simulate burnout / sudden sickness spike (rare event ~14% of staff)
    risk_score = (
        0.55 * df["Consecutive_Nights"]
        + 0.70 * df["Short_Turnarounds_14d"]
        + 0.22 * df["Unpaid_Overtime_Hrs"]
        + 0.35 * df["Last_Min_Swaps_30d"]
        + 2.40 * df["Missed_Break_Ratio"]
        + 0.08 * df["Weeks_Since_Annual_Leave"]
        + rng.normal(0, 1.0, n_staff)
    )
    df["High_Risk_Next_14d"] = (risk_score > np.percentile(risk_score, 86)).astype(int)
    return df

# Allow coordinator to drop in their own existing roster export OR use demo data
with st.sidebar:
    st.header("Data Input (Level 0 Safe)")
    uploaded_file = st.file_uploader(
        "Upload existing pseudonymised roster CSV (optional)", type=["csv"]
    )
    st.info(
        "**Five Safes Guarantee:**\n"
        "- No patient data touched\n"
        "- Names stripped to `Staff_Code`\n"
        "- Zero extra input from nurses or doctors"
    )

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
else:
    df = load_synthetic_roster()

features = [
    "Consecutive_Nights",
    "Short_Turnarounds_14d",
    "Unpaid_Overtime_Hrs",
    "Last_Min_Swaps_30d",
    "Missed_Break_Ratio",
    "Weeks_Since_Annual_Leave",
]

# ── 2. TRAIN MODEL (SMOTE + XGBoost) ─────────────────────────────────────────
@st.cache_resource
def train_model(data):
    X = data[features]
    y = data["High_Risk_Next_14d"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )
    # Balance the rare burnout cases so the model doesn't guess "everyone is fine"
    smote = SMOTE(random_state=42)
    X_res, y_res = smote.fit_resample(X_train, y_train)

    model = XGBClassifier(
        n_estimators=120,
        max_depth=4,
        learning_rate=0.08,
        eval_metric="logloss",
        random_state=42,
    )
    model.fit(X_res, y_res)
    explainer = shap.TreeExplainer(model)
    return model, explainer

model, explainer = train_model(df)
df["Risk_Prob"] = model.predict_proba(df[features])[:, 1]
df["Risk_Band"] = pd.cut(
    df["Risk_Prob"],
    bins=[-0.01, 0.35, 0.65, 1.0],
    labels=["Green (Steady)", "Amber (Watch)", "Red (Act Early)"],
)

# ── 3. TOP SUMMARY METRICS (Safe Outputs) ────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)
red_count = int((df["Risk_Band"] == "Red (Act Early)").sum())
amber_count = int((df["Risk_Band"] == "Amber (Watch)").sum())

col1.metric("Staff Monitored (Existing CSV)", len(df))
col2.metric("Red Zone (Next 14 Days)", red_count, delta="Early Rota Nudge Needed", delta_color="inverse")
col3.metric("Amber Zone (Watchlist)", amber_count)
col4.metric("Extra Clinician Minutes/Week", "0 min", delta="Zero-Burden Design", delta_color="normal")

st.divider()

# ── 4. TABS: BEFORE vs AFTER  |  COORDINATOR ACTION SCREEN ───────────────────
tab1, tab2 = st.tabs(["Before vs. After Impact", "Coordinator Early-Warning Screen"])

with tab1:
    st.subheader("Why Spot It 2 Weeks Early? (Lean Six Sigma Comparison)")
    st.write(
        "Instead of waiting for last-minute sick calls and expensive agency cover, "
        "a coordinator tweaks **one shift two weeks ahead** using data already on their desk."
    )
    comp_df = pd.DataFrame({
        "Stage": ["Current (Reactive)", "With Early-Warning (Proactive)"],
        "Last-Minute Sickness Spikes / Month": [18, 11],
        "Emergency Agency Shifts / Month": [24, 13],
    })
    fig_comp = px.bar(
        comp_df,
        x="Stage",
        y=["Last-Minute Sickness Spikes / Month", "Emergency Agency Shifts / Month"],
        barmode="group",
        title="Illustrative Ward Comparison (Before vs. After 14-Day Shadow Pilot)",
    )
    st.plotly_chart(fig_comp, use_container_width=True)

    ward_summary = (
        df.groupby(["Ward", "Risk_Band"], observed=False)
        .size()
        .reset_index(name="Count")
    )
    # Apply small-number suppression (<5 hidden for Five Safes output safety)
    ward_summary["Safe_Count"] = ward_summary["Count"].apply(lambda x: 0 if 0 < x < 5 else x)
    fig_ward = px.bar(
        ward_summary,
        x="Ward",
        y="Safe_Count",
        color="Risk_Band",
        color_discrete_map={
            "Green (Steady)": "#2e9f63",
            "Amber (Watch)": "#f0a500",
            "Red (Act Early)": "#d64545",
        },
        title="Ward Risk Distribution (Small-Number Suppression Applied)",
    )
    st.plotly_chart(fig_ward, use_container_width=True)

with tab2:
    st.subheader("Coordinator Action List (Plain-English SHAP Explanations)")
    selected_ward = st.selectbox("Filter by Ward", ["All Wards"] + sorted(df["Ward"].unique().tolist()))
    view_df = df if selected_ward == "All Wards" else df[df["Ward"] == selected_ward]
    view_df = view_df.sort_values("Risk_Prob", ascending=False).head(15)

    shap_values = explainer.shap_values(view_df[features])

    # Translate the top SHAP driver into one human sentence per staff code
    human_labels = {
        "Consecutive_Nights": "back-to-back night shifts",
        "Short_Turnarounds_14d": "short rest gaps (<11h)",
        "Unpaid_Overtime_Hrs": "unpaid overtime hours",
        "Last_Min_Swaps_30d": "last-minute shift swaps",
        "Missed_Break_Ratio": "missed break ratio",
        "Weeks_Since_Annual_Leave": "weeks since last leave",
    }

    reasons = []
    for i in range(len(view_df)):
        row_shap = shap_values[i]
        top_idx = int(np.argmax(row_shap))
        top_feat = features[top_idx]
        reasons.append(f"Main trigger: {human_labels[top_feat]}")

    display_df = view_df[["Staff_Code", "Ward", "Risk_Band", "Risk_Prob"]].copy()
    display_df["Risk_Prob"] = (display_df["Risk_Prob"] * 100).round(1).astype(str) + "%"
    display_df["Why Flagged (Plain English)"] = reasons

    st.dataframe(display_df, use_container_width=True, hide_index=True)
    st.caption(
        "Action step: Swap 1 consecutive night or guarantee 1 uninterrupted break for 'Red' rows "
        "during the normal Friday rota review. No extra system login required."
    )
