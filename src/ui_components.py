import html
import streamlit as st


# ==========================================
# CAREERINTEL AI - GLOBAL DESIGN SYSTEM
# ==========================================

COLORS = {
    "background": "#0B1120",
    "card": "#151D30",
    "primary": "#8B5CF6",
    "secondary": "#6366F1",
    "success": "#2DD4BF",
    "warning": "#FBBF24",
    "danger": "#F87171",
    "text": "#F8FAFC",
    "muted": "#94A3B8",
    "border": "#263248"
}

CHART_COLORS = [
    "#8B5CF6",
    "#6366F1",
    "#2DD4BF",
    "#60A5FA",
    "#F472B6",
    "#FBBF24",
    "#A78BFA",
    "#34D399"
]


# ==========================================
# GLOBAL STYLING
# ==========================================

def apply_global_style():

    st.html("""
    <style>

    .stApp {
        background-color: #0B1120;
        color: #F8FAFC;
    }

    .block-container {
        max-width: 1400px;
        padding-top: 2.5rem;
        padding-bottom: 3rem;
    }

    /* Sidebar */

    [data-testid="stSidebar"] {
        background: linear-gradient(
            180deg,
            #151D30 0%,
            #0B1120 100%
        );
        border-right: 1px solid #263248;
    }

    [data-testid="stSidebarNav"] a {
        border-radius: 10px;
        padding: 10px;
        margin-bottom: 4px;
    }

    [data-testid="stSidebarNav"] a:hover {
        background-color: rgba(139,92,246,0.15);
    }

    /* Metric cards */

    [data-testid="stMetric"] {
        background-color: #151D30;
        border: 1px solid #263248;
        border-radius: 16px;
        padding: 20px;
        min-height: 120px;
    }

    [data-testid="stMetricValue"] {
        color: #F8FAFC;
        font-weight: 700;
    }

    [data-testid="stMetricLabel"] {
        color: #94A3B8;
    }

    /* Buttons */

    .stButton > button,
    .stDownloadButton > button,
    .stFormSubmitButton > button {
        background: linear-gradient(
            135deg,
            #7C3AED,
            #6366F1
        );
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.65rem 1.2rem;
        font-weight: 600;
        transition: all 0.2s ease;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover,
    .stFormSubmitButton > button:hover {
        color: white;
        filter: brightness(1.12);
        box-shadow: 0 4px 20px
            rgba(139,92,246,0.25);
    }

    .stButton > button:disabled,
    .stFormSubmitButton > button:disabled {
        opacity: 0.45;
        cursor: not-allowed;
    }

    /* Forms */

    [data-testid="stForm"] {
        background-color: #151D30;
        border: 1px solid #263248;
        border-radius: 16px;
        padding: 24px;
    }

    /* Tabs */

    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
    }

    .stTabs [data-baseweb="tab"] {
        background-color: #151D30;
        border-radius: 10px 10px 0 0;
        padding: 10px 18px;
    }

    .stTabs [aria-selected="true"] {
        color: #C4B5FD;
    }

    /* Expanders */

    [data-testid="stExpander"] {
        background-color: #151D30;
        border: 1px solid #263248;
        border-radius: 12px;
    }

    /* Hero section */

    .ci-hero {
        background: linear-gradient(
            120deg,
            #241747 0%,
            #1E2450 55%,
            #151D30 100%
        );
        border: 1px solid #433568;
        border-radius: 24px;
        padding: clamp(24px, 5vw, 48px);
        margin-bottom: 20px;
    }

    .ci-eyebrow {
        color: #C4B5FD;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 2px;
        text-transform: uppercase;
    }

    .ci-hero-title {
        color: #FFFFFF;
        font-size: clamp(28px, 4vw, 48px);
        font-weight: 800;
        line-height: 1.2;
        margin-top: 14px;
        margin-bottom: 14px;
    }

    .ci-hero-description {
        color: #CBD5E1;
        font-size: 16px;
        line-height: 1.7;
        max-width: 850px;
    }

    /* Feature cards */

    .ci-card {
        background-color: #151D30;
        border: 1px solid #263248;
        border-radius: 16px;
        padding: 24px;
        min-height: 200px;
        margin-bottom: 8px;
        transition: all 0.2s ease;
    }

    .ci-card:hover {
        border-color: #8B5CF6;
        box-shadow: 0 6px 24px
            rgba(139,92,246,0.12);
    }

    .ci-card-icon {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 48px;
        height: 48px;
        background-color: rgba(139,92,246,0.15);
        border: 1px solid #433568;
        border-radius: 12px;
        color: #C4B5FD;
        font-size: 26px;
        margin-bottom: 14px;
    }

    .ci-card-title {
        color: #F8FAFC;
        font-size: 18px;
        font-weight: 700;
        margin-bottom: 8px;
    }

    .ci-card-description {
        color: #94A3B8;
        font-size: 14px;
        line-height: 1.6;
    }

    /* Section headings */

    .ci-section-title {
        color: #F8FAFC;
        font-size: 25px;
        font-weight: 700;
        margin-top: 24px;
        margin-bottom: 6px;
    }

    .ci-section-description {
        color: #94A3B8;
        font-size: 14px;
        margin-bottom: 20px;
    }

    /* Footer */

    .ci-footer {
        text-align: center;
        color: #94A3B8;
        font-size: 13px;
        padding: 24px 10px;
        border-top: 1px solid #263248;
        margin-top: 40px;
        line-height: 1.8;
    }

    /* Mobile responsiveness */

    @media (max-width: 768px) {

        .block-container {
            padding-top: 1.5rem;
            padding-left: 1rem;
            padding-right: 1rem;
        }

        .ci-card {
            padding: 18px;
            min-height: auto;
        }

        .ci-hero {
            border-radius: 16px;
        }

        [data-testid="stMetric"] {
            padding: 12px;
        }

        [data-testid="stForm"] {
            padding: 16px;
        }
    }

    </style>
    """)


