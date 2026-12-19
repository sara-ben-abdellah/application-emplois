import streamlit as st
import pandas as pd
from html import escape

from datetime import date

from database.db import JOURS, CRENEAUX

from models.etudiant import Etudiant
from models.seance import Seance
from models.groupe import Groupe
from models.filiere import Filiere
from models.enseignant import Enseignant
from models.salle import Salle

from services.reservations import rechercher_salle_libres
from services.export import (
    generer_excel_bytes,
    generer_pdf_bytes,
    preparer_lignes_emploi,
)

from ui.theme import (
    appliquer_theme,
    bouton_changer_theme,
    obtenir_mode_theme
)


st.set_page_config(
    page_title="PUI | Espace Étudiant",
    page_icon=None,
    layout="wide"
)


# Thème partagé avec la page de connexion et l'administration
appliquer_theme()
mode_actuel = obtenir_mode_theme()

if mode_actuel == "light":
    COULEUR_ACCENT = "#7C3AED"
    COULEUR_ACCENT_SECONDAIRE = "#F4A77A"
    COULEUR_TEXTE = "#111827"
    COULEUR_SURFACE = "#FFFFFF"
    COULEUR_FOND = "#FAFAFA"
    COULEUR_BORDURE = "#E5E7EB"
    COULEUR_TEXTE_SECONDAIRE = "#6B7280"
    COULEUR_SURFACE_HOVER = "#F3F4F6"
else:
    COULEUR_ACCENT = "#8B5CF6"
    COULEUR_ACCENT_SECONDAIRE = "#F4A77A"
    COULEUR_TEXTE = "#F3F4F6"
    COULEUR_SURFACE = "#181B23"
    COULEUR_FOND = "#0F1117"
    COULEUR_BORDURE = "#2A2F3D"
    COULEUR_TEXTE_SECONDAIRE = "#9CA3AF"
    COULEUR_SURFACE_HOVER = "#222633"


if not st.session_state.get("connecte", False):
    st.switch_page("pages/login.py")

utilisateur = st.session_state.get("utilisateur")

if utilisateur is None or utilisateur.role != "etudiant":
    st.error("Accès réservé aux étudiants.")
    st.stop()

etudiant = Etudiant.getbyid(utilisateur.id)

if etudiant is None:
    st.error("Profil étudiant introuvable.")
    st.stop()

groupe = Groupe.getbyid(etudiant.id_groupe)

if groupe is None:
    st.error("Votre groupe est introuvable.")
    st.stop()


if "student_page" not in st.session_state:
    st.session_state["student_page"] = "Mon emploi du temps"

if "menu_student_ouvert" not in st.session_state:
    st.session_state["menu_student_ouvert"] = False


PAGES = {
    "Mon emploi du temps": (
        "STUDENT SCHEDULE",
        "Mon emploi du temps",
        "Consultez les séances et les horaires de votre groupe."
    ),
    "Mon profil": (
        "STUDENT PROFILE",
        "Mon profil",
        "Consultez vos informations personnelles et académiques."
    ),
    "Rechercher une salle libre": (
        "CAMPUS RESOURCES",
        "Rechercher une salle libre",
        "Trouvez une salle disponible selon vos besoins."
    )
}


