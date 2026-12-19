from datetime import date
from models.reservation import Reservation
from models.salle import Salle
from models.seance import Seance
from models.creneau_bloque import CreneauBloque
from models.indisponibilite import Indisponibilite
from services.conflict_checker import verifier_conflits_reservation
from services.conflict_checker import date_vers_jour
from services.conflict_checker import parser_equipements


def enregistrer_demande (id_enseignant, id_salle, date_texte, creneau, motif=""): #enseignant
    if Salle.getbyid(id_salle) is None:
        return None, ["Salle inexistante."]
    
    conflits = verifier_conflits_reservation(id_enseignant, id_salle, date_texte, creneau,Seance.getall(),CreneauBloque.getall(),Indisponibilite.getall(),Reservation.getall())
    
    if conflits:
        return None,conflits
    reservation = Reservation(None, id_enseignant, id_salle, date_texte, creneau, motif, "en_attente")
    reservation.save()
    return reservation, []


def valider_reservation(id_reservation):   #admin
    res = Reservation.getbyid(id_reservation)
    if res is None:
        return False, ["Réservation introuvable"]
    if res.statut != "en_attente":
        return False, [f"Cette réservation est déjà traitée ({res.statut})."]
    conflits = verifier_conflits_reservation(
        res.id_enseignant,
        res.id_salle,
        res.date,
        res.creneau,
        Seance.getall(),
        CreneauBloque.getall(),
        Indisponibilite.getall(),
        Reservation.getall(),
        id_reservation_ignoree=res.id,
    )
    if conflits :
        return False, conflits
    res.update_statut("validee")
    return True, []


def rejeter_reservation(id_reservation): #admin
    res = Reservation.getbyid(id_reservation)
    if res is None:
        return False, ["Réservation introuvable"]
    if res.statut != "en_attente":
        return False, [f"Cette réservation est déjà traitée ({res.statut})."]
    res.update_statut("rejetee")
    return True, []


def rechercher_salle_libres(date_texte, creneau, capacite_min=0, equipements_requis=""): 
    if date.fromisoformat(date_texte) < date.today():
        return []
    jour = date_vers_jour(date_texte)
    if jour is None:
        return []
    for bloque in CreneauBloque.getall():
        if bloque.jour == jour and bloque.creneau == creneau:
            return []
    
    seances = Seance.getall()
    reservation = Reservation.getall()
    requis = parser_equipements(equipements_requis)

    salle_libres = []

    for salle in Salle.getall():
        #filtre 1
        if salle.capacite < capacite_min :
            continue
        #filtre 2
        dispo = parser_equipements(salle.equipements)
        equipement_ok = True
        for elem in requis :
            if elem not in dispo:
                equipement_ok = False
                break
        if not equipement_ok:
            continue
        #filtre 3 
        occupee = False 
        for seance in seances :
            if seance.jour == jour and seance.creneau == creneau and seance.id_salle == salle.id:
                occupee = True
                break
        if occupee:
            continue
        #filtre 4
        for res in reservation :
            if (
                res.statut == "validee"
                and res.date == date_texte
                and res.creneau == creneau
                and res.id_salle == salle.id
            ):
                occupee = True
                break
        if occupee:
            continue
        salle_libres.append(salle) # la salle a passe les 4 filtres donc on la garde 
    
    return salle_libres



    





