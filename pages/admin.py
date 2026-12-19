import streamlit as st
import pandas as pd
import altair as alt
import html

from database.db import JOURS, CRENEAUX

from models.utilisateur import Utilisateur
from models.admin import Admin
from models.enseignant import Enseignant
from models.etudiant import Etudiant
from models.filiere import Filiere
from models.groupe import Groupe
from models.salle import Salle
from models.seance import Seance
from models.reservation import Reservation

from services.generateur_emploi import (
    obtenir_statistiques,
    genere_emploi_du_temps,
    planifier_seance_manuelle
)

from services.reservations import (
    valider_reservation,
    rejeter_reservation
)

from services.export import (
    exporter_statistiques_csv,
    generer_excel_bytes,
    generer_pdf_bytes,
    preparer_lignes_emploi,
    preparer_lignes_statistiques,
)
from services.qr_service import qr_emploi_groupe, generer_qr

from ui.theme import (
    appliquer_theme,
    bouton_changer_theme,
    obtenir_mode_theme
)


# =========================================================
# CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="PUI | Administration",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded"
)


# Thème partagé avec la page de connexion
appliquer_theme()
mode_actuel = obtenir_mode_theme()

if mode_actuel == "light":
    COULEUR_ACCENT = "#7C3AED"
    COULEUR_ACCENT_SECONDAIRE = "#F4A77A"
    COULEUR_TEXTE = "#111827"
    COULEUR_SURFACE = "#FFFFFF"
    COULEUR_FOND = "#FAFAFA"
    COULEUR_BORDURE = "#E5E7EB"
    COULEUR_ENTETE_TABLEAU = "#111827"
    COULEUR_TEXTE_ENTETE = "#FFFFFF"
else:
    COULEUR_ACCENT = "#8B5CF6"
    COULEUR_ACCENT_SECONDAIRE = "#F4A77A"
    COULEUR_TEXTE = "#F3F4F6"
    COULEUR_SURFACE = "#181B23"
    COULEUR_FOND = "#0F1117"
    COULEUR_BORDURE = "#2A2F3D"
    COULEUR_ENTETE_TABLEAU = "#252936"
    COULEUR_TEXTE_ENTETE = "#F9FAFB"

if not st.session_state.get("connecte", False):
    st.switch_page("pages/login.py")

utilisateur = st.session_state.get("utilisateur")

if utilisateur is None or utilisateur.role != "admin":
    st.error("Accès réservé à l'administrateur.")
    st.stop()

if "admin_page" not in st.session_state:
    st.session_state["admin_page"] = "Tableau de bord"


PAGES = {
    "Tableau de bord": (
        "COMMAND CENTER",
        "Vue d'ensemble",
        "Pilotez l'activité universitaire depuis votre centre de contrôle."
    ),
    "Emploi du temps": (
        "SCHEDULING SYSTEM",
        "Gestion des emplois du temps",
        "Visualisez et générez une planification universitaire optimisée."
    ),
    "Planification manuelle": (
        "MANUAL OPERATIONS",
        "Planification manuelle",
        "Attribuez les salles, les enseignants et les créneaux."
    ),
    "Réservations": (
        "RESOURCE MANAGEMENT",
        "Gestion des réservations",
        "Contrôlez les demandes d'accès aux ressources universitaires."
    ),
    "Utilisateurs et ressources": (
        "CAMPUS DATABASE",
        "Utilisateurs et ressources",
        "Explorez les utilisateurs, les groupes et les infrastructures."
    )
}


# =========================================================
# BLACK DIAMOND × DARK ACADEMIA DESIGN SYSTEM
# =========================================================

