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
        +ajouter_seance(seance)
        +modifier_seance(id_seance, nouvelles_donnees)
        +supprimer_seance(id_seance)
        +consulter_emploi_groupe(id_groupe)
        +consulter_emploi_enseignant(id_enseignant)
        +obtenir_statistiques()
    }

    class Enseignant {
        +str departement
        +consulter_emploi_enseignant(id_enseignant)
        +signaler_indisponibilite(id_enseignant, date, debut, fin)
    }

    class Etudiant {
        +int num_apogee
        +str id_groupe
        +consulter_emploi_groupe(id_groupe)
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

    class Seance {
        +str id
        +str matiere
        +str type
        +date date
        +time debut
        +time fin
        +str id_enseignant
        +str id_groupe
        +str id_salle
    }

    class Salle {
        +str id
        +str nom
        +int capacite
    }

    %% Héritage (Inheritance)
    Utilisateur <|-- Administrateur
    Utilisateur <|-- Enseignant
    Utilisateur <|-- Etudiant

    %% Associations
    Filliere "1" --> "*" Groupe : contient
    Groupe "1" --> "*" Etudiant : contient
    Groupe "1" --> "*" Seance : assiste
    Salle "1" --> "*" Seance : héberge
    Enseignant "1" --> "*" Seance : enseigner

