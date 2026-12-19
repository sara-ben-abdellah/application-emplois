from services.conflict_checker import verifier_conflits_seance, date_vers_jour

from models.salle import Salle
from models.creneau_bloque import CreneauBloque
from models.indisponibilite import Indisponibilite
from models.reservation import Reservation
from models.seance import Seance
from models.groupe import Groupe

from database.db import CRENEAUX, JOURS


# =========================================================
# RECHERCHE DE LA MEILLEURE SALLE
# =========================================================

def trouver_meilleur_salle(
    seance,
    groupe,
    jour,
    creneau,
    salles,
    seances_placees,
    creneaux_bloques,
    indisponibilites,
    reservations
):
    """Retourne la première salle compatible avec la séance."""

    for salle in salles:
        # Les salles de type laboratoire sont réservées aux TP.
        if salle.type_salle == "labo" and seance.type_seance != "tp":
            continue

        conflits = verifier_conflits_seance(
            seance,
            salle,
            groupe,
            jour,
            creneau,
            seances_placees,
            creneaux_bloques,
            indisponibilites,
            reservations
        )

        if not conflits:
            return salle

    return None


# =========================================================
# SÉANCES NON PLANIFIÉES
# =========================================================

def obtenir_seances_non_planifiees():
    """Retourne les séances sans affectation complète, sans les modifier."""

    toutes_les_seances = Seance.getall()

    return [
        seance for seance in toutes_les_seances
        if (
            seance.jour is None
            or seance.creneau is None
            or seance.id_salle is None
        )
    ]


def _cree_trois_seances_consecutives(groupe, jour, creneau, seances_placees):
    """Indique si ce créneau créerait une série de 3 créneaux consécutifs."""
    creneaux_groupe = {
        s.creneau for s in seances_placees
        if s.id_groupe == groupe.id and s.jour == jour
        and s.creneau is not None
    }
    creneaux_groupe.add(creneau)

    for debut in (creneau - 2, creneau - 1, creneau):
        if all(debut + decalage in creneaux_groupe for decalage in range(3)):
            return True
    return False


def _candidats_creneaux(groupe, seances_placees):
    """Essaie d'abord les créneaux qui évitent 3 séances consécutives."""
    candidats = []
    for creneau in range(len(CRENEAUX)):
        for jour in JOURS:
            penalite = _cree_trois_seances_consecutives(
                groupe, jour, creneau, seances_placees
            )
            candidats.append((penalite, creneau, jour))
    return sorted(candidats, key=lambda element: element[0])


# =========================================================
# GÉNÉRATION COMPLÈTE (RÉINITIALISATION)
# =========================================================

def genere_emploi_du_temps():
    """Réinitialise puis génère entièrement l'emploi du temps."""

    Seance.reinitialiser_emploi()

    salles = Salle.getall()
    toutes_les_seances = Seance.getall()
    creneaux_bloques = CreneauBloque.getall()
    indisponibilites = Indisponibilite.getall()
    reservations = Reservation.getall()

    groupes_par_id = {g.id: g for g in Groupe.getall()}

    # Priorité aux TP, puis aux groupes ayant le plus grand effectif.
    toutes_les_seances.sort(
        key=lambda s: (
            s.type_seance == "tp",
            groupes_par_id[s.id_groupe].effectif
            if s.id_groupe in groupes_par_id else 0
        ),
        reverse=True
    )

    seances_placees = []
    seances_non_placees = []

    for seance in toutes_les_seances:
        groupe = groupes_par_id.get(seance.id_groupe)

        if groupe is None:
            seances_non_placees.append(seance)
            continue

        placee = False

        for _, creneau, jour in _candidats_creneaux(groupe, seances_placees):
            salle_choisie = trouver_meilleur_salle(
                seance, groupe, jour, creneau, salles, seances_placees,
                creneaux_bloques, indisponibilites, reservations
            )

            if salle_choisie is not None:
                seance.jour = jour
                seance.creneau = creneau
                seance.id_salle = salle_choisie.id
                seance.update()
                seances_placees.append(seance)
                placee = True
                break
        if not placee:
            seances_non_placees.append(seance)

    return seances_placees, seances_non_placees


# =========================================================
# GÉNÉRATION DES SÉANCES RESTANTES (SANS RÉINITIALISATION)
# =========================================================

