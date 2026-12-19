import hashlib
from database.db import get_connection

class Utilisateur:
    def __init__(self, id, nom, email, password, role):
        self.id = id
        self.nom = nom
        self.email = email
        self.password = password
        self.role = role

    @staticmethod
    def hasher_mot_de_passe(mot_de_passe_clair: str) -> str:
        return hashlib.sha256(mot_de_passe_clair.encode("utf-8")).hexdigest()

    def verifier_mot_de_passe(self, mot_de_passe_clair: str) -> bool:
        empreinte_saisie = self.hasher_mot_de_passe(mot_de_passe_clair)
        return empreinte_saisie == self.password

    @classmethod
    def authentifier(cls, email_saisi: str, mot_de_passe_clair: str):
        
        utilisateur = cls.getbyemail(email_saisi)
        if utilisateur is not None and utilisateur.verifier_mot_de_passe(mot_de_passe_clair):
            return utilisateur
        return None

    def save(self, connexion=None):
        connexion_externe = connexion is not None
        if not connexion_externe:
            connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "INSERT INTO utilisateur (nom, email, password_hash, role) VALUES (?, ?, ?, ?)",
                (self.nom, self.email, self.password, self.role),
            )
            if not connexion_externe:
                connexion.commit()
            self.id = curseur.lastrowid
            return self.id
        except Exception:
            if not connexion_externe:
                connexion.rollback()
            raise
        finally:
            if not connexion_externe:
                connexion.close()

    @classmethod
    def getbyid(cls, id_utilisateur):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "SELECT id, nom, email, password_hash, role FROM utilisateur WHERE id = ?",
                (id_utilisateur,),
            )
            ligne = curseur.fetchone()
            if ligne is None:
                return None
            return Utilisateur(
                id=ligne["id"],
                nom=ligne["nom"],
                email=ligne["email"],
                password=ligne["password_hash"],
                role=ligne["role"],
            )
        finally:
            connexion.close()

    @classmethod
    def getbyemail(cls, email_utilisateur):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "SELECT id, nom, email, password_hash, role FROM utilisateur WHERE email = ?",
                (email_utilisateur,),
            )
            ligne = curseur.fetchone()
            if ligne is None:
                return None
            return Utilisateur(
                id=ligne["id"],
                nom=ligne["nom"],
                email=ligne["email"],
                password=ligne["password_hash"],
                role=ligne["role"],
            )
        finally:
            connexion.close()

    @classmethod
    def getall(cls):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "SELECT id, nom, email, password_hash, role FROM utilisateur ORDER BY nom"
            )
            lignes = curseur.fetchall()

            resultat = []
            for ligne in lignes:
                objet = cls(
                    id=ligne["id"],
                    nom=ligne["nom"],
                    email=ligne["email"],
                    password=ligne["password_hash"],
                    role=ligne["role"],
                )
                resultat.append(objet)
            return resultat
        finally:
            connexion.close()
    
    @classmethod
    def delete(cls, id_utilisateur):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "DELETE FROM utilisateur WHERE id = ?",
                (id_utilisateur,)
            )
            connexion.commit()
            return curseur.rowcount
        finally:
            connexion.close()


