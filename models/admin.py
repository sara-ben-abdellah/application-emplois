from database.db import get_connection
from models.utilisateur import Utilisateur

class Admin(Utilisateur):
    def __init__(self, id, nom, email, password, poste):
        super().__init__(id, nom, email, password, role="admin")
        self.poste = poste
    def save(self):
        connexion = get_connection()
        try:
            super().save(connexion=connexion)
            curseur = connexion.cursor()
            curseur.execute(
                "INSERT INTO administrateur (id_utilisateur, poste) VALUES (?,?)",
                (self.id, self.poste),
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
                "SELECT u.id, u.nom, u.email, u.password_hash, a.poste FROM utilisateur u JOIN administrateur a ON u.id = a.id_utilisateur WHERE u.id = ?",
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
                poste = ligne["poste"],
            )
        finally:
            connexion.close()

    @classmethod
    def getall(cls):
        connexion = get_connection()
        try :
            curseur = connexion.cursor()
            curseur.execute(
                "SELECT u.id, u.nom, u.email, u.password_hash, a.poste FROM utilisateur u JOIN administrateur a ON u.id = a.id_utilisateur ORDER BY nom"
            )
            lignes = curseur.fetchall()
            resultat = []
            for ligne in lignes:
                objet = cls(
                    id = ligne["id"],
                    nom = ligne["nom"],
                    email = ligne["email"],
                    password = ligne["password_hash"],
                    poste = ligne["poste"]
                )
                resultat.append(objet)
            return resultat
        finally:
            connexion.close()