-- Création du keyspace
CREATE KEYSPACE IF NOT EXISTS elearnx 
WITH replication = {
    'class': 'SimpleStrategy',
    'replication_factor': 1
};

USE elearnx;

-- Table tuteurs
CREATE TABLE IF NOT EXISTS tuteurs (
    id_tuteur UUID PRIMARY KEY,
    nom TEXT,
    email TEXT,
    specialite TEXT,
    date_inscription TIMESTAMP
);

-- Table apprenants
CREATE TABLE IF NOT EXISTS apprenants (
    id_apprenant UUID PRIMARY KEY,
    nom TEXT,
    email TEXT,
    niveau TEXT,
    date_inscription TIMESTAMP
);

-- Table cours
CREATE TABLE IF NOT EXISTS cours (
    id_cours UUID PRIMARY KEY,
    titre TEXT,
    categorie TEXT,
    description TEXT,
    id_tuteur UUID,
    date_creation TIMESTAMP,
    prix DECIMAL
);

-- Table videos
CREATE TABLE IF NOT EXISTS videos (
    id_video UUID PRIMARY KEY,
    titre TEXT,
    url TEXT,
    id_cours UUID,
    duree INT,  -- en minutes
    ordre INT
);

-- Table progression
CREATE TABLE IF NOT EXISTS progression (
    id_apprenant UUID,
    id_cours UUID,
    progression INT,
    date_maj TIMESTAMP,
    PRIMARY KEY (id_apprenant, id_cours)
);

-- Index pour recherche rapide
CREATE INDEX IF NOT EXISTS idx_cours_tuteur ON cours(id_tuteur);
CREATE INDEX IF NOT EXISTS idx_videos_cours ON videos(id_cours);
CREATE INDEX IF NOT EXISTS idx_cours_categorie ON cours(categorie);