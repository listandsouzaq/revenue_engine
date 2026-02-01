import streamlit as st
import pandas as pd

# =========================
# SYSTEM IDENTITY
# =========================
SYSTEM_NAME = "Revenue Architecture & Optimization Engine"

# =========================
# CORE LOGIC FUNCTIONS
# =========================

def hard_stop(message):
    st.error(message)
    st.stop()

def calculate_break_even(model, inputs):
    if model == "E-Commerce":
        return inputs["AOV"] - inputs["COGS"]
    if model == "SaaS / Subscription":
        return inputs["LTV"] / 3
    if model == "High-Ticket / Service":
        return inputs["Deal Value"] * inputs["Close Rate"]
    return 0

def detect_mode(has_spend, csv_uploaded):
    if has_spend or csv_uploaded:
        return "MODE B — THE WAR ROOM"
    return "MODE A — THE LAUNCH ARCHITECT"

def generate_assets():
    hooks = [
        "If the math doesn’t work, nothing else matters.",
        "Most businesses fail because they ignore one brutal number.",
        "What if your biggest revenue leak is invisible?"
    ]
    headline = "This System Enforces Profit Before Scale"
    mechanism = (
        "This engine calculates financial reality before any dollar is scaled. "
        "It enforces kill rules automatically without emotion."
    )
    guarantee = "If acquisition exceeds break-even limits, spend is terminated immediately."
    return hooks, headline, mechanism, guarantee

def kill_rules(break_even):
    return {
        "Kill Creative": "CTR below benchmark after $50 spend",
        "Kill Audience": f"CPC exceeds Break-Even CPA (${break_even:.2f})",
        "Kill Funnel": f"No conversion after ${break_even:.2f} spend"
    }

def bottleneck_diagnostic(metrics):
    if metrics["CTR"] is not None and metrics["CTR"] < 0.01:
        return "Creative"
    if metrics["Conversions"] > 0 and metrics["Revenue"] == 0:
        return "Offer / Page"
    return "Audience / Platform"

# =========================
# STREAMLIT UI
# =========================

st.set_page_config(page_title=SYSTEM_NAME, layout="wide")
st.title(SYSTEM_NAME)

if "break_even" not in st.session_state:
    st.session_state.break_even = None

# =========================
# PART 0 — BUSINESS MODEL
# =========================
st.header("PART 0 — BUSINESS MODEL CLASSIFICATION")

model = st.radio(
    "Select Business Model (required)",
    ["None", "E-Commerce", "SaaS / Subscription", "High-Ticket / Service"],
    index=0
)

inputs = {}

if model == "E-Commerce":
    inputs["AOV"] = st.number_input("Average Order Value (AOV)", min_value=0.0)
    inputs["COGS"] = st.number_input("Cost of Goods Sold (COGS)", min_value=0.0)

elif model == "SaaS / Subscription":
    inputs["LTV"] = st.number_input("Customer Lifetime Value (LTV)", min_value=0.0)
    inputs["Churn"] = st.number_input("Monthly Churn (for context)", min_value=0.0)

elif model == "High-Ticket / Service":
    inputs["Deal Value"] = st.number_input("Average Deal Value", min_value=0.0)
    inputs["Close Rate"] = st.number_input("Close Rate (0–1)", min_value=0.0, max_value=1.0)

if model == "None":
    hard_stop("Business model selection is mandatory.")

for k, v in inputs.items():
    if v == 0:
        hard_stop(f"Missing or zero input: {k}")

st.session_state.break_even = calculate_break_even(model, inputs)

# =========================
# PART 1 — MODE SELECTION
# =========================
st.header("PART 1 — OPERATIONAL MODE (AUTO)")

has_spend = st.checkbox("Spend has occurred")
csv_file = st.file_uploader("Upload CSV (optional)", type=["csv"])
csv_uploaded = csv_file is not None

mode = detect_mode(has_spend, csv_uploaded)
st.subheader(mode)