st.markdown(f"""
<style>
:root {{
    --student-bg: {COULEUR_FOND};
    --student-surface: {COULEUR_SURFACE};
    --student-surface-hover: {COULEUR_SURFACE_HOVER};
    --student-input-bg: {"#EEF1F6" if mode_actuel == "light" else "#1D212B"};
    --student-text: {COULEUR_TEXTE};
    --student-muted: {COULEUR_TEXTE_SECONDAIRE};
    --student-border: {COULEUR_BORDURE};
    --student-accent: {COULEUR_ACCENT};
    --student-accent-hover: {"#6D28D9" if mode_actuel == "light" else "#A78BFA"};
    --student-accent-soft: {"rgba(124, 58, 237, 0.12)" if mode_actuel == "light" else "rgba(139, 92, 246, 0.18)"};
    --student-peach: #F4A77A;
}}

.stApp {{
    background:
        radial-gradient(ellipse at 88% 0%, rgba(139,92,246,.10), transparent 34%),
        radial-gradient(ellipse at 0% 100%, rgba(244,167,122,.09), transparent 34%),
        var(--student-bg) !important;
    color: var(--student-text) !important;
    font-family: var(--font-sans);
    background-attachment: fixed;
}}
header, footer, #MainMenu {{ visibility: hidden !important; }}
[data-testid="stSidebarNav"] {{ display: none !important; }}
.block-container {{ max-width: 1600px; padding: 2rem 2.5rem 3rem; }}

h1, h2, h3, h4, h5, h6 {{
    color: var(--student-text) !important;
    font-family: var(--font-sans) !important;
    font-weight: 750 !important;
    letter-spacing: -.4px;
}}
h1 {{ font-size: 2rem !important; }}
h2 {{ font-size: 1.5rem !important; }}
h3 {{ font-size: 1.15rem !important; }}
p, label, li, .stMarkdown, .stText, [data-testid="stCaptionContainer"] {{
    color: var(--student-text);
}}
.stCaption, [data-testid="stCaptionContainer"] {{
    color: var(--student-muted) !important;
}}

/* Header */
.app-header {{
    position: relative;
    overflow: hidden;
    background:
        radial-gradient(circle at 100% 0%, rgba(139,92,246,.16), transparent 38%),
        radial-gradient(circle at 0% 100%, rgba(244,167,122,.10), transparent 35%),
        linear-gradient(125deg, var(--student-surface), var(--student-bg) 78%);
    border: 1px solid var(--student-border);
    border-radius: 20px;
    padding: 28px 32px;
    margin: 8px 0 28px;
    box-shadow: 0 16px 45px rgba(0,0,0,.12);
}}
.app-header::after {{
    content: "PUI";
    position: absolute;
    right: 25px;
    bottom: -30px;
    color: var(--student-accent-soft);
    opacity: .42;
    font-family: var(--font-sans);
    font-size: 125px;
    font-weight: 900;
    letter-spacing: -8px;
    pointer-events: none;
}}
.app-header-top {{ display: flex; justify-content: space-between; align-items: center; gap: 20px; }}
.app-brand {{ display: flex; align-items: center; gap: 15px; }}
.app-brand-icon {{
    width: 54px; height: 54px; min-width: 54px;
    display: flex; align-items: center; justify-content: center;
    border-radius: 15px;
    background: linear-gradient(135deg, var(--student-accent), var(--student-peach));
    box-shadow: 0 8px 25px rgba(139,92,246,.20);
    color: #FFFFFF; font-size: 27px; font-weight: 800;
}}
.app-brand-name {{ color: var(--student-text); font-size: 13px; font-weight: 850; letter-spacing: 1.7px; }}
.app-brand-subtitle {{ color: var(--student-muted); font-size: 9px; font-weight: 750; letter-spacing: 2.4px; margin-top: 5px; }}
.app-user {{
    display: flex; align-items: center; gap: 12px;
    background: var(--student-accent-soft); border: 1px solid var(--student-border);
    border-radius: 13px; padding: 10px 15px; position: relative; z-index: 1;
}}
.app-user-avatar {{
    width: 40px; height: 40px; border-radius: 12px;
    display: flex; align-items: center; justify-content: center;
    background: linear-gradient(135deg, var(--student-accent), var(--student-peach));
    color: #FFFFFF; font-size: 17px; font-weight: 850;
}}
.app-user-name {{ color: var(--student-text); font-size: 13px; font-weight: 800; }}
.app-user-role {{ color: var(--student-accent); font-size: 10px; font-weight: 800; letter-spacing: 1.4px; margin-top: 4px; text-transform: uppercase; }}
.app-header-divider {{ height: 1px; background: linear-gradient(90deg, var(--student-accent), var(--student-peach), transparent); opacity: .65; margin: 23px 0 18px; }}
.app-breadcrumb {{ color: var(--student-accent); font-size: 10px; font-weight: 850; letter-spacing: 2.2px; margin-bottom: 10px; }}
.app-page-title {{ color: var(--student-text); font-family: var(--font-sans); font-size: 30px; font-weight: 850; letter-spacing: -.8px; text-transform: uppercase; }}
.app-page-description {{ color: var(--student-muted); font-size: 13px; margin-top: 8px; }}

/* Sidebar drawer */
section[data-testid="stSidebar"] {{
    background:
        radial-gradient(circle at 0% 0%, rgba(139,92,246,.14), transparent 38%),
        radial-gradient(circle at 100% 100%, rgba(244,167,122,.08), transparent 35%),
        linear-gradient(180deg, var(--student-surface), var(--student-bg) 88%) !important;
    border-right: 1px solid var(--student-border);
    display: block !important;
    visibility: visible !important;
    width: 300px !important;
    min-width: 300px !important;
    flex: 0 0 300px !important;
    position: fixed !important;
    top: 0 !important;
    left: 0 !important;
    height: 100vh !important;
    z-index: 1001 !important;
    transition: transform 260ms ease-in-out !important;
}}
section[data-testid="stSidebar"] > div {{ width: 300px !important; padding: 1.8rem 1rem 1.5rem; }}
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {{ color: var(--student-text) !important; }}
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] span {{ color: var(--student-text) !important; }}
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {{ color: var(--student-muted) !important; }}
section[data-testid="stSidebar"] hr {{ border-color: var(--student-border) !important; }}
section[data-testid="stSidebar"] div[role="radiogroup"] {{ gap: 9px; }}
section[data-testid="stSidebar"] div[role="radiogroup"] label {{
    background: var(--student-surface);
    border: 1px solid var(--student-border);
    border-radius: 11px;
    padding: 12px 13px;
    transition: background .18s ease, border-color .18s ease;
}}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {{
    background: var(--student-accent-soft);
    border-color: var(--student-accent);
}}
/* Replace Streamlit's default red radio indicator with the page violet */
section[data-testid="stSidebar"] input[type="radio"] {{
    accent-color: var(--student-accent) !important;
}}
section[data-testid="stSidebar"] div[data-baseweb="radio"] > div:first-child {{
    border-color: var(--student-accent) !important;
}}
section[data-testid="stSidebar"] div[data-baseweb="radio"][aria-checked="true"] > div:first-child {{
    background-color: var(--student-accent) !important;
    border-color: var(--student-accent) !important;
    box-shadow: inset 0 0 0 3px var(--student-surface) !important;
}}

/* Buttons */
div[data-testid="stButton"] > button,
div[data-testid="stFormSubmitButton"] > button,
div[data-testid="stDownloadButton"] > button {{
    background: linear-gradient(105deg, var(--student-accent), var(--student-peach)) !important;
    color: #FFFFFF !important; -webkit-text-fill-color: #FFFFFF !important;
    border: 1px solid transparent !important; border-radius: 10px !important;
    min-height: 43px; font-weight: 750 !important; letter-spacing: .15px;
    transition: background .18s ease, box-shadow .18s ease, transform .18s ease;
    box-shadow: 0 6px 18px rgba(139,92,246,.13);
}}
div[data-testid="stButton"] > button *,
div[data-testid="stFormSubmitButton"] > button *,
div[data-testid="stDownloadButton"] > button * {{ color: #FFFFFF !important; -webkit-text-fill-color: #FFFFFF !important; }}
div[data-testid="stButton"] > button:hover,
div[data-testid="stFormSubmitButton"] > button:hover,
div[data-testid="stDownloadButton"] > button:hover {{
    filter: brightness(1.06); box-shadow: 0 9px 24px rgba(139,92,246,.22); transform: translateY(-1px);
}}
section[data-testid="stSidebar"] .stButton > button {{
    background: var(--student-surface) !important;
    color: var(--student-accent) !important;
    -webkit-text-fill-color: var(--student-accent) !important;
    border: 1px solid var(--student-border) !important;
}}
section[data-testid="stSidebar"] .stButton > button:hover {{
    background: var(--student-accent-soft) !important;
    border-color: var(--student-accent) !important;
}}
/* Logout button: use the same violet-to-peach action style in both themes. */
.st-key-student_logout_button div[data-testid="stButton"] > button {{
    width: 100% !important;
    background: linear-gradient(105deg, var(--student-accent), var(--student-peach)) !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    border: 1px solid transparent !important;
    border-radius: 10px !important;
    font-weight: 750 !important;
    box-shadow: 0 6px 18px rgba(139,92,246,.16) !important;
}}
.st-key-student_logout_button div[data-testid="stButton"] > button * {{
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}}
.st-key-student_logout_button div[data-testid="stButton"] > button:hover {{
    filter: brightness(1.06);
    box-shadow: 0 8px 22px rgba(139,92,246,.24) !important;
}}

/* Metrics and content */
div[data-testid="stMetric"] {{
    position: relative; overflow: hidden;
    background: radial-gradient(circle at 100% 0%, var(--student-accent-soft), transparent 48%), var(--student-surface);
    border: 1px solid var(--student-border); border-radius: 15px; padding: 22px 20px;
    box-shadow: 0 8px 25px rgba(0,0,0,.07); transition: transform .2s ease, border-color .2s ease;
}}
div[data-testid="stMetric"]:hover {{ transform: translateY(-3px); border-color: var(--student-accent); }}
div[data-testid="stMetricLabel"] {{ color: var(--student-muted) !important; font-size: .82rem; font-weight: 700; }}
div[data-testid="stMetricValue"] {{ color: var(--student-text) !important; font-size: 1.8rem; font-weight: 800; }}
div[data-testid="stMetricDelta"] {{ color: var(--student-accent) !important; }}
div[data-testid="stForm"] {{ background: var(--student-surface); border: 1px solid var(--student-border); border-radius: 15px; padding: 25px; box-shadow: 0 8px 24px rgba(0,0,0,.06); }}
.stTextInput input, .stNumberInput input, .stDateInput input, .stTimeInput input, .stTextArea textarea {{
    background: var(--student-input-bg) !important; color: var(--student-text) !important;
    border: 1px solid var(--student-border) !important; border-radius: 9px !important;
}}
.stTextInput input:focus, .stNumberInput input:focus, .stDateInput input:focus, .stTextArea textarea:focus {{
    border-color: var(--student-accent) !important; box-shadow: 0 0 0 2px var(--student-accent-soft) !important;
}}
.stTextInput label, .stSelectbox label, .stRadio label, .stCheckbox label, .stDateInput label, .stNumberInput label, .stTextArea label, .stMultiSelect label {{ color: var(--student-text) !important; font-weight: 650; }}
div[data-baseweb="select"] > div {{ background: var(--student-input-bg) !important; border-color: var(--student-border) !important; border-radius: 9px !important; color: var(--student-text) !important; }}
div[data-baseweb="select"] span, div[data-baseweb="select"] input {{ color: var(--student-text) !important; }}
[data-baseweb="popover"], [data-baseweb="popover"] > div, [data-baseweb="menu"], [role="listbox"] {{ background: var(--student-surface) !important; color: var(--student-text) !important; }}
[data-baseweb="popover"] [role="option"], [data-baseweb="menu"] [role="option"], [role="listbox"] [role="option"] {{ background: var(--student-surface) !important; color: var(--student-text) !important; -webkit-text-fill-color: var(--student-text) !important; opacity: 1 !important; }}
[data-baseweb="popover"] [role="option"]:hover, [data-baseweb="menu"] [role="option"]:hover, [role="listbox"] [role="option"]:hover, [aria-selected="true"] {{ background: var(--student-accent-soft) !important; color: var(--student-text) !important; }}
.stTabs [data-baseweb="tab-list"] {{ gap: 8px; border-bottom: 1px solid var(--student-border); }}
.stTabs [data-baseweb="tab"] {{ background: var(--student-surface); color: var(--student-muted) !important; border-radius: 9px 9px 0 0; padding: 11px 18px; }}
.stTabs [aria-selected="true"] {{ background: var(--student-accent-soft) !important; color: var(--student-accent) !important; border-bottom: 2px solid var(--student-accent) !important; font-weight: 800; }}
div[data-testid="stDataFrame"], div[data-testid="stTable"] {{ background: var(--student-surface); border: 1px solid var(--student-border); border-radius: 11px; overflow: hidden; }}
div[data-testid="stVerticalBlockBorderWrapper"] {{ background: var(--student-surface); border: 1px solid var(--student-border); border-radius: 14px; padding: 12px; box-shadow: 0 6px 18px rgba(0,0,0,.05); }}
hr {{ border-color: var(--student-border) !important; }}
div[data-testid="stAlert"] {{ background: var(--student-surface) !important; color: var(--student-text) !important; border: 1px solid var(--student-border) !important; border-left: 4px solid var(--student-accent) !important; border-radius: 11px !important; }}
div[data-testid="stAlert"] *, div[data-testid="stAlert"] p, div[data-testid="stAlert"] span, div[data-testid="stAlert"] div {{ color: var(--student-text) !important; -webkit-text-fill-color: var(--student-text) !important; }}
.stCheckbox input, .stRadio input {{ accent-color: var(--student-accent) !important; }}

/* Fixed hamburger: violet/peach theme, never the default red */
.st-key-student_hamburger_fixed {{
    position: fixed !important; top: 12px !important; left: 12px !important;
    z-index: 10050 !important; width: 48px !important; height: 48px !important; margin: 0 !important;
}}
.st-key-student_hamburger_fixed button {{
    width: 48px !important; height: 48px !important; min-height: 48px !important; padding: 0 !important;
    background: linear-gradient(135deg, var(--student-surface), var(--student-accent-soft)) !important;
    color: var(--student-accent) !important; -webkit-text-fill-color: var(--student-accent) !important;
    border: 1px solid var(--student-accent) !important; border-radius: 12px !important;
    font-size: 23px !important; box-shadow: 0 4px 18px rgba(0,0,0,.14) !important;
}}
.st-key-student_hamburger_fixed button:hover {{
    background: linear-gradient(135deg, var(--student-accent-soft), rgba(244,167,122,.20)) !important;
    border-color: var(--student-peach) !important;
}}
[data-testid="collapsedControl"] {{ display: none !important; }}

@media (max-width: 900px) {{
    .block-container {{ padding-left: 1rem; padding-right: 1rem; }}
    .app-header-top {{ align-items: flex-start; flex-direction: column; }}
    .app-page-title {{ font-size: 23px; }}
    .app-brand-name {{ font-size: 11px; }}
    .app-header::after {{ font-size: 65px; }}
}}
</style>
""", unsafe_allow_html=True)


