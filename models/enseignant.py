from database.db import get_connection
from models.utilisateur import Utilisateur

class Enseignant(Utilisateur):
    def __init__(self, id, nom, email, password, departement):
        super().__init__(id, nom, email, password, role="enseignant")
        self.departement = departement
    def save(self):
        connexion = get_connection()
        try:
            super().save(connexion=connexion)
            curseur = connexion.cursor()
            curseur.execute(
                "INSERT INTO enseignant (id_utilisateur, departement) VALUES (?,?)",
                (self.id, self.departement),
            )
            connexion.commit()
            return self.id
        except Exception:
            connexion.rollback()
            self.id = None
            raise
        finally:
            connexion.close()

    @classmethod
    def getbyid(cls, id_utilisateur):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "SELECT u.id, u.nom, u.email, u.password_hash, e.departement FROM utilisateur u JOIN enseignant e ON u.id = e.id_utilisateur WHERE u.id = ?",
                (id_utilisateur,)
            )
            ligne = curseur.fetchone()
            if ligne is None:
                return None
            return cls(
                id = ligne["id"],
                nom = ligne["nom"],
                email = ligne["email"],
                password = ligne["password_hash"],
                departement = ligne["departement"],
            )
        finally:
            connexion.close()

    @classmethod
    def getall(cls):
        connexion = get_connection()
        try :
            curseur = connexion.cursor()
            curseur.execute(
                "SELECT u.id, u.nom, u.email, u.password_hash, e.departement FROM utilisateur u JOIN enseignant e ON u.id = e.id_utilisateur ORDER BY nom"
            )
            lignes = curseur.fetchall()
            resultat = []
            for ligne in lignes:
                objet = cls(
                    id = ligne["id"],
                    nom = ligne["nom"],
                    email = ligne["email"],
                    password = ligne["password_hash"],
                    departement = ligne["departement"]
                )
                resultat.append(objet)
            return resultat
        finally:
            connexion.close()