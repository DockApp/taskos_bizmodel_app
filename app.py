import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(page_title="TaskOS Business Model Studio", layout="wide")

# ====================== Sidebar: scenario + assumptions ======================
st.sidebar.title("Scenario and Assumptions")

scenario = st.sidebar.selectbox("Scenario preset", ["SMB Portfolio", "Enterprise Portfolio", "Mixed Portfolio"])

if scenario == "SMB Portfolio":
    defaults = dict(n_properties=40, avg_units=80, tasks_per_prop=45, task_value=40.0,
                    saas_fee=300.0, analytics_fee=400.0, licensing=0.0, take_rate=0.10,
                    worker_pct=0.80, growth_target=1.25)
elif scenario == "Enterprise Portfolio":
    defaults = dict(n_properties=150, avg_units=220, tasks_per_prop=75, task_value=52.0,
                    saas_fee=350.0, analytics_fee=2500.0, licensing=15000.0, take_rate=0.12,
                    worker_pct=0.78, growth_target=1.35)
else:  # Mixed
    defaults = dict(n_properties=90, avg_units=140, tasks_per_prop=60, task_value=45.0,
                    saas_fee=330.0, analytics_fee=1200.0, licensing=6000.0, take_rate=0.115,
                    worker_pct=0.79, growth_target=1.30)

n_properties = st.sidebar.number_input("Active properties", 1, 10000, defaults["n_properties"], 1)
avg_units = st.sidebar.number_input("Avg units per property", 1, 100000, defaults["avg_units"], 5)
tasks_per_prop = st.sidebar.number_input("Avg tasks per property per month", 1, 10000, defaults["tasks_per_prop"], 5)
task_value = st.sidebar.number_input("Average task GMV ($)", 1.0, 10000.0, defaults["task_value"], 1.0, format="%.2f")

saas_fee = st.sidebar.number_input("SaaS fee per property ($/mo)", 0.0, 100000.0, defaults["saas_fee"], 10.0, format="%.2f")
analytics_fee = st.sidebar.number_input("Analytics add-on ($/portfolio/mo)", 0.0, 1000000.0, defaults["analytics_fee"], 50.0, format="%.2f")
licensing = st.sidebar.number_input("AI automation licensing ($/mo)", 0.0, 1000000.0, defaults["licensing"], 100.0, format="%.2f")

take_rate = st.sidebar.slider("Transaction fee (take rate %)", 0.0, 30.0, defaults["take_rate"]*100, 0.5) / 100.0
worker_pct = st.sidebar.slider("Worker payout (% of GMV)", 0.0, 100.0, defaults["worker_pct"]*100, 0.5) / 100.0
growth_target = st.sidebar.slider("12-month growth multiplier", 1.00, 2.00, float(defaults["growth_target"]), 0.01)

st.sidebar.markdown("---")
cac = st.sidebar.number_input("Customer acquisition cost per property ($)", 0.0, 100000.0, 800.0, 10.0)
churn = st.sidebar.slider("Monthly property churn %", 0.0, 20.0, 1.8, 0.1) / 100.0
support_cost_per_prop = st.sidebar.number_input("Support & ops cost per property ($/mo)", 0.0, 10000.0, 30.0, 1.0)
infra_pct_of_gmv = st.sidebar.slider("Infra cost (% of GMV)", 0.0, 10.0, 1.0, 0.1) / 100.0

# ====================== Header ======================
st.title("TaskOS Business Model Studio")
st.caption("Interactive app to conceptualize the TaskOS SaaS + AI task economy with visuals, simulators, and portfolio analytics.")

# ====================== Narrative Sections ======================
with st.expander("1. Core Concept", expanded=True):
    st.write("TaskOS is a SaaS platform transforming property operations into a dynamic, AI-powered task economy. Each property functions as a digital workspace where recurring, predictive, and on-demand tasks are automatically created, assigned, and completed through a distributed network of skilled gig workers.")

with st.expander("2. Revenue Model", expanded=True):
    st.markdown("- SaaS Access (Per Property): recurring subscription for dashboard and automation tools.")
    st.markdown("- Transaction Fees: small percentage on each completed task.")
    st.markdown("- Data Analytics Subscription: advanced portfolio insights and predictive analytics.")
    st.markdown("- AI Automation Licensing: white-label or enterprise deployment at scale.")

with st.expander("3. Product Modules", expanded=False):
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("- AI Task Engine: predictive generation of maintenance, marketing, and compliance tasks.")
        st.markdown("- Geo Intelligence: smart assignment by proximity, skill, and availability.")
    with col2:
        st.markdown("- Wallet System: multi-currency with digital credits and stablecoin gateways for instant payouts.")
        st.markdown("- Dashboard: real-time operational intelligence across portfolios and properties.")

