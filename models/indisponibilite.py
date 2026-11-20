from database.db import get_connection

class Indisponibilite :
    def __init__(self, id, id_enseignant, date, creneau, motif):
        self.id = id
        self.id_enseignant = id_enseignant
        self.date = date
        self.creneau = creneau
        self.motif = motif
    def save(self):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "INSERT INTO indisponibilite (id_enseignant, date, creneau, motif) VALUES (?, ?, ?, ?)",
                (self.id_enseignant, self.date, self.creneau, self.motif)  
                )
            connexion.commit()
            self.id = curseur.lastrowid
            return self.id
        finally:
            connexion.close()
    @classmethod
    def getbyid(cls, id_indisponibilite):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "SELECT id, id_enseignant, date, creneau, motif FROM indisponibilite WHERE id = ?",
                (id_indisponibilite, )
            )
            ligne = curseur.fetchone()
            if ligne is None:
                return None
            return cls(
                id = ligne["id"],
                id_enseignant = ligne["id_enseignant"],
                date = ligne["date"],
                creneau = ligne["creneau"],
                motif = ligne["motif"]
            )
        finally:
            connexion.close()

    @classmethod
    def getall(cls):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "SELECT id, id_enseignant, date, creneau, motif FROM indisponibilite ORDER BY date"
            )
            lignes = curseur.fetchall()

            resultat = []
            for ligne in lignes:
                objet = cls(

                id = ligne["id"],
                id_enseignant = ligne["id_enseignant"],
                date = ligne["date"],
                creneau = ligne["creneau"],
                motif = ligne["motif"]

                )
                resultat.append(objet)
            return resultat
        finally:
            connexion.close()       

    @classmethod
    def delete(cls, id_indisponibilite):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "DELETE FROM indisponibilite WHERE id = ?",
                (id_indisponibilite,)
            )
            connexion.commit()
            return curseur.rowcount
        finally:
            connexion.close()     
