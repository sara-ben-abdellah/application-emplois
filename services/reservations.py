from models.reservation import Reservation
from models.salle import Salle
from models.seance import Seance
from models.creneau_bloque import CreneauBloque
from models.indisponibilite import Indisponibilite
from services.conflict_checker import verifier_conflits_reservation

def enregistrer_demande (id_enseignant, id_salle, date_texte, creneau, motif=""):

    if Salle.getbyid(id_salle) is None:
        return None, ["Salle inexistante."]

    conflits = verifier_conflits_reservation(id_enseignant, id_salle, date_texte, creneau,Seance.getall(),CreneauBloque.getall(),Indisponibilite.getall(),Reservation.getall(),
    )

    if conflits:
        return None,conflits
    reservation = Reservation(None, id_enseignant, id_salle, date_texte, creneau, motif, "en_attente")
    reservation.save()
    return reservation