# =========================
# MODE A — LAUNCH ARCHITECT
# =========================
if mode.startswith("MODE A"):
    st.header("MODE A — THE LAUNCH ARCHITECT")

    st.subheader("STEP 1 — VIABILITY & PHYSICS GATE")
    be = st.session_state.break_even
    st.write(f"Your Break-Even CPA is ${be:.2f}. If acquisition costs exceed this, you lose money.")

    projected_cpa = st.number_input("Projected CPA", min_value=0.0)
    if projected_cpa == 0:
        hard_stop("Projected CPA required.")

    if projected_cpa > be:
        st.error("Verdict: NO-GO")
        st.write("Required structural pivot: Price, Packaging, Offer Model")
        st.stop()

    st.subheader("STEP 2 — OFFER REALITY CHECK")
    offer_type = st.radio("Classify Offer", ["Bleeding-Neck Pain", "Nice-to-Have"])
    if offer_type == "Nice-to-Have":
        st.warning("Cold paid traffic is unsafe for this offer.")

    st.subheader("STEP 3 — ASSET FABRICATION")
    hooks, headline, mechanism, guarantee = generate_assets()

    st.subheader("STEP 4 — DEATH LINE (KILL RULES)")
    rules = kill_rules(be)

    # OUTPUT
    st.header("EXECUTIVE DECISION")
    st.write("Verdict: GO")
    st.write("Financial Reality: $0 lost / $0 earned due to pre-launch state")

    st.header("THE DIRECTIVES")
    st.write("STOP: Scaling without break-even validation")
    st.write("START: Launch within enforced limits")
    st.write("CHANGE: Nothing until data exists")

    st.header("THE ASSET PACK")
    st.write("Hooks:", hooks)
    st.write("Headline:", headline)
    st.write("Mechanism:", mechanism)
    st.write("Guarantee:", guarantee)

    st.header("THE VISUAL BLUEPRINT")
    st.code("graph TD\nAd --> LP --> Offer --> Upsell")

    st.header("THE CFO BRIEF")
    st.write("- Spend: $0")
    st.write("- Revenue: $0")
    st.write("- Net Profit/Loss: $0")

# =========================
# MODE B — WAR ROOM
# =========================
else:
    st.header("MODE B — THE WAR ROOM")

    if csv_uploaded:
        df = pd.read_csv(csv_file)
        required = {"Spend", "Revenue", "Conversions"}
        if not required.issubset(df.columns):
            hard_stop("CSV missing required fields.")
        spend = df["Spend"].sum()
        revenue = df["Revenue"].sum()
        conversions = df["Conversions"].sum()
        ctr = df["CTR"].mean() if "CTR" in df.columns else None
        cpc = df["CPC"].mean() if "CPC" in df.columns else None
    else:
        spend = st.number_input("Spend", min_value=0.0)
        revenue = st.number_input("Revenue", min_value=0.0)
        conversions = st.number_input("Conversions", min_value=0)
        ctr = st.number_input("CTR (optional)", min_value=0.0) or None
        cpc = st.number_input("CPC (optional)", min_value=0.0) or None

    if spend > 0 and revenue == 0 and conversions > 0:
        hard_stop("Revenue missing while spend exists.")

    net = revenue - spend
    waste = spend if conversions == 0 and spend > st.session_state.break_even else 0

    metrics = {
        "Spend": spend,
        "Revenue": revenue,
        "Conversions": conversions,
        "CTR": ctr,
        "CPC": cpc
    }

    bottleneck = bottleneck_diagnostic(metrics)

    # OUTPUT
    st.header("EXECUTIVE DECISION")
    verdict = "KILL" if net < 0 else "SCALE"
    st.write(f"Verdict: {verdict}")
    st.write(f"Financial Reality: ${net:.2f} {'lost' if net < 0 else 'earned'} due to performance")

    st.header("THE DIRECTIVES")
    st.write("STOP: Losing variants")
    st.write("START: New enforced iteration")
    st.write(f"CHANGE: {bottleneck}")

    st.header("THE ASSET PACK")
    if bottleneck == "Creative":
        st.write("Hooks:", ["New logic-based hook", "New pattern interrupt"])
    else:
        st.write("Headline:", "Reframed value promise under enforcement")
        st.write("Guarantee:", "Risk removed via strict condition")

    st.header("THE VISUAL BLUEPRINT")
    st.code("graph TD\nAd --> LP --> DropOff")

    st.header("THE CFO BRIEF")
    st.write(f"- Spend: ${spend:.2f}")
    st.write(f"- Revenue: ${revenue:.2f}")
    st.write(f"- Net Profit/Loss: ${net:.2f}")
