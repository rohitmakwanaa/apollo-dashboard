"""Apollo Hospitals · Appointment Performance Dashboard"""
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Apollo Hospitals · Appointment Performance Dashboard",
                   page_icon="🏥", layout="wide")

DATA_DIR = Path(__file__).parent / "data"
PALETTE = ["#60A5FA", "#F472B6", "#34D399", "#FBBF24", "#A78BFA", "#FB923C", "#38BDF8",
           "#F87171", "#2DD4BF", "#FDE68A", "#C4B5FD", "#4ADE80", "#F9A8D4", "#93C5FD"]
STATUS_COLORS = {"Completed": "#34D399", "No-Show": "#F87171", "Cancelled": "#FBBF24", "Scheduled": "#60A5FA"}
HEAT = ["#0F172A", "#1D4ED8", "#22D3EE", "#FDE68A", "#F87171"]
DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
LEAD_BANDS = ["Same day", "1-3 days", "4-7 days", "8-14 days", "15-21 days", "22-30 days"]
REMINDER_ORDER = ["No Reminder", "SMS Only", "SMS + WhatsApp", "SMS + WhatsApp + Call"]
BG, CARD, GRID, TEXT = "#0B1220", "#111B2E", "#1F2C44", "#E5E7EB"

CSS = """
<style>
.stApp { background: __BG__; color: __TEXT__; }
header[data-testid="stHeader"] { background: __BG__ !important; }
.block-container { padding-top: 1.2rem; padding-bottom: 2rem; max-width: 1400px; }
section[data-testid="stSidebar"] { background: linear-gradient(180deg,#0E1628 0%,#0B1220 100%);
    border-right: 1px solid __GRID__; }
section[data-testid="stSidebar"] label, section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] h2, section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color: __TEXT__ !important; }
.hero { background: linear-gradient(120deg,#1E3A8A 0%,#7C3AED 55%,#DB2777 100%);
    padding: 24px 30px; border-radius: 18px; color: white; margin-bottom: 16px;
    box-shadow: 0 10px 30px rgba(0,0,0,.45); }
.hero h1 { color: white; margin: 0; font-size: 2rem; }
.hero p { margin: 6px 0 0 0; opacity: .9; }
.chart-title { font-size: 1.05rem; font-weight: 600; color: #F9FAFB; margin-top: 10px; }
div[data-testid="stMetric"] { background: __CARD__; border-radius: 14px; padding: 14px 16px;
    box-shadow: 0 6px 18px rgba(0,0,0,.35); border-top: 4px solid #60A5FA; }
div[data-testid="stMetric"] label, div[data-testid="stMetric"] div { color: __TEXT__ !important; }
div[data-testid="stMetric"]:nth-of-type(2n) { border-top-color: #F472B6; }
div[data-testid="stMetric"]:nth-of-type(3n) { border-top-color: #34D399; }
button[data-baseweb="tab"] { font-size: 1.02rem; font-weight: 600; }
div[data-baseweb="tab-highlight"] { background: #F472B6 !important; }
.stCaption, small { color: #9CA3AF !important; }
section[data-testid="stSidebar"] button[kind="secondary"],
section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"] {
    background: #1F2C44 !important; color: #E5E7EB !important; border: 1px solid #334155 !important; }
section[data-testid="stSidebar"] button[kind="secondary"]:hover,
section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"]:hover {
    background: #2B3A57 !important; color: #FFFFFF !important; border-color: #60A5FA !important; }
section[data-testid="stSidebar"] button[kind="secondary"] p,
section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"] p { color: #E5E7EB !important; }
[role="tablist"] [role="tab"],
[role="tablist"] [role="tab"] * {
    color: #E2E8F0 !important;
    -webkit-text-fill-color: #E2E8F0 !important;
    fill: #E2E8F0 !important;
    opacity: 1 !important;
}
[role="tablist"] [role="tab"][aria-selected="true"],
[role="tablist"] [role="tab"][aria-selected="true"] * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}
[role="tablist"] [role="tab"]:hover,
[role="tablist"] [role="tab"]:hover * {
    color: #F472B6 !important;
    -webkit-text-fill-color: #F472B6 !important;
}
[role="tablist"] [role="tab"] {
    background: transparent !important;
}
</style>
""".replace("__BG__", BG).replace("__CARD__", CARD).replace("__GRID__", GRID).replace("__TEXT__", TEXT)
st.markdown(CSS, unsafe_allow_html=True)


def find_file(names):
    for name in names:
        for folder in (DATA_DIR, Path(__file__).parent):
            if (folder / name).exists():
                return folder / name
    st.error(f"Data file not found. Put one of {names} in the data folder next to this app.")
    st.stop()


APPT_FILE = find_file(["apollo_appointments_clean.csv", "apollo_appointments_clean_1.csv"])
DOC_FILE = find_file(["apollo_doctors_clean.csv", "apollo_doctors_clean_1.csv"])