with st.expander("4. Operational Framework", expanded=False):
    st.subheader("Step 1: Mapping and Digitization")
    st.markdown("- Digitally onboard all properties with metadata (location, type, units, tenant density, service needs).")
    st.markdown("- AI categorizes recurring task clusters for automation.")
    st.subheader("Step 2: Launching Local Gig Networks")
    st.markdown("- Recruit and verify local workers (cleaners, handymen, tech specialists).")
    st.markdown("- Define payout tiers and skill certifications.")
    st.subheader("Step 3: Dynamic Task Creation")
    st.markdown("- Predictive AI generates ongoing micro-tasks by trends, seasonality, and property needs.")
    st.markdown("- Managers can monitor performance in real time.")
    st.subheader("Step 4: Revenue-Linked Task Economy")
    st.markdown("- Each property acts as a work wallet; a portion of rent/service fees funds the operational pool.")
    st.markdown("- The pool triggers upcoming micro-tasks, creating a self-sustaining economy.")

with st.expander("5. Technology Core", expanded=False):
    st.subheader("Multi-Agent Intelligence")
    st.markdown("Each user (manager, worker, tenant) is represented by an adaptive AI agent that learns preferences, skill levels, and capacity. Agents autonomously collaborate and balance workload. Built on large-language-model reasoning and reinforcement learning to balance supply and demand.")
    st.subheader("Cognitive Task Generator")
    st.markdown("Analyzes data streams, tenant behavior, and environmental cues to generate task opportunities, expanding supply and demand.")
    st.subheader("Smart Contract and Verification Layer")
    st.markdown("Immutable ledger tracks payments, ratings, and results with instant micro-payments via stablecoin or fiat.")

st.divider()

# ====================== Simulation: KPIs and Unit Economics ======================
gmv_per_property = tasks_per_prop * task_value
total_gmv = n_properties * gmv_per_property
transaction_revenue = total_gmv * take_rate
saas_revenue = n_properties * saas_fee
analytics_revenue = analytics_fee
licensing_revenue = licensing
total_revenue = transaction_revenue + saas_revenue + analytics_revenue + licensing_revenue

worker_payouts = total_gmv * worker_pct
infra_cost = total_gmv * infra_pct_of_gmv
support_cost = n_properties * support_cost_per_prop
gross_margin = total_revenue - worker_payouts - infra_cost - support_cost

c1, c2, c3, c4 = st.columns(4)
c1.metric("Monthly GMV", f"${total_gmv:,.0f}")
c2.metric("Monthly Revenue", f"${total_revenue:,.0f}")
c3.metric("Worker Payouts", f"${worker_payouts:,.0f}")
c4.metric("Gross Margin (post infra+support)", f"${gross_margin:,.0f}")

# 12-month trend with churn and growth
months = pd.date_range(pd.Timestamp.today().normalize(), periods=12, freq="MS")
growth_curve = np.linspace(1.0, growth_target, 12)
# approximate active properties after churn
active_props_series = n_properties * ((1 - churn) ** np.arange(12)) * growth_curve
gmv_series = active_props_series * gmv_per_property
rev_series = active_props_series * (saas_fee + (gmv_per_property * take_rate)) + analytics_revenue + licensing_revenue

trend_df = pd.DataFrame({"Month": months, "GMV": gmv_series, "Revenue": rev_series, "Active Properties": active_props_series})
fig_trend = px.line(trend_df, x="Month", y=["GMV", "Revenue"], markers=True, title="GMV and Revenue Trend (12 months)")
st.plotly_chart(fig_trend, use_container_width=True)

# Revenue breakdown
rev_df = pd.DataFrame({
    "Stream": ["SaaS", "Transaction Fees", "Analytics", "AI Licensing"],
    "Revenue": [saas_revenue, transaction_revenue, analytics_revenue, licensing_revenue]
})
fig_rev = px.bar(rev_df, x="Stream", y="Revenue", title="Revenue Breakdown (Monthly)", text_auto=True)
st.plotly_chart(fig_rev, use_container_width=True)

st.divider()

# ====================== Sankey: Revenue-Linked Task Economy ======================
labels = ["Tenants/Rent", "Service Fees", "Work Wallet", "Predictive Tasks", "Gig Workers", "TaskOS Fees"]
label_idx = {l:i for i,l in enumerate(labels)}
sources = [label_idx["Tenants/Rent"], label_idx["Service Fees"], label_idx["Work Wallet"], label_idx["Predictive Tasks"]]
targets = [label_idx["Work Wallet"], label_idx["Work Wallet"], label_idx["Predictive Tasks"], label_idx["Gig Workers"]]

wallet_total = total_gmv
values = [wallet_total*0.6, wallet_total*0.4, wallet_total*0.9, wallet_total*worker_pct]

# add platform fee edge (wallet -> fees)
sources.append(label_idx["Work Wallet"])
targets.append(label_idx["TaskOS Fees"])
values.append(total_revenue)

fig_sankey = go.Figure(data=[go.Sankey(
    node=dict(label=labels, pad=20, thickness=18),
    link=dict(source=sources, target=targets, value=values)
)])
fig_sankey.update_layout(title_text="Revenue-Linked Task Economy", font_size=12)
st.plotly_chart(fig_sankey, use_container_width=True)

st.divider()

