"""

Remplit la base de données avec un jeu de données de démonstration réaliste

"""

import hashlib

# Permet d'exécuter seed.py aussi bien depuis la racine (`python -m database.seed`)
# que directement (`python database/seed.py`).
try:
    from database.db import get_connection, init_db
except ModuleNotFoundError:
    from db import get_connection, init_db


def hasher_mot_de_passe(mot_de_passe: str) -> str:
    """Transforme un mot de passe en clair en empreinte SHA-256."""
    return hashlib.sha256(mot_de_passe.encode("utf-8")).hexdigest()


def vider_tables(curseur):
    """
    Supprime les données existantes dans l'ordre inverse des clés étrangères
    pour pouvoir relancer seed.py autant de fois qu'on veut sans erreur.
    """
    tables_enfants_vers_parents = [
        "seance",
        "reservation",
        "indisponibilite",
        "creneau_bloque",
        "etudiant",
        "enseignant",
        "administrateur",
        "utilisateur",
        "groupe",
        "filiere",
        "salle",
    ]
    for table in tables_enfants_vers_parents:
        curseur.execute(f"DELETE FROM {table}")

    # Remet les compteurs AUTOINCREMENT à 1
    curseur.execute("DELETE FROM sqlite_sequence")


def creer_utilisateur_complet(curseur, nom, email, mot_de_passe, role, **details):
    """
    Étape 1 : Insère dans la table mère `utilisateur`.
    Étape 2 : Récupère l'ID généré (curseur.lastrowid) et insère dans la table fille.
    """
    password_hash = hasher_mot_de_passe(mot_de_passe)

    curseur.execute(
        """
        INSERT INTO utilisateur (nom, email, password_hash, role)
        VALUES (?, ?, ?, ?)
        """,
        (nom, email, password_hash, role),
    )
    id_utilisateur = curseur.lastrowid

    if role == "admin":
        curseur.execute(
            "INSERT INTO administrateur (id_utilisateur, poste) VALUES (?, ?)",
            (id_utilisateur, details.get("poste", "Responsable Scolarité")),
        )
    elif role == "enseignant":
        curseur.execute(
            "INSERT INTO enseignant (id_utilisateur, departement) VALUES (?, ?)",
            (id_utilisateur, details.get("departement", "Informatique")),
        )
    elif role == "etudiant":
        curseur.execute(
            """
            INSERT INTO etudiant (id_utilisateur, num_apogee, id_groupe)
            VALUES (?, ?, ?)
            """,
            (id_utilisateur, details["num_apogee"], details["id_groupe"]),
        )

    return id_utilisateur