def generer_seances_restantes():
    """
    Planifie uniquement les séances non affectées.

    Les séances déjà planifiées sont conservées et intégrées aux contrôles
    de conflits. Retourne (séances placées, séances non placées, bilan).
    """

    salles = Salle.getall()
    toutes_les_seances = Seance.getall()
    creneaux_bloques = CreneauBloque.getall()
    indisponibilites = Indisponibilite.getall()
    reservations = Reservation.getall()
    groupes_par_id = {g.id: g for g in Groupe.getall()}

    seances_deja_planifiees = [
        s for s in toutes_les_seances
        if (
            s.jour is not None
            and s.creneau is not None
            and s.id_salle is not None
        )
    ]

    seances_a_planifier = obtenir_seances_non_planifiees()
    seances_a_planifier.sort(
        key=lambda s: (
            s.type_seance == "tp",
            groupes_par_id[s.id_groupe].effectif
            if s.id_groupe in groupes_par_id else 0
        ),
        reverse=True
    )

    # Les affectations existantes servent de contraintes, sans être modifiées.
    seances_placees = list(seances_deja_planifiees)
    nouvelles_seances_placees = []
    seances_non_placees = []

    for seance in seances_a_planifier:
        groupe = groupes_par_id.get(seance.id_groupe)

        if groupe is None:
            seances_non_placees.append(seance)
            continue

        placee = False

        for _, creneau, jour in _candidats_creneaux(groupe, seances_placees):
            salle_choisie = trouver_meilleur_salle(
                seance, groupe, jour, creneau, salles, seances_placees,
                creneaux_bloques, indisponibilites, reservations
            )

            if salle_choisie is not None:
                seance.jour = jour
                seance.creneau = creneau
                seance.id_salle = salle_choisie.id
                seance.update()
                seances_placees.append(seance)
                nouvelles_seances_placees.append(seance)
                placee = True
                break
        if not placee:
            seances_non_placees.append(seance)

    nombre_placees = len(nouvelles_seances_placees)
    nombre_non_placees = len(seances_non_placees)

    raisons = {}
    if nombre_non_placees:
        raisons[
            "Aucun créneau ou salle compatible (conflits ou contraintes)"
        ] = nombre_non_placees

    bilan = {
        "nombre_planifiees": nombre_placees,
        "nombre_non_planifiees": nombre_non_placees,
        "raisons": raisons
    }

    return nouvelles_seances_placees, seances_non_placees, bilan


# =========================================================
# SIGNALER UNE INDISPONIBILITÉ ENSEIGNANT
# =========================================================

def signaler_indisponibilite(id_enseignant, date_texte, creneau, motif=""):
    """Enregistre une indisponibilité et tente de déplacer les séances concernées."""

    indispo = Indisponibilite(
        None,
        id_enseignant,
        date_texte,
        creneau,
        motif
    )
    indispo.save()

    jour = date_vers_jour(date_texte)
    if jour is None:
        return indispo, []

    salles = Salle.getall()
    toutes_les_seances = Seance.getall()
    creneaux_bloques = CreneauBloque.getall()
    indisponibilites = Indisponibilite.getall()
    reservations = Reservation.getall()
    groupes_par_id = {g.id: g for g in Groupe.getall()}

    seances_deplacees = []

    for seance in toutes_les_seances:
        if not (
            seance.id_enseignant == id_enseignant
            and seance.jour == jour
            and (creneau is None or seance.creneau == creneau)
        ):
            continue

        groupe = groupes_par_id.get(seance.id_groupe)
        if groupe is None:
            continue

        placee = False

        for nouveau_creneau in range(len(CRENEAUX)):
            for nouveau_jour in JOURS:
                salle_choisie = trouver_meilleur_salle(
                    seance,
                    groupe,
                    nouveau_jour,
                    nouveau_creneau,
                    salles,
                    toutes_les_seances,
                    creneaux_bloques,
                    indisponibilites,
                    reservations
                )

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

    return indispo, seances_deplacees


# =========================================================
# PLANIFICATION MANUELLE ADMIN
# =========================================================

def planifier_seance_manuelle(seance, id_salle, jour, creneau):
    """Ajoute ou modifie une séance après vérification des conflits."""

    salle = Salle.getbyid(id_salle)
    groupe = Groupe.getbyid(seance.id_groupe)

    if salle is None or groupe is None:
        return False, ["Salle ou groupe introuvable."]

    conflits = verifier_conflits_seance(
        seance,
        salle,
        groupe,
        jour,
        creneau,
        Seance.getall(),
        CreneauBloque.getall(),
        Indisponibilite.getall(),
        Reservation.getall()
    )

    if conflits:
        return False, conflits

    seance.jour = jour
    seance.creneau = creneau
    seance.id_salle = id_salle

    if seance.id is None:
        seance.save()
    else:
        seance.update()

    return True, []


# =========================================================
# STATISTIQUES TABLEAU DE BORD ADMIN
# =========================================================

def obtenir_statistiques():
    """Retourne le taux d'occupation des salles et la charge par créneau."""

    salles = Salle.getall()
    toutes_les_seances = Seance.getall()

    total_creneaux_semaine = len(JOURS) * len(CRENEAUX)
    taux_occupation_salles = {}

    for salle in salles:
        nb_seances_salle = sum(
            1 for seance in toutes_les_seances
            if seance.id_salle == salle.id and seance.jour is not None
        )

        pourcentage = (
            (nb_seances_salle / total_creneaux_semaine) * 100
            if total_creneaux_semaine > 0 else 0
        )
        taux_occupation_salles[salle.nom] = round(pourcentage, 1)

    charge_par_creneau = {}

    for indice_creneau, (debut, fin) in enumerate(CRENEAUX):
        nom_plage = f"{debut} - {fin}"
        charge_par_creneau[nom_plage] = sum(
            1 for seance in toutes_les_seances
            if seance.creneau == indice_creneau and seance.jour is not None
        )

    return taux_occupation_salles, charge_par_creneau