# ====================== Business Model Canvas ======================
st.subheader("Business Model Canvas")
colA, colB, colC = st.columns([1,1,1])
with colA:
    st.markdown("Key Partners")
    st.write("- Property owners and managers\n- Local gig networks and agencies\n- Payment gateways (fiat and stablecoin)\n- Compliance and insurance partners")
    st.markdown("Key Activities")
    st.write("- Predictive task generation\n- Worker verification and routing\n- Stablecoin/fiat settlement\n- Analytics and benchmarking")
    st.markdown("Key Resources")
    st.write("- AI Task Engine and agents\n- Geo Intelligence graph\n- Wallet and ledger infrastructure\n- Portfolio datasets")
with colB:
    st.markdown("Value Propositions")
    st.write("- Autonomous operations per property\n- Faster resolution and lower OPEX\n- Transparent payouts without disputes\n- Real-time performance intelligence")
    st.markdown("Customer Relationships")
    st.write("- Self-serve onboarding\n- CSM for enterprises\n- Community and certification programs")
    st.markdown("Channels")
    st.write("- Direct sales to portfolios\n- Marketplace onboarding\n- White-label partners")
with colC:
    st.markdown("Customer Segments")
    st.write("- Multi-family and mixed-use\n- Office and retail centers\n- Hospitality and student housing\n- REITs and asset managers")
    st.markdown("Cost Structure")
    st.write("- Cloud and data infrastructure\n- Support and compliance\n- Worker verification\n- R and D for AI and ledger")
    st.markdown("Revenue Streams")
    st.write("- SaaS per property\n- Transaction take rate\n- Analytics subscription\n- AI automation licensing")

st.divider()

# ====================== Architecture diagram (simple) ======================
st.subheader("System Architecture Overview")
nodes = ["Property Metadata", "AI Task Engine", "Geo Intelligence", "Wallet and Ledger", "Verification Layer", "Dashboard and APIs", "Workers", "Managers", "Tenants"]
positions = {
    "Property Metadata": (0, 2),
    "AI Task Engine": (1, 2),
    "Geo Intelligence": (2, 2),
    "Wallet and Ledger": (1, 1),
    "Verification Layer": (2, 1),
    "Dashboard and APIs": (1, 0),
    "Workers": (3, 2),
    "Managers": (0, 0),
    "Tenants": (2, 0),
}
edges = [
    ("Property Metadata", "AI Task Engine"),
    ("AI Task Engine", "Geo Intelligence"),
    ("AI Task Engine", "Wallet and Ledger"),
    ("Geo Intelligence", "Workers"),
    ("Workers", "Verification Layer"),
    ("Verification Layer", "Wallet and Ledger"),
    ("Wallet and Ledger", "Dashboard and APIs"),
    ("Managers", "Dashboard and APIs"),
    ("Tenants", "Dashboard and APIs"),
]
edge_x, edge_y = [], []
for s, t in edges:
    x0, y0 = positions[s]; x1, y1 = positions[t]
    edge_x += [x0, x1, None]; edge_y += [y0, y1, None]
node_x, node_y, node_text = [], [], []
for n in nodes:
    x, y = positions[n]; node_x.append(x); node_y.append(y); node_text.append(n)
fig_arch = go.Figure()
fig_arch.add_trace(go.Scatter(x=edge_x, y=edge_y, mode="lines", hoverinfo="none"))
fig_arch.add_trace(go.Scatter(x=node_x, y=node_y, mode="markers+text", text=node_text, textposition="bottom center", marker=dict(size=18)))
fig_arch.update_layout(title="High-Level Architecture", xaxis=dict(visible=False), yaxis=dict(visible=False))
st.plotly_chart(fig_arch, use_container_width=True)

st.divider()

# ====================== Data Explorer with sample portfolio ======================
st.subheader("Portfolio Performance Explorer (sample data)")
data_path = Path(__file__).parent / "assets" / "portfolio_sample.csv"
df = pd.read_csv(data_path)
st.dataframe(df, use_container_width=True)

metric = st.selectbox("Select metric", ["GMV", "Tasks", "Completion Rate", "Avg Task Value"])
fig = px.bar(df, x="Property", y=metric, title=f"{metric} by Property")
st.plotly_chart(fig, use_container_width=True)

# ====================== Simple LTV and Payback ======================
st.divider()
st.subheader("Unit Economics Snapshot")
monthly_saas_per_prop = saas_fee + (analytics_revenue / max(n_properties, 1))
monthly_contribution_per_prop = monthly_saas_per_prop + (gmv_per_property * take_rate) - support_cost_per_prop - (gmv_per_property * infra_pct_of_gmv)
ltv_12 = monthly_contribution_per_prop * 12
payback_months = cac / max(monthly_contribution_per_prop, 1e-6)

c5, c6, c7 = st.columns(3)
c5.metric("Monthly contribution per property", f"${monthly_contribution_per_prop:,.2f}")
c6.metric("12-month LTV per property", f"${ltv_12:,.0f}")
c7.metric("CAC payback (months)", f"{payback_months:,.1f}")

st.caption("All figures are illustrative and driven by your assumptions. Replace sample data with real portfolio exports when available.")
