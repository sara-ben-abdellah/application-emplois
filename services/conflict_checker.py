from datetime import date
from database.db import JOURS

# helpers pour un code clean est lisible

def date_vers_jour(date_texte: str): # nous donne le jour d'une certain date exemple : "2026-11-20" -> vendredi 
    date_objet = date.fromisoformat(date_texte)
    indice = date_objet.weekday()  
    if 0 <= indice < len(JOURS):
        return JOURS[indice]
    return None

def est_date_passee(date_texte: str) -> bool:
    return date.fromisoformat(date_texte) < date.today()

def parser_equipements(texte_equipements: str) -> list[str]: # supprimer les espaces , definir une liste d'apres le split et ignore les lettres en capital(lower()) dans la fonction equipments_manques pour eviter la repitition
    resultat = []
    if not texte_equipements:
        return resultat
    for element in texte_equipements.split(","):
        element_propre = element.strip().lower()
        if element_propre != "":
            resultat.append(element_propre)
    return resultat


# Fonction principale qui regroupe les 8 conflis et retourne la liste des conflits detectes 
def verifier_conflits_seance(seance, salle, groupe, jour: str, creneau: int, seances_placees: list, creneaux_bloques: list, indisponibilites: list, reservations: list) -> list[str]:
    conflits = []

    # 1. Verifie si la salle, l'enseignant ou le groupe sont deja occupes sur ce creneau
    for autre in seances_placees:
        # skip la meme seance en cours de verification
        if autre is seance or (seance.id is not None and autre.id == seance.id):
            continue

        if autre.jour == jour and autre.creneau == creneau:
            if autre.id_salle == salle.id:
                conflits.append(f"La salle {salle.nom} est déjà occupée ({jour}, créneau {creneau}).")
            if autre.id_enseignant == seance.id_enseignant:
                conflits.append(f"L'enseignant est déjà occupé ({jour}, créneau {creneau}).")
            if autre.id_groupe == seance.id_groupe:
                conflits.append(f"Le groupe {groupe.nom} a déjà une séance ({jour}, créneau {creneau}).")

    if salle.type_salle == "labo" and seance.type_seance != "tp":
        conflits.append(
            f"La salle {salle.nom} est un laboratoire réservé uniquement aux séances de TP."
        )

    # 2. Verifie si le groupe contient plus d'etudiants que la capacite de salle
    if groupe.effectif > salle.capacite:
        conflits.append(
            f"Capacité insuffisante : {salle.nom} ({salle.capacite} places) "
            f"ne peut pas accueillir {groupe.nom} ({groupe.effectif} étudiants)."
        )

    # 3. Verifie les equipements
    requis = parser_equipements(seance.equipement_requis)
    disponibles = parser_equipements(salle.equipements)
    for element in requis:
        if element not in disponibles:
            conflits.append(f"Équipement manquant dans {salle.nom} : {element}.")

    # 4. Verifie si (jour, creneau) sont dans les creneaux bloques de l'etablissement
    for bloque in creneaux_bloques:
        if bloque.jour == jour and bloque.creneau == creneau:
            conflits.append(f"Le créneau ({jour}, créneau {creneau}) est bloqué par l'établissement.")

    # 5. Verifie si un enseignant est indisponible
    for ind in indisponibilites:
        if est_date_passee(ind.date):
            continue
        if (
            (ind.creneau is None or ind.creneau == creneau)
            and ind.id_enseignant == seance.id_enseignant
            and date_vers_jour(ind.date) == jour
        ):
            conflits.append(f"L'enseignant a signalé une indisponibilité ({jour}, créneau {creneau}).")

    # 6. Verifie si la salle est deja reservee
    for res in reservations:
        if est_date_passee(res.date):
            continue
        if (
            res.statut == "validee"
            and res.id_salle == salle.id
            and date_vers_jour(res.date) == jour
            and res.creneau == creneau
        ):
            conflits.append(f"La salle {salle.nom} fait l'objet d'une réservation validée ({jour}, créneau {creneau}).")

    return conflits


def verifier_conflits_reservation(id_enseignant, id_salle, date_texte, creneau, seances_placees, creneaux_bloques, indisponibilites, reservations, id_reservation_ignoree=None) -> list[str]:
    r_conflits = []  
    jour = date_vers_jour(date_texte)      

    # verifier si la date de reservation n'est pas dans le weekend
    if jour is None:
        r_conflits.append("la date de reservation coincide avec le weekend")

    # verifier si la date de reservation n'est pas dans le passe
    if date.fromisoformat(date_texte) < date.today():
        r_conflits.append("date de reservation incorrecte")

    # verifier si le creneau de reservation coincide avec un creneau bloquee
    for bloque in creneaux_bloques:
        if bloque.jour == jour and bloque.creneau == creneau:
            r_conflits.append("ce creneau est bloquee")

    # verifier si une seance est deja programme dans le meme jour et creneau de reservation 
    for seance in seances_placees:
        if (
            seance.jour is not None
            and seance.creneau is not None
            and seance.jour == jour
            and seance.creneau == creneau
            and (seance.id_salle == id_salle or seance.id_enseignant == id_enseignant)
        ): 
            r_conflits.append("une seance est deja programmee dans ce jour et creneau")

    # verifier si l'enseignant qui fait cette reservation est indisponible 
    for ind in indisponibilites:
        if (
            (ind.creneau is None or ind.creneau == creneau)
            and ind.id_enseignant == id_enseignant
            and ind.date == date_texte
        ):
            r_conflits.append("L'enseignant est indisponible à cette date sur ce créneau")

    # verifie si il ya deja une reservation dans le meme jour et creneau de reservation
    for res in reservations:
        if id_reservation_ignoree is not None and res.id == id_reservation_ignoree:
            continue
        if (
            res.statut == "validee"
            and res.date == date_texte
            and res.creneau == creneau
        ):
            if res.id_salle == id_salle:
                r_conflits.append("il ya deja une reservation dans ce jour et creneau")
            if res.id_enseignant == id_enseignant:
                r_conflits.append("L'enseignant a déjà une réservation validée à cette date sur ce créneau")
    
    return r_conflits
