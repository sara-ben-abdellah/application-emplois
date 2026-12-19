from datetime import date
from html import escape

import pandas as pd
import streamlit as st

from database.db import JOURS, CRENEAUX
from models.enseignant import Enseignant
from models.seance import Seance
from models.groupe import Groupe
from models.salle import Salle
from models.reservation import Reservation
from services.generateur_emploi import signaler_indisponibilite
from services.reservations import enregistrer_demande, rechercher_salle_libres
from services.export import (
    generer_excel_bytes,
    generer_pdf_bytes,
    preparer_lignes_emploi,
)
from ui.theme import (
    NOM_APP,
    appliquer_theme,
    bouton_changer_theme,
    obtenir_mode_theme,
)


# ============================================================
# 1. CONFIGURATION ET AUTHENTIFICATION
# ============================================================
st.set_page_config(
    page_title=f"{NOM_APP} | Espace Enseignant",
    layout="wide",
    initial_sidebar_state="expanded",
)

if not st.session_state.get("connecte", False):
    st.switch_page("pages/login.py")

utilisateur = st.session_state.get("utilisateur")
if utilisateur is None or utilisateur.role != "enseignant":
    st.error("Accès réservé aux enseignants.")
    st.stop()

enseignant = Enseignant.getbyid(utilisateur.id)
if enseignant is None:
    st.error("Profil enseignant introuvable.")
    st.stop()

if "teacher_page" not in st.session_state:
    st.session_state["teacher_page"] = "Mon emploi du temps"
if "menu_teacher_ouvert" not in st.session_state:
    st.session_state["menu_teacher_ouvert"] = False


# ============================================================
# 2. THÈME PARTAGÉ
# ============================================================
appliquer_theme()
mode_actuel = obtenir_mode_theme()


# ============================================================
# 3. NAVIGATION
# ============================================================
PAGES = {
    "Mon emploi du temps": (
        "TEACHER SCHEDULE",
        "Mon emploi du temps",
        "Consultez vos séances et vos horaires planifiés.",
    ),
    "Signaler une indisponibilité": (
        "AVAILABILITY MANAGEMENT",
        "Signaler une indisponibilité",
        "Indiquez vos dates et créneaux d'indisponibilité.",
    ),
    "Réserver une salle": (
        "ROOM RESERVATION",
        "Demander une réservation",
        "Envoyez une demande de réservation de salle.",
    ),
    "Rechercher une salle libre": (
        "CAMPUS RESOURCES",
        "Rechercher une salle libre",
        "Trouvez une salle disponible selon vos besoins.",
    ),
    "Mes réservations": (
        "MY RESERVATIONS",
        "Mes réservations",
        "Consultez le suivi de vos demandes de réservation.",
    ),
}


