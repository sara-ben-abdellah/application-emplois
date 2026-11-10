## Diagramme de Classes

```mermaid
classDiagram
    class Utilisateur {
        +str id
        %% TODO 1: Add the shared 'nom' attribute here so child classes inherit it
        +str email
        -str password
        +str role
    }

    class Administrateur {
        +str poste
    }

    class Enseignant {
        +str departement
    }

    class Etudiant {
        +int num_apogee
        +str id_groupe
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
        +date date
        +time debut
        +time fin
        +str id_enseignant
        +str id_groupe
        %% TODO 2: Add the foreign key linking Seance to Salle here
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