# ==========================================
# HERO SECTION
# ==========================================

def render_hero(
    title,
    description,
    eyebrow="AI-Powered Career Intelligence"
):

    st.html(
        f"""
        <div class="ci-hero">
            <div class="ci-eyebrow">
                {html.escape(str(eyebrow))}
            </div>
            <div class="ci-hero-title">
                {html.escape(str(title))}
            </div>
            <div class="ci-hero-description">
                {html.escape(str(description))}
            </div>
        </div>
        """
    )


# ==========================================
# SECTION HEADING
# ==========================================

def render_section(title, description=""):

    st.html(
        f"""
        <div class="ci-section-title">
            {html.escape(str(title))}
        </div>
        <div class="ci-section-description">
            {html.escape(str(description))}
        </div>
        """
    )


# ==========================================
# FEATURE CARD
# ==========================================

def render_feature_card(
    icon,
    title,
    description
):

    st.html(
        f"""
        <div class="ci-card">
            <div class="ci-card-icon">
                {html.escape(str(icon))}
            </div>
            <div class="ci-card-title">
                {html.escape(str(title))}
            </div>
            <div class="ci-card-description">
                {html.escape(str(description))}
            </div>
        </div>
        """
    )


# ==========================================
# PLOTLY CHART STYLING
# ==========================================

def style_chart(fig, height=420):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#151D30",
        plot_bgcolor="#151D30",

        font=dict(
            family="Arial",
            color="#F8FAFC",
            size=12
        ),

        colorway=CHART_COLORS,

        height=height,

        margin=dict(
            l=30,
            r=30,
            t=50,
            b=30
        ),

        legend=dict(
            bgcolor="rgba(0,0,0,0)"
        ),

        hoverlabel=dict(
            bgcolor="#241747",
            font_color="#FFFFFF"
        )
    )

    fig.update_xaxes(
        gridcolor="#263248",
        zerolinecolor="#263248"
    )

    fig.update_yaxes(
        gridcolor="#263248",
        zerolinecolor="#263248"
    )

    return fig


# ==========================================
# FOOTER
# ==========================================

def render_footer():

    st.html("""
    <div class="ci-footer">
        <strong>
            CareerIntel AI — Version 1.0
        </strong>
        <br>
        AI/ML & Data Analytics Portfolio Project
        <br>
        Developed by Koramutla Sai Sindhura
        <br>
        Historical market intelligence.
        Salary estimates are indicative.
    </div>
    """)