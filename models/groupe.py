from database.db import get_connection
class Groupe:
    def __init__(self, id, nom, effectif, id_filiere):
        self.id = id
        self.nom = nom
        self.effectif = effectif
        self.id_filiere = id_filiere

    def save(self):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "INSERT INTO groupe (nom, effectif, id_filiere) VALUES (?, ?, ?)",
                (self.nom, self.effectif, self.id_filiere)  
                )
            connexion.commit()
            self.id = curseur.lastrowid
            return self.id
        finally:
            connexion.close()
    @classmethod
    def getbyid(cls, id_group):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "SELECT id, nom, effectif, id_filiere FROM groupe WHERE id = ?",
                (id_group,)
            )
            ligne = curseur.fetchone()
            if ligne is None:
                return None
            return cls(
                id = ligne["id"],
                nom = ligne["nom"],
                effectif = ligne["effectif"],
                id_filiere = ligne["id_filiere"]
            )
        finally:
            connexion.close()
    @classmethod
    def getall(cls):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "SELECT id, nom, effectif, id_filiere FROM groupe ORDER BY effectif"
            )
            lignes = curseur.fetchall()

            resultat = []
            for ligne in lignes:
                objet = cls(
                    id=ligne["id"],
                    nom=ligne["nom"],
                    effectif = ligne["effectif"],
                    id_filiere = ligne["id_filiere"]
                )
                resultat.append(objet)
            return resultat
        finally:
            connexion.close()            

    @classmethod
    def delete(cls, id_groupe):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "DELETE FROM groupe WHERE id = ?",
                (id_groupe,)
            )
            connexion.commit()
            return curseur.rowcount
        finally:
            connexion.close()                
