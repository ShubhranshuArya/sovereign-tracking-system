"""Sovereign Tracker dashboard (Streamlit).

Three feeds -- Govt Changes, Regulations, Tenders. Events appear immediately on
storage (optimistic display); each card shows the source link, the verbatim
quote (the proof), and a qa_status badge so trust is visible without hiding
anything. Filters: event type, date range, QA status.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent.parent))

from pipeline import db  # noqa: E402

EVENT_TABS = [
    ("Govt Changes", "ministerial_change"),
    ("Regulations", "regulation_change"),
    ("Tenders", "tender"),
]

QA_BADGE = {
    "pending": ("QA pending", "gray"),
    "checking": ("QA checking", "blue"),
    "pass": ("QA pass", "green"),
    "flagged": ("QA flagged", "red"),
}


@st.cache_data(ttl=10)
def load_events() -> pd.DataFrame:
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, country, event_type, title_en, summary_en,
                       entities_json, effective_date, source_name, source_url,
                       source_quote, trust_tier, language, ingested_at,
                       qa_status, qa_reason
                FROM events
                ORDER BY ingested_at DESC
                """
            )
            rows = cur.fetchall()
    return pd.DataFrame(rows)


def render_card(row: pd.Series) -> None:
    label, color = QA_BADGE.get(row["qa_status"], ("QA", "gray"))
    with st.container(border=True):
        top = st.columns([0.8, 0.2])
        with top[0]:
            st.markdown(f"**{row['title_en']}**")
        with top[1]:
            st.markdown(f":{color}[{label}]")

        meta = []
        if pd.notna(row.get("effective_date")) and row.get("effective_date"):
            meta.append(f"Effective {row['effective_date']}")
        meta.append(f"Tier {row['trust_tier']}")
        meta.append(row["source_name"])
        st.caption("  ·  ".join(str(m) for m in meta))

        if row.get("summary_en"):
            st.write(row["summary_en"])

        st.markdown(f"> {row['source_quote']}")

        link_cols = st.columns([0.6, 0.4])
        with link_cols[0]:
            if row.get("source_url"):
                st.markdown(f"[Source]({row['source_url']})")
        with link_cols[1]:
            if row["qa_status"] == "flagged" and row.get("qa_reason"):
                st.caption(f"Flagged: {row['qa_reason']}")


def main() -> None:
    st.set_page_config(page_title="Sovereign Tracker", layout="wide")
    st.title("Sovereign Tracker")
    st.caption("Egypt — ministerial changes, regulations, and tenders from authoritative public sources.")

    try:
        df = load_events()
    except Exception as err:
        st.error(f"Could not load events: {err}")
        return

    with st.sidebar:
        st.header("Filters")
        qa_options = ["pending", "checking", "pass", "flagged"]
        qa_filter = st.multiselect("QA status", qa_options, default=qa_options)
        date_from = st.date_input("From date", value=None)
        if st.button("Refresh"):
            st.cache_data.clear()
            st.rerun()

        st.divider()
        if not df.empty:
            st.metric("Total events", len(df))
            flagged = int((df["qa_status"] == "flagged").sum())
            st.metric("Flagged (reliability signal)", flagged)

    if df.empty:
        st.info("No events yet. The poller and extractor will populate this as sources are ingested.")
        return

    if qa_filter:
        df = df[df["qa_status"].isin(qa_filter)]
    if date_from:
        df = df[pd.to_datetime(df["ingested_at"]).dt.date >= date_from]

    tabs = st.tabs([f"{label} ({int((df['event_type'] == et).sum())})" for label, et in EVENT_TABS])
    for tab, (_, event_type) in zip(tabs, EVENT_TABS):
        with tab:
            feed = df[df["event_type"] == event_type]
            if feed.empty:
                st.info("No events in this feed yet.")
                continue
            for _, row in feed.iterrows():
                render_card(row)


if __name__ == "__main__":
    main()
else:
    main()
