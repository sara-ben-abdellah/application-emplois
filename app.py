import streamlit as st

from database.db import chemin_db, init_db
from ui.theme import NOM_APP

st.set_page_config(
    page_title=NOM_APP,
    layout="wide",
)

# Correspondance entre le rôle stocké en base et la page Streamlit dédiée
PAGES_PAR_ROLE = {
    "admin": "pages/admin.py",
    "enseignant": "pages/teacher.py",
    "etudiant": "pages/student.py",
}


def verifier_base_de_donnees():
    if not chemin_db.exists():
        init_db()


def rediriger_utilisateur():
    est_connecte = st.session_state.get("connecte", False)
    utilisateur_connecte = st.session_state.get("utilisateur")

    if est_connecte and utilisateur_connecte is not None:
        page_cible = PAGES_PAR_ROLE.get(utilisateur_connecte.role)
        if page_cible is not None:
            st.switch_page(page_cible)

        # Si le rôle est inconnu, on nettoie la session par sécurité
        st.session_state.clear()

    st.switch_page("pages/login.py")


verifier_base_de_donnees()
rediriger_utilisateur()
