
import sqlite3
from pathlib import Path

# Chemin de la base de données 
dossier = Path(__file__).parent
chemin_db = dossier / "emploi.db"


JOURS = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi"]

CRENEAUX = [
    ("09:00", "10:30"),  # creneau 0
    ("10:45", "12:15"),  # creneau 1
    ("12:30", "14:00"),  # creneau 2
    ("14:15", "15:45"),  # creneau 3
    ("16:00", "17:30")   # creneau 4
]


def get_connection():
    
    connexion = sqlite3.connect(chemin_db)

    connexion.execute("PRAGMA foreign_keys = ON")
    
    connexion.row_factory = sqlite3.Row
    return connexion


def init_db():
    
    connexion = get_connection()

    try:
        curseur = connexion.cursor()

        # 1. UTILISATEUR 
        curseur.execute("""
        CREATE TABLE IF NOT EXISTS utilisateur (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK (
                role IN ('admin', 'enseignant', 'etudiant')
            )
        )
        """)

        # 2. ADMINISTRATEUR 
        curseur.execute("""
        CREATE TABLE IF NOT EXISTS administrateur (
            id_utilisateur INTEGER PRIMARY KEY,
            poste TEXT,
            FOREIGN KEY (id_utilisateur)
                REFERENCES utilisateur(id)
                ON DELETE CASCADE
        )
        """)

        # 3. ENSEIGNANT 
        curseur.execute("""
        CREATE TABLE IF NOT EXISTS enseignant (
            id_utilisateur INTEGER PRIMARY KEY,
            departement TEXT,
            FOREIGN KEY (id_utilisateur)
                REFERENCES utilisateur(id)
                ON DELETE CASCADE
        )
        """)

        # 4. FILIERE
        curseur.execute("""
        CREATE TABLE IF NOT EXISTS filiere (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL UNIQUE
        )
        """)

        # 5. GROUPE
        curseur.execute("""
        CREATE TABLE IF NOT EXISTS groupe (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            effectif INTEGER NOT NULL CHECK (effectif > 0),
            id_filiere INTEGER NOT NULL,
            FOREIGN KEY (id_filiere)
                REFERENCES filiere(id)
        )
        """)

        # 6. ETUDIANT 
        curseur.execute("""
        CREATE TABLE IF NOT EXISTS etudiant (
            id_utilisateur INTEGER PRIMARY KEY,
            num_apogee TEXT NOT NULL UNIQUE,
            id_groupe INTEGER NOT NULL,
            FOREIGN KEY (id_utilisateur)
                REFERENCES utilisateur(id)
                ON DELETE CASCADE,
            FOREIGN KEY (id_groupe)
                REFERENCES groupe(id)
        )
        """)

        # 7. SALLE
        curseur.execute("""
        CREATE TABLE IF NOT EXISTS salle (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL UNIQUE,
            type TEXT NOT NULL CHECK (
                type IN ('amphi', 'salle', 'labo')
            ),
            capacite INTEGER NOT NULL CHECK (capacite > 0),
            equipements TEXT DEFAULT ''
        )
        """)

        

        # 8. SEANCE 
        curseur.execute("""
        CREATE TABLE IF NOT EXISTS seance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            matiere TEXT NOT NULL,
            type TEXT NOT NULL CHECK (
                type IN ('cours', 'td', 'tp', 'examen')
            ),
            jour TEXT CHECK (
                jour IS NULL OR jour IN ('Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi')
            ),
            creneau INTEGER CHECK (
                creneau IS NULL OR creneau BETWEEN 0 AND 4
            ),
            id_enseignant INTEGER NOT NULL,
            id_groupe INTEGER NOT NULL,
            id_salle INTEGER,
            equipement_requis TEXT DEFAULT '',
            FOREIGN KEY (id_enseignant)
                REFERENCES enseignant(id_utilisateur),
            FOREIGN KEY (id_groupe)
                REFERENCES groupe(id),
            FOREIGN KEY (id_salle)
                REFERENCES salle(id),
            CHECK (
                (jour IS NULL AND creneau IS NULL AND id_salle IS NULL)
                OR (jour IS NOT NULL AND creneau IS NOT NULL AND id_salle IS NOT NULL)
            ),
            UNIQUE (id_enseignant, jour, creneau),
            UNIQUE (id_groupe, jour, creneau),
            UNIQUE (id_salle, jour, creneau)
        )
        """)

        # 9. INDISPONIBILITE
        
        curseur.execute("""
        CREATE TABLE IF NOT EXISTS indisponibilite (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_enseignant INTEGER NOT NULL,
            date TEXT NOT NULL,
            creneau INTEGER CHECK (creneau IS NULL OR creneau BETWEEN 0 AND 4),
            motif TEXT,
            FOREIGN KEY (id_enseignant)
                REFERENCES enseignant(id_utilisateur)
        )
        """)

        # 10. RESERVATION 
        curseur.execute("""
        CREATE TABLE IF NOT EXISTS reservation (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_enseignant INTEGER NOT NULL,
            id_salle INTEGER NOT NULL,
            date TEXT NOT NULL,
            creneau INTEGER NOT NULL CHECK (creneau BETWEEN 0 AND 4),
            motif TEXT,
            statut TEXT NOT NULL DEFAULT 'en_attente'
                CHECK (statut IN ('en_attente', 'validee', 'rejetee')),
            FOREIGN KEY (id_enseignant)
                REFERENCES enseignant(id_utilisateur),
            FOREIGN KEY (id_salle)
                REFERENCES salle(id)
        )
        """)

        # 11. CRENEAU BLOQUE 
        curseur.execute("""
        CREATE TABLE IF NOT EXISTS creneau_bloque (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            jour TEXT NOT NULL CHECK (
                jour IN ('Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi')
            ),
            creneau INTEGER NOT NULL CHECK (creneau BETWEEN 0 AND 4),
            motif TEXT,
            UNIQUE (jour, creneau)
        )
        """)

        connexion.commit()
        print(f"Les 11 tables ont été créées avec succès dans : {chemin_db}")

    except sqlite3.Error as erreur:
        connexion.rollback()
        print("Erreur lors de l'initialisation de la base :", erreur)
        raise

    finally:
        connexion.close()


if __name__ == "__main__":
    init_db()
