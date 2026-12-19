"""
Remplit la base de données avec un jeu de données de démonstration complet et générique :
- 4 filières (ID, IDAI, Génie Industriel, Génie Énergétique) et leurs groupes
- Salles de cours, amphis et laboratoires spécialisés
- Utilisateurs génériques (1 admin, 8 enseignants, 16 étudiants)
- Séances à planifier, créneaux bloqués, indisponibilités et réservations
"""

from datetime import date, timedelta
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


def prochain_jour_ouvrable(indice_jour_cible: int) -> str:
    """
    Calcule la prochaine date au format ISO (YYYY-MM-DD) pour un jour de semaine
    (0 = Lundi, 1 = Mardi, 2 = Mercredi, 3 = Jeudi, 4 = Vendredi).

    Pourquoi calculer dynamiquement ?
    Le service `conflict_checker` refuse les réservations dans le passé ou le week-end.
    Des dates calculées à partir d'aujourd'hui restent donc valides à chaque exécution.
    """
    aujourdhui = date.today()
    ecart_jours = (indice_jour_cible - aujourdhui.weekday()) % 7
    if ecart_jours == 0:
        ecart_jours = 7
    date_cible = aujourdhui + timedelta(days=ecart_jours)
    return date_cible.isoformat()


def vider_tables(curseur):
    """
    Supprime les données existantes dans l'ordre inverse des clés étrangères
    afin de pouvoir relancer seed.py autant de fois que voulu (idempotence).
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

    # Remet les compteurs AUTOINCREMENT à 1 pour garder des IDs prévisibles
    curseur.execute("DELETE FROM sqlite_sequence")


def creer_utilisateur_complet(curseur, nom, email, mot_de_passe, role, **details):
    """
    Insère un utilisateur selon le schéma d'héritage (Class Table Inheritance) :
    1. Création dans la table mère `utilisateur`.
    2. Création dans la table fille correspondante (`administrateur`, `enseignant` ou `etudiant`).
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
            (id_utilisateur, details.get("departement", "Général")),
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


def creer_filieres_et_groupes(curseur) -> dict:
    """
    Crée les 4 filières demandées ainsi que 2 groupes par filière.
    Retourne un dictionnaire {nom_groupe: id_groupe}.
    """
    # Effectifs variés pour tester l'attribution automatique de la plus petite salle adaptée
    filieres_avec_groupes = [
        (
            "Ingénierie des Données (ID)",
            [("ID-G1", 32), ("ID-G2", 28)],
        ),
        (
            "Ingénierie des Données et Intelligence Artificielle (IDAI)",
            [("IDAI-G1", 34), ("IDAI-G2", 26)],
        ),
        (
            "Génie Industriel (GI)",
            [("GI-G1", 48), ("GI-G2", 30)],
        ),
        (
            "Génie Énergétique (GE)",
            [("GE-G1", 42), ("GE-G2", 25)],
        ),
    ]

    ids_groupes = {}
    for nom_filiere, groupes in filieres_avec_groupes:
        curseur.execute(
            "INSERT INTO filiere (nom) VALUES (?)",
            (nom_filiere,),
        )
        id_filiere = curseur.lastrowid

        for nom_groupe, effectif in groupes:
            curseur.execute(
                "INSERT INTO groupe (nom, effectif, id_filiere) VALUES (?, ?, ?)",
                (nom_groupe, effectif, id_filiere),
            )
            ids_groupes[nom_groupe] = curseur.lastrowid

    return ids_groupes


