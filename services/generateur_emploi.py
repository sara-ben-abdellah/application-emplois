from services.conflict_checker import verifier_conflits_seance
from models.salle import Salle
from models.creneau_bloque import CreneauBloque
from models.indisponibilite import Indisponibilite
from models.reservation import Reservation
from models.seance import Seance


def trouver_meilleur_salle(seance, groupe, jour, creneau, salles, seances_placees, creneaux_bloques, indispobiblites, reservations):
    for salle in salles : 
        if salle.type_salle == "labo" and seance.type_seance != "tp":
            continue
        conflits = verifier_conflits_seance(seance, salle, groupe, jour, creneau, seances_placees, creneaux_bloques, indispobiblites, reservations)
        if not conflits:
            return salle
    return None


def genere_emploi_du_temps()