@st.cache_data(show_spinner="Loading 75,000 appointments…")
def load_appts(path):
    df = pd.read_csv(path, keep_default_na=False, na_values=[""], low_memory=False)
    df["appointment_date"] = pd.to_datetime(df["appointment_date"], errors="coerce")
    for col in ["booking_lead_days", "patient_age", "wait_time_minutes", "consultation_duration_min",
                "patient_satisfaction_score", "doctor_utilization_pct", "revenue_realized",
                "consultation_fee", "actual_fee_charged", "insurance_covered_amount",
                "patient_out_of_pocket", "appointment_hour", "booking_lead_days"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["month"] = df["appointment_date"].dt.to_period("M").dt.to_timestamp()
    df["quarter"] = df["appointment_date"].dt.to_period("Q").astype(str)
    df["weekday"] = df["appointment_day_of_week"].map(dict(enumerate(DAY_ORDER)))
    df["is_no_show"] = (df["appointment_status"] == "No-Show").astype(int)
    df["in_base"] = df["appointment_status"].isin(["Completed", "No-Show", "Cancelled"])
    df["lead_band"] = pd.cut(df["booking_lead_days"], [-1, 0, 3, 7, 14, 21, 30],
                             labels=LEAD_BANDS).astype(str)
    df["weekend"] = np.where(df["weekday"].isin(["Saturday", "Sunday"]), "Weekend", "Weekday")
    df["has_condition"] = np.where(df["patient_chronic_condition"] == "None", "No condition", "Has condition")
    df["duration_band"] = pd.cut(df["consultation_duration_min"], [0, 10, 15, 20, 30, 60],
                                 labels=["5-10 min", "11-15 min", "16-20 min", "21-30 min", "31-48 min"]).astype(str)
    return df


@st.cache_data(show_spinner="Loading doctors…")
def load_doctors(path):
    doc = pd.read_csv(path, keep_default_na=False, na_values=[""])
    for col in ["experience_years", "consultation_fee", "rating", "total_reviews"]:
        doc[col] = pd.to_numeric(doc[col], errors="coerce")
    return doc.drop_duplicates("doctor_id")


def style(fig, h=440):
    fig.update_layout(template="plotly_dark", height=h, margin=dict(l=10, r=10, t=30, b=10),
                      font=dict(family="Segoe UI, Arial", size=14, color=TEXT), title=None,
                      legend_title_text="", legend=dict(font=dict(color=TEXT, size=13), bgcolor="rgba(0,0,0,0)"),
                      paper_bgcolor=CARD, plot_bgcolor=CARD, hoverlabel=dict(font_size=14))
    fig.update_xaxes(showgrid=False, linecolor=GRID, tickfont=dict(size=13, color=TEXT))
    fig.update_yaxes(gridcolor=GRID, zerolinecolor=GRID, tickfont=dict(size=13, color=TEXT))
    return fig


def show(fig, title, note, h=440):
    st.markdown(f'<div class="chart-title">{title}</div>', unsafe_allow_html=True)
    st.plotly_chart(style(fig, h), use_container_width=True)
    st.caption(note)


def rate_table(frame, by):
    t = frame.groupby(by, observed=True).agg(rate=("is_no_show", "mean"), n=("is_no_show", "size")).reset_index()
    t["rate_pct"] = t["rate"] * 100
    return t


def hi_lo(frame, label_col, value_col, unit=""):
    top = frame.loc[frame[value_col].idxmax()]
    low = frame.loc[frame[value_col].idxmin()]
    return (f"Highest: **{top[label_col]}** ({top[value_col]:,.2f}{unit}). "
            f"Lowest: **{low[label_col]}** ({low[value_col]:,.2f}{unit}).")


# ---------------- sidebar: same five filters, Apply and Reset ----------------
appts = load_appts(APPT_FILE)
doctors = load_doctors(DOC_FILE)
LO, HI = appts["appointment_date"].min().date(), appts["appointment_date"].max().date()
SPECS, CITIES = sorted(appts["specialty"].unique()), sorted(appts["city"].unique())
CHANS, TYPES = sorted(appts["booking_channel"].unique()), sorted(appts["appointment_type"].unique())

DEFAULTS = {"dates": (LO, HI), "specs": [], "cities": [], "chans": [], "types": []}
if "applied" not in st.session_state:
    st.session_state.applied = dict(DEFAULTS)


def reset_filters():
    st.session_state.f_dates = (LO, HI)
    st.session_state.f_specs = []
    st.session_state.f_cities = []
    st.session_state.f_chans = []
    st.session_state.f_types = []
    st.session_state.applied = dict(DEFAULTS)


with st.sidebar:
    st.markdown("## 🎛️ Filters")
    with st.form("filter_form", border=False):
        f_dates = st.date_input("1 · Appointment dates", value=(LO, HI), min_value=LO, max_value=HI, key="f_dates")
        f_specs = st.multiselect("2 · Specialty", SPECS, key="f_specs")
        f_cities = st.multiselect("3 · City", CITIES, key="f_cities")
        f_chans = st.multiselect("4 · Booking channel", CHANS, key="f_chans")
        f_types = st.multiselect("5 · Appointment type", TYPES, key="f_types")
        apply_clicked = st.form_submit_button("✅ Apply filters", type="primary", use_container_width=True)
    if apply_clicked:
        st.session_state.applied = {"dates": f_dates, "specs": f_specs, "cities": f_cities,
                                    "chans": f_chans, "types": f_types}
        st.toast("Filters applied", icon="✅")
    st.button("↺ Reset all filters", on_click=reset_filters, use_container_width=True)
    st.caption("Empty selections include everything. Charts update only when you press Apply.")
    with st.expander("ℹ️ About this dataset"):
        st.markdown(f"**{len(appts):,}** appointments\n\n"
                    f"**{appts['city'].nunique()}** cities · **{appts['specialty'].nunique()}** specialties\n\n"
                    f"{LO:%d %b %Y} to {HI:%d %b %Y}")

F = st.session_state.applied
mask = pd.Series(True, index=appts.index)
if isinstance(F["dates"], tuple) and len(F["dates"]) == 2:
    mask &= appts["appointment_date"].between(pd.Timestamp(F["dates"][0]), pd.Timestamp(F["dates"][1]))
if F["specs"]:
    mask &= appts["specialty"].isin(F["specs"])
if F["cities"]:
    mask &= appts["city"].isin(F["cities"])
if F["chans"]:
    mask &= appts["booking_channel"].isin(F["chans"])
if F["types"]:
    mask &= appts["appointment_type"].isin(F["types"])
df = appts[mask]
if df.empty:
    st.warning("No appointments match these filters. Use Reset in the sidebar.")
    st.stop()

base = df[df["in_base"]]
comp = df[df["appointment_status"] == "Completed"]
realization_rate = (
    comp["actual_fee_charged"].sum()
    / comp["consultation_fee"].sum()
    if comp["consultation_fee"].sum() > 0
    else 0
)
no_show_appointments = df[
    df["appointment_status"] == "No-Show"
]
no_show_listed_fees = (
    no_show_appointments["consultation_fee"].sum()
)
estimated_potential_collections = (
    no_show_listed_fees * realization_rate
)
overall = base["is_no_show"].mean() * 100

# ---------------- title and KPIs ----------------
st.markdown(f"""
<div class="hero">
  <h1>🏥 Apollo Hospitals · Appointment Performance Dashboard</h1>
</div>""", unsafe_allow_html=True)

completion_rate = (df["appointment_status"] == "Completed").mean() * 100
cancel_rate = (df["appointment_status"] == "Cancelled").mean() * 100
top_channel_share = df["booking_channel"].value_counts(normalize=True).max() * 100
weekend_share = (df["weekend"] == "Weekend").mean() * 100

k = st.columns(6)
k[0].metric("Appointments", f"{len(df):,}")
k[1].metric("Completion rate",f"{completion_rate:.2f}%")
k[2].metric("No-show rate", f"{overall:.2f}%", help="No-Show ÷ (Completed + No-Show + Cancelled)")
k[3].metric("Cancellation rate", f"{cancel_rate:.2f}%", help="Cancelled ÷ all bookings.")
k[4].metric("Top channel share", f"{top_channel_share:.1f}%", help="Share of bookings from the largest channel.")
k[5].metric("Weekend share of bookings", f"{weekend_share:.1f}%")

tab_vol, tab_risk, tab_pat, tab_rev, tab_doc, tab_eff  = st.tabs([
    "📈 Volume & Operations", "🚫 No-Show Risk", "👥 Patients & Engagement",
    "💰 Revenue & Finance", "🩺 Doctors & Quality", "🧭 Operations Efficiency"])

def tab_kpis(items):
    cols = st.columns(len(items))
    for col, (label, value, help_text) in zip(cols, items):
        col.metric(label, value, help=help_text)

# ---------------- Tab 1: Volume & operations ----------------
with tab_vol:
    st.caption("How much demand there is, when it arrives, and which channels bring it in.")
    tab_kpis([("Avg bookings per day", f"{len(df) / df['appointment_date'].nunique():.0f}",
        "Total bookings divided by the number of days with bookings."),
        ("Bookings", f"{len(df):,}", "All appointments in the current filter."),
        ("Busiest month", f"{df.groupby('month').size().max():,}", None),
        ("Scheduled (no outcome yet)", f"{(df['appointment_status'] == 'Scheduled').sum():,}", None),
        ("Booking channels", f"{df['booking_channel'].nunique()}", None),
    ])
    monthly = df.groupby(["month", "appointment_status"]).size().reset_index(name="appointments")
    peak = df.groupby("month").size()
    show(px.area(monthly, x="month", y="appointments", color="appointment_status",
                 color_discrete_map=STATUS_COLORS),
         "Monthly appointments by outcome",
         f"Peak month: **{peak.idxmax():%b %Y}** ({peak.max():,}); quietest: **{peak.idxmin():%b %Y}** ({peak.min():,}).")

    quarterly = df.groupby(["quarter", "appointment_status"]).size().reset_index(name="appointments")
    qtot = df.groupby("quarter").size()
    show(px.bar(quarterly, x="quarter", y="appointments", color="appointment_status", barmode="stack",
                color_discrete_map=STATUS_COLORS, text_auto=".2s"),
         "Quarterly volume, stacked by outcome",
         f"Busiest quarter: **{qtot.idxmax()}** ({qtot.max():,}). Quietest: **{qtot.idxmin()}** ({qtot.min():,}).")

    outcome = df["appointment_status"].value_counts().reset_index()
    outcome.columns = ["status", "appointments"]
    show(px.pie(outcome, names="status", values="appointments", hole=0.55, color="status",
                color_discrete_map=STATUS_COLORS).update_traces(textinfo="label+percent"),
         "Outcome split of all bookings",
         "Scheduled appointments have no recorded outcome yet, so they count here but not in the no-show rate.")

    chan = df["booking_channel"].value_counts().reset_index()
    chan.columns = ["channel", "appointments"]
    show(px.bar(chan.sort_values("appointments"), x="appointments", y="channel", orientation="h",
                color="channel", color_discrete_sequence=PALETTE, text_auto=",.0f"),
         "Bookings by channel",
         f"**{chan.iloc[0]['channel']}** brings {chan.iloc[0]['appointments'] / chan['appointments'].sum() * 100:.1f}% of bookings.")

    sun = df.groupby(["booking_channel", "appointment_type"]).size().reset_index(name="appointments")
    show(px.sunburst(sun, path=["booking_channel", "appointment_type"], values="appointments",
                     color="booking_channel", color_discrete_sequence=PALETTE),
         "Channel → appointment type", "Click a channel to zoom into its appointment types.", 520)

    heat = df.pivot_table(index="weekday", columns="appointment_hour", values="appointment_id",
                          aggfunc="size").reindex(DAY_ORDER)
    busiest = heat.stack().idxmax()
    show(px.imshow(heat, color_continuous_scale=HEAT, aspect="auto",
                   labels=dict(x="Hour of day", y="Day", color="Bookings")),
         "Weekday × hour demand",
         f"Busiest slot: **{busiest[0]} at {busiest[1]}:00** ({heat.max().max():,.0f} bookings).", 460)

    mix = (df.groupby(["booking_channel", "appointment_type"]).size()
           / df.groupby("booking_channel").size() * 100).reset_index(name="share")
    show(px.bar(mix, x="booking_channel", y="share", color="appointment_type", barmode="stack",
                color_discrete_sequence=PALETTE, text_auto=".0f",
                labels={"share": "Share of channel (%)", "booking_channel": "Channel"}),
         "Appointment-type mix within each channel",
         "Each bar adds to 100%, so you can compare how each channel's bookings are split.")

# ---------------- Tab 2: No-show risk ----------------
avg_lead_time = df["booking_lead_days"].mean()

with tab_risk:
    st.caption("Which factors make a booked patient less likely to attend.")
    tab_kpis([
        ("No-shows", f"{int(base['is_no_show'].sum()):,}", None),
        ("Highest lead-time rate", f"{base.groupby('lead_band')['is_no_show'].mean().max() * 100:.1f}%", None),
        ("Avg booking lead time", f"{avg_lead_time:.1f} days", "Average days between booking and appointment."),
        ("Specialties above average", f"{(base.groupby('specialty')['is_no_show'].mean() * 100 > overall).sum()}", None),
    ])
    lead = rate_table(base, "lead_band").set_index("lead_band").reindex(LEAD_BANDS).reset_index()
    fig = px.bar(lead, x="lead_band", y="rate_pct", color="rate_pct", text=lead["rate_pct"].map("{:.1f}%".format),
                 color_continuous_scale=["#34D399", "#FBBF24", "#F87171"],
                 labels={"rate_pct": "No-show rate (%)", "lead_band": "Booking lead time"})
    fig.update_traces(textposition="outside")
    fig.add_hline(y=overall, line_dash="dash", line_color="#F9FAFB", annotation_text=f"Overall {overall:.2f}%")
    show(fig, "No-show rate by booking lead time",
         f"Lead time matters: {hi_lo(lead.dropna(subset=['rate_pct']), 'lead_band', 'rate_pct', '%')}")

    tod = base.groupby(["time_of_day", "weekend"])["is_no_show"].mean().mul(100).reset_index(name="rate_pct")
    show(px.bar(tod, x="time_of_day", y="rate_pct", color="weekend", barmode="group",
                color_discrete_map={"Weekday": "#60A5FA", "Weekend": "#F472B6"}, text_auto=".1f",
                labels={"rate_pct": "No-show rate (%)", "time_of_day": "Time of day"}),
         "Time of day and weekend effect",
         "Compare each time slot's weekday bar with its weekend bar.")

    rem = rate_table(base, "reminder_type").set_index("reminder_type").reindex(REMINDER_ORDER).reset_index()
    baseline = rem.loc[rem["reminder_type"] == "No Reminder", "rate_pct"].iloc[0]
    fig = px.bar(rem, x="reminder_type", y="rate_pct", color="reminder_type", text_auto=".1f",
                 color_discrete_sequence=["#F87171", "#60A5FA", "#34D399", "#A78BFA"],
                 labels={"rate_pct": "No-show rate (%)", "reminder_type": "Reminder type"})
    fig.add_hline(y=baseline, line_dash="dot", line_color="#F9FAFB", annotation_text=f"No reminder {baseline:.2f}%")
    show(fig, "Reminder effectiveness",
         f"No reminder: **{baseline:.2f}%** missed. Lowest: **{rem['rate_pct'].min():.2f}%** "
         f"({rem.loc[rem['rate_pct'].idxmin(), 'reminder_type']}).")

    spec = rate_table(base, "specialty").sort_values("rate_pct")
    fig = px.bar(spec, x="rate_pct", y="specialty", orientation="h", color="rate_pct",
                 color_continuous_scale=HEAT, text_auto=".1f",
                 labels={"rate_pct": "No-show rate (%)", "specialty": "Specialty"})
    fig.add_vline(x=overall, line_dash="dash", line_color="#F9FAFB", annotation_text=f"Overall {overall:.2f}%")
    show(fig, "No-show rate by specialty", hi_lo(spec, "specialty", "rate_pct", "%"), 520)

    city = rate_table(base, "city").sort_values("rate_pct", ascending=False)
    fig = px.bar(city, x="city", y="rate_pct", color="city", color_discrete_sequence=PALETTE, text_auto=".1f",
                 labels={"rate_pct": "No-show rate (%)", "city": "City"})
    fig.add_hline(y=overall, line_dash="dash", line_color="#F9FAFB", annotation_text=f"Overall {overall:.2f}%")
    show(fig, "No-show rate by city", hi_lo(city, "city", "rate_pct", "%"))

    tc = base.pivot_table(index="appointment_type", columns="booking_channel", values="is_no_show", aggfunc="mean") * 100
    show(px.imshow(tc, text_auto=".1f", color_continuous_scale=["#34D399", "#FBBF24", "#F87171"], aspect="auto",
                   labels=dict(x="Booking channel", y="Appointment type", color="No-show %")),
         "Appointment type × channel risk", "Darker red marks the highest-risk combinations.", 400)

# ---------------- Tab 3: Patients & engagement ----------------
with tab_pat:
    st.caption("Who the patients are, how loyal they are, and whether membership changes attendance.")
    tab_kpis([
        ("Unique patients", f"{df['patient_id'].nunique():,}", None),
        ("Repeat-visit share", f"{(df['repeat_visit'] == 'Yes').mean() * 100:.1f}%", None),
        ("Member no-show rate", f"{base.loc[base['apollo_member'] == 'Yes', 'is_no_show'].mean() * 100:.1f}%", None),
        ("Non-member no-show rate", f"{base.loc[base['apollo_member'] == 'No', 'is_no_show'].mean() * 100:.1f}%", None),
    ])
    pri = (base.assign(prior=base["patient_prior_no_shows"].clip(upper=5))
           .groupby("prior")["is_no_show"].mean().mul(100).reset_index(name="rate_pct"))
    fig = px.line(pri, x="prior", y="rate_pct", markers=True,
                  labels={"prior": "Prior no-shows (5 = 5+)", "rate_pct": "No-show rate (%)"})
    fig.update_traces(line=dict(color="#F472B6", width=4), marker=dict(size=12))
    show(fig, "No-show rate by prior no-show history",
         f"Rate rises from **{pri['rate_pct'].iloc[0]:.1f}%** (no prior no-shows) to **{pri['rate_pct'].iloc[-1]:.1f}%** (5+).")

    ag = base.pivot_table(index="age_group", columns="patient_gender", values="is_no_show", aggfunc="mean") * 100
    show(px.imshow(ag, text_auto=".1f", color_continuous_scale=HEAT, aspect="auto",
                   labels=dict(x="Gender", y="Age group", color="No-show %")),
         "Age group × gender", "Read across a row to compare genders within an age group.", 420)

    reason = rate_table(base, "visit_reason").sort_values("rate_pct")
    show(px.bar(reason, x="rate_pct", y="visit_reason", orientation="h", color="visit_reason",
                color_discrete_sequence=PALETTE, text_auto=".1f",
                labels={"rate_pct": "No-show rate (%)", "visit_reason": "Visit reason"}),
         "No-show rate by visit reason", hi_lo(reason, "visit_reason", "rate_pct", "%"), 520)

    seg = base.assign(segment=np.where(base["apollo_member"] == "Yes", "Member", "Non-member") + " · " +
                      np.where(base["repeat_visit"] == "Yes", "Repeat", "First-time"))
    seg = rate_table(seg, "segment")
    show(px.bar(seg, x="segment", y="rate_pct", color="segment", color_discrete_sequence=PALETTE, text_auto=".1f",
                labels={"rate_pct": "No-show rate (%)", "segment": "Membership · visit type"}),
         "Membership and visit type", hi_lo(seg, "segment", "rate_pct", "%"))

    chron = rate_table(base, "has_condition")
    show(px.pie(chron, names="has_condition", values="n", hole=0.5,
                color_discrete_sequence=["#60A5FA", "#F472B6"]),
         "Chronic-condition status",
         " · ".join(f"{r.has_condition}: {r.rate_pct:.2f}% no-show" for r in chron.itertuples()))

    visits = df.groupby("patient_id").size().clip(upper=10).value_counts().sort_index().reset_index()
    visits.columns = ["visits", "patients"]
    show(px.bar(visits, x="visits", y="patients", color="visits", color_continuous_scale=HEAT,
                labels={"visits": "Visits booked (10 = 10+)", "patients": "Number of patients"}),
         "Patient loyalty",
         f"{df['patient_id'].nunique():,} unique patients; {(df['repeat_visit'] == 'Yes').mean() * 100:.1f}% of bookings are repeat visits.")

# ---------------- Tab 4: Revenue & finance ----------------
with tab_rev:
    st.caption("Patient revenue from Completed visits, and estimated potential collections from no-shows.")
    tab_kpis([
        ("Patient collections", f"₹{comp['revenue_realized'].sum() / 1e7:,.2f} Cr", "Out-of-pocket, Completed visits."),
        ("Avg revenue per visit", f"₹{comp['revenue_realized'].mean():,.0f}", None),
        ("Est. potential collections", f"₹{estimated_potential_collections / 1e7:,.2f} Cr", "From no-shows."),
        ("Insurance share of visits", f"{(comp['payment_mode'] == 'Insurance').mean() * 100:.1f}%", None),
    ])
    rs = (comp.groupby("specialty")["revenue_realized"].sum().div(1e6)
          .reset_index(name="revenue_mn").sort_values("revenue_mn"))
    show(px.bar(rs, x="revenue_mn", y="specialty", orientation="h", color="revenue_mn",
                color_continuous_scale=["#FBBF24", "#60A5FA", "#A78BFA"], text_auto=".1f",
                labels={"revenue_mn": "Patient revenue (₹ million)", "specialty": "Specialty"}),
         "Patient revenue by specialty",
         f"Top earner: **{rs.iloc[-1]['specialty']}** (₹{rs.iloc[-1]['revenue_mn']:.1f} M).", 520)

    avg_type = (comp.groupby(["specialty", "appointment_type"])["revenue_realized"].mean()
                .reset_index(name="avg_revenue"))
    show(px.bar(avg_type, x="specialty", y="avg_revenue", color="appointment_type", barmode="group",
                color_discrete_sequence=PALETTE, text_auto=".0f",
                labels={"avg_revenue": "Average revenue (₹)", "specialty": "Specialty"}),
         "Average revenue per visit by specialty and type",
         "Compare the bars within each specialty to see which appointment type earns the most per visit.", 500)

    city_rev = comp.groupby("city")["revenue_realized"].sum().reset_index(name="revenue")
    top_city = city_rev.loc[city_rev["revenue"].idxmax()]
    show(px.treemap(city_rev, path=["city"], values="revenue", color="revenue",
                    color_continuous_scale=["#FBBF24", "#34D399", "#60A5FA"]),
         "City revenue share",
         f"**{top_city['city']}** leads with ₹{top_city['revenue'] / 1e7:.2f} Cr.", 480)

    pm = comp.groupby("payment_mode").agg(visits=("appointment_id", "size"),
                                          revenue=("revenue_realized", "sum")).reset_index()
    pm["Visit share %"] = pm["visits"] / pm["visits"].sum() * 100
    pm["Revenue share %"] = pm["revenue"] / pm["revenue"].sum() * 100
    pm = pm.melt(id_vars="payment_mode", value_vars=["Visit share %", "Revenue share %"],
                 var_name="measure", value_name="share")
    show(px.bar(pm, x="payment_mode", y="share", color="measure", barmode="group",
                color_discrete_sequence=["#60A5FA", "#34D399"], text_auto=".1f",
                labels={"share": "Share (%)", "payment_mode": "Payment mode"}),
         "Payment modes: share of visits vs share of revenue",
         "When the visit share is larger than the revenue share, that mode is common but low in value.")

    ins = comp.assign(insurer=np.where(comp["insurance_covered_amount"] > 0, "Insurer paid", "No insurer payment"))
    ins = ins.groupby("insurer")[["actual_fee_charged", "patient_out_of_pocket"]].mean().reset_index()
    ins = ins.melt(id_vars="insurer", var_name="measure", value_name="rupees")
    ins["measure"] = ins["measure"].map({"actual_fee_charged": "Average fee", "patient_out_of_pocket": "Patient pays"})
    show(px.bar(ins, x="insurer", y="rupees", color="measure", barmode="group",
                color_discrete_sequence=["#A78BFA", "#FB923C"], text_auto=".0f",
                labels={"rupees": "Average (₹)", "insurer": ""}),
         "Insurance: average fee vs what the patient pays",
         "Insured patients pay a much smaller share of the fee out of pocket.")

    # Estimated potential collections by specialty
    collections_by_spec  = (df[df["appointment_status"] == "No-Show"]
             .groupby("specialty")["consultation_fee"].sum()
             .mul(realization_rate / 1e6)
             .reset_index(name="estimated_collections_mn")
             .sort_values("estimated_collections_mn"))
    show(
    px.bar(
        collections_by_spec ,
        x="estimated_collections_mn",
        y="specialty",
        orientation="h",
        color="estimated_collections_mn",
        color_continuous_scale=["#FBBF24", "#F87171"],
        text_auto=".2f",
        labels={
            "estimated_collections_mn": "Estimated potential collections (₹ million)",
            "specialty": "Specialty" }),
    "Estimated potential collections from no-shows by specialty",
    "Estimates potential charges using the fee realization rate of completed appointments.", 520)

# ---------------- Tab 5: Doctors & quality ----------------
avg_consult_length = comp["consultation_duration_min"].mean()
with tab_doc:
    st.caption("Doctor utilisation, waiting time and satisfaction. Quality metrics use Completed visits only.")
    tab_kpis([
        ("Avg utilisation", f"{comp['doctor_utilization_pct'].mean():.1f}%", "Completed visits only."),
        ("Avg consultation length", f"{avg_consult_length:.1f} min", "Completed visits only."),
        ("Median wait", f"{comp['wait_time_minutes'].median():.0f} min", "Completed visits only."),
        ("Avg satisfaction", f"{comp['patient_satisfaction_score'].mean():.2f} / 5", None),
        ("Doctors", f"{len(doctors):,}", None),
    ])
    util = comp.groupby("specialty")["doctor_utilization_pct"].mean().reset_index().sort_values("doctor_utilization_pct")
    show(px.bar(util, x="doctor_utilization_pct", y="specialty", orientation="h",
                color="doctor_utilization_pct", color_continuous_scale=HEAT, text_auto=".1f",
                labels={"doctor_utilization_pct": "Average utilisation (%)", "specialty": "Specialty"}),
         "Doctor utilisation by specialty", hi_lo(util, "specialty", "doctor_utilization_pct", "%"), 520)

    show(px.scatter(doctors, x="experience_years", y="consultation_fee", color="specialty",
                    size="total_reviews", hover_name="doctor_name", color_discrete_sequence=PALETTE,
                    labels={"experience_years": "Experience (years)", "consultation_fee": "Listed fee (₹)"}),
         "Doctor experience vs listed fee",
         f"Correlation: **{doctors['experience_years'].corr(doctors['consultation_fee']):.2f}**. Hover a dot for the doctor's name.", 520)

    show(px.box(comp, x="specialty", y="wait_time_minutes", color="specialty", color_discrete_sequence=PALETTE,
                labels={"wait_time_minutes": "Waiting time (minutes)", "specialty": "Specialty"}),
         "Waiting time by specialty",
         f"Median wait: **{comp['wait_time_minutes'].median():.0f} minutes**. Dots beyond the whiskers are long waits.", 520)

    sat = comp.groupby("duration_band")["patient_satisfaction_score"].mean().reset_index()
    fig = px.bar(sat, x="duration_band", y="patient_satisfaction_score", color="duration_band",
                 color_discrete_sequence=PALETTE, text_auto=".2f",
                 labels={"patient_satisfaction_score": "Average satisfaction (out of 5)", "duration_band": "Consultation length"})
    fig.update_yaxes(range=[0, 5])
    show(fig, "Satisfaction by consultation length",
         f"Scores range from **{sat['patient_satisfaction_score'].min():.2f}** to "
         f"**{sat['patient_satisfaction_score'].max():.2f}**, so length makes little difference.")

    sat_spec = comp.groupby("specialty")["patient_satisfaction_score"].mean().reset_index()
    sat_spec = sat_spec.sort_values("patient_satisfaction_score")
    show(px.bar(sat_spec, x="patient_satisfaction_score", y="specialty", orientation="h",
                color="patient_satisfaction_score", color_continuous_scale=HEAT, text_auto=".2f",
                labels={"patient_satisfaction_score": "Average satisfaction (out of 5)", "specialty": "Specialty"}),
         "Satisfaction by specialty", hi_lo(sat_spec, "specialty", "patient_satisfaction_score"), 520)

    st.markdown('<div class="chart-title">Top doctors by rating</div>', unsafe_allow_html=True)
    top = doctors.sort_values("rating", ascending=False).head(15)[
        ["doctor_name", "specialty", "rating", "total_reviews", "experience_years", "consultation_fee"]]
    st.dataframe(top, hide_index=True, use_container_width=True,
                 column_config={"rating": st.column_config.ProgressColumn("Rating", min_value=0, max_value=5, format="%.1f")})

# ---------------- Tab 6: Operations efficiency ----------------
with tab_eff:
    st.caption("How the operation performs over time, by channel and by city, and where to act first.")
    tab_kpis([
        ("Latest 3-month no-show rate",
         f"{base.groupby('month')['is_no_show'].mean().tail(3).mean() * 100:.2f}%", "Average of the last three months."),
        ("Cities tracked", f"{df['city'].nunique()}", None),
        ("Specialties tracked", f"{df['specialty'].nunique()}", None),
        ("Channels tracked", f"{df['booking_channel'].nunique()}", None),
    ])
    # Chart 1: rolling no-show rate by month
    monthly_rate = base.groupby("month")["is_no_show"].mean().mul(100).reset_index(name="rate_pct")
    monthly_rate["rolling_3_month"] = monthly_rate["rate_pct"].rolling(3, min_periods=1).mean()
    fig = px.line(monthly_rate, x="month", y=["rate_pct", "rolling_3_month"], markers=True,
                  color_discrete_map={"rate_pct": "#F87171", "rolling_3_month": "#60A5FA"},
                  labels={"value": "No-show rate (%)", "month": "Month", "variable": ""})
    show(fig, "Monthly no-show rate with 3-month rolling average",
         "Use the rolling line to see the trend, since single months swing with volume.")

    # Chart 2: outcome mix by booking channel
    channel_outcome = (df.groupby(["booking_channel", "appointment_status"]).size()
                       / df.groupby("booking_channel").size() * 100).reset_index(name="share")
    show(px.bar(channel_outcome, x="booking_channel", y="share", color="appointment_status",
                barmode="stack", color_discrete_map=STATUS_COLORS, text_auto=".0f",
                labels={"share": "Share of channel (%)", "booking_channel": "Channel"}),
         "Outcome mix by booking channel",
         "Each bar adds to 100%. A taller red segment means more no-shows through that channel.")

    # Chart 3: doctor utilisation against average waiting time
    doc_ops = comp.groupby("specialty").agg(utilisation=("doctor_utilization_pct", "mean"),
                                            waiting=("wait_time_minutes", "mean"),
                                            visits=("appointment_id", "size")).reset_index()
    show(px.scatter(doc_ops, x="utilisation", y="waiting", size="visits", color="specialty",
                    text="specialty", size_max=40, color_discrete_sequence=PALETTE,
                    labels={"utilisation": "Average utilisation (%)", "waiting": "Average wait (minutes)"}),
         "Utilisation against waiting time, by specialty",
         "Specialties in the bottom-right run busy but keep patients waiting least.", 500)

    # Chart 4: cities compared on no-show rate and revenue
    city_ops = base.groupby("city")["is_no_show"].mean().mul(100).reset_index(name="no_show_pct")
    city_rev_ops = comp.groupby("city")["revenue_realized"].sum().div(1e6).reset_index(name="revenue_mn")
    city_ops = city_ops.merge(city_rev_ops, on="city", how="left")
    show(px.scatter(city_ops, x="no_show_pct", y="revenue_mn", size="revenue_mn", color="city",
                    text="city", size_max=40, color_discrete_sequence=PALETTE,
                    labels={"no_show_pct": "No-show rate (%)", "revenue_mn": "Revenue (₹ million)"}),
         "Cities: no-show rate against revenue",
         "Cities in the top-right combine high revenue with high no-shows, which makes them the priority to fix.", 480)

    # Chart 5: specialty scorecard, ranked by the average of three normalised measures
    score = rate_table(base, "specialty")[["specialty", "rate_pct"]].rename(columns={"rate_pct": "no_show_pct"})
    score = score.merge(comp.groupby("specialty")["patient_satisfaction_score"].mean().reset_index(),
                        on="specialty", how="left")
    score = score.merge(comp.groupby("specialty")["wait_time_minutes"].mean().reset_index(),
                        on="specialty", how="left")
    scaled = score[["no_show_pct", "patient_satisfaction_score", "wait_time_minutes"]]
    scaled = (scaled - scaled.min()) / (scaled.max() - scaled.min())
    score["scorecard"] = (1 - scaled["no_show_pct"] + scaled["patient_satisfaction_score"]
                          + (1 - scaled["wait_time_minutes"])) / 3 * 100
    score = score.sort_values("scorecard")
    show(px.bar(score, x="scorecard", y="specialty", orientation="h", color="scorecard",
                color_continuous_scale=["#F87171", "#FBBF24", "#34D399"], text_auto=".0f",
                labels={"scorecard": "Scorecard (0–100, higher is better)", "specialty": "Specialty"}),
         "Specialty scorecard",
         "Combines low no-show rate, high satisfaction and short waits, each scaled from 0 to 1 and averaged.", 520)