# ============================================================
# 4. CSS — IMPORTANT : TOUT LE CSS EST DANS UN BLOC <style>
#    Aucun texte CSS ne doit être affiché directement dans Streamlit.
# ============================================================
st.markdown(
    f"""
    <style>
    :root {{
        --teacher-bg: {"#FAFAFA" if mode_actuel == "light" else "#0F1117"};
        --teacher-surface: {"#FFFFFF" if mode_actuel == "light" else "#181B23"};
        --teacher-surface-hover: {"#F3F4F6" if mode_actuel == "light" else "#222633"};
        --teacher-input-bg: {"#EEF1F6" if mode_actuel == "light" else "#1D212B"};
        --teacher-text: {"#111827" if mode_actuel == "light" else "#F3F4F6"};
        --teacher-muted: {"#6B7280" if mode_actuel == "light" else "#9CA3AF"};
        --teacher-border: {"#E5E7EB" if mode_actuel == "light" else "#2A2F3D"};
        --teacher-accent: {"#7C3AED" if mode_actuel == "light" else "#8B5CF6"};
        --teacher-peach: #F4A77A;
        --teacher-accent-soft: {"rgba(124,58,237,.12)" if mode_actuel == "light" else "rgba(139,92,246,.18)"};
    }}
    .stApp {{
        background:
            radial-gradient(ellipse at 88% 0%, rgba(139,92,246,.10), transparent 34%),
            radial-gradient(ellipse at 0% 100%, rgba(244,167,122,.09), transparent 34%),
            var(--teacher-bg) !important;
        background-attachment: fixed !important;
        color: var(--teacher-text) !important;
    }}

    [data-testid="stAppViewContainer"] {{
        background: transparent !important;
    }}

    .block-container {{
        max-width: 1600px;
        padding-top: 2rem;
        padding-bottom: 3rem;
        padding-left: 3rem;
        padding-right: 3rem;
    }}

    h1, h2, h3 {{
        color: var(--text) !important;
        font-family: var(--font-sans);
        font-weight: 650 !important;
        letter-spacing: -0.025em;
    }}
    p {{ color: var(--text-muted); }}

    /* En-tête PUI : même composition que l'espace Étudiant */
    .app-header {{
        position: relative;
        overflow: hidden;
        background:
            radial-gradient(circle at 100% 0%, rgba(139,92,246,.16), transparent 38%),
            radial-gradient(circle at 0% 100%, rgba(244,167,122,.10), transparent 35%),
            linear-gradient(125deg, var(--teacher-surface), var(--teacher-bg) 78%);
        border: 1px solid var(--teacher-border);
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
        color: var(--teacher-accent-soft);
        opacity: .42;
        font-size: 125px;
        font-weight: 900;
        letter-spacing: -8px;
        pointer-events: none;
    }}
    .app-header-top {{ display:flex; justify-content:space-between; align-items:center; gap:20px; }}
    .app-brand {{ display:flex; align-items:center; gap:15px; }}
    .app-brand-icon {{
        width:54px; height:54px; min-width:54px; display:flex; align-items:center;
        justify-content:center; border-radius:15px;
        background:linear-gradient(135deg,var(--teacher-accent),var(--teacher-peach));
        box-shadow:0 8px 25px rgba(139,92,246,.20); color:#FFFFFF;
        font-size:27px; font-weight:800;
    }}
    .app-brand-name {{ color:var(--teacher-text); font-size:13px; font-weight:850; letter-spacing:1.7px; }}
    .app-brand-subtitle {{ color:var(--teacher-muted); font-size:9px; font-weight:750; letter-spacing:2.4px; margin-top:5px; }}
    .app-user {{
        display:flex; align-items:center; gap:12px; background:var(--teacher-accent-soft);
        border:1px solid var(--teacher-border); border-radius:13px; padding:10px 15px;
        position:relative; z-index:1;
    }}
    .app-user-avatar {{
        width:40px; height:40px; border-radius:12px; display:flex; align-items:center;
        justify-content:center; background:linear-gradient(135deg,var(--teacher-accent),var(--teacher-peach));
        color:#FFFFFF; font-size:17px; font-weight:850;
    }}
    .app-user-name {{ color:var(--teacher-text); font-size:13px; font-weight:800; }}
    .app-user-role {{ color:var(--teacher-accent); font-size:10px; font-weight:800; letter-spacing:1.4px; margin-top:4px; text-transform:uppercase; }}
    .app-header-divider {{ height:1px; background:linear-gradient(90deg,var(--teacher-accent),var(--teacher-peach),transparent); opacity:.65; margin:23px 0 18px; }}
    .app-breadcrumb {{ color:var(--teacher-accent); font-size:10px; font-weight:850; letter-spacing:2.2px; margin-bottom:10px; }}
    .app-page-title {{ color:var(--teacher-text); font-size:30px; font-weight:850; letter-spacing:-.8px; text-transform:uppercase; }}
    .app-page-description {{ color:var(--teacher-muted); font-size:13px; margin-top:8px; }}
    h1,h2,h3,h4,h5,h6 {{ color:var(--teacher-text) !important; }}
    p, label, li, .stMarkdown {{ color:var(--teacher-text); }}
    [data-testid="stCaptionContainer"] {{ color:var(--teacher-muted) !important; }}

    /* Sidebar fixe avec tiroir personnalisé */
    header[data-testid="stHeader"] {{
        visibility: visible !important;
        display: flex !important;
        background: transparent !important;
        z-index: 1001 !important;
    }}
    #MainMenu, footer, [data-testid="stSidebarNav"] {{ display: none !important; }}
    [data-testid="collapsedControl"] {{ display: none !important; }}

    section[data-testid="stSidebar"] {{
        display: block !important;
        visibility: visible !important;
        width: 300px !important;
        min-width: 300px !important;
        max-width: 300px !important;
        flex: 0 0 300px !important;
        position: fixed !important;
        top: 0 !important;
        left: 0 !important;
        height: 100vh !important;
        z-index: 1001 !important;
        background: var(--teacher-surface) !important;
        border-right: 1px solid var(--teacher-border) !important;
        transition: transform 260ms ease-in-out !important;
        will-change: transform;
    }}
    section[data-testid="stSidebar"] > div {{
        width: 300px !important;
        padding: 1.5rem 1rem !important;
        background: var(--teacher-surface) !important;
    }}
    section[data-testid="stSidebar"] * {{ color: var(--teacher-text); }}
    section[data-testid="stSidebar"] hr {{ border-color: var(--teacher-border) !important; }}
    .sidebar-heading {{
        color: var(--text);
        font-size: 19px;
        font-weight: 700;
        letter-spacing: -0.5px;
        margin-bottom: 3px;
    }}
    .sidebar-label {{
        color: var(--text-muted);
        font-size: 10px;
        font-weight: 750;
        letter-spacing: 1.4px;
        margin-top: 22px;
        margin-bottom: 10px;
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] {{ gap: 7px; }}
    section[data-testid="stSidebar"] div[role="radiogroup"] label {{
        border: 1px solid transparent;
        border-radius: 9px;
        padding: 10px 12px;
        transition: background .18s ease, border-color .18s ease;
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {{
        background: var(--teacher-accent-soft);
        border-color: var(--teacher-accent);
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {{
        background: var(--teacher-accent-soft);
        border-color: var(--teacher-accent);
    }}

    /* Bouton de déconnexion */
    .st-key-teacher_logout_button div[data-testid="stButton"] > button {{
        width: 100% !important;
        background: linear-gradient(105deg, var(--teacher-accent), var(--teacher-peach)) !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        border: 1px solid transparent !important;
        border-radius: 10px !important;
        font-weight: 750 !important;
        box-shadow: 0 5px 15px rgba(80, 60, 110, .12) !important;
    }}
    .st-key-teacher_logout_button div[data-testid="stButton"] > button * {{
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
    }}

    /* Hamburger fixe */
    .st-key-teacher_hamburger_fixed {{
        position: fixed !important;
        top: 12px !important;
        left: 12px !important;
        z-index: 10050 !important;
        width: 48px !important;
        height: 48px !important;
        margin: 0 !important;
    }}
    .st-key-teacher_hamburger_fixed button {{
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        width: 48px !important;
        height: 48px !important;
        min-height: 48px !important;
        padding: 0 !important;
        background: var(--teacher-surface) !important;
        color: var(--accent) !important;
        -webkit-text-fill-color: var(--teacher-accent) !important;
        border: 1px solid var(--teacher-accent) !important;
        border-radius: 12px !important;
        font-size: 22px !important;
        box-shadow: 0 3px 12px rgba(0,0,0,.08) !important;
    }}
    .st-key-teacher_hamburger_fixed button:hover {{
        background: var(--teacher-accent-soft) !important;
        border-color: var(--teacher-peach) !important;
    }}

    /* Boutons, formulaires et champs */
    div[data-testid="stButton"] > button,
    div[data-testid="stFormSubmitButton"] > button {{
        background: var(--accent) !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        border: 1px solid var(--accent) !important;
        border-radius: 9px !important;
        min-height: 42px;
        font-weight: 650 !important;
        transition: background .18s ease, border-color .18s ease;
    }}
    div[data-testid="stButton"] > button *,
    div[data-testid="stFormSubmitButton"] > button * {{
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
    }}
    div[data-testid="stButton"] > button:hover,
    div[data-testid="stFormSubmitButton"] > button:hover {{
        background: var(--accent-hover) !important;
        border-color: var(--accent-hover) !important;
    }}
    div[data-testid="stForm"] {{
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 13px;
        padding: 23px;
        box-shadow: 0 4px 16px rgba(40, 30, 60, .035);
    }}
    div[data-testid="stTextInput"] input,
    div[data-testid="stNumberInput"] input,
    div[data-testid="stTextArea"] textarea,
    div[data-testid="stDateInput"] input {{
        background: var(--input-bg) !important;
        color: var(--text) !important;
        -webkit-text-fill-color: var(--text) !important;
        border: 1px solid var(--border) !important;
        border-radius: 9px !important;
        color-scheme: {mode_actuel} !important;
    }}
    div[data-testid="stTextInput"] input:focus,
    div[data-testid="stNumberInput"] input:focus,
    div[data-testid="stTextArea"] textarea:focus,
    div[data-testid="stDateInput"] input:focus {{
        border-color: var(--accent) !important;
        box-shadow: 0 0 0 2px var(--accent-soft) !important;
    }}
    div[data-testid="stTextInput"] input::placeholder,
    div[data-testid="stTextArea"] textarea::placeholder {{
        color: var(--text-muted) !important;
        -webkit-text-fill-color: var(--text-muted) !important;
    }}
    div[data-testid="stSelectbox"] [data-baseweb="select"] > div {{
        background: var(--input-bg) !important;
        border: 1px solid var(--border) !important;
        border-radius: 9px !important;
        color: var(--text) !important;
    }}
    div[data-testid="stSelectbox"] span,
    div[data-testid="stSelectbox"] label,
    div[data-testid="stTextInput"] label,
    div[data-testid="stTextArea"] label,
    div[data-testid="stDateInput"] label,
    div[data-testid="stNumberInput"] label {{ color: var(--text) !important; }}

    [data-baseweb="popover"], [data-baseweb="menu"], [data-baseweb="menu"] ul {{
        background: var(--teacher-surface) !important;
        color: var(--text) !important;
    }}
    [data-baseweb="menu"] li {{ color: var(--text) !important; }}
    [data-baseweb="menu"] li:hover {{ background: var(--accent-soft) !important; }}

    div[data-testid="stMetric"] {{
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 17px 19px;
        box-shadow: 0 3px 13px rgba(40,30,60,.035);
    }}
    div[data-testid="stMetricLabel"] {{ color: var(--text-muted) !important; font-size: 12px; }}
    div[data-testid="stMetricValue"] {{ color: var(--text) !important; font-weight: 700; }}
    div[data-testid="stDataFrame"] {{
        background: var(--teacher-surface) !important;
        border: 1px solid var(--teacher-accent) !important;
        border-radius: 12px !important;
        overflow: hidden !important;
    }}
    div[data-testid="stAlert"] {{ border-radius: 9px; }}
    hr {{ border-color: var(--border) !important; }}

    @media (max-width: 900px) {{
        .block-container {{ padding-left: 1.1rem; padding-right: 1.1rem; }}
        .app-header-top {{ align-items:flex-start; flex-direction:column; }}
        .app-page-title {{ font-size:23px; }}
        .app-brand-name {{ font-size:11px; }}
        .app-header::after {{ font-size:65px; }}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 5. FONCTIONS GÉNÉRALES
# ============================================================
def deconnexion():
    st.session_state.clear()
    st.switch_page("pages/login.py")


def afficher_entete(page):
    breadcrumb, titre, description = PAGES[page]
    nom_enseignant = str(getattr(enseignant, "nom", None) or "Enseignant")
    initiale = nom_enseignant.strip()[0].upper() if nom_enseignant.strip() else "E"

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
                    <div class="app-user-name">{escape(nom_enseignant)}</div>
                    <div class="app-user-role">ENSEIGNANT</div>
                </div>
            </div>
        </div>
        <div class="app-header-divider"></div>
        <div class="app-breadcrumb">
            PUI SYSTEM &nbsp; / &nbsp; ESPACE ENSEIGNANT &nbsp; / &nbsp; {escape(breadcrumb)}
        </div>
        <div class="app-page-title">{escape(titre)}</div>
        <div class="app-page-description">{escape(description)}</div>
    </div>
    """)