st.markdown("""
<style>
:root {
    --admin-bg: var(--bg);
    --admin-surface: var(--surface);
    --admin-surface-hover: var(--surface-hover);
    --admin-input-bg: var(--input-bg);
    --admin-text: var(--text);
    --admin-muted: var(--text-muted);
    --admin-border: var(--border);
    --admin-accent: var(--accent);
    --admin-accent-hover: var(--accent-hover);
    --admin-accent-soft: var(--accent-soft);
    --admin-peach: #F4A77A;
}

.stApp {
    background:
        radial-gradient(ellipse at 88% 0%, rgba(139,92,246,.10), transparent 34%),
        radial-gradient(ellipse at 0% 100%, rgba(244,167,122,.09), transparent 34%),
        var(--admin-bg) !important;
    color: var(--admin-text);
    font-family: var(--font-sans);
    background-attachment: fixed;
}

header, footer, #MainMenu { visibility: hidden !important; }
[data-testid="stSidebarNav"] { display: none !important; }

.block-container {
    max-width: 1600px;
    padding: 2rem 2.5rem 3rem;
}

h1, h2, h3, h4 {
    color: var(--admin-text) !important;
    font-family: var(--font-sans) !important;
    font-weight: 750 !important;
    letter-spacing: -.4px;
}
h1 { font-size: 2rem !important; }
h2 { font-size: 1.5rem !important; }
h3 { font-size: 1.15rem !important; }
p, label, li, .stMarkdown { color: var(--admin-text); }

/* En-tête */
.app-header {
    position: relative;
    overflow: hidden;
    background:
        radial-gradient(circle at 100% 0%, rgba(139,92,246,.16), transparent 38%),
        radial-gradient(circle at 0% 100%, rgba(244,167,122,.10), transparent 35%),
        linear-gradient(125deg, var(--admin-surface), var(--admin-bg) 78%);
    border: 1px solid var(--admin-border);
    border-radius: 20px;
    padding: 28px 32px;
    margin: 8px 0 28px;
    box-shadow: 0 16px 45px rgba(0,0,0,.12);
}
.app-header::after {
    content: "PUI";
    position: absolute;
    right: 25px;
    bottom: -30px;
    color: var(--admin-accent-soft);
    opacity: .42;
    font-family: var(--font-sans);
    font-size: 125px;
    font-weight: 900;
    letter-spacing: -8px;
    pointer-events: none;
}
.app-header-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 20px;
}
.app-brand { display: flex; align-items: center; gap: 15px; }
.app-brand-icon {
    width: 54px;
    height: 54px;
    min-width: 54px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 15px;
    background: linear-gradient(135deg, var(--admin-accent), var(--admin-peach));
    box-shadow: 0 8px 25px rgba(139,92,246,.20);
    color: #FFFFFF;
    font-size: 27px;
    font-weight: 800;
}
.app-brand-name {
    color: var(--admin-text);
    font-size: 13px;
    font-weight: 850;
    letter-spacing: 1.7px;
}
.app-brand-subtitle {
    color: var(--admin-muted);
    font-size: 9px;
    font-weight: 750;
    letter-spacing: 2.4px;
    margin-top: 5px;
}
.app-user {
    display: flex;
    align-items: center;
    gap: 12px;
    background: var(--admin-accent-soft);
    border: 1px solid var(--admin-border);
    border-radius: 13px;
    padding: 10px 15px;
    position: relative;
    z-index: 1;
}
.app-user-avatar {
    width: 40px;
    height: 40px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, var(--admin-accent), var(--admin-peach));
    color: #FFFFFF;
    font-size: 17px;
    font-weight: 850;
}
.app-user-name { color: var(--admin-text); font-size: 13px; font-weight: 800; }
.app-user-role {
    color: var(--admin-accent);
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.4px;
    margin-top: 4px;
    text-transform: uppercase;
}
.app-header-divider {
    height: 1px;
    background: linear-gradient(90deg, var(--admin-accent), var(--admin-peach), transparent);
    opacity: .65;
    margin: 23px 0 18px;
}
.app-breadcrumb {
    color: var(--admin-accent);
    font-size: 10px;
    font-weight: 850;
    letter-spacing: 2.2px;
    margin-bottom: 10px;
}
.app-page-title {
    color: var(--admin-text);
    font-family: var(--font-sans);
    font-size: 30px;
    font-weight: 850;
    letter-spacing: -.8px;
    text-transform: uppercase;
}
.app-page-description { color: var(--admin-muted); font-size: 13px; margin-top: 8px; }

/* Navigation latérale */
section[data-testid="stSidebar"] {
    background:
        radial-gradient(circle at 0% 0%, rgba(139,92,246,.14), transparent 38%),
        radial-gradient(circle at 100% 100%, rgba(244,167,122,.08), transparent 35%),
        linear-gradient(180deg, var(--admin-surface), var(--admin-bg) 88%) !important;
    border-right: 1px solid var(--admin-border);
}
section[data-testid="stSidebar"] > div { padding: 1.8rem 1rem 1.5rem; }
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 { color: var(--admin-text) !important; }
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] span { color: var(--admin-text) !important; }
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color: var(--admin-muted) !important; }
section[data-testid="stSidebar"] hr { border-color: var(--admin-border) !important; }
section[data-testid="stSidebar"] div[role="radiogroup"] { gap: 9px; }
section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: var(--admin-surface);
    border: 1px solid var(--admin-border);
    border-radius: 11px;
    padding: 12px 13px;
    transition: all .2s ease;
}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: var(--admin-accent-soft);
    border-color: var(--admin-accent);
    transform: translateX(3px);
}

/* Boutons */
div[data-testid="stButton"] > button,
div[data-testid="stFormSubmitButton"] > button,
div[data-testid="stDownloadButton"] > button {
    background: linear-gradient(105deg, var(--admin-accent), var(--admin-peach)) !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    border: 1px solid transparent !important;
    border-radius: 10px !important;
    min-height: 43px;
    font-weight: 750 !important;
    letter-spacing: .15px;
    transition: all .2s ease;
    box-shadow: 0 6px 18px rgba(139,92,246,.13);
}
div[data-testid="stButton"] > button *,
div[data-testid="stFormSubmitButton"] > button *,
div[data-testid="stDownloadButton"] > button * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}
div[data-testid="stButton"] > button:hover,
div[data-testid="stFormSubmitButton"] > button:hover,
div[data-testid="stDownloadButton"] > button:hover {
    filter: brightness(1.06);
    box-shadow: 0 9px 24px rgba(139,92,246,.22);
    transform: translateY(-2px);
}
section[data-testid="stSidebar"] .stButton > button {
    background: var(--admin-surface) !important;
    color: var(--admin-accent) !important;
    -webkit-text-fill-color: var(--admin-accent) !important;
    border: 1px solid var(--admin-border) !important;
}
section[data-testid="stSidebar"] .stButton > button:hover {
    background: var(--admin-accent-soft) !important;
    border-color: var(--admin-accent) !important;
}

/* Cartes de statistiques */
div[data-testid="stMetric"] {
    position: relative;
    overflow: hidden;
    background:
        radial-gradient(circle at 100% 0%, var(--admin-accent-soft), transparent 48%),
        var(--admin-surface);
    border: 1px solid var(--admin-border);
    border-radius: 15px;
    padding: 22px 20px;
    box-shadow: 0 8px 25px rgba(0,0,0,.07);
    transition: transform .2s ease, border-color .2s ease;
}
div[data-testid="stMetric"]:hover {
    transform: translateY(-3px);
    border-color: var(--admin-accent);
}
div[data-testid="stMetricLabel"] { color: var(--admin-muted) !important; font-size: .82rem; font-weight: 700; }
div[data-testid="stMetricValue"] { color: var(--admin-text) !important; font-size: 1.8rem; font-weight: 800; }
div[data-testid="stMetricDelta"] { color: var(--admin-accent) !important; }

/* Formulaires et champs */
div[data-testid="stForm"] {
    background: var(--admin-surface);
    border: 1px solid var(--admin-border);
    border-radius: 15px;
    padding: 25px;
    box-shadow: 0 8px 24px rgba(0,0,0,.06);
}
.stTextInput input, .stNumberInput input, .stDateInput input,
.stTimeInput input, .stTextArea textarea {
    background: var(--admin-input-bg) !important;
    color: var(--admin-text) !important;
    border: 1px solid var(--admin-border) !important;
    border-radius: 9px !important;
}
.stTextInput input:focus, .stNumberInput input:focus,
.stDateInput input:focus, .stTextArea textarea:focus {
    border-color: var(--admin-accent) !important;
    box-shadow: 0 0 0 2px var(--admin-accent-soft) !important;
}
.stTextInput label, .stSelectbox label, .stRadio label,
.stCheckbox label, .stDateInput label, .stNumberInput label,
.stTextArea label, .stMultiSelect label {
    color: var(--admin-text) !important;
    font-weight: 650;
}
div[data-baseweb="select"] > div {
    background: var(--admin-input-bg) !important;
    border-color: var(--admin-border) !important;
    border-radius: 9px !important;
    color: var(--admin-text) !important;
}
div[data-baseweb="select"] span, div[data-baseweb="select"] input { color: var(--admin-text) !important; }

/* Menus déroulants */
[data-baseweb="popover"], [data-baseweb="popover"] > div,
[data-baseweb="menu"], [role="listbox"] {
    background: var(--admin-surface) !important;
    color: var(--admin-text) !important;
}
[data-baseweb="popover"] [role="option"],
[data-baseweb="menu"] [role="option"], [role="listbox"] [role="option"] {
    background: var(--admin-surface) !important;
    color: var(--admin-text) !important;
    -webkit-text-fill-color: var(--admin-text) !important;
    opacity: 1 !important;
}
[data-baseweb="popover"] [role="option"] *,
[data-baseweb="menu"] [role="option"] *,
[role="listbox"] [role="option"] * {
    color: var(--admin-text) !important;
    -webkit-text-fill-color: var(--admin-text) !important;
    opacity: 1 !important;
}
[data-baseweb="popover"] [role="option"]:hover,
[data-baseweb="menu"] [role="option"]:hover,
[role="listbox"] [role="option"]:hover,
[data-baseweb="popover"] [aria-selected="true"],
[data-baseweb="menu"] [aria-selected="true"],
[role="listbox"] [aria-selected="true"] {
    background: var(--admin-accent-soft) !important;
    color: var(--admin-text) !important;
    -webkit-text-fill-color: var(--admin-text) !important;
}

/* Onglets, tableaux et conteneurs */
.stTabs [data-baseweb="tab-list"] { gap: 8px; border-bottom: 1px solid var(--admin-border); }
.stTabs [data-baseweb="tab"] {
    background: var(--admin-surface);
    color: var(--admin-muted) !important;
    border-radius: 9px 9px 0 0;
    padding: 11px 18px;
}
.stTabs [aria-selected="true"] {
    background: var(--admin-accent-soft) !important;
    color: var(--admin-accent) !important;
    border-bottom: 2px solid var(--admin-accent) !important;
    font-weight: 800;
}
div[data-testid="stDataFrame"], div[data-testid="stTable"] {
    background: var(--admin-surface);
    border: 1px solid var(--admin-border);
    border-radius: 11px;
    overflow: hidden;
}
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--admin-surface);
    border: 1px solid var(--admin-border);
    border-radius: 14px;
    padding: 12px;
    box-shadow: 0 6px 18px rgba(0,0,0,.05);
}
div[data-testid="stVegaLiteChart"], div[data-testid="stArrowVegaLiteChart"] {
    background: var(--admin-surface) !important;
    border: 1px solid var(--admin-border) !important;
    border-radius: 13px;
    padding: 12px;
}
div[data-testid="stVegaLiteChart"] > div,
div[data-testid="stArrowVegaLiteChart"] > div,
div[data-testid="stVegaLiteChart"] .vega-embed,
div[data-testid="stArrowVegaLiteChart"] .vega-embed {
    background: var(--admin-surface) !important;
}

/* Alertes et séparateurs */
hr { border-color: var(--admin-border) !important; }
div[data-testid="stAlert"] {
    background: var(--admin-surface) !important;
    color: var(--admin-text) !important;
    border: 1px solid var(--admin-border) !important;
    border-left: 4px solid var(--admin-accent) !important;
    border-radius: 11px !important;
}
div[data-testid="stAlert"] *,
div[data-testid="stAlert"] p,
div[data-testid="stAlert"] span,
div[data-testid="stAlert"] div,
div[data-testid="stAlert"] li,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] * {
    color: var(--admin-text) !important;
    -webkit-text-fill-color: var(--admin-text) !important;
}
[data-testid="stAlert"] svg { color: var(--admin-accent) !important; fill: var(--admin-accent) !important; }
.stCaption, [data-testid="stCaptionContainer"] { color: var(--admin-muted) !important; }
.stCheckbox input, .stRadio input { accent-color: var(--admin-accent); }

/* Déconnexion : style dédié, identique à l'espace étudiant */
.st-key-admin_logout_button div[data-testid="stButton"] > button {
    width: 100% !important;
    background: linear-gradient(105deg, var(--admin-accent), var(--admin-peach)) !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    border: 1px solid transparent !important;
    border-radius: 10px !important;
    font-weight: 750 !important;
    box-shadow: 0 6px 18px rgba(139,92,246,.16) !important;
}
.st-key-admin_logout_button div[data-testid="stButton"] > button * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}
.st-key-admin_logout_button div[data-testid="stButton"] > button:hover {
    filter: brightness(1.06);
    box-shadow: 0 8px 22px rgba(139,92,246,.24) !important;
}

/* Actions du calendrier : boutons sobres, sans dégradé voyant */
div[class*="st-key-ajouter_case_"] button,
div[class*="st-key-modifier_seance_"] button,
div[class*="st-key-demander_suppression_"] button,
div[class*="st-key-ajouter_autre_seance_"] button,
div[class*="st-key-placer_non_planifiee_"] button {
    background: var(--admin-surface) !important;
    color: var(--admin-text) !important;
    -webkit-text-fill-color: var(--admin-text) !important;
    border: 1px solid var(--admin-border) !important;
    border-radius: 9px !important;
    box-shadow: none !important;
    min-height: 34px !important;
    font-size: 11px !important;
    font-weight: 650 !important;
    letter-spacing: 0 !important;
    transform: none !important;
}
div[class*="st-key-ajouter_case_"] button:hover,
div[class*="st-key-modifier_seance_"] button:hover,
div[class*="st-key-demander_suppression_"] button:hover,
div[class*="st-key-ajouter_autre_seance_"] button:hover,
div[class*="st-key-placer_non_planifiee_"] button:hover {
    background: var(--admin-accent-soft) !important;
    border-color: var(--admin-accent) !important;
    color: var(--admin-accent) !important;
    -webkit-text-fill-color: var(--admin-accent) !important;
}

/* Bouton hamburger fixe */
.st-key-admin_hamburger_fixed {
    position: fixed !important;
    top: 12px !important;
    left: 12px !important;
    z-index: 10050 !important;
    width: 48px !important;
    height: 48px !important;
    margin: 0 !important;
}
.st-key-admin_hamburger_fixed button {
    width: 48px !important;
    height: 48px !important;
    min-height: 48px !important;
    padding: 0 !important;
    background: var(--admin-surface) !important;
    color: var(--admin-accent) !important;
    -webkit-text-fill-color: var(--admin-accent) !important;
    border: 1px solid var(--admin-border) !important;
    border-radius: 12px !important;
    font-size: 23px !important;
    box-shadow: 0 4px 18px rgba(0,0,0,.12) !important;
}
.st-key-admin_hamburger_fixed button:hover {
    background: var(--admin-accent-soft) !important;
    border-color: var(--admin-accent) !important;
}
section[data-testid="stSidebar"] {
    display: block !important;
    visibility: visible !important;
    width: 300px !important;
    min-width: 300px !important;
    flex: 0 0 300px !important;
    position: fixed !important;
    top: 0 !important;
    left: 0 !important;
    height: 100vh !important;
    width: 300px !important;
    min-width: 300px !important;
    z-index: 1001 !important;
    transition: transform 260ms ease-in-out !important;
}
section[data-testid="stSidebar"] > div { width: 300px !important; }
[data-testid="collapsedControl"] { display: none !important; }

@media (max-width: 900px) {
    .block-container { padding-left: 1rem; padding-right: 1rem; }
    .app-header-top { align-items: flex-start; flex-direction: column; }
    .app-page-title { font-size: 23px; }
    .app-brand-name { font-size: 11px; }
    .app-header::after { font-size: 65px; }
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# FUNCTIONS
# =========================================================

def deconnexion():
    st.session_state.clear()
    st.switch_page("pages/login.py")


def ajouter_message_flash(niveau, texte):
    messages = st.session_state.setdefault("admin_flash_messages", [])
    messages.append((niveau, texte))


def afficher_messages_flash():
    messages = st.session_state.pop("admin_flash_messages", [])
    for niveau, texte in messages:
        if niveau == "success":
            st.success(texte)
        elif niveau == "warning":
            st.warning(texte)
        elif niveau == "error":
            st.error(texte)
        else:
            st.info(texte)


def formater_creneau(creneau):
    if creneau is not None and 0 <= creneau < len(CRENEAUX):
        debut, fin = CRENEAUX[creneau]
        return f"{debut} - {fin}"
    return "Non planifié"


def boutons_export_tableau(lignes, titre, nom_base, cle):
    if not lignes:
        return
    col_excel, col_pdf = st.columns(2)
    with col_excel:
        st.download_button(
            label="Télécharger en Excel (.xlsx)",
            data=generer_excel_bytes(lignes, nom_feuille=titre),
            file_name=f"{nom_base}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key=f"export_excel_{cle}",
            use_container_width=True,
        )
    with col_pdf:
        st.download_button(
            label="Télécharger en PDF (.pdf)",
            data=generer_pdf_bytes(lignes, titre=titre),
            file_name=f"{nom_base}.pdf",
            mime="application/pdf",
            key=f"export_pdf_{cle}",
            use_container_width=True,
        )


def afficher_entete(page):

    breadcrumb, titre, description = PAGES[page]

    nom_admin = utilisateur.nom or "Administrateur"

    initiale = (
        nom_admin.strip()[0].upper()
        if nom_admin.strip()
        else "A"
    )

    st.html(f"""
    <div class="app-header">

        <div class="app-header-top">

            <div class="app-brand">

                <div class="app-brand-icon">
                    P
                </div>

                <div>
                    <div class="app-brand-name">
                        PLANIFICATION UNIVERSITAIRE INTELLIGENTE
                    </div>

                    <div class="app-brand-subtitle">
                        PUI / ADMIN COMMAND CENTER
                    </div>
                </div>

            </div>

            <div class="app-user">

                <div class="app-user-avatar">
                    {html.escape(initiale)}
                </div>

                <div>
                    <div class="app-user-name">
                        {html.escape(nom_admin)}
                    </div>

                    <div class="app-user-role">
                        ADMINISTRATEUR
                    </div>
                </div>

            </div>

        </div>

        <div class="app-header-divider"></div>

        <div class="app-breadcrumb">
            PUI SYSTEM &nbsp; / &nbsp; ADMINISTRATION
            &nbsp; / &nbsp; {html.escape(breadcrumb)}
        </div>

        <div class="app-page-title">
            {html.escape(titre)}
        </div>

        <div class="app-page-description">
            {html.escape(description)}
        </div>

    </div>
    """)


def afficher_tableau(df, **kwargs):
    """Tableaux cohérents avec le thème : en-tête noir en clair, surfaces sombres en dark."""
    if df is None or df.empty:
        st.info("Aucune donnée à afficher.")
        return

    if mode_actuel == "light":
        couleur_entete = "#111827"
        texte_entete = "#FFFFFF"
        couleur_cellule = "#FFFFFF"
        texte_cellule = "#111827"
        couleur_bordure_tableau = "#E5E7EB"
    else:
        couleur_entete = "#252936"
        texte_entete = "#F9FAFB"
        couleur_cellule = "#181B23"
        texte_cellule = "#F3F4F6"
        couleur_bordure_tableau = "#343A49"

    tableau_style = (
        df.style
        .set_properties(**{
            "background-color": couleur_cellule,
            "color": texte_cellule,
            "border-color": couleur_bordure_tableau,
            "font-size": "13px",
        })
        .set_table_styles([
            {
                "selector": "th",
                "props": [
                    ("background-color", couleur_entete),
                    ("color", texte_entete),
                    ("font-weight", "750"),
                    ("border-color", couleur_bordure_tableau),
                    ("padding", "10px 12px"),
                ],
            },
            {
                "selector": "td",
                "props": [
                    ("background-color", couleur_cellule),
                    ("color", texte_cellule),
                    ("border-color", couleur_bordure_tableau),
                    ("padding", "9px 12px"),
                ],
            },
        ])
    )

    st.dataframe(
        tableau_style,
        use_container_width=kwargs.get("use_container_width", True),
        hide_index=kwargs.get("hide_index", True)
    )


def afficher_emploi(seances):

    lignes = []

    for seance in seances:

        enseignant = Enseignant.getbyid(seance.id_enseignant)
        groupe = Groupe.getbyid(seance.id_groupe)

        salle = (
            Salle.getbyid(seance.id_salle)
            if seance.id_salle
            else None
        )

        creneau_texte = ""

        if (
            seance.creneau is not None
            and 0 <= seance.creneau < len(CRENEAUX)
        ):

            debut, fin = CRENEAUX[seance.creneau]

            creneau_texte = f"{debut} - {fin}"

        lignes.append({
            "Matière": seance.matiere,
            "Type": seance.type_seance.upper(),
            "Jour": seance.jour or "Non planifiée",
            "Créneau": creneau_texte or "Non planifié",
            "Enseignant": enseignant.nom if enseignant else "Inconnu",
            "Groupe": groupe.nom if groupe else "Inconnu",
            "Salle": salle.nom if salle else "Non attribuée"
        })

    if lignes:

        afficher_tableau(
            pd.DataFrame(lignes),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("Aucune séance à afficher.")


def preparer_seances_groupe(id_groupe):
    """Prépare les séances planifiées d'un groupe pour le contenu du QR code."""
    seances = [
        seance for seance in Seance.getall()
        if (
            seance.id_groupe == id_groupe
            and seance.jour is not None
            and seance.creneau is not None
        )
    ]

    seances.sort(
        key=lambda seance: (
            JOURS.index(seance.jour) if seance.jour in JOURS else 99,
            seance.creneau if seance.creneau is not None else 99
        )
    )

    lignes = []

    for seance in seances:
        salle = (
            Salle.getbyid(seance.id_salle)
            if seance.id_salle is not None
            else None
        )
        enseignant = (
            Enseignant.getbyid(seance.id_enseignant)
            if seance.id_enseignant is not None
            else None
        )

        creneau_texte = "Non planifié"
        if seance.creneau is not None and 0 <= seance.creneau < len(CRENEAUX):
            debut, fin = CRENEAUX[seance.creneau]
            creneau_texte = f"{debut} - {fin}"

        lignes.append({
            "jour": seance.jour,
            "creneau": creneau_texte,
            "matiere": seance.matiere,
            "type": seance.type_seance,
            "salle_nom": salle.nom if salle else "Non attribuée",
            "enseignant_nom": enseignant.nom if enseignant else ""
        })

    return lignes


# =========================================================
# HAMBURGER BUTTON — persistent ChatGPT-style toggle
# =========================================================

if "menu_admin_ouvert" not in st.session_state:
    st.session_state["menu_admin_ouvert"] = False

# Keep the hamburger fixed in the upper-left corner on every admin page.
with st.container(key="admin_hamburger_fixed"):
    if st.button("☰", key="ouvrir_menu_admin", help="Ouvrir / fermer le menu"):
        st.session_state["menu_admin_ouvert"] = not st.session_state["menu_admin_ouvert"]
        st.rerun()

menu_ouvert = st.session_state["menu_admin_ouvert"]

st.markdown(f"""
<style>
section[data-testid="stSidebar"] {{
    transform: translateX({"0" if menu_ouvert else "-105%"}) !important;
    box-shadow: {"8px 0 35px rgba(0,0,0,.18)" if menu_ouvert else "none"} !important;
}}
</style>
""", unsafe_allow_html=True)


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    # No separate close button: the same ☰ button toggles this drawer,
    # matching ChatGPT's navigation behavior.
    st.html("""
    <div style="
        padding: 8px 4px 15px;
        text-align: left;
    ">
        <div style="
            font-size: 11px;
            color: var(--accent);
            font-weight: 900;
            letter-spacing: 3px;
        ">
            PUI / SYSTEM
        </div>

        <div style="
            font-size: 25px;
            color: var(--text);
            font-family: Arial Black, sans-serif;
            font-weight: 900;
            margin-top: 5px;
        ">
            CONTROL
            <span style="color:var(--accent);">CENTER.</span>
        </div>

        <div style="
            font-size: 10px;
            color: var(--text-muted);
            letter-spacing: 1.5px;
            margin-top: 6px;
        ">
            ADMINISTRATIVE INTERFACE
        </div>
    </div>
    """)

    st.divider()

    st.caption(f"SESSION ACTIVE : {utilisateur.nom}")

    page = st.radio(
        "NAVIGATION",
        list(PAGES.keys()),
        key="admin_page"
    )

    st.divider()

    st.html("""
    <div style="
        font-size: 10px;
        color: var(--text-muted);
        letter-spacing: 1.5px;
        padding: 8px 0;
    ">
        PUI MANAGEMENT SYSTEM<br>
        <span style="color:var(--accent);">●</span>
        ADMINISTRATOR ACCESS
    </div>
    """)

    with st.container(key="admin_logout_button"):
        if st.button("⟵  Se déconnecter", use_container_width=True):
            deconnexion()


# =========================================================
# HEADER
# =========================================================

col_espace, col_theme = st.columns([10, 1])
with col_theme:
    bouton_changer_theme(cle="theme_admin")

afficher_entete(page)
afficher_messages_flash()


# =========================================================
# DASHBOARD
# =========================================================

if page == "Tableau de bord":

    taux_occupation, charge_creneaux = obtenir_statistiques()

    seances = Seance.getall()
    enseignants = Enseignant.getall()
    etudiants = Etudiant.getall()

    seances_planifiees = [
        s for s in seances
        if s.jour is not None and s.creneau is not None
    ]

    seances_non_planifiees = [
        s for s in seances
        if s.jour is None or s.creneau is None
    ]

    reservations_attente = [
        r for r in Reservation.getall()
        if r.statut == "en_attente"
    ]

    st.html("""
    <div style="
        color:var(--accent);
        font-size:10px;
        font-weight:900;
        letter-spacing:3px;
        margin-bottom:8px;
    ">
        ◈ LIVE CAMPUS OVERVIEW
    </div>
    """)

    st.markdown("## Votre campus, en un coup d'œil.")

    st.caption(
        "Indicateurs clés de la planification universitaire."
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Séances planifiées",
        len(seances_planifiees)
    )

    col2.metric(
        "À planifier",
        len(seances_non_planifiees)
    )

    col3.metric(
        "Enseignants",
        len(enseignants)
    )

    col4.metric(
        "Étudiants",
        len(etudiants)
    )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("◈ Occupation des salles")

        if taux_occupation:

            df_salles = pd.DataFrame(
                list(taux_occupation.items()),
                columns=["Salle", "Occupation (%)"]
            )

            graphique_salles = (
                alt.Chart(df_salles)
                .mark_bar(color=COULEUR_ACCENT, cornerRadiusTopLeft=5, cornerRadiusTopRight=5)
                .encode(
                    x=alt.X(
                        "Salle:N",
                        title="Salle",
                        axis=alt.Axis(labelColor=COULEUR_TEXTE, titleColor=COULEUR_TEXTE, gridColor=COULEUR_BORDURE)
                    ),
                    y=alt.Y(
                        "Occupation (%):Q",
                        title="Occupation (%)",
                        axis=alt.Axis(labelColor=COULEUR_TEXTE, titleColor=COULEUR_TEXTE, gridColor=COULEUR_BORDURE)
                    ),
                    tooltip=["Salle", "Occupation (%)"]
                )
                .properties(background=COULEUR_SURFACE, height=280)
                .configure_view(fill=COULEUR_SURFACE, stroke=COULEUR_BORDURE)
                .configure_axis(domainColor=COULEUR_BORDURE, tickColor=COULEUR_BORDURE)
            )

            st.altair_chart(graphique_salles, use_container_width=True, theme=None)

        else:

            st.info("Aucune donnée disponible.")

    with col2:

        st.subheader("◈ Charge par créneau")

        if charge_creneaux:

            df_creneaux = pd.DataFrame(
                list(charge_creneaux.items()),
                columns=["Créneau", "Nombre de séances"]
            )

            graphique_creneaux = (
                alt.Chart(df_creneaux)
                .mark_bar(color=COULEUR_ACCENT_SECONDAIRE, cornerRadiusTopLeft=5, cornerRadiusTopRight=5)
                .encode(
                    x=alt.X(
                        "Créneau:N",
                        title="Créneau",
                        axis=alt.Axis(labelColor=COULEUR_TEXTE, titleColor=COULEUR_TEXTE, gridColor=COULEUR_BORDURE)
                    ),
                    y=alt.Y(
                        "Nombre de séances:Q",
                        title="Nombre de séances",
                        axis=alt.Axis(labelColor=COULEUR_TEXTE, titleColor=COULEUR_TEXTE, gridColor=COULEUR_BORDURE)
                    ),
                    tooltip=["Créneau", "Nombre de séances"]
                )
                .properties(background=COULEUR_SURFACE, height=280)
                .configure_view(fill=COULEUR_SURFACE, stroke=COULEUR_BORDURE)
                .configure_axis(domainColor=COULEUR_BORDURE, tickColor=COULEUR_BORDURE)
            )

            st.altair_chart(graphique_creneaux, use_container_width=True, theme=None)

        else:

            st.info("Aucune donnée disponible.")

    st.divider()

    st.subheader("◈ Centre de notifications")

    col1, col2 = st.columns([1, 2])

    with col1:

        st.metric(
            "Réservations en attente",
            len(reservations_attente)
        )

    with col2:

        if reservations_attente:

            st.markdown("""
            <div style="
                background:var(--surface);
                border:1px solid var(--border);
                border-left:4px solid var(--accent);
                border-radius:10px;
                padding:18px;
                color:var(--text);
                -webkit-text-fill-color:var(--text);
                font-size:14px;
                line-height:1.6;
            ">
                Des demandes attendent votre validation.
                Accédez à la rubrique Réservations pour les traiter.
            </div>
            """, unsafe_allow_html=True)

        else:

            st.markdown("""
            <div style="
                background:var(--surface);
                border:1px solid var(--border);
                border-left:4px solid var(--accent);
                border-radius:10px;
                padding:18px;
                color:var(--text);
                -webkit-text-fill-color:var(--text);
                font-size:14px;
            ">
                Tout est à jour. Aucune demande en attente.
            </div>
            """, unsafe_allow_html=True)

    st.divider()

    st.subheader("◈ Export des statistiques")

    lignes_stats = preparer_lignes_statistiques()
    boutons_export_tableau(lignes_stats, "Statistiques du campus", "statistiques", "dashboard_stats")

    if st.button("Préparer le fichier CSV", key="preparer_stats_csv"):
        try:
            chemin = exporter_statistiques_csv()
            with open(chemin, "rb") as fichier:
                st.session_state["admin_stats_csv"] = fichier.read()
            st.success("Le fichier CSV est prêt.")
        except Exception as e:
            st.error(f"Erreur lors de l'export : {e}")

    if st.session_state.get("admin_stats_csv"):
        st.download_button(
            label="Télécharger les statistiques",
            data=st.session_state["admin_stats_csv"],
            file_name="statistiques.csv",
            mime="text/csv",
            key="telecharger_stats_csv"
        )

    st.divider()
    st.subheader("◈ Export QR code — Emploi du temps par groupe")
    st.caption(
        "Générez un QR code contenant les séances planifiées d'un groupe. "
        "Le code peut ensuite être téléchargé et partagé."
    )

    groupes_qr = Groupe.getall()

    if not groupes_qr:
        st.info("Aucun groupe disponible pour générer un QR code.")
    else:
        groupe_choisi = st.selectbox(
            "Choisir le groupe à exporter",
            groupes_qr,
            format_func=lambda groupe: groupe.nom,
            key="qr_export_groupe"
        )

        if st.button("Générer le QR code", key="generer_qr_groupe"):
            try:
                seances_qr = preparer_seances_groupe(groupe_choisi.id)
                texte_qr = qr_emploi_groupe(groupe_choisi.nom, seances_qr)
                qr_bytes = generer_qr(texte_qr, border=4)

                nom_fichier = (
                    groupe_choisi.nom.strip()
                    .replace(" ", "_")
                    .replace("/", "-")
                ) or "groupe"

                st.image(
                    qr_bytes,
                    caption=f"Emploi du temps : {groupe_choisi.nom}",
                    width=240
                )
                st.download_button(
                    label=f"Télécharger le QR code ({groupe_choisi.nom})",
                    data=qr_bytes,
                    file_name=f"qr_emploi_{nom_fichier}.png",
                    mime="image/png",
                    key=f"telecharger_qr_{groupe_choisi.id}"
                )

                if not seances_qr:
                    st.info(
                        "Ce groupe n'a actuellement aucune séance planifiée. "
                        "Le QR code indiquera cette information."
                    )
            except Exception as e:
                st.error(f"Erreur lors de la génération du QR code : {e}")


# =========================================================
# EMPLOI DU TEMPS
# =========================================================

elif page == "Emploi du temps":

    st.subheader("◈ Génération automatique")

    st.markdown("""
    <div style="
        background:var(--surface);
        border:1px solid var(--border);
        border-left:4px solid var(--accent);
        border-radius:10px;
        padding:16px 18px;
        color:var(--text);
        -webkit-text-fill-color:var(--text);
        font-size:14px;
        line-height:1.6;
    ">
        La génération automatique réattribue les créneaux des séances existantes.
        Elle ne supprime ni les séances ni la base de données.
    </div>
    """, unsafe_allow_html=True)

    confirmation = st.checkbox(
        "Je confirme vouloir relancer la planification automatique."
    )

    if st.button(
        "Générer l'emploi du temps",
        disabled=not confirmation
    ):

        try:

            with st.spinner("Génération de l'emploi du temps..."):

                placees, non_placees = genere_emploi_du_temps()

            ajouter_message_flash(
                "success",
                f"Génération terminée : {len(placees)} séance(s) planifiée(s)."
            )

            if non_placees:

                details_non_placees = "\n".join(
                    f"- {seance.matiere} — {seance.type_seance} — Groupe {seance.id_groupe}"
                    for seance in non_placees
                )

                ajouter_message_flash(
                    "warning",
                    f"{len(non_placees)} séance(s) n'ont pas pu être planifiées :\n{details_non_placees}"
                )

            st.rerun()

        except Exception as e:

            st.error(f"Erreur pendant la génération : {e}")

    st.divider()

    st.subheader("◈ Emploi du temps interactif")

    st.caption(
        "Recherchez, filtrez, ajoutez, modifiez, déplacez ou supprimez les séances. "
        "Chaque changement de position passe par le contrôle des conflits avant sauvegarde."
    )

    toutes_les_seances = Seance.getall()
    enseignants = Enseignant.getall()
    groupes = Groupe.getall()
    salles = Salle.getall()

    enseignants_par_id = {e.id: e for e in enseignants}
    groupes_par_id = {g.id: g for g in groupes}
    salles_par_id = {s.id: s for s in salles}

    def nom_enseignant(seance):
        enseignant = enseignants_par_id.get(seance.id_enseignant)
        return enseignant.nom if enseignant else "Inconnu"

    def nom_groupe(seance):
        groupe = groupes_par_id.get(seance.id_groupe)
        return groupe.nom if groupe else "Inconnu"

    def nom_salle(seance):
        salle = salles_par_id.get(seance.id_salle)
        return salle.nom if salle else "Non attribuée"

    col_recherche, col_type = st.columns([2, 1])

    with col_recherche:
        recherche_matiere = st.text_input(
            "Rechercher une matière",
            placeholder="Saisir le nom d'une matière..."
        )

    with col_type:
        types_disponibles = sorted({
            s.type_seance for s in toutes_les_seances
            if s.type_seance
        })
        type_selectionne = st.selectbox(
            "Type de séance",
            ["Tous"] + types_disponibles
        )

    col_groupe, col_enseignant, col_salle, col_jour = st.columns(4)

    with col_groupe:
        groupes_disponibles = sorted(
            groupes,
            key=lambda g: g.nom.lower()
        )
        groupe_selectionne = st.selectbox(
            "Groupe",
            ["Tous"] + groupes_disponibles,
            format_func=lambda g: "Tous les groupes" if g == "Tous" else g.nom
        )

    with col_enseignant:
        enseignants_disponibles = sorted(
            enseignants,
            key=lambda e: e.nom.lower()
        )
        enseignant_selectionne = st.selectbox(
            "Enseignant",
            ["Tous"] + enseignants_disponibles,
            format_func=lambda e: "Tous les enseignants" if e == "Tous" else e.nom
        )

    with col_salle:
        salles_disponibles = sorted(
            salles,
            key=lambda s: s.nom.lower()
        )
        salle_selectionnee = st.selectbox(
            "Salle",
            ["Toutes"] + salles_disponibles,
            format_func=lambda s: "Toutes les salles" if s == "Toutes" else s.nom
        )

    with col_jour:
        jour_selectionne = st.selectbox(
            "Jour",
            ["Tous"] + JOURS
        )

    seances_filtrees = toutes_les_seances

    if recherche_matiere.strip():
        terme = recherche_matiere.strip().casefold()
        seances_filtrees = [
            s for s in seances_filtrees
            if terme in (s.matiere or "").casefold()
        ]

    if type_selectionne != "Tous":
        seances_filtrees = [
            s for s in seances_filtrees
            if s.type_seance == type_selectionne
        ]

    if groupe_selectionne != "Tous":
        seances_filtrees = [
            s for s in seances_filtrees
            if s.id_groupe == groupe_selectionne.id
        ]

    if enseignant_selectionne != "Tous":
        seances_filtrees = [
            s for s in seances_filtrees
            if s.id_enseignant == enseignant_selectionne.id
        ]

    if salle_selectionnee != "Toutes":
        seances_filtrees = [
            s for s in seances_filtrees
            if s.id_salle == salle_selectionnee.id
        ]

    if jour_selectionne != "Tous":
        seances_filtrees = [
            s for s in seances_filtrees
            if s.jour == jour_selectionne
        ]

    seances_filtrees = sorted(
        seances_filtrees,
        key=lambda s: (
            JOURS.index(s.jour) if s.jour in JOURS else len(JOURS),
            s.creneau if s.creneau is not None else len(CRENEAUX),
            s.matiere.casefold() if s.matiere else ""
        )
    )

    nb_planifiees = sum(
        1 for s in seances_filtrees
        if s.jour is not None and s.creneau is not None
    )
    nb_non_planifiees = len(seances_filtrees) - nb_planifiees

    col_total, col_planifiees, col_non_planifiees = st.columns(3)

    col_total.metric("Séances affichées", len(seances_filtrees))
    col_planifiees.metric("Séances planifiées", nb_planifiees)
    col_non_planifiees.metric("Séances non planifiées", nb_non_planifiees)

    if seances_filtrees:
        lignes_export_emploi = preparer_lignes_emploi(seances_filtrees)
        boutons_export_tableau(
            lignes_export_emploi,
            "Emploi du temps",
            "emploi_du_temps",
            "admin_emploi",
        )

    st.divider()

    # -----------------------------------------------------
    # CALENDRIER HEBDOMADAIRE INTERACTIF
    # -----------------------------------------------------

    jours_affiches = JOURS[:5]

    def texte_securise(valeur):
        return html.escape(str(valeur if valeur not in (None, "") else "—"))

    seances_par_case = {}
    seances_non_planifiees = []

    for seance in seances_filtrees:
        if (
            seance.jour in jours_affiches
            and seance.creneau is not None
            and 0 <= seance.creneau < len(CRENEAUX)
        ):
            cle = (seance.creneau, seance.jour)
            seances_par_case.setdefault(cle, []).append(seance)
        else:
            seances_non_planifiees.append(seance)

    # -----------------------------------------------------
    # FORMULAIRE AJOUT / MODIFICATION — AFFICHÉ AVANT LE CALENDRIER
    # -----------------------------------------------------
    action_calendrier = st.session_state.get("calendar_action")
    st.session_state.pop("calendar_delete_id", None)

    if action_calendrier in ("add", "edit"):
        st.divider()
        est_modification = action_calendrier == "edit"
        seance_a_modifier = None

        if est_modification:
            id_a_modifier = st.session_state.get("calendar_session_id")
            seance_a_modifier = Seance.getbyid(id_a_modifier)
            if seance_a_modifier is None:
                st.error("Cette séance n'existe plus dans la base de données.")
                st.session_state.pop("calendar_action", None)
                st.rerun()

        st.subheader("Modifier la séance" if est_modification else "Ajouter une séance")
        st.caption(
            "Modifiez les informations puis enregistrez. Le système vérifie "
            "les conflits avant de sauvegarder dans SQLite."
        )

        if not enseignants or not groupes or not salles:
            st.warning(
                "Pour créer ou modifier une séance, il faut au moins un "
                "enseignant, un groupe et une salle enregistrés."
            )
        else:
            valeur_matiere = seance_a_modifier.matiere if est_modification else ""
            valeur_type = seance_a_modifier.type_seance if est_modification else "cours"
            valeur_enseignant = seance_a_modifier.id_enseignant if est_modification else enseignants[0].id
            valeur_groupe = seance_a_modifier.id_groupe if est_modification else groupes[0].id
            valeur_salle = seance_a_modifier.id_salle if est_modification else salles[0].id
            valeur_jour = (
                seance_a_modifier.jour if est_modification and seance_a_modifier.jour in JOURS
                else st.session_state.get("calendar_day", JOURS[0])
            )
            valeur_creneau = (
                seance_a_modifier.creneau
                if est_modification and seance_a_modifier.creneau is not None
                and 0 <= seance_a_modifier.creneau < len(CRENEAUX)
                else st.session_state.get("calendar_slot", 0)
            )

            enseignants_ids = [x.id for x in enseignants]
            groupes_ids = [x.id for x in groupes]
            salles_ids = [x.id for x in salles]
            types_seance = ["cours", "td", "tp", "examen"]

            with st.form(
                f"form_calendrier_{action_calendrier}_{seance_a_modifier.id if est_modification else 'nouvelle'}"
            ):
                col_a, col_b = st.columns(2)
                with col_a:
                    matiere_saisie = st.text_input(
                        "Matière", value=valeur_matiere,
                        key=f"cal_matiere_{action_calendrier}_{seance_a_modifier.id if est_modification else 'new'}"
                    )
                    type_saisie = st.selectbox(
                        "Type de séance", types_seance,
                        index=types_seance.index(valeur_type) if valeur_type in types_seance else 0,
                        key=f"cal_type_{action_calendrier}_{seance_a_modifier.id if est_modification else 'new'}"
                    )
                    enseignant_saisi = st.selectbox(
                        "Enseignant", enseignants,
                        index=enseignants_ids.index(valeur_enseignant) if valeur_enseignant in enseignants_ids else 0,
                        format_func=lambda x: x.nom,
                        key=f"cal_enseignant_{action_calendrier}_{seance_a_modifier.id if est_modification else 'new'}"
                    )
                    groupe_saisi = st.selectbox(
                        "Groupe", groupes,
                        index=groupes_ids.index(valeur_groupe) if valeur_groupe in groupes_ids else 0,
                        format_func=lambda x: x.nom,
                        key=f"cal_groupe_{action_calendrier}_{seance_a_modifier.id if est_modification else 'new'}"
                    )
                with col_b:
                    salle_saisie = st.selectbox(
                        "Salle", salles,
                        index=salles_ids.index(valeur_salle) if valeur_salle in salles_ids else 0,
                        format_func=lambda x: f"{x.nom} — {x.type_salle} — capacité {x.capacite}",
                        key=f"cal_salle_{action_calendrier}_{seance_a_modifier.id if est_modification else 'new'}"
                    )
                    jour_saisi = st.selectbox(
                        "Jour", JOURS, index=JOURS.index(valeur_jour),
                        key=f"cal_jour_{action_calendrier}_{seance_a_modifier.id if est_modification else 'new'}"
                    )
                    creneau_saisi = st.selectbox(
                        "Créneau", range(len(CRENEAUX)),
                        index=valeur_creneau,
                        format_func=lambda i: f"{CRENEAUX[i][0]} - {CRENEAUX[i][1]}",
                        key=f"cal_creneau_{action_calendrier}_{seance_a_modifier.id if est_modification else 'new'}"
                    )
                    equipement_saisi = st.text_input(
                        "Équipements requis",
                        value=seance_a_modifier.equipement_requis or "" if est_modification else "",
                        key=f"cal_equipement_{action_calendrier}_{seance_a_modifier.id if est_modification else 'new'}"
                    )

                col_save, col_cancel = st.columns([1, 1])
                with col_save:
                    enregistrer_calendrier = st.form_submit_button(
                        "Enregistrer les modifications" if est_modification else "Ajouter la séance",
                        use_container_width=True
                    )
                with col_cancel:
                    annuler_calendrier = st.form_submit_button(
                        "Annuler", use_container_width=True
                    )

            if annuler_calendrier:
                st.session_state.pop("calendar_action", None)
                st.session_state.pop("calendar_session_id", None)
                st.rerun()

            if enregistrer_calendrier:
                if not matiere_saisie.strip():
                    st.error("Veuillez saisir le nom de la matière.")
                else:
                    if est_modification:
                        # Sauvegarder les anciennes valeurs pour pouvoir restaurer
                        # la séance si la nouvelle affectation est refusée.
                        ancienne_valeur = (
                            seance_a_modifier.matiere,
                            seance_a_modifier.type_seance,
                            seance_a_modifier.jour,
                            seance_a_modifier.creneau,
                            seance_a_modifier.id_enseignant,
                            seance_a_modifier.id_groupe,
                            seance_a_modifier.id_salle,
                            seance_a_modifier.equipement_requis
                        )
                        # Le vérificateur de conflits ignore déjà la séance
                        # en cours grâce à son identifiant. Il ne faut donc pas
                        # effacer son ancienne affectation dans la base.
                    else:
                        ancienne_valeur = None
                        seance_a_modifier = Seance(
                            None, matiere_saisie.strip(), type_saisie,
                            None, None, enseignant_saisi.id,
                            groupe_saisi.id, None, equipement_saisi.strip()
                        )

                    seance_a_modifier.matiere = matiere_saisie.strip()
                    seance_a_modifier.type_seance = type_saisie
                    seance_a_modifier.id_enseignant = enseignant_saisi.id
                    seance_a_modifier.id_groupe = groupe_saisi.id
                    seance_a_modifier.equipement_requis = equipement_saisi.strip()

                    try:
                        succes, conflits = planifier_seance_manuelle(
                            seance_a_modifier,
                            salle_saisie.id,
                            jour_saisi,
                            creneau_saisi
                        )
                    except Exception as erreur:
                        succes, conflits = False, [str(erreur)]

                    if succes:
                        ajouter_message_flash(
                            "success",
                            "Séance mise à jour." if est_modification else "Séance ajoutée."
                        )
                        st.session_state.pop("calendar_action", None)
                        st.session_state.pop("calendar_session_id", None)
                        st.rerun()
                    else:
                        if est_modification and ancienne_valeur is not None:
                            seance_restaurer = Seance.getbyid(seance_a_modifier.id)
                            if seance_restaurer is not None:
                                (
                                    seance_restaurer.matiere,
                                    seance_restaurer.type_seance,
                                    seance_restaurer.jour,
                                    seance_restaurer.creneau,
                                    seance_restaurer.id_enseignant,
                                    seance_restaurer.id_groupe,
                                    seance_restaurer.id_salle,
                                    seance_restaurer.equipement_requis
                                ) = ancienne_valeur
                                seance_restaurer.update()
                        st.error("Séance non enregistrée : un conflit a été détecté.")
                        for conflit in conflits:
                            st.write(f"- {conflit}")


    # En-tête des jours
    entetes = st.columns([0.82] + [1] * len(jours_affiches))
    with entetes[0]:
        st.markdown(
            "<div style='height:48px;display:flex;align-items:center;"
            "color:var(--text-muted);font-size:11px;font-weight:700;'>HEURE</div>",
            unsafe_allow_html=True
        )

    for index, jour in enumerate(jours_affiches, start=1):
        with entetes[index]:
            st.markdown(
                "<div style='height:48px;display:flex;align-items:center;"
                f"justify-content:center;background:{COULEUR_ENTETE_TABLEAU};"
                "border:1px solid var(--border);border-radius:9px;"
                f"color:{COULEUR_TEXTE_ENTETE};font-size:12px;font-weight:800;'>"
                f"{texte_securise(jour).upper()}</div>",
                unsafe_allow_html=True
            )

    # Une ligne par créneau et une colonne par jour.
    # Un clic sur une case vide prépare l'ajout avec jour/créneau préremplis.
    # Un clic sur une séance ouvre son formulaire de modification.
    for index_creneau, (debut, fin) in enumerate(CRENEAUX):
        cellules = st.columns([0.82] + [1] * len(jours_affiches))

        with cellules[0]:
            st.markdown(
                "<div style='min-height:94px;display:flex;flex-direction:column;"
                "justify-content:flex-start;padding:9px 4px;color:var(--text);"
                "font-size:11px;font-weight:700;'>"
                f"<span>{texte_securise(debut)}</span>"
                f"<span style='color:var(--text-muted);font-weight:500;'>"
                f"{texte_securise(fin)}</span></div>",
                unsafe_allow_html=True
            )

        for index_jour, jour in enumerate(jours_affiches, start=1):
            with cellules[index_jour]:
                seances_case = seances_par_case.get((index_creneau, jour), [])

                if not seances_case:
                    if st.button(
                        "+ Ajouter",
                        key=f"ajouter_case_{jour}_{index_creneau}",
                        help=f"Ajouter une séance le {jour}, {debut} - {fin}",
                        use_container_width=True
                    ):
                        st.session_state["calendar_action"] = "add"
                        st.session_state["calendar_day"] = jour
                        st.session_state["calendar_slot"] = index_creneau
                        st.session_state["calendar_session_id"] = None
                        st.rerun()
                else:
                    for seance in seances_case:
                        st.markdown(
                            f"""
                            <div style="min-height:72px;margin:5px 0 3px;padding:9px 10px;
                                background:var(--surface);
                                border:1px solid var(--border);
                                border-left:3px solid var(--accent);border-radius:10px;
                                overflow-wrap:anywhere;">
                                <div style="color:var(--text);font-size:12px;font-weight:800;
                                    line-height:1.35;margin-bottom:5px;">
                                    {texte_securise(seance.matiere)}
                                </div>
                                <div style="color:var(--text-muted);font-size:10px;font-weight:700;
                                    margin-bottom:4px;">
                                    {texte_securise(seance.type_seance).upper()}
                                </div>
                                <div style="color:var(--text-muted);font-size:10px;line-height:1.45;">
                                    {texte_securise(nom_groupe(seance))}<br>
                                    {texte_securise(nom_enseignant(seance))}<br>
                                    Salle : {texte_securise(nom_salle(seance))}
                                </div>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )
                        col_modifier, col_supprimer, col_ajouter = st.columns(3, gap="small")
                        with col_modifier:
                            if st.button(
                                "Modifier",
                                key=f"modifier_seance_{seance.id}",
                                use_container_width=True
                            ):
                                st.session_state["calendar_action"] = "edit"
                                st.session_state["calendar_session_id"] = seance.id
                                st.session_state["calendar_day"] = seance.jour
                                st.session_state["calendar_slot"] = seance.creneau
                                st.rerun()
                        with col_supprimer:
                            if st.button(
                                "Supprimer",
                                key=f"demander_suppression_{seance.id}",
                                use_container_width=True
                            ):
                                try:
                                    resultat_suppression = Seance.delete(seance.id)
                                    if resultat_suppression:
                                        st.toast("Séance supprimée.", icon="🗑️")
                                    else:
                                        st.warning("Cette séance n'a pas été supprimée.")
                                    st.rerun()
                                except Exception as erreur:
                                    st.error(f"Suppression impossible : {erreur}")
                        with col_ajouter:
                            if st.button(
                                "Ajouter",
                                key=f"ajouter_autre_seance_{seance.id}",
                                help="Ajouter une autre séance sur ce créneau",
                                use_container_width=True
                            ):
                                st.session_state["calendar_action"] = "add"
                                st.session_state["calendar_day"] = jour
                                st.session_state["calendar_slot"] = index_creneau
                                st.session_state["calendar_session_id"] = None
                                st.rerun()

    if seances_non_planifiees:
        st.markdown("#### Séances non affichées dans le calendrier")
        st.caption(
            "Ces séances n'ont pas de jour/créneau valide ou se trouvent "
            "en dehors des cinq jours affichés. Vous pouvez les modifier ci-dessous "
            "pour les placer dans le calendrier."
        )
        lignes_non_planifiees = []
        for seance in seances_non_planifiees:
            lignes_non_planifiees.append({
                "Matière": seance.matiere,
                "Jour": seance.jour or "Non planifiée",
                "Groupe": nom_groupe(seance),
                "Enseignant": nom_enseignant(seance),
                "Salle": nom_salle(seance)
            })
        afficher_tableau(
            pd.DataFrame(lignes_non_planifiees),
            use_container_width=True,
            hide_index=True
        )
        for seance in seances_non_planifiees:
            if st.button(
                f"✎ Modifier / placer : {seance.matiere} — {nom_groupe(seance)}",
                key=f"placer_non_planifiee_{seance.id}"
            ):
                st.session_state["calendar_action"] = "edit"
                st.session_state["calendar_session_id"] = seance.id
                st.session_state["calendar_day"] = seance.jour or JOURS[0]
                st.session_state["calendar_slot"] = (
                    seance.creneau if seance.creneau is not None
                    and 0 <= seance.creneau < len(CRENEAUX) else 0
                )
                st.rerun()


# =========================================================
# PLANIFICATION MANUELLE
# =========================================================

elif page == "Planification manuelle":

    st.subheader("◈ Centre de planification manuelle")

    st.write(
        "Ajouter une nouvelle séance ou planifier une séance existante."
    )

    enseignants = Enseignant.getall()
    groupes = Groupe.getall()
    salles = Salle.getall()

    seances_non_planifiees = [
        s for s in Seance.getall()
        if s.jour is None or s.creneau is None
    ]

    mode = st.radio(
        "Type de planification",
        ["Nouvelle séance", "Séance existante"]
    )

    if mode == "Nouvelle séance":

        if not enseignants or not groupes or not salles:

            st.warning(
                "Il faut disposer d'au moins un enseignant, un groupe "
                "et une salle pour créer une séance."
            )

        else:

            with st.form("form_nouvelle_seance"):

                matiere = st.text_input("Matière")

                type_seance = st.selectbox(
                    "Type de séance",
                    ["cours", "td", "tp", "examen"]
                )

                enseignant_selectionne = st.selectbox(
                    "Enseignant",
                    enseignants,
                    format_func=lambda x: x.nom
                )

                groupe_selectionne = st.selectbox(
                    "Groupe",
                    groupes,
                    format_func=lambda x: x.nom
                )

                salle_selectionnee = st.selectbox(
                    "Salle",
                    salles,
                    format_func=lambda x: (
                        f"{x.nom} — {x.type_salle} — "
                        f"Capacité : {x.capacite}"
                    )
                )

                jour = st.selectbox("Jour", JOURS)

                creneau = st.selectbox(
                    "Créneau",
                    range(len(CRENEAUX)),
                    format_func=lambda i: (
                        f"{CRENEAUX[i][0]} - {CRENEAUX[i][1]}"
                    )
                )

                equipement = st.text_input(
                    "Équipements requis",
                    placeholder="Exemple : projecteur, ordinateur"
                )

                enregistrer = st.form_submit_button(
                    "Planifier la séance"
                )

            if enregistrer:

                if not matiere.strip():

                    st.error("Veuillez saisir le nom de la matière.")

                else:

                    seance = Seance(
                        None,
                        matiere.strip(),
                        type_seance,
                        None,
                        None,
                        enseignant_selectionne.id,
                        groupe_selectionne.id,
                        None,
                        equipement.strip()
                    )

                    succes, conflits = planifier_seance_manuelle(
                        seance,
                        salle_selectionnee.id,
                        jour,
                        creneau
                    )

                    if succes:

                        ajouter_message_flash("success", "Séance planifiée avec succès.")
                        st.rerun()

                    else:

                        st.error("Impossible de planifier cette séance.")

                        for conflit in conflits:
                            st.write(f"- {conflit}")

    else:

        if not seances_non_planifiees:

            st.info("Aucune séance non planifiée.")

        elif not salles:

            st.warning("Aucune salle disponible dans la base de données.")

        else:

            with st.form("form_seance_existante"):

                seance_selectionnee = st.selectbox(
                    "Séance à planifier",
                    seances_non_planifiees,
                    format_func=lambda s: (
                        f"{s.matiere} — {s.type_seance} "
                        f"(Groupe {s.id_groupe})"
                    )
                )

                salle_selectionnee = st.selectbox(
                    "Salle",
                    salles,
                    format_func=lambda x: x.nom
                )

                jour = st.selectbox("Jour", JOURS)

                creneau = st.selectbox(
                    "Créneau",
                    range(len(CRENEAUX)),
                    format_func=lambda i: (
                        f"{CRENEAUX[i][0]} - {CRENEAUX[i][1]}"
                    )
                )

                enregistrer = st.form_submit_button("Planifier")

            if enregistrer:

                succes, conflits = planifier_seance_manuelle(
                    seance_selectionnee,
                    salle_selectionnee.id,
                    jour,
                    creneau
                )

                if succes:

                    ajouter_message_flash("success", "Séance planifiée avec succès.")
                    st.rerun()

                else:

                    st.error("Impossible de planifier cette séance.")

                    for conflit in conflits:
                        st.write(f"- {conflit}")


# =========================================================
# RESERVATIONS
# =========================================================

elif page == "Réservations":

    st.subheader("◈ Centre de gestion des réservations")

    reservations = Reservation.getall()

    en_attente = [
        r for r in reservations
        if r.statut == "en_attente"
    ]

    validees = [
        r for r in reservations
        if r.statut == "validee"
    ]

    rejetees = [
        r for r in reservations
        if r.statut == "rejetee"
    ]

    col1, col2, col3 = st.columns(3)

    col1.metric("En attente", len(en_attente))
    col2.metric("Validées", len(validees))
    col3.metric("Rejetées", len(rejetees))

    st.divider()

    st.subheader("◈ Demandes à traiter")

    if not en_attente:

        st.success("Aucune demande en attente.")

    for reservation in en_attente:

        enseignant = Enseignant.getbyid(reservation.id_enseignant)
        salle = Salle.getbyid(reservation.id_salle)

        with st.container(border=True):

            st.html(f"""
            <div style="
                color:var(--accent);
                font-size:10px;
                font-weight:900;
                letter-spacing:2px;
            ">
                RESERVATION REQUEST / #{reservation.id}
            </div>
            """)

            st.write(f"**Demande n° {reservation.id}**")

            st.write(
                f"Enseignant : {enseignant.nom if enseignant else 'Inconnu'}"
            )

            st.write(
                f"Salle : {salle.nom if salle else 'Inconnue'}"
            )

            st.write(f"Date : {reservation.date}")

            if reservation.creneau is not None and 0 <= reservation.creneau < len(CRENEAUX):

                debut, fin = CRENEAUX[reservation.creneau]

                st.write(f"Créneau : {debut} - {fin}")

            st.write(f"Motif : {reservation.motif or 'Non précisé'}")

            col1, col2 = st.columns(2)

            with col1:

                if st.button(
                    "✓ Valider",
                    key=f"valider_{reservation.id}",
                    use_container_width=True
                ):

                    succes, conflits = valider_reservation(reservation.id)

                    if succes:

                        ajouter_message_flash("success", "Réservation validée.")
                        st.rerun()

                    else:

                        st.error("Validation impossible.")

                        for conflit in conflits:
                            st.write(f"- {conflit}")

            with col2:

                if st.button(
                    "✕ Rejeter",
                    key=f"rejeter_{reservation.id}",
                    use_container_width=True
                ):

                    succes, erreurs = rejeter_reservation(reservation.id)

                    if succes:

                        ajouter_message_flash("success", "Réservation rejetée.")
                        st.rerun()

                    else:

                        for erreur in erreurs:
                            st.error(erreur)

    st.divider()

    st.subheader("◈ Historique des réservations")

    historique = validees + rejetees

    if historique:

        lignes = []

        for reservation in historique:

            enseignant = Enseignant.getbyid(reservation.id_enseignant)
            salle = Salle.getbyid(reservation.id_salle)

            lignes.append({
                "Enseignant": enseignant.nom if enseignant else "Inconnu",
                "Salle": salle.nom if salle else "Inconnue",
                "Date": reservation.date,
                "Créneau": formater_creneau(reservation.creneau),
                "Statut": reservation.statut
            })

        afficher_tableau(
            pd.DataFrame(lignes),
            use_container_width=True,
            hide_index=True
        )
        boutons_export_tableau(
            lignes,
            "Historique des réservations",
            "historique_reservations",
            "admin_reservations",
        )

    else:

        st.markdown("""
        <div style="
            background:var(--surface);
            border:1px solid var(--border);
            border-radius:10px;
            padding:16px;
            color:var(--text);
            -webkit-text-fill-color:var(--text);
            font-size:14px;
        ">
            Aucun historique disponible.
        </div>
        """, unsafe_allow_html=True)


# =========================================================
# USERS AND RESOURCES
# =========================================================

elif page == "Utilisateurs et ressources":

    st.subheader("◈ Base de données du campus")

    onglet1, onglet2, onglet3, onglet4 = st.tabs(
        [
            "Administrateurs",
            "Enseignants",
            "Étudiants",
            "Salles et groupes"
        ]
    )

    # ADMINISTRATORS

    with onglet1:

        st.subheader("Administrateurs")

        administrateurs = Admin.getall()

        if administrateurs:

            lignes_admins = [
                {
                    "Nom": a.nom,
                    "Email": a.email,
                    "Poste": a.poste
                }
                for a in administrateurs
            ]

            afficher_tableau(
                pd.DataFrame(lignes_admins),
                use_container_width=True,
                hide_index=True
            )
            boutons_export_tableau(lignes_admins, "Administrateurs", "administrateurs", "tab_admins")

        else:

            st.info("Aucun administrateur.")

    # TEACHERS

    with onglet2:

        st.subheader("Enseignants")

        enseignants = Enseignant.getall()

        if enseignants:

            lignes_enseignants = [
                {
                    "Nom": e.nom,
                    "Email": e.email,
                    "Département": e.departement
                }
                for e in enseignants
            ]

            afficher_tableau(
                pd.DataFrame(lignes_enseignants),
                use_container_width=True,
                hide_index=True
            )
            boutons_export_tableau(lignes_enseignants, "Enseignants", "enseignants", "tab_enseignants")

        else:

            st.info("Aucun enseignant.")

    # STUDENTS

    with onglet3:

        st.subheader("Étudiants")

        etudiants = Etudiant.getall()

        if etudiants:

            lignes = []

            for e in etudiants:

                groupe = Groupe.getbyid(e.id_groupe)

                lignes.append({
                    "Nom": e.nom,
                    "Email": e.email,
                    "N° Apogée": e.num_apogee,
                    "Groupe": groupe.nom if groupe else "Inconnu"
                })

            afficher_tableau(
                pd.DataFrame(lignes),
                use_container_width=True,
                hide_index=True
            )
            boutons_export_tableau(lignes, "Étudiants", "etudiants", "tab_etudiants")

        else:

            st.info("Aucun étudiant.")

    # ROOMS AND GROUPS

    with onglet4:

        st.subheader("Salles")

        salles = Salle.getall()

        if salles:

            lignes_salles = [
                {
                    "Nom": s.nom,
                    "Type": s.type_salle,
                    "Capacité": s.capacite,
                    "Équipements": s.equipements
                }
                for s in salles
            ]

            afficher_tableau(
                pd.DataFrame(lignes_salles),
                use_container_width=True,
                hide_index=True
            )
            boutons_export_tableau(lignes_salles, "Salles", "salles", "tab_salles")

        else:

            st.info("Aucune salle.")

        st.divider()

        st.subheader("Groupes")

        groupes = Groupe.getall()

        if groupes:

            lignes = []

            for g in groupes:

                filiere = Filiere.getbyid(g.id_filiere)

                lignes.append({
                    "Groupe": g.nom,
                    "Effectif": g.effectif,
                    "Filière": filiere.nom if filiere else "Inconnue"
                })

            afficher_tableau(
                pd.DataFrame(lignes),
                use_container_width=True,
                hide_index=True
            )
            boutons_export_tableau(lignes, "Groupes", "groupes", "tab_groupes")

        else:

            st.info("Aucun groupe.")