def style_dataframe(df):
    """Applique des couleurs fixes selon le thème actif (pas de variables CSS dans Styler)."""
    return (
        df.style
        .set_properties(**{
            "background-color": COULEUR_SURFACE,
            "color": COULEUR_TEXTE,
            "border-color": COULEUR_BORDURE,
            "font-size": "13px"
        })
        .set_table_styles([
            {
                "selector": "th",
                "props": [
                    ("background-color", COULEUR_SURFACE_HOVER),
                    ("color", COULEUR_ACCENT),
                    ("font-weight", "700"),
                    ("border-color", COULEUR_BORDURE)
                ]
            },
            {
                "selector": "td",
                "props": [
                    ("background-color", COULEUR_SURFACE),
                    ("color", COULEUR_TEXTE),
                    ("border-color", COULEUR_BORDURE)
                ]
            }
        ])
    )


def valeur_texte(valeur, valeur_defaut="—"):
    """Évite d'afficher None dans les tableaux et les fiches."""
    if valeur is None or str(valeur).strip() == "":
        return valeur_defaut
    return str(valeur)


def convertir_index_creneau(valeur):
    """Convertit un créneau stocké en entier ou en texte vers son index."""
    if valeur is None:
        return None
    try:
        index = int(valeur)
    except (TypeError, ValueError):
        return None
    return index if 0 <= index < len(CRENEAUX) else None


