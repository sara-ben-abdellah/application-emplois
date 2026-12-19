import base64

import streamlit as st

from models.utilisateur import Utilisateur
from ui.theme import (
    NOM_APP,
    appliquer_theme,
    bouton_changer_theme,
    obtenir_mode_theme,
)

st.set_page_config(
    page_title=f"{NOM_APP} | Connexion",
    layout="wide",
)

if "connecte" not in st.session_state:
    st.session_state["connecte"] = False

PAGES_PAR_ROLE = {
    "admin": "pages/admin.py",
    "enseignant": "pages/teacher.py",
    "etudiant": "pages/student.py",
}


def generer_filigrane_svg_base64(couleur: str) -> str:
    """Construit le SVG de l'emploi du temps (motif 3) en base64 pour CSS ::before."""
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1440 820" fill="none">
        <g stroke="{couleur}" stroke-width="1.3" stroke-opacity="0.50">
            <line x1="120" y1="120" x2="120" y2="780" />
            <line x1="376" y1="120" x2="376" y2="780" />
            <line x1="632" y1="120" x2="632" y2="780" />
            <line x1="888" y1="120" x2="888" y2="780" />
            <line x1="1144" y1="120" x2="1144" y2="780" />
            <line x1="1400" y1="120" x2="1400" y2="780" />

            <line x1="48" y1="162" x2="1400" y2="162" />
            <line x1="48" y1="286" x2="1400" y2="286" />
            <line x1="48" y1="410" x2="1400" y2="410" />
            <line x1="48" y1="534" x2="1400" y2="534" />
            <line x1="48" y1="658" x2="1400" y2="658" />
            <line x1="48" y1="780" x2="1400" y2="780" />
        </g>

        <g fill="{couleur}" font-family="Segoe UI, Arial, sans-serif" font-size="13" font-weight="600" letter-spacing="1.2" opacity="0.72">
            <text x="248" y="146" text-anchor="middle">LUNDI</text>
            <text x="504" y="146" text-anchor="middle">MARDI</text>
            <text x="760" y="146" text-anchor="middle">MERCREDI</text>
            <text x="1016" y="146" text-anchor="middle">JEUDI</text>
            <text x="1272" y="146" text-anchor="middle">VENDREDI</text>

            <text x="48" y="192">09:00</text>
            <text x="48" y="316">10:45</text>
            <text x="48" y="440">12:30</text>
            <text x="48" y="564">14:15</text>
            <text x="48" y="688">16:00</text>
        </g>

        <!-- Blocs de séances en filigrane (colonnes gauche et droite) -->
        <rect x="136" y="178" width="224" height="92" rx="14" fill="{couleur}" fill-opacity="0.52" />
        <rect x="136" y="426" width="224" height="92" rx="14" stroke="{couleur}" stroke-width="2" fill="{couleur}" fill-opacity="0.18" />
        <rect x="136" y="674" width="224" height="90" rx="14" fill="{couleur}" fill-opacity="0.38" />

        <rect x="392" y="302" width="224" height="92" rx="14" fill="{couleur}" fill-opacity="0.34" />
        <rect x="392" y="550" width="224" height="92" rx="14" stroke="{couleur}" stroke-width="2" fill="{couleur}" fill-opacity="0.20" />

        <rect x="904" y="178" width="224" height="92" rx="14" stroke="{couleur}" stroke-width="2" fill="{couleur}" fill-opacity="0.20" />
        <rect x="904" y="550" width="224" height="92" rx="14" fill="{couleur}" fill-opacity="0.44" />

        <rect x="1160" y="302" width="224" height="92" rx="14" fill="{couleur}" fill-opacity="0.52" />
        <rect x="1160" y="426" width="224" height="92" rx="14" stroke="{couleur}" stroke-width="2" fill="{couleur}" fill-opacity="0.18" />
        <rect x="1160" y="674" width="224" height="90" rx="14" fill="{couleur}" fill-opacity="0.38" />
    </svg>"""
    return base64.b64encode(svg.encode("utf-8")).decode("ascii")


# 1. Appliquer le thème partagé (police Inter, couleurs clair/sombre, boutons blancs)
appliquer_theme()

# 2. Style spécifique à la page de connexion (dégradé doux + filigrane emploi du temps)
mode_actuel = obtenir_mode_theme()
if mode_actuel == "light":
    fond_degrade = (
        "radial-gradient(ellipse 68% 44% at 14% 0%, rgba(168, 85, 247, 0.44), transparent 70%),"
        "radial-gradient(ellipse 58% 40% at 86% 0%, rgba(251, 191, 146, 0.36), transparent 70%),"
        "#FFFFFF"
    )
    filigrane_b64 = generer_filigrane_svg_base64("#7C3AED")
    opacite_filigrane = "0.17"
else:
    fond_degrade = (
        "radial-gradient(ellipse 68% 44% at 14% 0%, rgba(139, 92, 246, 0.30), transparent 70%),"
        "radial-gradient(ellipse 58% 40% at 86% 0%, rgba(192, 132, 252, 0.14), transparent 70%),"
        "var(--bg)"
    )
    filigrane_b64 = generer_filigrane_svg_base64("#A78BFA")
    opacite_filigrane = "0.18"

st.markdown(
    f"""
    <style>
    .stApp {{
        background: {fond_degrade} !important;
    }}

    /* Filigrane injecté via ::before en data URI (évite que st.html ne filtre <svg>) */
    .stApp::before {{
        content: "";
        position: fixed;
        inset: 0;
        z-index: 0;
        pointer-events: none;
        background-image: url("data:image/svg+xml;base64,{filigrane_b64}");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        opacity: {opacite_filigrane};
        -webkit-mask-image: radial-gradient(
            ellipse 40% 52% at 50% 52%,
            rgba(0, 0, 0, 0.04) 0%,
            rgba(0, 0, 0, 0.88) 65%,
            rgba(0, 0, 0, 1) 100%
        );
        mask-image: radial-gradient(
            ellipse 40% 52% at 50% 52%,
            rgba(0, 0, 0, 0.04) 0%,
            rgba(0, 0, 0, 0.88) 65%,
            rgba(0, 0, 0, 1) 100%
        );
    }}

    [data-testid="stAppViewContainer"] {{
        position: relative;
        z-index: 1;
    }}

    .block-container {{
        max-width: 100% !important;
        padding: 20vh 2rem 3rem 2rem !important;
    }}

    div[data-testid="stElementContainer"]:has(.login-brand),
    div.element-container:has(.login-brand) {{
        height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
    }}

    /* Titre fixé en haut à gauche absolu */
    .login-brand {{
        position: fixed;
        top: 22px;
        left: 28px;
        z-index: 100;
        display: inline-flex;
        align-items: center;
        height: 44px;
        font-family: var(--font-sans);
        font-size: 1.65rem;
        font-weight: 600;
        color: var(--text);
        letter-spacing: -0.025em;
        line-height: 1;
    }}

    /* Conteneur entier du bouton thème fixé en haut à droite pour garder son infobulle alignée */
    div[data-testid="stElementContainer"]:has(.ancre-theme-theme_login) + div[data-testid="stElementContainer"],
    div.element-container:has(.ancre-theme-theme_login) + div.element-container {{
        position: fixed !important;
        top: 22px !important;
        right: 28px !important;
        width: auto !important;
        z-index: 100 !important;
        margin: 0 !important;
        padding: 0 !important;
    }}

    .login-heading {{
        text-align: center;
        font-family: var(--font-sans);
        font-size: 2.65rem;
        font-weight: 600;
        color: var(--text);
        margin: 0 0 2.25rem 0;
        letter-spacing: -0.03em;
    }}

    /* Sur la page de connexion, le formulaire reste sans cadre ni fond pour un rendu épuré */
    div[data-testid="stForm"] {{
        max-width: 440px;
        width: 100%;
        margin: 0 auto;
        background: transparent !important;
        border: none !important;
        padding: 0 !important;
    }}

    /* Champs doux et arrondis sur toutes les couches BaseWeb */
    .stTextInput div[data-testid="stTextInputRootElement"],
    .stTextInput div[data-baseweb="input"],
    div[data-testid="stTextInputRootElement"],
    div[data-testid="stTextInput"] [data-baseweb="input"] {{
        background-color: var(--input-bg) !important;
        background: var(--input-bg) !important;
        border: 1px solid var(--border) !important;
        border-radius: 12px !important;
        box-shadow: none !important;
        overflow: hidden;
        transition: border-color 0.15s ease, box-shadow 0.15s ease, background-color 0.15s ease;
    }}

    .stTextInput div[data-testid="stTextInputRootElement"] > div,
    .stTextInput div[data-baseweb="input"] > div,
    .stTextInput div[data-baseweb="base-input"],
    div[data-testid="stTextInput"] [data-baseweb="base-input"] {{
        background-color: var(--input-bg) !important;
        background: var(--input-bg) !important;
        border: none !important;
        box-shadow: none !important;
    }}

    .stTextInput input,
    div[data-testid="stTextInput"] input {{
        background-color: var(--input-bg) !important;
        background: var(--input-bg) !important;
        border: none !important;
        box-shadow: none !important;
        outline: none !important;
        color: var(--text) !important;
        -webkit-text-fill-color: var(--text) !important;
        caret-color: var(--text) !important;
        height: 52px;
        padding-left: 16px !important;
        font-size: 1.02rem !important;
        color-scheme: {mode_actuel} !important;
    }}

    .stTextInput input:focus,
    div[data-testid="stTextInput"] input:focus {{
        border: none !important;
        box-shadow: none !important;
        outline: none !important;
    }}

    .stTextInput div[data-testid="stTextInputRootElement"]:focus-within,
    .stTextInput div[data-baseweb="input"]:focus-within,
    div[data-testid="stTextInputRootElement"]:focus-within,
    div[data-testid="stTextInput"] [data-baseweb="input"]:focus-within {{
        background-color: var(--surface) !important;
        background: var(--surface) !important;
        border-color: var(--accent) !important;
        box-shadow: 0 0 0 3px var(--accent-soft) !important;
    }}

    .stTextInput div[data-testid="stTextInputRootElement"]:focus-within > div,
    .stTextInput div[data-testid="stTextInputRootElement"]:focus-within input,
    .stTextInput div[data-baseweb="input"]:focus-within > div,
    .stTextInput div[data-baseweb="input"]:focus-within input {{
        background-color: var(--surface) !important;
        background: var(--surface) !important;
    }}

    .stTextInput input::placeholder,
    div[data-testid="stTextInput"] input::placeholder {{
        color: var(--text-muted) !important;
        -webkit-text-fill-color: var(--text-muted) !important;
        opacity: 1 !important;
    }}

    .stTextInput input:-webkit-autofill,
    .stTextInput input:-webkit-autofill:hover,
    .stTextInput input:-webkit-autofill:focus,
    div[data-testid="stTextInput"] input:-webkit-autofill,
    div[data-testid="stTextInput"] input:-webkit-autofill:hover,
    div[data-testid="stTextInput"] input:-webkit-autofill:focus {{
        -webkit-text-fill-color: var(--text) !important;
        -webkit-box-shadow: 0 0 0 1000px var(--input-bg) inset !important;
    }}

    .stTextInput button,
    div[data-testid="stTextInput"] button {{
        background: transparent !important;
        border: none !important;
        color: var(--text-muted) !important;
    }}

    .stTextInput button svg,
    div[data-testid="stTextInput"] button svg {{
        fill: var(--text-muted) !important;
        color: var(--text-muted) !important;
    }}

    /* Bouton pilule pleine largeur */
    div[data-testid="stFormSubmitButton"] button {{
        border-radius: 999px !important;
        height: 54px !important;
        min-height: 54px !important;
        margin-top: 1rem;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        font-size: 1.05rem !important;
        font-weight: 600 !important;
    }}

    div[data-testid="stFormSubmitButton"] button *,
    div[data-testid="stFormSubmitButton"] button p {{
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        font-size: 1.05rem !important;
        font-weight: 600 !important;
    }}

    div[data-testid="stAlert"] {{
        max-width: 440px;
        margin: 1rem auto 0 auto;
    }}

    @media (max-width: 640px) {{
        .login-brand {{
            top: 16px;
            left: 16px;
            font-size: 1.15rem;
        }}

        div[data-testid="stElementContainer"]:has(.ancre-theme-theme_login) + div[data-testid="stElementContainer"],
        div.element-container:has(.ancre-theme-theme_login) + div.element-container {{
            top: 16px !important;
            right: 16px !important;
        }}

        .login-heading {{
            font-size: 2rem;
        }}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# 3. Éléments de coin : titre en haut à gauche absolu, bouton thème en haut à droite absolu
st.html(f'<div class="login-brand">{NOM_APP}</div>')

bouton_changer_theme(cle="theme_login")

# 4. Bloc de connexion centré
_, col_centre, _ = st.columns([1, 1.3, 1])

with col_centre:
    st.html('<div class="login-heading">Bienvenue</div>')

    with st.form("formulaire_connexion", border=False):
        email = st.text_input(
            "Adresse e-mail",
            placeholder="Adresse e-mail",
            label_visibility="collapsed",
        )
        mot_de_passe = st.text_input(
            "Mot de passe",
            type="password",
            placeholder="Mot de passe",
            label_visibility="collapsed",
        )
        soumis = st.form_submit_button(
            "Entrer dans mon espace",
            type="primary",
            use_container_width=True,
        )

    if soumis:
        if email.strip() == "" or mot_de_passe == "":
            st.warning(
                "Veuillez renseigner votre adresse e-mail et votre mot de passe."
            )
        else:
            utilisateur = Utilisateur.authentifier(email.strip(), mot_de_passe)

            if utilisateur is not None:
                st.session_state["utilisateur"] = utilisateur
                st.session_state["connecte"] = True
                page_cible = PAGES_PAR_ROLE.get(utilisateur.role)

                if page_cible is not None:
                    st.switch_page(page_cible)
                else:
                    st.error("Rôle utilisateur non reconnu.")
            else:
                st.error("Adresse e-mail ou mot de passe incorrect.")