def creer_salles(curseur) -> dict:
    """
    Crée des amphis, salles de cours et laboratoires avec capacités et équipements variés.
    Retourne un dictionnaire {nom_salle: id_salle}.
    """
    # Les capacités des labos couvrent les plus grands groupes de chaque filière
    # afin que chaque séance de TP puisse trouver une salle compatible.
    salles_data = [
        ("Amphi A", "amphi", 120, "projecteur,micro"),
        ("Amphi B", "amphi", 100, "projecteur,micro,tableau_interactif"),
        ("Salle 101", "salle", 35, "projecteur"),
        ("Salle 102", "salle", 30, "projecteur"),
        ("Salle 103", "salle", 55, "projecteur,tableau_interactif"),
        ("Salle 104", "salle", 50, "projecteur"),
        ("Salle 201", "salle", 40, "projecteur,tableau_interactif"),
        ("Labo Info 1", "labo", 36, "projecteur,ordinateurs"),
        ("Labo Info 2", "labo", 30, "projecteur,ordinateurs"),
        ("Labo Industriel", "labo", 50, "projecteur,ordinateurs,atelier_industriel"),
        ("Labo Énergétique", "labo", 45, "projecteur,banc_thermique"),
    ]

    ids_salles = {}
    for nom, type_salle, capacite, equipements in salles_data:
        curseur.execute(
            "INSERT INTO salle (nom, type, capacite, equipements) VALUES (?, ?, ?, ?)",
            (nom, type_salle, capacite, equipements),
        )
        ids_salles[nom] = curseur.lastrowid

    return ids_salles


def creer_utilisateurs(curseur, ids_groupes: dict) -> dict:
    """
    Crée 1 administrateur, 8 enseignants génériques (2 par filière)
    et 2 étudiants génériques par groupe (16 étudiants au total).
    Retourne un dictionnaire {cle_prof: id_enseignant}.
    """
    # 1. Administrateur principal
    creer_utilisateur_complet(
        curseur,
        nom="Admin Principal",
        email="admin@fstt.ac.ma",
        mot_de_passe="admin123",
        role="admin",
        poste="Chef de scolarité",
    )

    # 2. Enseignants génériques (2 par département / filière)
    departements_enseignants = [
        ("prof1", "Enseignant 1", "Ingénierie des Données"),
        ("prof2", "Enseignant 2", "Ingénierie des Données"),
        ("prof3", "Enseignant 3", "Intelligence Artificielle"),
        ("prof4", "Enseignant 4", "Intelligence Artificielle"),
        ("prof5", "Enseignant 5", "Génie Industriel"),
        ("prof6", "Enseignant 6", "Génie Industriel"),
        ("prof7", "Enseignant 7", "Génie Énergétique"),
        ("prof8", "Enseignant 8", "Génie Énergétique"),
    ]

    ids_enseignants = {}
    for cle_prof, nom_prof, departement in departements_enseignants:
        id_prof = creer_utilisateur_complet(
            curseur,
            nom=nom_prof,
            email=f"{cle_prof}@fstt.ac.ma",
            mot_de_passe="prof123",
            role="enseignant",
            departement=departement,
        )
        ids_enseignants[cle_prof] = id_prof

    # 3. Étudiants génériques : 2 étudiants rattachés à chacun des 8 groupes
    compteur_etudiant = 1
    for nom_groupe, id_groupe in ids_groupes.items():
        for _ in range(2):
            num_apogee = f"2026{compteur_etudiant:04d}"
            creer_utilisateur_complet(
                curseur,
                nom=f"Etudiant {compteur_etudiant} ({nom_groupe})",
                email=f"etudiant{compteur_etudiant}@etu.fstt.ac.ma",
                mot_de_passe="etu123",
                role="etudiant",
                num_apogee=num_apogee,
                id_groupe=id_groupe,
            )
            compteur_etudiant += 1

    return ids_enseignants