def cle_jour(jour):
    if jour is None:
        return 99
    jour_normalise = str(jour).strip().lower()
    jours_normalises = [str(j).strip().lower() for j in JOURS]
    try:
        return jours_normalises.index(jour_normalise)
    except ValueError:
        return 99


def deconnexion():
    st.session_state.clear()
    st.switch_page("pages/login.py")


def afficher_entete(page):
    breadcrumb, titre, description = PAGES[page]
    nom_etudiant = valeur_texte(getattr(etudiant, "nom", None), "Étudiant")
    initiale = nom_etudiant.strip()[0].upper() if nom_etudiant.strip() else "E"

    st.html(f"""
    <div class="app-header">
        <div class="app-header-top">
            <div class="app-brand">
                <div class="app-brand-icon">P</div>
                <div>
                    <div class="app-brand-name">PLANIFICATION UNIVERSITAIRE INTELLIGENTE</div>
                    <div class="app-brand-subtitle">VOTRE ESPACE UNIVERSITAIRE</div>
                </div>
            </div>
            <div class="app-user">
                <div class="app-user-avatar">{escape(initiale)}</div>
                <div>
                    <div class="app-user-name">{escape(nom_etudiant)}</div>
                    <div class="app-user-role">ÉTUDIANT</div>
                </div>
            </div>
        </div>
        <div class="app-header-divider"></div>
        <div class="app-breadcrumb">
            PUI SYSTEM &nbsp; / &nbsp; ESPACE ÉTUDIANT &nbsp; / &nbsp; {escape(breadcrumb)}
        </div>
        <div class="app-page-title">{escape(titre)}</div>
        <div class="app-page-description">{escape(description)}</div>
    </div>
    """)