def afficher_tableau(df):
    st.dataframe(df, use_container_width=True, hide_index=True)


def obtenir_horaire(creneau):
    if creneau is not None:
        try:
            index = int(creneau)
            if 0 <= index < len(CRENEAUX):
                debut, fin = CRENEAUX[index]
                return f"{debut} - {fin}"
        except (TypeError, ValueError):
            pass
    return "Non planifié"


def afficher_seances(seances):
    """Calendrier hebdomadaire enseignant en lecture seule."""
    def cle_jour_locale(jour):
        return str(jour or "").strip().casefold()

    groupes_cache = {}
    salles_cache = {}

    def details_seance(seance):
        id_groupe = getattr(seance, "id_groupe", None)
        id_salle = getattr(seance, "id_salle", None)
        groupe = None
        salle = None
        if id_groupe is not None:
            cle = str(id_groupe)
            if cle not in groupes_cache:
                groupes_cache[cle] = Groupe.getbyid(id_groupe)
            groupe = groupes_cache[cle]
        if id_salle is not None:
            cle = str(id_salle)
            if cle not in salles_cache:
                salles_cache[cle] = Salle.getbyid(id_salle)
            salle = salles_cache[cle]
        return groupe, salle

    if not seances:
        st.info("Aucune séance à afficher.")
        return

    jours_affiches = JOURS[:5]
    jours_valides = {cle_jour_locale(j): j for j in jours_affiches}
    seances_par_case = {}
    seances_non_planifiees = []

    for seance in seances:
        jour = jours_valides.get(cle_jour_locale(getattr(seance, "jour", None)))
        try:
            index = int(getattr(seance, "creneau", None))
            if not 0 <= index < len(CRENEAUX):
                index = None
        except (TypeError, ValueError):
            index = None

        if jour is not None and index is not None:
            seances_par_case.setdefault((index, jour), []).append(seance)
        else:
            seances_non_planifiees.append(seance)

    entetes = st.columns([0.82] + [1] * len(jours_affiches))
    with entetes[0]:
        st.markdown(
            "<div style='height:44px;display:flex;align-items:center;"
            "color:var(--text-muted);font-size:10px;font-weight:750;'>HEURE</div>",
            unsafe_allow_html=True,
        )
    for index_jour, jour in enumerate(jours_affiches, start=1):
        with entetes[index_jour]:
            st.markdown(
                "<div style='height:44px;display:flex;align-items:center;"
                "justify-content:center;background:var(--surface-hover);"
                "border:1px solid var(--border);border-radius:8px;"
                "color:var(--text);font-size:11px;font-weight:750;'>"
                f"{escape(str(jour).upper())}</div>",
                unsafe_allow_html=True,
            )

    for index_creneau, (debut, fin) in enumerate(CRENEAUX):
        cellules = st.columns([0.82] + [1] * len(jours_affiches))
        with cellules[0]:
            st.markdown(
                "<div style='min-height:100px;display:flex;flex-direction:column;"
                "gap:3px;padding:9px 4px;color:var(--text);font-size:10px;font-weight:700;'>"
                f"<span>{escape(str(debut))}</span>"
                f"<span style='color:var(--text-muted);font-weight:500;'>{escape(str(fin))}</span></div>",
                unsafe_allow_html=True,
            )

        for index_jour, jour in enumerate(jours_affiches, start=1):
            with cellules[index_jour]:
                seances_case = seances_par_case.get((index_creneau, jour), [])
                if not seances_case:
                    st.markdown(
                        "<div style='min-height:78px;margin:4px 0;padding:8px;"
                        "background:var(--surface);border:1px dashed var(--border);"
                        "border-radius:8px;opacity:.55;'></div>",
                        unsafe_allow_html=True,
                    )
                    continue

                for seance in seances_case:
                    groupe, salle = details_seance(seance)
                    matiere = escape(str(getattr(seance, "matiere", None) or "Matière non précisée"))
                    type_seance = escape(str(getattr(seance, "type_seance", None) or "Non précisé"))
                    nom_groupe = escape(str(getattr(groupe, "nom", None) or "Non attribué"))
                    nom_salle = escape(str(getattr(salle, "nom", None) or "Non attribuée"))
                    with st.container(border=True):
                        st.markdown(
                            f"<div style='border-left:3px solid var(--accent);padding-left:8px;'>"
                            f"<div style='color:var(--text);font-size:11px;font-weight:750;line-height:1.35;'>{matiere}</div>"
                            f"<div style='color:var(--accent);font-size:9px;font-weight:750;margin-top:4px;'>{type_seance.upper()}</div>"
                            f"<div style='color:var(--text-muted);font-size:9px;margin-top:5px;'>"
                            f"Groupe : {nom_groupe}<br>Salle : {nom_salle}</div></div>",
                            unsafe_allow_html=True,
                        )
                        with st.expander("Détails", expanded=False):
                            st.write(f"**Matière :** {getattr(seance, 'matiere', None) or 'Non précisée'}")
                            st.write(f"**Type :** {getattr(seance, 'type_seance', None) or 'Non précisé'}")
                            st.write(f"**Jour :** {jour}")
                            st.write(f"**Horaire :** {debut} - {fin}")
                            st.write(f"**Groupe :** {getattr(groupe, 'nom', None) or 'Non attribué'}")
                            st.write(f"**Salle :** {getattr(salle, 'nom', None) or 'Non attribuée'}")

    if seances_non_planifiees:
        with st.expander(f"Séances non planifiées ({len(seances_non_planifiees)})"):
            for seance in seances_non_planifiees:
                groupe, salle = details_seance(seance)
                st.markdown(f"**{getattr(seance, 'matiere', None) or 'Matière non précisée'}**")
                st.caption(
                    f"{getattr(seance, 'jour', None) or 'Jour non défini'} · "
                    f"Groupe : {getattr(groupe, 'nom', None) or 'Non attribué'} · "
                    f"Salle : {getattr(salle, 'nom', None) or 'Non attribuée'}"
                )


