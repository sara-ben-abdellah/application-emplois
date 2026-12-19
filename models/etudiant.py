from database.db import get_connection
from models.utilisateur import Utilisateur

class Etudiant(Utilisateur):
    def __init__(self, id, nom, email, password, num_apogee, id_groupe):
        super().__init__(id, nom, email, password, role="etudiant")
        self.num_apogee = num_apogee
        self.id_groupe = id_groupe
    def save(self):
        connexion = get_connection()
        try:
            super().save(connexion=connexion)
            curseur = connexion.cursor()
            curseur.execute(
                "INSERT INTO etudiant (id_utilisateur, num_apogee, id_groupe) VALUES (?,?,?)",
                (self.id, self.num_apogee, self.id_groupe),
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
                "SELECT u.id, u.nom, u.email, u.password_hash, s.num_apogee, s.id_groupe FROM utilisateur u JOIN etudiant s ON u.id = s.id_utilisateur WHERE u.id = ?",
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
                num_apogee = ligne["num_apogee"],
                id_groupe = ligne["id_groupe"]
            )
        finally:
            connexion.close()

    @classmethod
    def getall(cls):
        connexion = get_connection()
        try :
            curseur = connexion.cursor()
            curseur.execute(
                "SELECT u.id, u.nom, u.email, u.password_hash, s.num_apogee, s.id_groupe FROM utilisateur u JOIN etudiant s ON u.id = s.id_utilisateur ORDER BY nom"
            )
            lignes = curseur.fetchall()
            resultat = []
            for ligne in lignes:
                objet = cls(
                    id = ligne["id"],
                    nom = ligne["nom"],
                    email = ligne["email"],
                    password = ligne["password_hash"],
                    num_apogee = ligne["num_apogee"],
                    id_groupe = ligne["id_groupe"],
                )
                resultat.append(objet)
            return resultat
        finally:
            connexion.close()
    