def afficher_emploi(seances):
    """Calendrier hebdomadaire en lecture seule, aligné sur celui de l'Admin."""
    def index_creneau(valeur):
        try:
            index = int(valeur)
            return index if 0 <= index < len(CRENEAUX) else None
        except (TypeError, ValueError):
            return None

    def jour_normalise(valeur):
        return str(valeur or "").strip().casefold()

    enseignants_cache = {}
    salles_cache = {}

    def details(seance):
        id_enseignant = getattr(seance, "id_enseignant", None)
        id_salle = getattr(seance, "id_salle", None)
        enseignant = None
        salle = None
        if id_enseignant is not None:
            cle = str(id_enseignant)
            if cle not in enseignants_cache:
                enseignants_cache[cle] = Enseignant.getbyid(id_enseignant)
            enseignant = enseignants_cache[cle]
        if id_salle is not None:
            cle = str(id_salle)
            if cle not in salles_cache:
                salles_cache[cle] = Salle.getbyid(id_salle)
            salle = salles_cache[cle]
        return enseignant, salle

    if not seances:
        st.info("Aucune séance prévue pour votre groupe.")
        return

    jours_affiches = JOURS[:5]
    seances_par_case = {}
    seances_non_planifiees = []
    jours_valides = {jour_normalise(j): j for j in jours_affiches}

    for seance in seances:
        jour_original = getattr(seance, "jour", None)
        index = index_creneau(getattr(seance, "creneau", None))
        jour = jours_valides.get(jour_normalise(jour_original))
        if jour is not None and index is not None:
            seances_par_case.setdefault((index, jour), []).append(seance)
        else:
            seances_non_planifiees.append(seance)

    # Même grille que le calendrier Admin : une colonne par jour,
    # une ligne par créneau. Ici, aucune action de gestion n'est disponible.
    entetes = st.columns([0.82] + [1] * len(jours_affiches))
    with entetes[0]:
        st.markdown(
            "<div style='height:48px;display:flex;align-items:center;"
            "color:var(--text-muted);font-size:11px;font-weight:700;'>HEURE</div>",
            unsafe_allow_html=True,
        )
    for index_jour, jour in enumerate(jours_affiches, start=1):
        with entetes[index_jour]:
            st.markdown(
                "<div style='height:48px;display:flex;align-items:center;"
                "justify-content:center;background:var(--surface-hover);"
                "border:1px solid var(--border);border-radius:9px;"
                "color:var(--accent);font-size:12px;font-weight:800;'>"
                f"{jour.upper()}</div>",
                unsafe_allow_html=True,
            )

    for index_creneau, (debut, fin) in enumerate(CRENEAUX):
        cellules = st.columns([0.82] + [1] * len(jours_affiches))
        with cellules[0]:
            st.markdown(
                "<div style='min-height:105px;display:flex;flex-direction:column;"
                "padding:9px 4px;color:var(--text);font-size:11px;font-weight:700;'>"
                f"<span>{debut}</span><span style='color:var(--text-muted);font-weight:500;'>{fin}</span></div>",
                unsafe_allow_html=True,
            )

        for index_jour, jour in enumerate(jours_affiches, start=1):
            with cellules[index_jour]:
                seances_case = seances_par_case.get((index_creneau, jour), [])
                if not seances_case:
                    st.markdown(
                        "<div style='min-height:82px;margin:5px 0;padding:10px;"
                        "background:var(--surface);border:1px dashed var(--border);"
                        "border-radius:9px;opacity:.55;'></div>",
                        unsafe_allow_html=True,
                    )
                    continue

                for numero, seance in enumerate(seances_case, start=1):
                    enseignant, salle = details(seance)
                    matiere = valeur_texte(getattr(seance, "matiere", None), "Matière non précisée")
                    type_seance = valeur_texte(getattr(seance, "type_seance", None), "Non précisé")
                    nom_enseignant = valeur_texte(getattr(enseignant, "nom", None), "Non attribué")
                    nom_salle = valeur_texte(getattr(salle, "nom", None), "Non attribuée")
                    horaire = f"{debut} - {fin}"

                    with st.container(border=True):
                        st.markdown(
                            f"<div style='border-left:3px solid var(--accent);padding-left:9px;'>"
                            f"<div style='color:var(--text);font-size:12px;font-weight:800;line-height:1.35;'>{escape(str(matiere))}</div>"
                            f"<div style='color:var(--accent);font-size:10px;font-weight:750;margin-top:5px;'>{escape(str(type_seance).upper())}</div>"
                            f"<div style='color:var(--text-muted);font-size:10px;margin-top:5px;'>"
                            f"{escape(str(nom_enseignant))}<br>{escape(str(nom_salle))}</div></div>",
                            unsafe_allow_html=True,
                        )
                        with st.expander("Détails de la séance", expanded=False):
                            st.write(f"**Matière :** {matiere}")
                            st.write(f"**Type :** {type_seance.upper()}")
                            st.write(f"**Jour :** {jour}")
                            st.write(f"**Horaire :** {horaire}")
                            st.write(f"**Enseignant :** {nom_enseignant}")
                            st.write(f"**Salle :** {nom_salle}")

    if seances_non_planifiees:
        with st.expander(f"Séances non planifiées ({len(seances_non_planifiees)})"):
            for numero, seance in enumerate(seances_non_planifiees, start=1):
                enseignant, salle = details(seance)
                st.markdown(f"**{valeur_texte(getattr(seance, 'matiere', None))}**")
                st.caption(
                    f"{valeur_texte(getattr(seance, 'jour', None), 'Jour non défini')} · "
                    f"{valeur_texte(getattr(enseignant, 'nom', None), 'Enseignant non attribué')} · "
                    f"{valeur_texte(getattr(salle, 'nom', None), 'Salle non attribuée')}"
                )


