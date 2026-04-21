INSERT INTO specialite (code_specialite, nom_specialite) VALUES
('SEC', 'Sécurité informatique'),
('INF', 'Informatique'),
('IA', 'Intelligence artificielle'),
('TEL', 'Télécommunications');

INSERT INTO professeur (nom_professeur, prenom_professeur, email, id_specialite) VALUES
('Lachapelle', 'Isabelle', 'isabelle.lachapelle@uqo.ca', 1),
('Gauthier', 'Martin', 'martin.gauthier@uqo.ca', 2),
('Savard', 'Pierre', 'pierre.savard@uqo.ca', 3),
('DesLauriers', 'Lionel', 'lionel.deslauriers@uqo.ca', 4);

INSERT INTO cours (code_cours, nom_cours, credits, id_professeur) VALUES
('SEC6255', 'Introduction à la sécurité informatique', 3, 1),
('INF6201', 'Programmation orientée objet', 3, 2),
('IA6301', 'Fondements de l''intelligence artificielle', 3, 3),
('TEL6401', 'Technologies avancées en télécommunications', 3, 4);

INSERT INTO etudiant (code_etudiant, nom_etudiant, prenom_etudiant, email, niveau, id_specialite) VALUES
('HMS-H2026-001', 'Abidi', 'Hiba', 'hiba.abidi@uqo.ca', 'Master', 1),
('HMS-H2026-002', 'Bali', 'Sarah', 'sarah.bali@uqo.ca', 'Bachelor', 2),
('HMS-H2026-003', 'Menasria', 'Mohamed', 'mohamed.menasria@uqo.ca', 'Master', 3),
('HMS-H2026-004', 'Bergeron', 'Tania', 'tania.bergeron@uqo.ca', 'Bachelor', 4),
('HMS-H2026-005', 'Ozturk', 'Merve', 'merve.ozturk@uqo.ca', 'Master', 1);

INSERT INTO etudiant (code_etudiant, nom_etudiant, prenom_etudiant, email, niveau, id_specialite) VALUES
('HMS-H2026-006', 'Abidi', 'Lina', 'lina.abidi@uqo.ca', 'Bachelor', 2),
('HMS-H2026-007', 'Lee', 'Sarah', 'sarah.lee@uqo.ca', 'Master', 3);


INSERT INTO inscription (id_etudiant, id_cours, trimestre, note_finale) VALUES
(1, 1, 'Hiver 2026', 85.5),
(1, 2, 'Hiver 2026', 90.0),
(2, 2, 'Hiver 2026', 89.0),
(3, 3, 'Hiver 2026', 92.0),
(4, 4, 'Hiver 2026', 88.0),
(5, 1, 'Hiver 2026', 79.0);

INSERT INTO inscription (id_etudiant, id_cours, trimestre, note_finale) VALUES
(6, 2, 'Hiver 2026', 87.0),
(7, 3, 'Hiver 2026', 91.5);

