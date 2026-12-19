from datetime import date
from services.conflict_checker import verifier_conflits_seance
from models.salle import Salle
from models.creneau_bloque import CreneauBloque
from models.indisponibilite import Indisponibilite
from models.reservation import Reservation
from models.seance import Seance
from models.groupe import Groupe
from database.db import CRENEAUX
from database.db import JOURS
from services.conflict_checker import date_vers_jour




def trouver_meilleur_salle(seance, groupe, jour, creneau, salles, seances_placees, creneaux_bloques, indisponibilites, reservations):
    for salle in salles : 
        if salle.type_salle == "labo" and seance.type_seance != "tp":
            continue
        conflits = verifier_conflits_seance(seance, salle, groupe, jour, creneau, seances_placees, creneaux_bloques, indisponibilites, reservations)
        if not conflits:
            return salle
    return None


def genere_emploi_du_temps(): # pour l'admin
    
    Seance.reinitialiser_emploi()
    salles = Salle.getall()
    toutes_les_seances = Seance.getall()
    creneaux_bloques = CreneauBloque.getall()
    indisponibilites = Indisponibilite.getall()
    reservations = Reservation.getall()

    groupes_par_id = {} # une seance identifie un groupe just par le id_groupe mais trouver_meilleur_salle a besoin de tout l'objet Groupe donc on a introduit un dictionnaire 
    for g in Groupe.getall():
        groupes_par_id[g.id] = g

    #on trier toutes_les_seances pour que les tps soit la priorite en cours de generation de l'emploi
    toutes_les_seances.sort(key = lambda s: (s.type_seance == "tp", groupes_par_id[s.id_groupe].effectif), reverse=True)

    seances_placees = []
    seances_non_placees = []
    charge_par_creneau = {c: 0 for c in range(len(CRENEAUX))}
    charge_par_jour = {j: 0 for j in JOURS}

    for seance in toutes_les_seances:
        groupe = groupes_par_id[seance.id_groupe]
        placee = False
        creneaux_tries = sorted(range(len(CRENEAUX)), key=lambda c: charge_par_creneau[c])
        jours_tries = sorted(JOURS, key=lambda j: charge_par_jour[j])
        for creneau in creneaux_tries:
            for jour in jours_tries:
                salle_choisie = trouver_meilleur_salle(seance, groupe, jour, creneau, salles, seances_placees, creneaux_bloques, indisponibilites, reservations )
                if salle_choisie is not None:
                    seance.jour = jour
                    seance.creneau = creneau
                    seance.id_salle = salle_choisie.id
                    seance.update()
                    seances_placees.append(seance)
                    charge_par_creneau[creneau] += 1
                    charge_par_jour[jour] += 1
                    placee = True
                    break
            if placee:
                break
        if not placee:
            seances_non_placees.append(seance)

    return seances_placees, seances_non_placees

                
def signaler_indisponibilite(id_enseignant, date_texte, creneau, motif=""): #pour l'enseignant
    jour = date_vers_jour(date_texte)
    if jour is None or date.fromisoformat(date_texte) < date.today():
        return None, [], []

    indispo = Indisponibilite(None, id_enseignant, date_texte, creneau, motif)
    indispo.save()
    
    salles = Salle.getall()
    toutes_les_seances = Seance.getall()
    creneaux_bloques = CreneauBloque.getall()
    indisponibilites = Indisponibilite.getall()
    reservations = Reservation.getall()
    
    groupes_par_id = {} # une seance identifie un groupe just par le id_groupe mais trouver_meilleur_salle a besoin de tout l'objet Groupe donc on a introduit un dictionnaire 
    for g in Groupe.getall():
        groupes_par_id[g.id] = g

    seances_deplacees = []
    seances_non_placees = []

    for seance in toutes_les_seances:
        if (
            seance.id_enseignant == id_enseignant
            and seance.jour == jour
            and (creneau is None or seance.creneau == creneau)

        ):
            groupe = groupes_par_id[seance.id_groupe]
            placee = False

            for nouveau_creneau in range(len(CRENEAUX)):
                for nouveau_jour in JOURS:
                    salle_choisie = trouver_meilleur_salle(seance, groupe, nouveau_jour, nouveau_creneau, salles, toutes_les_seances, creneaux_bloques, indisponibilites, reservations)
                    if salle_choisie is not None:
                        seance.jour = nouveau_jour
                        seance.creneau = nouveau_creneau
                        seance.id_salle = salle_choisie.id
                        seance.update()
                        seances_deplacees.append(seance)
                        placee = True
                        break
                if placee:
                    break
            if not placee:
                seance.jour = None
                seance.creneau = None
                seance.id_salle = None
                seance.update()
                seances_non_placees.append(seance)
    return indispo, seances_deplacees, seances_non_placees


def planifier_seance_manuelle(seance, id_salle, jour, creneau): # pour l'admin (ajout ou modification manuelle)
    salle = Salle.getbyid(id_salle)
    groupe = Groupe.getbyid(seance.id_groupe)

    if salle is None or groupe is None:
        return False, ["Salle ou groupe introuvable."]

    # On verifie tous les conflits avant d'enregistrer le choix manuel de l'admin
    conflits = verifier_conflits_seance(seance, salle, groupe, jour, creneau, Seance.getall(), CreneauBloque.getall(), Indisponibilite.getall(), Reservation.getall())
    if conflits:
        return False, conflits
    # Aucun conflit : on affecte le jour, le creneau et la salle
    seance.jour = jour
    seance.creneau = creneau
    seance.id_salle = id_salle

    if seance.id is None:
        seance.save()
    else:
        seance.update()

    return True, []


def obtenir_statistiques(): # pour le tableau de bord de l admin
    salles = Salle.getall()
    toutes_les_seances = Seance.getall()

    # Nombre total de creneaux possibles pour une salle dans la semaine
    total_creneaux_semaine = len(JOURS) * len(CRENEAUX)

    taux_occupation_salles = {}
    for salle in salles:
        nb_seances_salle = 0
        for seance in toutes_les_seances:
            if seance.id_salle == salle.id and seance.jour is not None:
                nb_seances_salle += 1

        pourcentage = (nb_seances_salle / total_creneaux_semaine) * 100
        taux_occupation_salles[salle.nom] = round(pourcentage, 1)

    #  pour voir les creneaux surcharges
    charge_par_creneau = {}
    for indice_creneau in range(len(CRENEAUX)):
        debut, fin = CRENEAUX[indice_creneau]
        nom_plage = f"{debut} - {fin}"

        nb_seances_creneau = 0
        for seance in toutes_les_seances:
            if seance.creneau == indice_creneau and seance.jour is not None:
                nb_seances_creneau += 1

        charge_par_creneau[nom_plage] = nb_seances_creneau

    return taux_occupation_salles, charge_par_creneau


                   

            


        




    

    

    