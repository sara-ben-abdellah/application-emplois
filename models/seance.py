from database.db import get_connection
class Seance:
    def __init__(self, id, matiere, type_seance, jour, creneau, id_enseignant, id_groupe, id_salle, equipement_requis=""):
        self.id = id
        self.matiere = matiere
        self.type_seance = type_seance
        self.jour = jour
        self.creneau = creneau
        self.id_enseignant = id_enseignant
        self.id_groupe = id_groupe
        self.id_salle = id_salle
        self.equipement_requis = equipement_requis
    
    def save(self):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "INSERT INTO seance (matiere, type, jour, creneau, id_enseignant, id_groupe, id_salle, equipement_requis) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (self.matiere, self.type_seance, self.jour, self.creneau, self.id_enseignant, self.id_groupe, self.id_salle, self.equipement_requis)  
                )
            connexion.commit()
            self.id = curseur.lastrowid
            return self.id
        finally:
            connexion.close()
    
    @classmethod
    def getbyid(cls, id_seance):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "SELECT id, matiere, type, jour, creneau, id_enseignant, id_groupe, id_salle, equipement_requis FROM seance WHERE id = ?",
                (id_seance, )
            )
            ligne = curseur.fetchone()
            if ligne is None:
                return None
            return cls(
                id = ligne["id"],
                matiere = ligne["matiere"],
                type_seance = ligne["type"],
                jour = ligne["jour"],
                creneau = ligne["creneau"],
                id_enseignant = ligne["id_enseignant"],
                id_groupe = ligne["id_groupe"],
                id_salle = ligne["id_salle"],
                equipement_requis = ligne["equipement_requis"]
            )
        finally:
            connexion.close()

    @classmethod
    def getall(cls):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "SELECT id, matiere, type, jour, creneau, id_enseignant, id_groupe, id_salle, equipement_requis FROM seance ORDER BY id"
            )
            lignes = curseur.fetchall()

            resultat = []
            for ligne in lignes:
                objet = cls(
                id = ligne["id"],
                matiere = ligne["matiere"],
                type_seance = ligne["type"],
                jour = ligne["jour"],
                creneau = ligne["creneau"],
                id_enseignant = ligne["id_enseignant"],
                id_groupe = ligne["id_groupe"],
                id_salle = ligne["id_salle"],
                equipement_requis = ligne["equipement_requis"]
                )
                resultat.append(objet)
            return resultat
        finally:
            connexion.close()

    def update(self):
        
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                """
                UPDATE seance
                SET matiere = ?, type = ?, jour = ?, creneau = ?,
                    id_enseignant = ?, id_groupe = ?, id_salle = ?, equipement_requis = ?
                WHERE id = ?
                """,
                (
                    self.matiere,
                    self.type_seance,
                    self.jour,
                    self.creneau,
                    self.id_enseignant,
                    self.id_groupe,
                    self.id_salle,
                    self.equipement_requis,
                    self.id,
                ),
            )
            connexion.commit()
            return curseur.rowcount
        finally:
            connexion.close()

    @classmethod
    def reinitialiser_emploi(cls):
        
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "UPDATE seance SET jour = NULL, creneau = NULL, id_salle = NULL"
            )
            connexion.commit()
            return curseur.rowcount
        finally:
            connexion.close()

    @classmethod
    def delete(cls, id_seance):
        connexion = get_connection()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "DELETE FROM seance WHERE id = ?",
                (id_seance,)
            )
            connexion.commit()
            return curseur.rowcount
        finally:
            connexion.close()                

    


