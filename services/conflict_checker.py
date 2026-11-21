from datetime import date
from database.db import JOURS

#helpers pour un code clean est lisible

def date_vers_jour(date_texte: str): # nous donne le jour d'une certain date exemple : "2026-11-20" -> vendredi 
    date_objet = date.fromisoformat(date_texte)
    indice = date_objet.weekday()  
    if 0 <= indice < len(JOURS):
        return JOURS[indice]
    return None

def parser_equipements(texte_equipements: str) -> list[str]: # supprimer les espaces , definir une liste d'apres le split et ignore les lettres en capital(lower()) dans la fonction equipments_manques pour eviter la repitition
    resultat = []
    if not texte_equipements:
        return resultat
    for element in texte_equipements.split(","):
        element_propre = element.strip().lower()
        if element_propre != "":
            resultat.append(element_propre)
    return resultat

def est_meme_seance(seance_a, seance_b) : # skip la meme seance en cours de verification 
    if seance_a is seance_b:
        return True
    if seance_a.id is not None and seance_a.id == seance_b.id:
        return True
    return False


# Verifie si la salle est deja utilisee par une autre seance sur ce creneau
def salle_occupee(seance, salle, jour: str, creneau: int, seances_placees: list) -> bool:
    for autre in seances_placees:
        if (
            not est_meme_seance(seance, autre)
            and autre.jour == jour
            and autre.creneau == creneau
            and autre.id_salle == salle.id
        ):
            return True
    return False

# Verifie si l'enseignant donne deja une autre seance sur ce creneau
def enseignant_occupe(seance, jour: str, creneau: int, seances_placees: list) -> bool:
    for autre in seances_placees:
        if (
            not est_meme_seance(seance, autre)
            and autre.jour == jour
            and autre.creneau == creneau
            and autre.id_enseignant == seance.id_enseignant
        ):
            return True
    return False

# Verifie si le groupe assiste deja a une autre seance sur ce creneau
def groupe_occupe(seance, jour: str, creneau: int, seances_placees: list) -> bool:
    for autre in seances_placees:
        if (
            not est_meme_seance(seance, autre)
            and autre.jour == jour
            and autre.creneau == creneau
            and autre.id_groupe == seance.id_groupe
        ):
            return True
    return False

# Verifie si le groupe contient plus d'etudiants que la capacite de salle
def capacite_insuffisante(salle, groupe) -> bool:
    return groupe.effectif > salle.capacite

#verifie les equipements
def equipements_manquants(seance, salle) -> list[str]:
    requis = parser_equipements(seance.equipement_requis)
    disponibles = parser_equipements(salle.equipements)

    manquants = []
    for element in requis:
        if element not in disponibles:
            manquants.append(element)
    return manquants

# Verifie si (jour, creneau) sont dans les creneaux bloques de l'etablissement
def creneau_bloque(jour: str, creneau: int, creneaux_bloques: list) -> bool:
    for bloque in creneaux_bloques:
        if bloque.jour == jour and bloque.creneau == creneau:
            return True
    return False

# verifie si un enseignant est indisponible
def enseignant_indisponible(seance, jour, creneau, indisponibilites) -> bool:
    for ind in indisponibilites:
        if (
            (ind.creneau is None or ind.creneau == creneau)
            and ind.id_enseignant == seance.id_enseignant
            and date_vers_jour(ind.date) == jour
        ):
            return True
    return False
#verifie si la salle est deja reservee
def salle_reservee(salle, jour, creneau, reservations) -> bool:
    for res in reservations:
        if (
            res.statut == "validee"
            and res.id_salle == salle.id
            and date_vers_jour(res.date) == jour
            and res.creneau == creneau
        ):
            return True
    return False

# Fonction principale qui regroupe les 8 conflis et retourne la liste des conflits detectes
def verifier_conflits_seance(seance, salle, groupe, jour: str, creneau: int, seances_placees: list, creneaux_bloques: list, indisponibilites: list, reservations: list) -> list[str]:
    conflits = []
    if salle_occupee(seance, salle, jour, creneau, seances_placees):
        conflits.append(f"La salle {salle.nom} est dejà occupée ({jour}, créneau {creneau}).")

    if enseignant_occupe(seance, jour, creneau, seances_placees):
        conflits.append(f"L'enseignant est déjà occupé ({jour}, créneau {creneau}).")

    if groupe_occupe(seance, jour, creneau, seances_placees):
        conflits.append(f"Le groupe {groupe.nom} a déjà une séance ({jour}, créneau {creneau}).")

    if capacite_insuffisante(salle, groupe):
        conflits.append(
            f"Capacité insuffisante : {salle.nom} ({salle.capacite} places) "
            f"ne peut pas accueillir {groupe.nom} ({groupe.effectif} étudiants)."
        )

    manquants = equipements_manquants(seance, salle)
    if manquants:
        liste_texte = ", ".join(manquants)
        conflits.append(f"Équipement(s) manquant(s) dans {salle.nom} : {liste_texte}.")

    if creneau_bloque(jour, creneau, creneaux_bloques):
        conflits.append(f"Le créneau ({jour}, créneau {creneau}) est bloqué par l'établissement.")

    if enseignant_indisponible(seance, jour, creneau, indisponibilites):
        conflits.append(f"L'enseignant a signalé une indisponibilité ({jour}, créneau {creneau}).")

    if salle_reservee(salle, jour, creneau, reservations):
        conflits.append(f"La salle {salle.nom} fait l'objet d'une réservation validée ({jour}, créneau {creneau}).")

    return conflits