# HAMBURGER BUTTON
with st.container(key="student_hamburger_fixed"):
    if st.button("☰", key="ouvrir_menu_student", help="Ouvrir / fermer le menu"):
        st.session_state["menu_student_ouvert"] = not st.session_state["menu_student_ouvert"]
        st.rerun()

menu_ouvert = st.session_state["menu_student_ouvert"]
st.markdown(f"""
<style>
section[data-testid="stSidebar"] {{
    transform: translateX({"0" if menu_ouvert else "-105%"}) !important;
    box-shadow: {"8px 0 35px rgba(0,0,0,.18)" if menu_ouvert else "none"} !important;
}}
</style>
""", unsafe_allow_html=True)


# SIDEBAR
with st.sidebar:
    st.html("""
    <div style="padding: 8px 4px 15px; text-align: left;">
        <div style="font-size: 11px; color: var(--student-accent); font-weight: 900; letter-spacing: 3px;">
            PUI / SYSTEM
        </div>
        <div style="font-size: 25px; color: var(--student-text); font-family: Arial Black, sans-serif; font-weight: 900; margin-top: 5px;">
            STUDENT <span style="color:var(--student-accent);">PORTAL.</span>
        </div>
        <div style="font-size: 10px; color: var(--student-muted); letter-spacing: 1.5px; margin-top: 6px;">
            STUDENT INTERFACE
        </div>
    </div>
    """)

    st.divider()
    st.caption(f"SESSION ACTIVE : {valeur_texte(getattr(etudiant, 'nom', None), 'Étudiant')}")

    page = st.radio(
        "NAVIGATION",
        list(PAGES.keys()),
        key="student_page"
    )

    st.divider()
    st.html("""
    <div style="font-size: 10px; color: var(--student-muted); letter-spacing: 1.5px; padding: 8px 0;">
        PUI MANAGEMENT SYSTEM<br>
        <span style="color:var(--student-accent);">●</span> STUDENT ACCESS
    </div>
    """)

    with st.container(key="student_logout_button"):
        if st.button("⟵  Se déconnecter", use_container_width=True):
            deconnexion()


