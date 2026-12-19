import csv
import os #
from services.generateur_emploi import obtenir_statistiques
DOSSIER_EXPORTS= os.path.join(os.path.dirname(os.path.dirname(__file__)), "exports")

def exporter_statistiques_csv(nom_fichier = "statistiques.csv"): 
    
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