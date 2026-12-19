## Diagramme de Classes

```mermaid
classDiagram
    %% ===== MODÈLES : HIÉRARCHIE UTILISATEURS =====
    class Utilisateur {
        +int id
        +str nom
        +str email
        +str password
        +str role
        +hasher_mot_de_passe(mot_de_passe_clair)$ str
        +verifier_mot_de_passe(mot_de_passe_clair) bool
        +authentifier(email_saisi, mot_de_passe_clair)$ Utilisateur
        +save() int
        +getbyid(id_utilisateur)$ Utilisateur
        +getbyemail(email_utilisateur)$ Utilisateur
        +getall()$ list~Utilisateur~
        +delete(id_utilisateur)$ int
    }

    class Admin {
        +str poste
        +save() int
        +getbyid(id_utilisateur)$ Admin
        +getall()$ list~Admin~
    }

    class Enseignant {
        +str departement
        +save() int
        +getbyid(id_utilisateur)$ Enseignant
        +getall()$ list~Enseignant~
    }

    class Etudiant {
        +str num_apogee
        +int id_groupe
        +save() int
        +getbyid(id_utilisateur)$ Etudiant
        +getall()$ list~Etudiant~
    }

    %% ===== MODÈLES : STRUCTURE ACADÉMIQUE & RESSOURCES =====
    class Filiere {
        +int id
        +str nom
        +save() int
        +getbyid(id_filiere)$ Filiere
        +getall()$ list~Filiere~
        +delete(id_filiere)$ int
    }

    class Groupe {
        +int id
        +str nom
        +int effectif
        +int id_filiere
        +save() int
        +getbyid(id_group)$ Groupe
        +getall()$ list~Groupe~
        +delete(id_groupe)$ int
    }

    class Salle {
        +int id
        +str nom
        +str type_salle
        +int capacite
        +str equipements
        +save() int
        +getbyid(id_salle)$ Salle
        +getall()$ list~Salle~
        +delete(id_salle)$ int
    }

    %% ===== MODÈLES : PLANIFICATION & CONTRAINTES =====
    class Seance {
        +int id
        +str matiere
        +str type_seance
        +Optional~str~ jour
        +Optional~int~ creneau
        +int id_enseignant
        +int id_groupe
        +Optional~int~ id_salle
        +str equipement_requis
        +save() int
        +getbyid(id_seance)$ Seance
        +getall()$ list~Seance~
        +update() int
        +reinitialiser_emploi()$ int
        +delete(id_seance)$ int
    }

    class Reservation {
        +int id
        +int id_enseignant
        +int id_salle
        +str date
        +int creneau
        +str motif
        +str statut
        +save() int
        +getbyid(id_reservation)$ Reservation
        +getall()$ list~Reservation~
        +update_statut(nouveau_statut) int
        +delete(id_reservation)$ int
    }

    class Indisponibilite {
        +int id
        +int id_enseignant
        +str date
        +Optional~int~ creneau
        +str motif
        +save() int
        +getbyid(id_indisponibilite)$ Indisponibilite
        +getall()$ list~Indisponibilite~
        +delete(id_indisponibilite)$ int
    }

    class CreneauBloque {
        +int id
        +str jour
        +int creneau
        +str motif
        +save() int
        +getbyid(id_creneau)$ CreneauBloque
        +getall()$ list~CreneauBloque~
        +delete(id_creneau)$ int
    }

    %% ===== COUCHE SERVICES (MODULES MÉTIER) =====
    class conflict_checker {
        <<service>>
        +date_vers_jour(date_texte)$ Optional~str~
        +parser_equipements(texte_equipements)$ list~str~
        +verifier_conflits_seance(seance, salle, groupe, jour, creneau, ...)$ list~str~
        +verifier_conflits_reservation(id_enseignant, id_salle, date_texte, creneau, ...)$ list~str~
    }

    class generateur_emploi {
        <<service>>
        +trouver_meilleur_salle(seance, groupe, jour, creneau, ...)$ Optional~Salle~
        +genere_emploi_du_temps()$ tuple
        +signaler_indisponibilite(id_enseignant, date_texte, creneau, motif)$ tuple
        +planifier_seance_manuelle(seance, id_salle, jour, creneau)$ tuple
        +obtenir_statistiques()$ tuple
    }

    class reservations {
        <<service>>
        +enregistrer_demande(id_enseignant, id_salle, date_texte, creneau, motif)$ tuple
        +valider_reservation(id_reservation)$ tuple
        +rejeter_reservation(id_reservation)$ tuple
        +rechercher_salle_libres(date_texte, creneau, capacite_min, equipements_requis)$ list~Salle~
    }

    class export {
        <<service>>
        +exporter_statistiques_csv(nom_fichier)$ str
    }

    class qr_service {
        <<service>>
        +generer_qr(donnees, box_size, border)$ bytes
        +lire_champ(element, cle, defaut)$ Any
        +qr_emploi_groupe(groupe_nom, seances)$ str
    }

    %% ===== HÉRITAGE =====
    Utilisateur <|-- Admin
    Utilisateur <|-- Enseignant
    Utilisateur <|-- Etudiant

    %% ===== ASSOCIATIONS (CLÉS ÉTRANGÈRES EN BASE) =====
    Filiere "1" --> "*" Groupe : contient
    Groupe "1" --> "*" Etudiant : regroupe
    Groupe "1" --> "*" Seance : assiste
    Enseignant "1" --> "*" Seance : enseigne
    Salle "0..1" --> "*" Seance : héberge
    Enseignant "1" --> "*" Reservation : demande
    Salle "1" --> "*" Reservation : concerne
    Enseignant "1" --> "*" Indisponibilite : signale

    %% ===== DÉPENDANCES DE LA COUCHE SERVICES =====
    generateur_emploi ..> conflict_checker : utilise
    generateur_emploi ..> Seance : planifie
    generateur_emploi ..> Indisponibilite : enregistre
    reservations ..> conflict_checker : utilise
    reservations ..> Reservation : gère
    reservations ..> Salle : recherche
    export ..> generateur_emploi : lit statistiques
    qr_service ..> Seance : formate
```