# HEADER + DARK MODE CONTROL
col_espace, col_theme = st.columns([10, 1])
with col_theme:
    bouton_changer_theme(cle="theme_student")

afficher_entete(page)


# MON EMPLOI DU TEMPS
if page == "Mon emploi du temps":
    toutes_seances = Seance.getall() or []

    # Comparaison normalisée : évite de perdre les séances si SQLite renvoie
    # un identifiant texte alors que le profil étudiant contient un entier.
    id_groupe_etudiant = str(etudiant.id_groupe).strip()
    seances = [
        s for s in toutes_seances
        if str(getattr(s, "id_groupe", "")).strip() == id_groupe_etudiant
    ]

    seances.sort(
        key=lambda s: (
            cle_jour(getattr(s, "jour", None)),
            convertir_index_creneau(getattr(s, "creneau", None))
            if convertir_index_creneau(getattr(s, "creneau", None)) is not None
            else 99
        )
    )

    planifiees = [
        s for s in seances
        if getattr(s, "jour", None) is not None
        and str(getattr(s, "jour", "")).strip() != ""
        and convertir_index_creneau(getattr(s, "creneau", None)) is not None
    ]

    st.html("""
    <div style="color:var(--student-accent); font-size:10px; font-weight:900; letter-spacing:3px; margin-bottom:8px;">
        ◈ MY ACADEMIC SCHEDULE
    </div>
    """)

    st.markdown("## Votre semaine universitaire.")
    st.caption("Retrouvez les séances programmées pour votre groupe.")

    col1, col2 = st.columns(2)
    col1.metric("Total des séances", len(seances))
    col2.metric("Séances planifiées", len(planifiees))

    st.divider()
    st.subheader("◈ Emploi du temps de mon groupe")
    if seances:
        lignes_export = preparer_lignes_emploi(seances)
        col_excel, col_pdf = st.columns(2)
        with col_excel:
            st.download_button(
                label="Télécharger en Excel (.xlsx)",
                data=generer_excel_bytes(lignes_export, nom_feuille=groupe.nom),
                file_name=f"emploi_{groupe.nom}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="student_export_excel",
                use_container_width=True,
            )
        with col_pdf:
            st.download_button(
                label="Télécharger en PDF (.pdf)",
                data=generer_pdf_bytes(lignes_export, titre=f"Emploi du temps - {groupe.nom}"),
                file_name=f"emploi_{groupe.nom}.pdf",
                mime="application/pdf",
                key="student_export_pdf",
                use_container_width=True,
            )
    afficher_emploi(seances)


