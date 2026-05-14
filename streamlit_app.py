from __future__ import annotations

import base64
from datetime import datetime
from typing import Optional

import pandas as pd
import streamlit as st

# Try the package name from requirements.txt first, then the real PyPI name.
GEO_AVAILABLE = True
geo_widget = None
try:
    from streamlit_gps_location import streamlit_gps_location as geo_widget  # type: ignore
except ImportError:
    try:
        from streamlit_geolocation import streamlit_geolocation as geo_widget  # type: ignore
    except ImportError:
        GEO_AVAILABLE = False


st.set_page_config(
    page_title="Field Report",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        .block-container {
            max-width: 480px;
            padding-top: 1.2rem;
            padding-bottom: 3rem;
        }
        h1 { font-size: 1.6rem !important; margin-bottom: 0.2rem; }
        .app-subtitle {
            color: #6b7280;
            font-size: 0.9rem;
            margin-bottom: 1.4rem;
        }
        .section-label {
            text-transform: uppercase;
            letter-spacing: 0.08em;
            font-size: 0.72rem;
            color: #6b7280;
            font-weight: 600;
            margin-top: 1.4rem;
            margin-bottom: 0.4rem;
        }
        .coord-card {
            background: #f3f4f6;
            border-radius: 10px;
            padding: 0.75rem 1rem;
            font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
            font-size: 0.9rem;
            margin-bottom: 0.6rem;
        }
        .stButton>button { width: 100%; }
        .stDownloadButton>button { width: 100%; }
    </style>
    """,
    unsafe_allow_html=True,
)


for key, default in {
    "latitude": None,
    "longitude": None,
    "accuracy": None,
    "photo_bytes": None,
    "report_html": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


def fmt_coord(value: Optional[float], unit: str = "") -> str:
    if value is None:
        return "Not captured"
    try:
        return f"{float(value):.6f}{unit}"
    except (TypeError, ValueError):
        return "Invalid value"


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace("\n", "<br/>")
    )


def build_report_html(
    researcher: str,
    title: str,
    description: str,
    latitude: Optional[float],
    longitude: Optional[float],
    accuracy: Optional[float],
    photo_bytes: Optional[bytes],
    timestamp: datetime,
) -> str:
    if photo_bytes:
        photo_b64 = base64.b64encode(photo_bytes).decode("ascii")
        photo_block = (
            f'<img src="data:image/png;base64,{photo_b64}" '
            'alt="Field photograph" class="photo"/>'
        )
    else:
        photo_block = '<div class="no-photo">No photograph attached</div>'

    if latitude is not None and longitude is not None:
        maps_url = f"https://www.google.com/maps?q={latitude},{longitude}"
        coords_block = f"""
            <table class="kv">
                <tr><th>Latitude</th><td>{latitude:.6f}</td></tr>
                <tr><th>Longitude</th><td>{longitude:.6f}</td></tr>
                <tr><th>Accuracy</th><td>{fmt_coord(accuracy, ' m')}</td></tr>
                <tr><th>Map link</th>
                    <td><a href="{maps_url}">{maps_url}</a></td></tr>
            </table>
        """
    else:
        coords_block = '<p class="muted">No GPS coordinates were captured.</p>'

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Field Report - {esc(title)}</title>
<style>
    @page {{ size: A4; margin: 18mm; }}
    body {{
        font-family: Georgia, 'Times New Roman', serif;
        color: #1f2937;
        line-height: 1.5;
        max-width: 760px;
        margin: 0 auto;
        padding: 24px;
    }}
    header {{
        border-bottom: 3px solid #1f2937;
        padding-bottom: 12px;
        margin-bottom: 28px;
    }}
    header .eyebrow {{
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        text-transform: uppercase;
        letter-spacing: 0.18em;
        font-size: 11px;
        color: #6b7280;
    }}
    header h1 {{ font-size: 28px; margin: 6px 0 4px; }}
    header .meta {{ font-size: 13px; color: #4b5563; }}
    h2 {{
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        font-size: 13px;
        text-transform: uppercase;
        letter-spacing: 0.14em;
        color: #6b7280;
        border-bottom: 1px solid #e5e7eb;
        padding-bottom: 4px;
        margin-top: 32px;
        margin-bottom: 12px;
    }}
    .description {{ white-space: pre-wrap; text-align: justify; }}
    table.kv {{
        border-collapse: collapse;
        width: 100%;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        font-size: 14px;
    }}
    table.kv th {{
        text-align: left;
        width: 32%;
        padding: 6px 10px 6px 0;
        color: #6b7280;
        font-weight: 600;
        vertical-align: top;
    }}
    table.kv td {{ padding: 6px 0; word-break: break-all; }}
    .photo {{
        display: block;
        max-width: 100%;
        max-height: 480px;
        margin: 0 auto;
        border: 1px solid #e5e7eb;
        border-radius: 4px;
    }}
    .no-photo {{
        text-align: center;
        color: #9ca3af;
        font-style: italic;
        padding: 40px 0;
        border: 1px dashed #d1d5db;
        border-radius: 4px;
    }}
    .muted {{ color: #6b7280; font-style: italic; }}
    footer {{
        margin-top: 40px;
        padding-top: 12px;
        border-top: 1px solid #e5e7eb;
        font-size: 11px;
        color: #9ca3af;
        text-align: center;
    }}
    @media print {{ body {{ padding: 0; }} }}
</style>
</head>
<body>

<header>
    <div class="eyebrow">Field Research Report</div>
    <h1>{esc(title)}</h1>
    <div class="meta">
        Researcher: <strong>{esc(researcher)}</strong> &middot;
        {timestamp.strftime('%B %d, %Y at %H:%M')}
    </div>
</header>

<h2>Description</h2>
<div class="description">{esc(description)}</div>

<h2>Location</h2>
{coords_block}

<h2>Visual evidence</h2>
{photo_block}

<footer>
    Document generated on {timestamp.strftime('%Y-%m-%d %H:%M:%S')} &middot;
    Field Scientist Reporting App
</footer>

</body>
</html>"""


st.title("Field Report")
st.markdown(
    '<div class="app-subtitle">'
    "Document a discovery with notes, location and photo evidence."
    "</div>",
    unsafe_allow_html=True,
)

st.markdown('<div class="section-label">1. Researcher</div>',
            unsafe_allow_html=True)
researcher = st.text_input(
    "Name of the researcher",
    placeholder="e.g. Dr. Ana Vidal",
)
title = st.text_input(
    "Title of the discovery",
    placeholder="e.g. Lichen colony at 1,800 m altitude",
)
description = st.text_area(
    "Description / field notes",
    placeholder="Habitat, behaviour, environmental conditions, sample size...",
    height=140,
)

st.markdown('<div class="section-label">2. GPS Location</div>',
            unsafe_allow_html=True)

if GEO_AVAILABLE and geo_widget is not None:
    st.caption("Tap the button below and accept the browser's location prompt.")
    try:
        location = geo_widget()
    except Exception as exc:
        st.error(f"Could not initialise the GPS widget: {exc}")
        location = None

    if isinstance(location, dict):
        lat = location.get("latitude")
        lon = location.get("longitude")
        acc = location.get("accuracy")
        if lat is not None and lon is not None:
            st.session_state.latitude = lat
            st.session_state.longitude = lon
            st.session_state.accuracy = acc
else:
    st.warning(
        "The GPS component is not installed. Enter coordinates manually below."
    )
    col_lat, col_lon = st.columns(2)
    with col_lat:
        manual_lat = st.number_input(
            "Latitude", min_value=-90.0, max_value=90.0,
            value=0.0, format="%.6f",
        )
    with col_lon:
        manual_lon = st.number_input(
            "Longitude", min_value=-180.0, max_value=180.0,
            value=0.0, format="%.6f",
        )
    if st.button("Use these coordinates"):
        st.session_state.latitude = manual_lat
        st.session_state.longitude = manual_lon
        st.session_state.accuracy = None

if (
    st.session_state.latitude is not None
    and st.session_state.longitude is not None
):
    st.markdown(
        f"""
        <div class="coord-card">
            Latitude: {st.session_state.latitude:.6f}<br/>
            Longitude: {st.session_state.longitude:.6f}<br/>
            Accuracy: {fmt_coord(st.session_state.accuracy, ' m')}
        </div>
        """,
        unsafe_allow_html=True,
    )
    try:
        map_df = pd.DataFrame(
            {
                "lat": [float(st.session_state.latitude)],
                "lon": [float(st.session_state.longitude)],
            }
        )
        st.map(map_df, zoom=14)
    except Exception as exc:
        st.error(f"Could not render map: {exc}")
else:
    st.info("Location has not been captured yet.")

st.markdown('<div class="section-label">3. Visual evidence</div>',
            unsafe_allow_html=True)

photo = st.camera_input("Take a photo of the discovery")
if photo is not None:
    st.session_state.photo_bytes = photo.getvalue()
elif st.session_state.photo_bytes is not None:
    st.caption("Photo captured. Take another to replace it.")

st.markdown('<div class="section-label">4. Report</div>',
            unsafe_allow_html=True)

missing: list[str] = []
if not researcher.strip():
    missing.append("Researcher name")
if not title.strip():
    missing.append("Discovery title")
if not description.strip():
    missing.append("Description")
if st.session_state.latitude is None or st.session_state.longitude is None:
    missing.append("GPS coordinates")
if st.session_state.photo_bytes is None:
    missing.append("Photo")

if missing:
    st.warning(
        "Complete the following before generating the report:\n\n- "
        + "\n- ".join(missing)
    )

if st.button("Generate report", type="primary", disabled=bool(missing)):
    try:
        st.session_state.report_html = build_report_html(
            researcher=researcher.strip(),
            title=title.strip(),
            description=description.strip(),
            latitude=float(st.session_state.latitude),
            longitude=float(st.session_state.longitude),
            accuracy=(
                float(st.session_state.accuracy)
                if st.session_state.accuracy is not None
                else None
            ),
            photo_bytes=st.session_state.photo_bytes,
            timestamp=datetime.now(),
        )
        st.success("Report generated successfully.")
    except Exception as exc:
        st.session_state.report_html = None
        st.error(f"The report could not be generated: {exc}")

if st.session_state.report_html:
    safe_title = "".join(
        c if c.isalnum() or c in ("-", "_") else "_"
        for c in (title or "field_report").strip()
    ) or "field_report"
    filename_base = f"{safe_title}_{datetime.now().strftime('%Y%m%d_%H%M')}"

    st.download_button(
        label="Download report (HTML)",
        data=st.session_state.report_html.encode("utf-8"),
        file_name=f"{filename_base}.html",
        mime="text/html",
    )
    st.caption(
        "Open the downloaded file in your browser, then choose "
        "Print -> Save as PDF to obtain a portable PDF copy."
    )

    with st.expander("Preview the report"):
        st.components.v1.html(
            st.session_state.report_html, height=720, scrolling=True
        )
