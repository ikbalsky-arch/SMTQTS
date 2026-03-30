"""
components.py — Reusable UI building blocks
"""

import streamlit as st
import pandas as pd
from datetime import date


def metric_card(icon: str, value: str, label: str, color: str = ""):
    style = f"background:{color};" if color else ""
    st.markdown(f"""
    <div class="metric-card" style="{style}">
        <div class="metric-icon">{icon}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-label">{label}</div>
    </div>
    """, unsafe_allow_html=True)


def badge(text: str, variant: str = "green") -> str:
    return f'<span class="badge badge-{variant}">{text}</span>'


def attendance_badge(status: str) -> str:
    mapping = {
        "Hadir":   ("green",  "✅ Hadir"),
        "Sakit":   ("gold",   "🤒 Sakit"),
        "Izin":    ("blue",   "📋 Izin"),
        "Alfa":    ("red",    "❌ Alfa"),
        "On-Time": ("green",  "✅ Tepat Waktu"),
        "Late":    ("gold",   "⚠️ Terlambat"),
        "Absent-Reason":   ("blue", "📋 Absen Beralasan"),
        "Absent-NoReason": ("red",  "❌ Absen Tanpa Alasan"),
    }
    v, t = mapping.get(status, ("gray", status))
    return f'<span class="badge badge-{v}">{t}</span>'


def section_header(icon: str, title: str):
    st.markdown(f"""
    <div class="section-header">
        <span style="font-size:1.3rem">{icon}</span>
        <h3>{title}</h3>
    </div>
    """, unsafe_allow_html=True)


def announcement_cards(announcements):
    if not announcements:
        st.info("Belum ada pengumuman.")
        return
    for ann in announcements:
        st.markdown(f"""
        <div class="announcement-card">
            <div class="ann-date">📅 {ann['date']} · oleh {ann['poster_name']}</div>
            <div class="ann-title">{ann['title']}</div>
            <div class="ann-content">{ann['content']}</div>
        </div>
        """, unsafe_allow_html=True)


def progress_juz(current: float, total: float = 30):
    pct = min(100, round(current / total * 100, 1))
    st.markdown(f"""
    <div style="margin:.4rem 0">
        <div style="display:flex;justify-content:space-between;font-size:.82rem;color:#6b7280;margin-bottom:.3rem">
            <span>Juz {current:.1f} / {total}</span>
            <span>{pct}%</span>
        </div>
        <div class="progress-container">
            <div class="progress-bar" style="width:{pct}%"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def score_chips(scores: dict):
    """Display a row of score chips."""
    chips = ""
    for label, val in scores.items():
        chips += f'<span class="score-chip">📊 {label}: <b>{val}</b></span>&nbsp;'
    st.markdown(f"<div style='display:flex;flex-wrap:wrap;gap:.4rem;margin:.3rem 0'>{chips}</div>",
                unsafe_allow_html=True)


def attendance_summary_chart(records):
    """Show attendance breakdown as colored bars."""
    if not records:
        st.info("Belum ada data kehadiran.")
        return
    counts = {"Hadir": 0, "Sakit": 0, "Izin": 0, "Alfa": 0}
    for r in records:
        st._legacy = True
        s = r["status"] if hasattr(r, "__getitem__") else r
        counts[s] = counts.get(s, 0) + 1
    total = sum(counts.values()) or 1

    cols = st.columns(4)
    icons = {"Hadir": "✅", "Sakit": "🤒", "Izin": "📋", "Alfa": "❌"}
    colors = {
        "Hadir": "linear-gradient(135deg,#1a6b4a,#2d8f63)",
        "Sakit": "linear-gradient(135deg,#c9a227,#f0d98a)",
        "Izin":  "linear-gradient(135deg,#1d4ed8,#60a5fa)",
        "Alfa":  "linear-gradient(135deg,#b91c1c,#f87171)",
    }
    for i, (status, count) in enumerate(counts.items()):
        with cols[i]:
            pct = round(count / total * 100)
            st.markdown(f"""
            <div style="background:{colors[status]};border-radius:12px;padding:1rem;
                        color:white;text-align:center;box-shadow:0 4px 12px rgba(0,0,0,.15)">
                <div style="font-size:1.6rem">{icons[status]}</div>
                <div style="font-size:1.8rem;font-weight:700;font-family:'Playfair Display',serif">{count}</div>
                <div style="font-size:.75rem;opacity:.9;text-transform:uppercase;letter-spacing:.06em">{status}</div>
                <div style="font-size:.8rem;opacity:.8">{pct}%</div>
            </div>
            """, unsafe_allow_html=True)


def grades_table(grades):
    """Render grades as a clean pivot table."""
    if not grades:
        st.info("Belum ada data nilai.")
        return
    df = pd.DataFrame([dict(g) for g in grades])
    if df.empty:
        st.info("Belum ada data nilai.")
        return
    pivot = df.pivot_table(
        values="score",
        index="mapel",
        columns="grade_type",
        aggfunc="mean"
    ).round(1).reset_index()
    pivot.columns.name = None
    st.dataframe(pivot, use_container_width=True, hide_index=True)


def card_container(content_fn, title=None):
    """Wrap content in a styled card."""
    if title:
        st.markdown(f"<div class='card'><h4 style='margin-top:0;color:var(--emerald-dark)'>{title}</h4>",
                    unsafe_allow_html=True)
    else:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
    content_fn()
    st.markdown("</div>", unsafe_allow_html=True)
