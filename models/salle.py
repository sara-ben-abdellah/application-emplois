from database.db import get_connection
class Salle:
    def __init__(self, id , nom, type_salle, capacite, equipements=""):
        self.id = id
        self.nom = nom
        self.type_salle = type_salle
        self.capacite = capacite
        self.equipements = equipements
    def save(self):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "INSERT INTO salle (nom, type, capacite, equipements) VALUES (?, ?, ?, ?)",
                (self.nom, self.type_salle, self.capacite, self.equipements)  
                )
            connexion.commit()
            self.id = curseur.lastrowid
            return self.id
        finally:
            connexion.close()
    @classmethod
    def getbyid(cls, id_salle):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "SELECT id, nom, type, capacite, equipements FROM salle WHERE id = ?",
                (id_salle,)
            )
            ligne = curseur.fetchone()
            if ligne is None:
                return None
            return cls(
                id = ligne["id"],
                nom = ligne["nom"],
                type_salle = ligne["type"],
                capacite = ligne["capacite"],
                equipements = ligne["equipements"]
            )
        finally:
            connexion.close()
    @classmethod
    def getall(cls):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "SELECT id, nom, type, equipements, capacite FROM salle ORDER BY capacite"
            )
            lignes = curseur.fetchall()

            resultat = []
            for ligne in lignes:
                objet = cls(
                id = ligne["id"],
                nom = ligne["nom"],
                type_salle = ligne["type"],
                capacite = ligne["capacite"],
                equipements = ligne["equipements"]
                )
                resultat.append(objet)
            return resultat
        finally:
            connexion.close()

    @classmethod
    def delete(cls, id_salle):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "DELETE FROM salle WHERE id = ?",
                (id_salle,)
            )
            connexion.commit()
            return curseur.rowcount
        finally:
            connexion.close()