def creer_seances(curseur, ids_enseignants: dict, ids_groupes: dict) -> int:
    """
    Insère les séances à planifier (jour, creneau et id_salle laissés à NULL
    pour que le générateur automatique puisse construire l'emploi du temps).
    """
    seances_a_planifier = [
        # --- Filière ID ---
        ("Python pour la Data Science", "cours", "prof1", "ID-G1", "projecteur"),
        ("Python pour la Data Science", "tp", "prof1", "ID-G1", "ordinateurs"),
        ("Bases de Données SQL", "cours", "prof2", "ID-G1", "projecteur"),
        ("Bases de Données SQL", "tp", "prof2", "ID-G1", "ordinateurs"),
        ("Python pour la Data Science", "cours", "prof1", "ID-G2", "projecteur"),
        ("Python pour la Data Science", "tp", "prof1", "ID-G2", "ordinateurs"),
        ("Statistiques Appliquées", "td", "prof2", "ID-G2", "projecteur"),
        ("Bases de Données SQL", "tp", "prof2", "ID-G2", "ordinateurs"),
        # --- Filière IDAI ---
        ("Machine Learning", "cours", "prof3", "IDAI-G1", "projecteur"),
        ("Machine Learning", "tp", "prof3", "IDAI-G1", "ordinateurs"),
        ("Deep Learning", "cours", "prof4", "IDAI-G1", "projecteur"),
        ("Deep Learning", "tp", "prof4", "IDAI-G1", "ordinateurs"),
        ("Machine Learning", "cours", "prof3", "IDAI-G2", "projecteur"),
        ("Machine Learning", "tp", "prof3", "IDAI-G2", "ordinateurs"),
        ("Traitement du Langage Naturel", "td", "prof4", "IDAI-G2", "projecteur"),
        ("Deep Learning", "tp", "prof4", "IDAI-G2", "ordinateurs"),
        # --- Filière Génie Industriel (GI) ---
        ("Gestion de Production", "cours", "prof5", "GI-G1", "projecteur"),
        ("Simulation Industrielle", "tp", "prof5", "GI-G1", "atelier_industriel"),
        ("Recherche Opérationnelle", "cours", "prof6", "GI-G1", "projecteur"),
        ("Recherche Opérationnelle", "td", "prof6", "GI-G1", "projecteur"),
        ("Gestion de Production", "cours", "prof5", "GI-G2", "projecteur"),
        ("Simulation Industrielle", "tp", "prof5", "GI-G2", "atelier_industriel"),
        ("Qualité et Fiabilité", "td", "prof6", "GI-G2", "projecteur"),
        ("Contrôle Qualité", "tp", "prof6", "GI-G2", "ordinateurs"),
        # --- Filière Génie Énergétique (GE) ---
        ("Thermodynamique Appliquée", "cours", "prof7", "GE-G1", "projecteur"),
        ("Thermodynamique Appliquée", "tp", "prof7", "GE-G1", "banc_thermique"),
        ("Énergies Renouvelables", "cours", "prof8", "GE-G1", "projecteur"),
        ("Énergies Renouvelables", "td", "prof8", "GE-G1", "projecteur"),
        ("Thermodynamique Appliquée", "cours", "prof7", "GE-G2", "projecteur"),
        ("Thermodynamique Appliquée", "tp", "prof7", "GE-G2", "banc_thermique"),
        ("Transferts Thermiques", "td", "prof8", "GE-G2", "projecteur"),
        ("Systèmes Photovoltaïques", "tp", "prof8", "GE-G2", "banc_thermique"),
    ]

    for matiere, type_seance, cle_prof, nom_groupe, equipement in seances_a_planifier:
        curseur.execute(
            """
            INSERT INTO seance (
                matiere, type, jour, creneau,
                id_enseignant, id_groupe, id_salle, equipement_requis
            )
            VALUES (?, ?, NULL, NULL, ?, ?, NULL, ?)
            """,
            (
                matiere,
                type_seance,
                ids_enseignants[cle_prof],
                ids_groupes[nom_groupe],
                equipement,
            ),
        )

    return len(seances_a_planifier)


