-- ============================================================================
-- Script SQL d'initialisation pour MySQL 8.0 (TP7 - Persistance des données)
-- Références Cours : Slides 38-39 (LDD), Slides 45-46 (LMD), Slides 48-50
-- Références TP    : Exercices 4, 5, 6, 7, 8, 9, 10 (Slides 12 à 25)
-- ============================================================================

-- Exercice 4 : Création de la base de données (Cours Slide 39 / TP Slide 13)
CREATE DATABASE IF NOT EXISTS db_persons;

-- Exercice 5 : Consulter la liste des bases de données (TP Slide 15)
SHOW DATABASES;

-- Exercice 7 : Sélectionner la base de données db_persons (TP Slide 19)
USE db_persons;

-- Exercice 6 : Création de la table person (Cours Slide 39, 48 / TP Slide 17)
-- Clé primaire 'id' de type INT, 'nom' et 'prenom' en VARCHAR(20), 'points' en FLOAT
CREATE TABLE IF NOT EXISTS person (
    id INT PRIMARY KEY,
    nom VARCHAR(20),
    prenom VARCHAR(20),
    points FLOAT
);

-- Exercice 7 : Consulter la liste des tables (TP Slide 19)
SHOW TABLES;

-- Exercice 9 : Afficher la structure (schéma) de la table person (TP Slide 23)
DESCRIBE person;

-- Exercice 10 : CRUD sur la table person (Cours Slide 46 / TP Slide 25)
-- Insertion de données initiales (si la table est vide)
INSERT IGNORE INTO person (id, nom, prenom, points) VALUES
    (1, 'nom1', 'prenom1', 5),
    (2, 'nom2', 'prenom2', 10),
    (3, 'nom3', 'prenom3', 15);

-- Exercice 8 & 10 : Lire le contenu de la table person (Cours Slide 46, 50 / TP Slide 21, 25)
SELECT * FROM person;
