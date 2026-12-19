import csv
import io
import os
import pandas as pd
from fpdf import FPDF
from fpdf.fonts import FontFace
from database.db import CRENEAUX, JOURS
from models.enseignant import Enseignant
from models.groupe import Groupe
from models.salle import Salle
from services.generateur_emploi import obtenir_statistiques

DOSSIER_EXPORTS = os.path.join(os.path.dirname(os.path.dirname(__file__)), "exports")


def nettoyer_texte_pdf(valeur) -> str:
    texte = str(valeur if valeur is not None else "")
    remplacements = {
        "—": "-",
        "–": "-",
        "’": "'",
        "‘": "'",
        "œ": "oe",
        "Œ": "OE",
        "€": "EUR",
    }
    for ancien, nouveau in remplacements.items():
        texte = texte.replace(ancien, nouveau)
    return texte.encode("latin-1", "replace").decode("latin-1")


def preparer_lignes_statistiques() -> list[dict]:
    taux_occupation_salles, charge_par_creneau = obtenir_statistiques()
    lignes = []
    for salle, taux in taux_occupation_salles.items():
        lignes.append({
            "Catégorie": "Taux d'occupation des salles (%)",
            "Élément": salle,
            "Valeur": taux,
        })
    for plage, nombre in charge_par_creneau.items():
        lignes.append({
            "Catégorie": "Charge par créneau (nombre de séances)",
            "Élément": plage,
            "Valeur": nombre,
        })
    return lignes


def preparer_lignes_emploi(seances: list) -> list[dict]:
    enseignants_par_id = {e.id: e.nom for e in Enseignant.getall()}
    groupes_par_id = {g.id: g.nom for g in Groupe.getall()}
    salles_par_id = {s.id: s.nom for s in Salle.getall()}

    seances_triees = sorted(
        seances,
        key=lambda s: (
            JOURS.index(s.jour) if s.jour in JOURS else len(JOURS),
            s.creneau if s.creneau is not None else len(CRENEAUX),
            (s.matiere or "").casefold(),
        ),
    )

    lignes = []
    for seance in seances_triees:
        if seance.creneau is not None and 0 <= seance.creneau < len(CRENEAUX):
            debut, fin = CRENEAUX[seance.creneau]
            creneau_texte = f"{debut} - {fin}"
        else:
            creneau_texte = "Non planifié"

        lignes.append({
            "Jour": seance.jour or "Non planifiée",
            "Créneau": creneau_texte,
            "Matière": seance.matiere or "",
            "Type": (seance.type_seance or "").upper(),
            "Groupe": groupes_par_id.get(seance.id_groupe, "Inconnu"),
            "Enseignant": enseignants_par_id.get(seance.id_enseignant, "Inconnu"),
            "Salle": salles_par_id.get(seance.id_salle, "Non attribuée"),
        })
    return lignes


def generer_excel_bytes(lignes: list[dict], nom_feuille: str = "Export") -> bytes:
    buffer = io.BytesIO()
    dataframe = pd.DataFrame(lignes)
    feuille_propre = nom_feuille
    for caractere in (":", "\\", "/", "?", "*", "[", "]"):
        feuille_propre = feuille_propre.replace(caractere, "-")
    feuille_propre = feuille_propre.strip()[:31] or "Export"
    with pd.ExcelWriter(buffer, engine="openpyxl") as ecrivain:
        dataframe.to_excel(ecrivain, index=False, sheet_name=feuille_propre)
    return buffer.getvalue()


def generer_pdf_bytes(lignes: list[dict], titre: str = "Export") -> bytes:
    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, nettoyer_texte_pdf(titre), new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(4)

    if not lignes:
        pdf.set_font("Helvetica", size=11)
        pdf.cell(0, 10, nettoyer_texte_pdf("Aucune donnée à exporter."), align="C")
        return bytes(pdf.output())

    colonnes = list(lignes[0].keys())
    pdf.set_font("Helvetica", size=9)
    style_entete = FontFace(emphasis="BOLD", color=255, fill_color=(27, 54, 93))
    with pdf.table(
        headings_style=style_entete,
        cell_fill_color=(244, 246, 249),
        cell_fill_mode="ROWS",
    ) as table:
        entete = table.row()
        for colonne in colonnes:
            entete.cell(nettoyer_texte_pdf(colonne))
        for ligne in lignes:
            rangee = table.row()
            for colonne in colonnes:
                rangee.cell(nettoyer_texte_pdf(ligne.get(colonne, "")))

    return bytes(pdf.output())


def exporter_tableau_excel(lignes: list[dict], nom_fichier: str = "export.xlsx", nom_feuille: str = "Export") -> str:
    os.makedirs(DOSSIER_EXPORTS, exist_ok=True)
    chemin = os.path.join(DOSSIER_EXPORTS, nom_fichier)
    with open(chemin, "wb") as fichier:
        fichier.write(generer_excel_bytes(lignes, nom_feuille))
    return chemin


def exporter_tableau_pdf(lignes: list[dict], titre: str = "Export", nom_fichier: str = "export.pdf") -> str:
    os.makedirs(DOSSIER_EXPORTS, exist_ok=True)
    chemin = os.path.join(DOSSIER_EXPORTS, nom_fichier)
    with open(chemin, "wb") as fichier:
        fichier.write(generer_pdf_bytes(lignes, titre))
    return chemin


def exporter_statistiques_csv(nom_fichier="statistiques.csv"):
    taux_occupation_salles, charge_par_creneau = obtenir_statistiques()
    os.makedirs(DOSSIER_EXPORTS, exist_ok=True)
    chemin = os.path.join(DOSSIER_EXPORTS, nom_fichier)

    with open(chemin, "w", newline="", encoding="utf-8-sig") as fichier:
        ecrivain = csv.writer(fichier, delimiter=";")

        ecrivain.writerow(["categorie", "element", "valeur"])

        for salle, taux in taux_occupation_salles.items():
            valeur = str(taux).replace(".", ",")
            ecrivain.writerow(["Taux d'occupation des salles (%)", salle, valeur])

        for plage, nombre in charge_par_creneau.items():
            ecrivain.writerow(["Charge par créneau (nombre de séances)", plage, nombre])

    return chemin