# MON PROFIL
elif page == "Mon profil":
    filiere = Filiere.getbyid(groupe.id_filiere) if getattr(groupe, "id_filiere", None) is not None else None

    st.html("""
    <div style="color:var(--student-accent); font-size:10px; font-weight:900; letter-spacing:3px; margin-bottom:8px;">
        ◈ PERSONAL STUDENT RECORD
    </div>
    """)

    st.markdown("## Votre espace personnel.")
    st.caption("Vos informations personnelles et votre situation académique.")
    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("◈ Informations personnelles")
        with st.container(border=True):
            st.write(f"**Nom :** {valeur_texte(getattr(etudiant, 'nom', None), 'Non renseigné')}")
            st.write(f"**Email :** {valeur_texte(getattr(etudiant, 'email', None), 'Non renseigné')}")
            st.write(f"**Numéro Apogée :** {valeur_texte(getattr(etudiant, 'num_apogee', None), 'Non renseigné')}")

    with col2:
        st.subheader("◈ Informations académiques")
        with st.container(border=True):
            st.write(f"**Groupe :** {valeur_texte(getattr(groupe, 'nom', None), 'Inconnu')}")
            st.write(f"**Filière :** {valeur_texte(getattr(filiere, 'nom', None), 'Inconnue')}")
            st.write(f"**Effectif du groupe :** {valeur_texte(getattr(groupe, 'effectif', None), 'Non renseigné')}")


# RECHERCHER UNE SALLE LIBRE
elif page == "Rechercher une salle libre":
    st.html("""
    <div style="color:var(--student-accent); font-size:10px; font-weight:900; letter-spacing:3px; margin-bottom:8px;">
        ◈ CAMPUS RESOURCE FINDER
    </div>
    """)

    st.markdown("## Trouvez votre espace de travail.")
    st.caption(
        "Recherchez les salles disponibles selon une date, un créneau "
        "et vos besoins."
    )
    st.divider()

    with st.form("form_recherche_salle"):
        date_recherche = st.date_input(
            "Date",
            value=date.today(),
            min_value=date.today()
        )

        creneau_choisi = st.selectbox(
            "Créneau",
            options=list(range(len(CRENEAUX))),
            format_func=lambda i: f"{CRENEAUX[i][0]} - {CRENEAUX[i][1]}"
        )

        capacite = st.number_input(
            "Capacité minimale",
            min_value=0,
            value=0,
            step=1
        )

        equipements = st.text_input(
            "Équipements souhaités",
            placeholder="Exemple : projecteur, ordinateur"
        )

        rechercher = st.form_submit_button(
            "Rechercher les salles",
            use_container_width=True
        )

    if rechercher:
        if date_recherche.weekday() >= 5:
            st.warning("Choisissez un jour entre lundi et vendredi.")
        else:
            salles_libres = rechercher_salle_libres(
                date_recherche.isoformat(),
                int(creneau_choisi),
                int(capacite),
                equipements.strip()
            ) or []

            if salles_libres:
                lignes = []
                for salle in salles_libres:
                    lignes.append({
                        "Salle": valeur_texte(getattr(salle, "nom", None), "Sans nom"),
                        "Type": valeur_texte(getattr(salle, "type_salle", None), "Non précisé"),
                        "Capacité": valeur_texte(getattr(salle, "capacite", None), "—"),
                        "Équipements": valeur_texte(getattr(salle, "equipements", None), "Aucun")
                    })

                st.divider()
                st.subheader("◈ Salles disponibles")
                st.success(
                    f"{len(salles_libres)} salle(s) correspondent à votre recherche."
                )

                df = pd.DataFrame(
                    lignes,
                    columns=["Salle", "Type", "Capacité", "Équipements"]
                )
                st.dataframe(
                    style_dataframe(df),
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("Aucune salle libre ne correspond à votre recherche.")
