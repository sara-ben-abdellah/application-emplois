# application-emplois
```mermaid
classDiagram
    class Utilisateur {
        +str id
        +str email
        -str password
        +str role
    }

    class Enseignant {
        +str nom
        +str departement
    }

    class Filliere {
        +str id
        +str nom
    }

    class Groupe {
        +str id
        +str nom
        +str filliere_id
    }

    %% Inheritance: Enseignant inherits from Utilisateur
    Utilisateur <|-- Enseignant

    %% Association: 1 Filliere has many (*) Groupes
    Filliere "1" --> "*" Groupe : contient