### Notes de conception
- **Architecture en couches** :
  - `database/` : schéma SQLite (`db.py`) et données de démonstration (`seed.py`).
  - `models/` : 11 classes métier suivant le pattern **Active Record** (chaque classe encapsule ses attributs et ses opérations CRUD SQLite).
  - `services/` : 5 modules fonctionnels contenant la logique métier (détection de conflits, génération d'emploi du temps, gestion des réservations, export CSV, génération de QR codes).
  - `pages/` : interface utilisateur Streamlit (`login.py`, `admin.py`, `teacher.py`, `student.py`).
- **Héritage en base de données (Class Table Inheritance)** : une table mère `utilisateur` (`id`, `nom`, `email`, `password_hash`, `role`) et trois tables filles (`administrateur`, `enseignant`, `etudiant`) reliées par `id_utilisateur` avec `ON DELETE CASCADE`. En Python, la table `administrateur` correspond à la classe `Admin`.
- **Salle.type_salle** (colonne SQL `type`) : `amphi`, `salle` ou `labo`. **Salle.equipements** : chaîne séparée par des virgules (ex. `projecteur,ordinateurs`).
- **Seance** : représente à la fois une séance **à planifier** (`jour`, `creneau` et `id_salle` valent `None`) et une séance **planifiée** dans l'emploi du temps hebdomadaire sur 5 créneaux fixes (`0` = 09:00–10:30, `1` = 10:45–12:15, `2` = 12:30–14:00, `3` = 14:15–15:45, `4` = 16:00–17:30), du lundi au vendredi.
- **Reservation.date / Indisponibilite.date** : stockées en `str` au format ISO (`YYYY-MM-DD`).
- **Reservation.statut** : `en_attente`, `validee` ou `rejetee`.
- **Indisponibilite.creneau** : `None` signifie indisponible toute la journée.
- **CreneauBloque** : plage horaire (`jour`, `creneau`) interdite pour tout l'établissement (vérifiée par `conflict_checker`, sans clé étrangère directe vers les autres tables).
