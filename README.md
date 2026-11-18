## Diagramme de Classes

```mermaid
classDiagram
    class Utilisateur {
        +str id
        +str nom
        +str email
        -str password
        +str role
    }

    class Administrateur {
        +str poste
        +generer_emploi_du_temps()
        +ajouter_seance(seance)
        +modifier_seance(id_seance, nouvelles_donnees)
        +supprimer_seance(id_seance)
        +valider_reservation(id_reservation)
        +rejeter_reservation(id_reservation)
        +consulter_emploi_groupe(id_groupe)
        +consulter_emploi_enseignant(id_enseignant)
        +obtenir_statistiques()
        +exporter_emploi(format)
    }

    class Enseignant {
        +str departement
        +consulter_emploi_enseignant(id_enseignant)
        +signaler_indisponibilite(date, creneau, motif)
        +demander_reservation(id_salle, date, creneau, motif)
        +rechercher_salle_libre(jour, creneau, capacite_min, equipement)
    }

    class Etudiant {
        +int num_apogee
        +str id_groupe
        +consulter_emploi_groupe(id_groupe)
        +rechercher_salle_libre(jour, creneau)
    }

    class Filliere {
        +str id
        +str nom
    }

    class Groupe {
        +str id
        +str nom
        +int effectif
        +str id_filliere
    }

    class Salle {
        +str id
        +str nom
        +str type
        +int capacite
        +str equipements
    }

    class Cours {
        +str id
        +str matiere
        +str type
        +str id_groupe
        +str id_enseignant
        +int nb_seances_par_semaine
        +str equipement_requis
    }

    class Seance {
        +str id
        +str id_cours
        +str matiere
        +str type
        +str jour
        +int creneau
        +str id_enseignant
        +str id_groupe
        +str id_salle
    }

    class Reservation {
        +str id
        +str id_enseignant
        +str id_salle
        +date date
        +int creneau
        +str motif
        +str statut
    }

    class Indisponibilite {
        +str id
        +str id_enseignant
        +date date
        +int creneau
        +str motif
    }

    class CreneauBloque {
        +str id
        +str jour
        +int creneau
        +str motif
    }

    %% Héritage (Inheritance)
    Utilisateur <|-- Administrateur
    Utilisateur <|-- Enseignant
    Utilisateur <|-- Etudiant

    %% Associations
    Filliere "1" --> "*" Groupe : contient
    Groupe "1" --> "*" Etudiant : contient
    Groupe "1" --> "*" Cours : suit
    Enseignant "1" --> "*" Cours : assure
    Cours "1" --> "*" Seance : planifié en
    Groupe "1" --> "*" Seance : assiste
    Salle "1" --> "*" Seance : héberge
    Enseignant "1" --> "*" Seance : enseigner
    Enseignant "1" --> "*" Reservation : demande
    Salle "1" --> "*" Reservation : concerne
    Administrateur "1" --> "*" Reservation : valide
    Enseignant "1" --> "*" Indisponibilite : signale
```

### Notes de conception
- **Héritage en base de données (Class Table Inheritance)** : une table mère `utilisateur` (id, nom, email, password_hash, role) et trois tables filles (`administrateur`, `enseignant`, `etudiant`) reliées par `id_utilisateur` avec `ON DELETE CASCADE`.
- **Salle.type** : `amphi`, `salle` ou `labo`. **Salle.equipements** : liste séparée par des virgules (ex. `projecteur,ordinateurs`).
- **Seance.jour / creneau** : emploi du temps hebdomadaire sur 5 créneaux fixes
  (0 = 09:00–10:30, 1 = 10:45–12:15, 2 = 12:30–14:00, 3 = 14:15–15:45, 4 = 16:00–17:30), du lundi au vendredi.
- **Cours** = les besoins à planifier (entrée du générateur) ; **Seance** = le résultat placé dans l'emploi du temps.
- **Reservation.statut** : `en_attente`, `validee` ou `rejetee`.
- **Indisponibilite.creneau** vide = indisponible toute la journée.
- **CreneauBloque** : plage horaire interdite pour tout le monde.