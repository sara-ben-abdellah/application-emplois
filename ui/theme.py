import base64
from pathlib import Path
from typing import Optional

import streamlit as st

# Nom officiel de l'application (partagé par tous les espaces : admin, enseignant, étudiant)
NOM_APP = "Portail Emploi du Temps"

# Dossier contenant les icônes PNG (sun.png, moon.png)
DOSSIER_ASSETS = Path(__file__).resolve().parent.parent / "assets"

# Palettes centralisées : modifier une couleur ici met à jour toute l'application
THEME_CLAIR = {
    "bg": "#FAFAFA",
    "surface": "#FFFFFF",
    "surface_hover": "#F3F4F6",
    "input_bg": "#EEF1F6",
    "text": "#111827",
    "text_muted": "#6B7280",
    "border": "#E5E7EB",
    "accent": "#7C3AED",
    "accent_hover": "#6D28D9",
    "accent_soft": "rgba(124, 58, 237, 0.12)",
}

THEME_SOMBRE = {
    "bg": "#0F1117",
    "surface": "#181B23",
    "surface_hover": "#222633",
    "input_bg": "#1D212B",
    "text": "#F3F4F6",
    "text_muted": "#9CA3AF",
    "border": "#2A2F3D",
    "accent": "#8B5CF6",
    "accent_hover": "#A78BFA",
    "accent_soft": "rgba(139, 92, 246, 0.18)",
}


def obtenir_mode_theme() -> str:
    """Retourne le mode actif ('light' ou 'dark') stocké dans la session."""
    if "theme" not in st.session_state:
        st.session_state["theme"] = "light"
    return st.session_state["theme"]


def charger_icone_base64(nom_fichier: str) -> Optional[str]:
    """Lit une icône PNG dans assets/ et la convertit en base64 pour HTML/CSS."""
    chemin_icone = DOSSIER_ASSETS / nom_fichier
    if not chemin_icone.exists():
        return None
    return base64.b64encode(chemin_icone.read_bytes()).decode("ascii")


def bouton_changer_theme(cle: str = "btn_theme") -> None:
    """Affiche un bouton circulaire avec l'icône lune/soleil (PNG) pour basculer le thème."""
    mode_actuel = obtenir_mode_theme()
    nom_icone = "moon.png" if mode_actuel == "light" else "sun.png"
    icone_b64 = charger_icone_base64(nom_icone)
    info_bulle = (
        "Passer en mode sombre" if mode_actuel == "light" else "Passer en mode clair"
    )

    if icone_b64 is not None:
        # display: none évite que l'ancre ajoute un espace Flexbox au-dessus du bouton
        st.markdown(
            f"""
            <style>
            div[data-testid="stElementContainer"]:has(.ancre-theme-{cle}),
            div.element-container:has(.ancre-theme-{cle}) {{
                display: none !important;
            }}
            div[data-testid="stElementContainer"]:has(.ancre-theme-{cle}) + div[data-testid="stElementContainer"] div[data-testid="stButton"],
            div.element-container:has(.ancre-theme-{cle}) + div.element-container div[data-testid="stButton"] {{
                display: flex;
                justify-content: flex-end;
                align-items: center;
                margin: 0 !important;
            }}
            div[data-testid="stElementContainer"]:has(.ancre-theme-{cle}) + div[data-testid="stElementContainer"] button,
            div.element-container:has(.ancre-theme-{cle}) + div.element-container button {{
                width: 44px !important;
                min-width: 44px !important;
                height: 44px !important;
                min-height: 44px !important;
                padding: 0 !important;
                border-radius: 999px !important;
                background-color: var(--surface) !important;
                background-image: url("data:image/png;base64,{icone_b64}") !important;
                background-repeat: no-repeat !important;
                background-position: center !important;
                background-size: 20px 20px !important;
                color: transparent !important;
                box-shadow: 0 2px 10px rgba(0, 0, 0, 0.08);
            }}
            div[data-testid="stElementContainer"]:has(.ancre-theme-{cle}) + div[data-testid="stElementContainer"] button p,
            div.element-container:has(.ancre-theme-{cle}) + div.element-container button p {{
                margin: 0 !important;
                line-height: 1 !important;
            }}
            </style>
            <span class="ancre-theme-{cle}"></span>
            """,
            unsafe_allow_html=True,
        )
        libelle = " "
    else:
        libelle = "🌙" if mode_actuel == "light" else "☀️"

    if st.button(libelle, key=cle, type="secondary", help=info_bulle):
        st.session_state["theme"] = "dark" if mode_actuel == "light" else "light"
        st.rerun()