def seed_db():
    """Crée les tables si nécessaire et insère les données de démonstration."""
    init_db()
    connexion = get_connection()

    try:
        curseur = connexion.cursor()
        vider_tables(curseur)

        # 1. FILIERES
        curseur.execute(
            "INSERT INTO filiere (nom) VALUES (?)",
            ("Ingénierie des Données (ID)",),
        )
        id_filiere_id = curseur.lastrowid

        curseur.execute(
            "INSERT INTO filiere (nom) VALUES (?)",
            ("Génie Informatique (GI)",),
        )
        id_filiere_gi = curseur.lastrowid

        # 2. GROUPES (effectifs variés pour tester le choix intelligent des salles)
        groupes_data = [
            ("ID-G1", 32, id_filiere_id),
            ("ID-G2", 28, id_filiere_id),
            ("GI-G1", 55, id_filiere_gi),
        ]
        ids_groupes = {}
        for nom, effectif, id_filiere in groupes_data:
            curseur.execute(
                "INSERT INTO groupe (nom, effectif, id_filiere) VALUES (?, ?, ?)",
                (nom, effectif, id_filiere),
            )
            ids_groupes[nom] = curseur.lastrowid

        # 3. SALLES (différentes capacités et équipements)
        salles_data = [
            ("Amphi A", "amphi", 120, "projecteur,micro"),
            ("Salle 101", "salle", 35, "projecteur"),
            ("Salle 102", "salle", 30, "projecteur"),
            ("Salle 103", "salle", 60, "projecteur,tableau_interactif"),
            ("Labo Info 1", "labo", 35, "projecteur,ordinateurs"),
            ("Labo Info 2", "labo", 30, "projecteur,ordinateurs"),
        ]
        for nom, type_salle, capacite, equipements in salles_data:
            curseur.execute(
                "INSERT INTO salle (nom, type, capacite, equipements) VALUES (?, ?, ?, ?)",
                (nom, type_salle, capacite, equipements),
            )

        # 4. UTILISATEURS (1 Admin, 3 Enseignants, 3 Étudiants)
        creer_utilisateur_complet(
            curseur,
            nom="Admin Principal",
            email="admin@fstt.ac.ma",
            mot_de_passe="admin123",
            role="admin",
            poste="Chef de scolarité",
        )

        prof_khali = creer_utilisateur_complet(
            curseur,
            nom="Pr. Khali Issa",
            email="s.khali@fstt.ac.ma",
            mot_de_passe="prof123",
            role="enseignant",
            departement="Mathématiques & Data Science",
        )
        prof_alami = creer_utilisateur_complet(
            curseur,
            nom="Pr. Alami",
            email="m.alami@fstt.ac.ma",
            mot_de_passe="prof123",
            role="enseignant",
            departement="Informatique",
        )
        prof_bennani = creer_utilisateur_complet(
            curseur,
            nom="Pr. Bennani",
            email="k.bennani@fstt.ac.ma",
            mot_de_passe="prof123",
            role="enseignant",
            departement="Informatique",
        )

        creer_utilisateur_complet(
            curseur,
            nom="Mezwar (Étudiant ID-G1)",
            email="mezwar@etu.fstt.ac.ma",
            mot_de_passe="etu123",
            role="etudiant",
            num_apogee="20260001",
            id_groupe=ids_groupes["ID-G1"],
        )
        creer_utilisateur_complet(
            curseur,
            nom="Sara (Étudiante ID-G2)",
            email="sara@etu.fstt.ac.ma",
            mot_de_passe="etu123",
            role="etudiant",
            num_apogee="20260002",
            id_groupe=ids_groupes["ID-G2"],
        )
        creer_utilisateur_complet(
            curseur,
            nom="Youssef (Étudiant GI-G1)",
            email="youssef@etu.fstt.ac.ma",
            mot_de_passe="etu123",
            role="etudiant",
            num_apogee="20260003",
            id_groupe=ids_groupes["GI-G1"],
        )

        # 5. SEANCES A PLANIFIER (jour=NULL, creneau=NULL, id_salle=NULL)
        # Le générateur automatique (services/generateur_emploi.py) remplira jour, creneau et id_salle.
        seances_a_planifier = [
            # Groupe ID-G1 (32 étudiants -> nécessite une salle de capacité >= 32)
            ("Python pour la Data Science", "cours", prof_khali, ids_groupes["ID-G1"], "projecteur"),
            ("Python pour la Data Science", "tp", prof_khali, ids_groupes["ID-G1"], "ordinateurs"),
            ("Bases de Données SQL", "cours", prof_alami, ids_groupes["ID-G1"], "projecteur"),
            ("Bases de Données SQL", "tp", prof_alami, ids_groupes["ID-G1"], "ordinateurs"),
            # Groupe ID-G2 (28 étudiants -> rentre dans Salle 102 / Labo Info 2 de 30 places)
            ("Python pour la Data Science", "cours", prof_khali, ids_groupes["ID-G2"], "projecteur"),
            ("Python pour la Data Science", "tp", prof_khali, ids_groupes["ID-G2"], "ordinateurs"),
            ("Statistiques descriptives", "td", prof_bennani, ids_groupes["ID-G2"], "projecteur"),
            ("Statistiques descriptives", "td", prof_bennani, ids_groupes["ID-G2"], "projecteur"),
            # Groupe GI-G1 (55 étudiants -> nécessite Salle 103 (60 places) ou Amphi A (120 places))
            ("Architecture Logicielle", "cours", prof_alami, ids_groupes["GI-G1"], "projecteur"),
            ("Architecture Logicielle", "cours", prof_alami, ids_groupes["GI-G1"], "projecteur"),
            ("Algorithmique Avancée", "td", prof_bennani, ids_groupes["GI-G1"], "projecteur"),
        ]
        for matiere, type_s, id_ens, id_grp, equip in seances_a_planifier:
            curseur.execute(
                """
                INSERT INTO seance (
                    matiere, type, jour, creneau,
                    id_enseignant, id_groupe, id_salle, equipement_requis
                )
                VALUES (?, ?, NULL, NULL, ?, ?, NULL, ?)
                """,
                (matiere, type_s, id_ens, id_grp, equip),
            )

        # 6. CRENEAUX BLOQUES (Vendredi 12:30-14:00 et Mercredi 16:00-17:30)
        curseur.execute(
            "INSERT INTO creneau_bloque (jour, creneau, motif) VALUES (?, ?, ?)",
            ("Vendredi", 2, "Pause du vendredi (12:30 - 14:00)"),
        )
        curseur.execute(
            "INSERT INTO creneau_bloque (jour, creneau, motif) VALUES (?, ?, ?)",
            ("Mercredi", 4, "Activités culturelles et sportives (16:00 - 17:30)"),
        )

        connexion.commit()
        print("Données de démonstration insérées avec succès (11 séances à planifier) !")
        print("Comptes de test :")
        print("  - Admin      : admin@fstt.ac.ma       / admin123")
        print("  - Enseignant : s.khali@fstt.ac.ma     / prof123")
        print("  - Étudiant   : mezwar@etu.fstt.ac.ma  / etu123")

    except Exception as erreur:
        connexion.rollback()
        print("Erreur lors du remplissage (seed) :", erreur)
        raise

    finally:
        connexion.close()


if __name__ == "__main__":
    seed_db()