def creer_contraintes_et_reservations(curseur, ids_enseignants: dict, ids_salles: dict):
    """
    Ajoute des créneaux bloqués globaux, quelques indisponibilités enseignants
    et des demandes de réservation (validée et en attente) pour tester les conflits.
    """
    # 1. Créneaux bloqués pour tout l'établissement
    creneaux_bloques = [
        ("Vendredi", 2, "Pause du vendredi (12:30 - 14:00)"),
        ("Mercredi", 4, "Activités culturelles et sportives (16:00 - 17:30)"),
        ("Jeudi", 4, "Réunion pédagogique hebdomadaire (16:00 - 17:30)"),
    ]
    for jour, creneau, motif in creneaux_bloques:
        curseur.execute(
            "INSERT INTO creneau_bloque (jour, creneau, motif) VALUES (?, ?, ?)",
            (jour, creneau, motif),
        )

    # 2. Indisponibilités d'enseignants (creneau=None signifie toute la journée)
    indisponibilites = [
        ("prof1", prochain_jour_ouvrable(0), 0, "Réunion de département"),
        ("prof5", prochain_jour_ouvrable(1), None, "Mission entreprise (journée complète)"),
        ("prof7", prochain_jour_ouvrable(3), 1, "Encadrement PFE"),
    ]
    for cle_prof, date_iso, creneau, motif in indisponibilites:
        curseur.execute(
            """
            INSERT INTO indisponibilite (id_enseignant, date, creneau, motif)
            VALUES (?, ?, ?, ?)
            """,
            (ids_enseignants[cle_prof], date_iso, creneau, motif),
        )

    # 3. Réservations de salles (sur des créneaux non bloqués et dates futures)
    reservations = [
        ("prof2", "Amphi A", prochain_jour_ouvrable(1), 3, "Conférence Data Engineering", "validee"),
        ("prof3", "Salle 103", prochain_jour_ouvrable(2), 2, "Séminaire Intelligence Artificielle", "en_attente"),
        ("prof8", "Salle 201", prochain_jour_ouvrable(4), 3, "Présentation projets énergétiques", "en_attente"),
    ]
    for cle_prof, nom_salle, date_iso, creneau, motif, statut in reservations:
        curseur.execute(
            """
            INSERT INTO reservation (id_enseignant, id_salle, date, creneau, motif, statut)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                ids_enseignants[cle_prof],
                ids_salles[nom_salle],
                date_iso,
                creneau,
                motif,
                statut,
            ),
        )


def seed_db():
    """Crée les tables si nécessaire et insère tout le jeu de données de démonstration."""
    init_db()
    connexion = get_connection()

    try:
        curseur = connexion.cursor()
        vider_tables(curseur)

        # Ordre d'insertion : tables parents avant tables enfants (clés étrangères)
        ids_groupes = creer_filieres_et_groupes(curseur)
        ids_salles = creer_salles(curseur)
        ids_enseignants = creer_utilisateurs(curseur, ids_groupes)
        nb_seances = creer_seances(curseur, ids_enseignants, ids_groupes)
        creer_contraintes_et_reservations(curseur, ids_enseignants, ids_salles)

        connexion.commit()
        print("Base de données remplie avec succès :")
        print("  - 4 filières (ID, IDAI, Génie Industriel, Génie Énergétique)")
        print(f"  - {len(ids_groupes)} groupes, {len(ids_salles)} salles")
        print(f"  - 1 admin, {len(ids_enseignants)} enseignants, 16 étudiants")
        print(f"  - {nb_seances} séances à planifier, 3 créneaux bloqués, 3 indisponibilités, 3 réservations")
        print("\nComptes de test :")
        print("  - Admin      : admin@fstt.ac.ma            / admin123")
        print("  - Enseignant : prof1@fstt.ac.ma .. prof8@  / prof123")
        print("  - Étudiant   : etudiant1@etu.fstt.ac.ma .. / etu123")

    except Exception as erreur:
        connexion.rollback()
        print("Erreur lors du remplissage (seed) :", erreur)
        raise

    finally:
        connexion.close()


if __name__ == "__main__":
    seed_db()