def afficher_salles(salles):
    if not salles:
        st.info("Aucune salle libre ne correspond à votre recherche.")
        return

    lignes = [
        {
            "Salle": salle.nom,
            "Type": salle.type_salle,
            "Capacité": salle.capacite,
            "Équipements": salle.equipements,
        }
        for salle in salles
    ]
    afficher_tableau(pd.DataFrame(lignes))


# ============================================================
# 6. HAMBURGER — OUVRIR / FERMER LE MENU
# ============================================================
with st.container(key="teacher_hamburger_fixed"):
    if st.button("☰", key="ouvrir_menu_teacher", help="Ouvrir / fermer le menu"):
        st.session_state["menu_teacher_ouvert"] = not st.session_state["menu_teacher_ouvert"]
        st.rerun()

menu_ouvert = st.session_state["menu_teacher_ouvert"]
st.markdown(
    f"""
    <style>
    section[data-testid="stSidebar"] {{
        transform: translateX({"0" if menu_ouvert else "-105%"}) !important;
        box-shadow: {"8px 0 30px rgba(0,0,0,.13)" if menu_ouvert else "none"} !important;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 7. SIDEBAR — NAVIGATION ENSEIGNANT
# ============================================================
with st.sidebar:
    st.html("""
    <div style="padding:8px 4px 15px;text-align:left;">
        <div style="font-size:11px;color:var(--teacher-accent);font-weight:900;letter-spacing:3px;">PUI / SYSTEM</div>
        <div style="font-size:25px;color:var(--teacher-text);font-family:Arial Black,sans-serif;font-weight:900;margin-top:5px;">
            TEACHER <span style="color:var(--teacher-accent);">PORTAL.</span>
        </div>
        <div style="font-size:10px;color:var(--teacher-muted);letter-spacing:1.5px;margin-top:6px;">TEACHER INTERFACE</div>
    </div>
    """)
    st.divider()
    st.caption(f"SESSION ACTIVE : {enseignant.nom}")

    page = st.radio(
        "Navigation",
        options=list(PAGES.keys()),
        key="teacher_page",
        label_visibility="collapsed",
    )

    st.divider()
    st.caption("PUI · Portail universitaire")
    with st.container(key="teacher_logout_button"):
        if st.button("⟵  Se déconnecter", use_container_width=True):
            deconnexion()


# ============================================================
# 8. EN-TÊTE COMMUN + CONTRÔLE DU THÈME
# ============================================================
col_espace, col_theme = st.columns([10, 1])
with col_theme:
    bouton_changer_theme(cle="theme_teacher")

afficher_entete(page)


# ============================================================
# 9. MON EMPLOI DU TEMPS
# ============================================================
if page == "Mon emploi du temps":
    seances = [
        s for s in Seance.getall()
        if str(s.id_enseignant) == str(enseignant.id)
    ]

    def cle_tri_seance(seance):
        try:
            index_creneau = int(seance.creneau) if seance.creneau is not None else 99
        except (TypeError, ValueError):
            index_creneau = 99
        return (
            JOURS.index(seance.jour) if seance.jour in JOURS else 99,
            index_creneau,
        )

    seances.sort(key=cle_tri_seance)
    planifiees = [s for s in seances if s.jour is not None and s.creneau is not None]

    st.html("""
    <div style="color:var(--teacher-accent);font-size:10px;font-weight:900;letter-spacing:3px;margin-bottom:8px;">
        ◈ MY ACADEMIC SCHEDULE
    </div>
    """)
    st.markdown("## Votre semaine universitaire.")
    st.caption("Retrouvez les séances qui vous sont attribuées.")

    col1, col2 = st.columns(2)
    col1.metric("Total des séances", len(seances))
    col2.metric("Séances planifiées", len(planifiees))

    st.divider()
    st.subheader("◈ Mon calendrier hebdomadaire")
    st.caption(
        "Consultez vos séances et ouvrez leurs détails. "
        "La gestion des séances est réservée à l'administration."
    )
    if seances:
        lignes_export = preparer_lignes_emploi(seances)
        col_excel, col_pdf = st.columns(2)
        with col_excel:
            st.download_button(
                label="Télécharger en Excel (.xlsx)",
                data=generer_excel_bytes(lignes_export, nom_feuille="Emploi du temps"),
                file_name="mon_emploi_du_temps.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="teacher_export_excel",
                use_container_width=True,
            )
        with col_pdf:
            st.download_button(
                label="Télécharger en PDF (.pdf)",
                data=generer_pdf_bytes(lignes_export, titre=f"Emploi du temps - {enseignant.nom}"),
                file_name="mon_emploi_du_temps.pdf",
                mime="application/pdf",
                key="teacher_export_pdf",
                use_container_width=True,
            )
    afficher_seances(seances)


# ============================================================
# 10. SIGNALER UNE INDISPONIBILITÉ
# ============================================================
elif page == "Signaler une indisponibilité":
    st.subheader("Déclarer une indisponibilité")
    st.write("Indiquez la date et le créneau pendant lesquels vous ne serez pas disponible.")

    with st.form("form_indisponibilite"):
        date_indispo = st.date_input(
            "Date",
            value=date.today(),
            min_value=date.today(),
        )
        choix_creneau = st.selectbox(
            "Créneau",
            ["Toute la journée"] + [f"{debut} - {fin}" for debut, fin in CRENEAUX],
        )
        motif = st.text_area(
            "Motif",
            placeholder="Précisez le motif de votre indisponibilité...",
        )
        envoyer = st.form_submit_button("Signaler l'indisponibilité", use_container_width=True)

    if envoyer:
        if date_indispo.weekday() >= 5:
            st.error("Veuillez choisir un jour de la semaine (lundi à vendredi).")
        else:
            if choix_creneau == "Toute la journée":
                creneau_indispo = None
            else:
                creneau_indispo = [f"{debut} - {fin}" for debut, fin in CRENEAUX].index(choix_creneau)

            try:
                indispo, seances_deplacees, seances_non_placees = signaler_indisponibilite(
                    enseignant.id,
                    date_indispo.isoformat(),
                    creneau_indispo,
                    motif.strip(),
                )
                if indispo is None:
                    st.error("Date invalide : choisissez un jour ouvrable à partir d'aujourd'hui.")
                else:
                    st.success("Votre indisponibilité a été enregistrée.")
                    if seances_deplacees:
                        st.info(f"{len(seances_deplacees)} séance(s) ont été déplacées.")
                    if seances_non_placees:
                        st.warning(
                            f"{len(seances_non_placees)} séance(s) n'ont pas pu être replanifiées "
                            "et ont été remises en attente de planification."
                        )
                    if not seances_deplacees and not seances_non_placees:
                        st.info("Aucune séance n'a été impactée par cette indisponibilité.")
            except Exception as e:
                st.error(f"Erreur : {e}")


# ============================================================
# 11. RÉSERVER UNE SALLE
# ============================================================
elif page == "Réserver une salle":
    st.subheader("Demander une réservation")
    salles = Salle.getall()

    if not salles:
        st.warning("Aucune salle disponible.")
    else:
        with st.form("form_reservation"):
            salle_selectionnee = st.selectbox(
                "Salle souhaitée",
                salles,
                format_func=lambda s: f"{s.nom} — {s.type_salle} — Capacité : {s.capacite}",
            )
            date_reservation = st.date_input(
                "Date souhaitée",
                value=date.today(),
                min_value=date.today(),
            )
            creneau_reservation = st.selectbox(
                "Créneau",
                range(len(CRENEAUX)),
                format_func=lambda i: f"{CRENEAUX[i][0]} - {CRENEAUX[i][1]}",
            )
            motif_reservation = st.text_area(
                "Motif de réservation",
                placeholder="Expliquez la raison de votre demande...",
            )
            envoyer_reservation = st.form_submit_button("Envoyer la demande", use_container_width=True)

        if envoyer_reservation:
            if date_reservation.weekday() >= 5:
                st.error("Les réservations sont possibles du lundi au vendredi.")
            else:
                try:
                    reservation, conflits = enregistrer_demande(
                        enseignant.id,
                        salle_selectionnee.id,
                        date_reservation.isoformat(),
                        creneau_reservation,
                        motif_reservation.strip(),
                    )
                    if reservation:
                        st.success("Votre demande a été envoyée. Elle est en attente de validation.")
                    else:
                        st.error("Impossible d'enregistrer la demande.")
                        for conflit in conflits:
                            st.write(f"- {conflit}")
                except Exception as e:
                    st.error(f"Erreur : {e}")


# ============================================================
# 12. RECHERCHER UNE SALLE LIBRE
# ============================================================
elif page == "Rechercher une salle libre":
    st.subheader("Rechercher une salle disponible")

    with st.form("form_recherche_salle"):
        date_recherche = st.date_input(
            "Date",
            value=date.today(),
            min_value=date.today(),
        )
        creneau_recherche = st.selectbox(
            "Créneau",
            range(len(CRENEAUX)),
            format_func=lambda i: f"{CRENEAUX[i][0]} - {CRENEAUX[i][1]}",
        )
        capacite = st.number_input("Capacité minimale", min_value=0, value=0, step=1)
        equipements = st.text_input(
            "Équipements requis",
            placeholder="Exemple : projecteur, ordinateur",
        )
        rechercher = st.form_submit_button("Rechercher les salles", use_container_width=True)

    if rechercher:
        if date_recherche.weekday() >= 5:
            st.warning("Choisissez un jour entre lundi et vendredi.")
        else:
            try:
                salles_libres = rechercher_salle_libres(
                    date_recherche.isoformat(),
                    creneau_recherche,
                    capacite,
                    equipements.strip(),
                )
                afficher_salles(salles_libres)
            except Exception as e:
                st.error(f"Erreur : {e}")


# ============================================================
# 13. MES RÉSERVATIONS
# ============================================================
elif page == "Mes réservations":
    reservations = [
        r for r in Reservation.getall()
        if str(r.id_enseignant) == str(enseignant.id)
    ]

    st.subheader("Historique de mes réservations")
    if not reservations:
        st.info("Vous n'avez effectué aucune demande de réservation.")
    else:
        lignes = []
        for reservation in reservations:
            salle = Salle.getbyid(reservation.id_salle)
            lignes.append({
                "Salle": salle.nom if salle else "Inconnue",
                "Date": reservation.date,
                "Créneau": obtenir_horaire(reservation.creneau),
                "Motif": reservation.motif,
                "Statut": reservation.statut,
            })
        afficher_tableau(pd.DataFrame(lignes))
        col_excel, col_pdf = st.columns(2)
        with col_excel:
            st.download_button(
                label="Télécharger en Excel (.xlsx)",
                data=generer_excel_bytes(lignes, nom_feuille="Mes réservations"),
                file_name="mes_reservations.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="teacher_resas_export_excel",
                use_container_width=True,
            )
        with col_pdf:
            st.download_button(
                label="Télécharger en PDF (.pdf)",
                data=generer_pdf_bytes(lignes, titre=f"Réservations - {enseignant.nom}"),
                file_name="mes_reservations.pdf",
                mime="application/pdf",
                key="teacher_resas_export_pdf",
                use_container_width=True,
            )