def appliquer_theme() -> None:
    """Injecte la police Inter, les variables CSS et les styles de base clair/sombre."""
    mode_actuel = obtenir_mode_theme()
    palette = THEME_CLAIR if mode_actuel == "light" else THEME_SOMBRE

    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        :root {{
            --bg: {palette["bg"]};
            --surface: {palette["surface"]};
            --surface-hover: {palette["surface_hover"]};
            --input-bg: {palette["input_bg"]};
            --text: {palette["text"]};
            --text-muted: {palette["text_muted"]};
            --border: {palette["border"]};
            --accent: {palette["accent"]};
            --accent-hover: {palette["accent_hover"]};
            --accent-soft: {palette["accent_soft"]};
            --font-sans: "Inter", system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
            color-scheme: {mode_actuel};
        }}

        /* Police professionnelle simple (sans écraser les icônes Material de Streamlit) */
        .stApp,
        .stApp p,
        .stApp label,
        .stApp li,
        .stApp input,
        .stApp textarea,
        .stApp button,
        .stApp select {{
            font-family: var(--font-sans);
        }}

        .stApp {{
            background-color: var(--bg);
            color: var(--text);
        }}

        /* On masque l'en-tête, la sidebar par défaut et l'aide "Press Enter to submit" */
        header[data-testid="stHeader"],
        footer,
        #MainMenu,
        [data-testid="stSidebar"],
        [data-testid="collapsedControl"],
        div[data-testid="InputInstructions"] {{
            display: none !important;
        }}

        .block-container {{
            max-width: 1320px;
            padding: 1.25rem 2rem 3rem 2rem;
        }}

        h1, h2, h3, h4 {{
            color: var(--text) !important;
            font-family: var(--font-sans) !important;
            font-weight: 600 !important;
            letter-spacing: -0.02em;
        }}

        p, label, li, .stMarkdown {{
            color: var(--text);
        }}

        .stCaption, [data-testid="stCaptionContainer"] {{
            color: var(--text-muted) !important;
        }}

        hr {{
            border-color: var(--border) !important;
        }}

        /* Champs texte, nombre, date et selectbox adaptés aux deux modes */
        .stTextInput div[data-testid="stTextInputRootElement"],
        .stTextInput div[data-baseweb="input"],
        .stTextInput div[data-baseweb="base-input"],
        div[data-testid="stTextInputRootElement"],
        div[data-testid="stTextInput"] [data-baseweb="input"],
        div[data-testid="stTextInput"] [data-baseweb="base-input"],
        div[data-testid="stNumberInput"] [data-baseweb="input"],
        div[data-testid="stDateInput"] [data-baseweb="input"],
        div[data-testid="stSelectbox"] [data-baseweb="select"] > div,
        div[data-testid="stMultiSelect"] [data-baseweb="select"] > div {{
            background-color: var(--surface) !important;
            background: var(--surface) !important;
            color: var(--text) !important;
            border: 1px solid var(--border) !important;
            border-radius: 10px !important;
            color-scheme: {mode_actuel} !important;
        }}

        .stTextInput input,
        div[data-testid="stTextInput"] input,
        div[data-testid="stNumberInput"] input,
        div[data-testid="stDateInput"] input,
        div[data-testid="stTextArea"] textarea {{
            background-color: var(--surface) !important;
            background: var(--surface) !important;
            color: var(--text) !important;
            -webkit-text-fill-color: var(--text) !important;
            caret-color: var(--text) !important;
            border-radius: 10px !important;
            color-scheme: {mode_actuel} !important;
        }}

        div[data-testid="stTextArea"] textarea {{
            border: 1px solid var(--border) !important;
        }}

        div[data-testid="stSelectbox"] [data-baseweb="select"] span,
        div[data-testid="stSelectbox"] [data-baseweb="select"] input,
        div[data-testid="stSelectbox"] svg {{
            color: var(--text) !important;
            -webkit-text-fill-color: var(--text) !important;
            fill: var(--text-muted) !important;
        }}

        /* Menus déroulants (popover) des selectbox */
        div[data-baseweb="popover"]:not(:has(div[data-testid="stTooltipContent"])) [data-baseweb="menu"],
        div[data-baseweb="popover"]:not(:has(div[data-testid="stTooltipContent"])) ul {{
            background-color: var(--surface) !important;
            border: 1px solid var(--border) !important;
            border-radius: 10px !important;
        }}

        div[data-baseweb="popover"]:not(:has(div[data-testid="stTooltipContent"])) li[role="option"] {{
            background-color: var(--surface) !important;
            color: var(--text) !important;
        }}

        div[data-baseweb="popover"]:not(:has(div[data-testid="stTooltipContent"])) li[role="option"]:hover {{
            background-color: var(--accent-soft) !important;
            color: var(--accent) !important;
        }}

        .stTextInput input::placeholder,
        div[data-testid="stTextInput"] input::placeholder,
        div[data-testid="stTextArea"] textarea::placeholder {{
            color: var(--text-muted) !important;
            -webkit-text-fill-color: var(--text-muted) !important;
            opacity: 1 !important;
        }}

        div[data-testid="stTextInputRootElement"]:focus-within,
        div[data-testid="stNumberInput"] [data-baseweb="input"]:focus-within,
        div[data-testid="stDateInput"] [data-baseweb="input"]:focus-within,
        div[data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within,
        div[data-testid="stTextArea"] textarea:focus {{
            border-color: var(--accent) !important;
            box-shadow: 0 0 0 3px var(--accent-soft) !important;
        }}

        /* Cartes KPI (st.metric) et formulaires */
        div[data-testid="stMetric"] {{
            background-color: var(--surface);
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 1rem 1.2rem;
        }}

        div[data-testid="stMetricLabel"] p {{
            color: var(--text-muted) !important;
            font-size: 0.85rem !important;
            font-weight: 500 !important;
        }}

        div[data-testid="stMetricValue"] {{
            color: var(--text) !important;
            font-weight: 600 !important;
        }}

        div[data-testid="stForm"] {{
            background-color: var(--surface);
            border: 1px solid var(--border);
            border-radius: 14px;
            padding: 1.5rem;
        }}

        /* Onglets (st.tabs) propres avec soulignement violet */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 6px;
            border-bottom: 1px solid var(--border);
        }}

        .stTabs [data-baseweb="tab"] {{
            color: var(--text-muted) !important;
            font-weight: 500;
            padding: 0.6rem 1rem;
        }}

        .stTabs [aria-selected="true"] {{
            color: var(--accent) !important;
            border-bottom: 2px solid var(--accent) !important;
            font-weight: 600;
        }}

        /* Boutons principaux et de formulaire : fond violet, texte toujours blanc */
        button[kind="primary"],
        button[data-testid="stBaseButton-primary"],
        button[data-testid="stBaseButton-primaryFormSubmit"],
        button[data-testid="stBaseButton-secondaryFormSubmit"],
        div[data-testid="stFormSubmitButton"] button,
        div[data-testid="stDownloadButton"] button {{
            background-color: var(--accent) !important;
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
            border: 1px solid var(--accent) !important;
            border-radius: 9px !important;
            font-weight: 500 !important;
            transition: background-color 0.15s ease, border-color 0.15s ease;
        }}

        button[kind="primary"] *,
        button[data-testid="stBaseButton-primary"] *,
        button[data-testid="stBaseButton-primaryFormSubmit"] *,
        button[data-testid="stBaseButton-secondaryFormSubmit"] *,
        div[data-testid="stFormSubmitButton"] button *,
        div[data-testid="stFormSubmitButton"] button p,
        div[data-testid="stDownloadButton"] button * {{
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
        }}

        button[kind="primary"]:hover,
        button[data-testid="stBaseButton-primary"]:hover,
        button[data-testid="stBaseButton-primaryFormSubmit"]:hover,
        button[data-testid="stBaseButton-secondaryFormSubmit"]:hover,
        div[data-testid="stFormSubmitButton"] button:hover,
        div[data-testid="stDownloadButton"] button:hover {{
            background-color: var(--accent-hover) !important;
            border-color: var(--accent-hover) !important;
            color: #FFFFFF !important;
        }}

        /* Boutons secondaires (navigation haute, actions neutres, toggle thème) */
        button[kind="secondary"],
        button[data-testid="stBaseButton-secondary"] {{
            background-color: var(--surface) !important;
            color: var(--text) !important;
            border: 1px solid var(--border) !important;
            border-radius: 9px !important;
            font-weight: 500 !important;
            transition: background-color 0.15s ease, border-color 0.15s ease;
        }}

        button[kind="secondary"]:hover,
        button[data-testid="stBaseButton-secondary"]:hover {{
            background-color: var(--surface-hover) !important;
            border-color: var(--accent) !important;
        }}

        [data-testid="stAlert"] {{
            border-radius: 10px;
        }}

        /* Infobulles (tooltips) : fond sombre et texte blanc à fort contraste dans les deux modes */
        div[role="tooltip"],
        div[data-baseweb="tooltip"],
        div[data-baseweb="popover"]:has(div[data-testid="stTooltipContent"]) > div,
        div[data-testid="stTooltipContent"] {{
            background-color: #181B23 !important;
            color: #FFFFFF !important;
            border-radius: 8px !important;
        }}

        div[data-baseweb="popover"]:has(div[data-testid="stTooltipContent"]) > div {{
            border: 1px solid #2A2F3D !important;
            box-shadow: 0 6px 18px rgba(0, 0, 0, 0.18) !important;
        }}

        div[role="tooltip"] *,
        div[role="tooltip"] p,
        div[data-baseweb="tooltip"] *,
        div[data-testid="stTooltipContent"],
        div[data-testid="stTooltipContent"] *,
        div[data-testid="stTooltipContent"] p,
        div[data-baseweb="popover"]:has(div[data-testid="stTooltipContent"]) * {{
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
            font-size: 0.85rem !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
