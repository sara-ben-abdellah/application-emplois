from database.db import get_connection

class CreneauBloque :
    def __init__(self, id, jour, creneau, motif):
        self.id = id
        self.jour = jour
        self.creneau = creneau
        self.motif = motif
    
    def save(self):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "INSERT INTO creneau_bloque (jour, creneau, motif) VALUES (?, ?, ?)",
                (self.jour, self.creneau, self.motif)  
                )
            connexion.commit()
            self.id = curseur.lastrowid
            return self.id
        finally:
            connexion.close()
    
    @classmethod
    def getbyid(cls, id_creneau):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "SELECT id, jour, creneau, motif FROM creneau_bloque WHERE id = ?",
                (id_creneau, )
            )
            ligne = curseur.fetchone()
            if ligne is None:
                return None
            return cls(
                id = ligne["id"],
                jour = ligne["jour"],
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
                "SELECT id, jour, creneau, motif FROM creneau_bloque ORDER BY creneau"
            )
            lignes = curseur.fetchall()

            resultat = []
            for ligne in lignes:
                objet = cls(

                id = ligne["id"],
                jour = ligne["jour"],
                creneau = ligne["creneau"],
                motif = ligne["motif"]

                )
                resultat.append(objet)
            return resultat
        finally:
            connexion.close()       

    @classmethod
    def delete(cls, id_creneau):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "DELETE FROM creneau_bloque WHERE id = ?",
                (id_creneau,)
            )
            connexion.commit()
            return curseur.rowcount
        finally:
            connexion.close()     
