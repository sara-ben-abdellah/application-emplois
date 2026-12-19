from database.db import get_connection

class Filiere :
    def __init__(self, id, nom):
        self.id = id
        self.nom = nom
    def save(self):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "INSERT INTO filiere (nom) VALUES (?)",
                (self.nom,)  
                )
            connexion.commit()
            self.id = curseur.lastrowid
            return self.id
        finally:
            connexion.close()
    @classmethod
    def getbyid(cls, id_filiere):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "SELECT id, nom FROM filiere WHERE id = ?",
                (id_filiere,)
            )
            ligne = curseur.fetchone()
            if ligne is None:
                return None
            return cls(
                id = ligne["id"],
                nom = ligne["nom"]
            )
        finally:
            connexion.close()
    @classmethod
    def getall(cls):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "SELECT id, nom FROM filiere ORDER BY nom"
            )
            lignes = curseur.fetchall()

            resultat = []
            for ligne in lignes:
                objet = cls(
                    id=ligne["id"],
                    nom=ligne["nom"],
                )
                resultat.append(objet)
            return resultat
        finally:
            connexion.close()       

    @classmethod
    def delete(cls, id_filiere):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "DELETE FROM filiere WHERE id = ?",
                (id_filiere,)
            )
            connexion.commit()
            return curseur.rowcount
        finally:
            connexion.close()     
