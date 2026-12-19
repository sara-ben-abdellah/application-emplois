from database.db import get_connection

class Reservation :
    def __init__(self, id, id_enseignant, id_salle, date, creneau, motif, statut):
        self.id = id
        self.id_enseignant = id_enseignant
        self.id_salle = id_salle
        self.date = date
        self.creneau = creneau
        self.motif = motif
        self.statut = statut
    def save(self):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "INSERT INTO reservation (id_enseignant, id_salle, date, creneau, motif, statut) VALUES (?, ?, ?, ?, ?, ?)",
                (self.id_enseignant, self.id_salle, self.date, self.creneau, self.motif, self.statut)  
                )
            connexion.commit()
            self.id = curseur.lastrowid
            return self.id
        finally:
            connexion.close()
    @classmethod
    def getbyid(cls, id_reservation):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "SELECT id, id_enseignant, id_salle, date, creneau, motif, statut FROM reservation WHERE id = ?",
                (id_reservation, )
            )
            ligne = curseur.fetchone()
            if ligne is None:
                return None
            return cls(
                id = ligne["id"],
                id_enseignant = ligne["id_enseignant"],
                id_salle = ligne["id_salle"],
                date = ligne["date"],
                creneau = ligne["creneau"],
                motif = ligne["motif"],
                statut = ligne["statut"]

            )
        finally:
            connexion.close()

    @classmethod
    def getall(cls):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "SELECT id, id_enseignant, id_salle, date, creneau, motif, statut FROM reservation ORDER BY date"
            )
            lignes = curseur.fetchall()

            resultat = []
            for ligne in lignes:
                objet = cls(

                id = ligne["id"],
                id_enseignant = ligne["id_enseignant"],
                id_salle = ligne["id_salle"],
                date = ligne["date"],
                creneau = ligne["creneau"],
                motif = ligne["motif"],
                statut = ligne["statut"]


                )
                resultat.append(objet)
            return resultat
        finally:
            connexion.close()       

    def update_statut(self, nouveau_statut: str):
        # Met à jour le statut 'en_attente', 'validee', 'rejetee' de cette réservation en base.
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "UPDATE reservation SET statut = ? WHERE id = ?",
                (nouveau_statut, self.id),
            )
            connexion.commit()
            self.statut = nouveau_statut
            return curseur.rowcount
        finally:
            connexion.close()

    @classmethod
    def delete(cls, id_reservation):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "DELETE FROM reservation WHERE id = ?",
                (id_reservation,)
            )
            connexion.commit()
            return curseur.rowcount
        finally:
            connexion.close()     
