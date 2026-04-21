CREATE TABLE specialite (
    id_specialite SERIAL PRIMARY KEY,
    code_specialite VARCHAR(20)  UNIQUE NOT NULL,
    nom_specialite VARCHAR(100) NOT NULL
);

CREATE TABLE etudiant (
    id_etudiant SERIAL PRIMARY KEY,
    code_etudiant VARCHAR(20) UNIQUE NOT NULL,
    nom_etudiant VARCHAR(50) NOT NULL,
    prenom_etudiant VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    niveau VARCHAR(20) NOT NULL,
    id_specialite INT NOT NULL,
    CONSTRAINT fk_specialite_etudiant
    FOREIGN KEY (id_specialite) REFERENCES specialite(id_specialite)
);

CREATE TABLE professeur (
    id_professeur SERIAL PRIMARY KEY,
    nom_professeur VARCHAR(50) NOT NULL,
    prenom_professeur VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    id_specialite INT NOT NULL,
    CONSTRAINT fk_specialite_professeur
    FOREIGN KEY (id_specialite) REFERENCES specialite(id_specialite)
);

CREATE TABLE cours (
    id_cours SERIAL PRIMARY KEY,
    code_cours VARCHAR(20) UNIQUE NOT NULL,
    nom_cours VARCHAR(100) NOT NULL,
    credits INT NOT NULL,
    id_professeur INT NOT NULL,
    CONSTRAINT fk_cours_professeur
    FOREIGN KEY (id_professeur) REFERENCES professeur(id_professeur)
);

CREATE TABLE inscription (
    id_inscription SERIAL PRIMARY KEY,
    id_etudiant INT NOT NULL,
    id_cours INT NOT NULL,
    trimestre VARCHAR(20) NOT NULL,
    note_finale NUMERIC(5,2),
    CONSTRAINT fk_inscription_etudiant
    FOREIGN KEY (id_etudiant) REFERENCES etudiant(id_etudiant),
    CONSTRAINT fk_inscription_cours
    FOREIGN KEY (id_cours) REFERENCES cours(id_cours)
);