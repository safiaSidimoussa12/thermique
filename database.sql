
-- ============================================================

-- Zone climatique
CREATE TABLE IF NOT EXISTS zone_climatique (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nomZoneClimatique VARCHAR(100) NOT NULL
);

-- Source d'énergie
CREATE TABLE IF NOT EXISTS source_energie (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nomSource VARCHAR(100) NOT NULL,
    etatSource VARCHAR(50),
    caracteristiques VARCHAR(200)
);

-- Bâtiment
CREATE TABLE IF NOT EXISTS batiment (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    codeBatiment VARCHAR(50) UNIQUE NOT NULL,
    adresseBatiment VARCHAR(200) NOT NULL,
    coordonneesGeographiques VARCHAR(100),
    typeBatiment VARCHAR(50) NOT NULL,
    surface FLOAT NOT NULL,
    volume FLOAT NOT NULL,
    anneeConstruction INTEGER,
    nombreNiveaux INTEGER,
    nombreOccupants INTEGER,
    zoneClimatique_id INTEGER REFERENCES zone_climatique(id),
    sourceEnergie_id INTEGER REFERENCES source_energie(id)
);

-- Mur
CREATE TABLE IF NOT EXISTS mur (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    numeroMur VARCHAR(20) NOT NULL,
    longueurMur FLOAT NOT NULL,
    hauteurMur FLOAT NOT NULL,
    etatMur VARCHAR(50),
    kMur FLOAT NOT NULL,
    typeMur VARCHAR(100),
    batiment_id INTEGER NOT NULL REFERENCES batiment(id)
);

-- Ouvrant
CREATE TABLE IF NOT EXISTS ouvrant (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    numeroOuvrant VARCHAR(20) NOT NULL,
    surfaceOuvrant FLOAT NOT NULL,
    kOuvrant FLOAT NOT NULL,
    etatOuvrant VARCHAR(50),
    typeOuvrant VARCHAR(100),
    batiment_id INTEGER NOT NULL REFERENCES batiment(id)
);

-- Plancher
CREATE TABLE IF NOT EXISTS plancher (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    numeroPlancher VARCHAR(20) NOT NULL,
    etatPlancher VARCHAR(50),
    surfacePlancher FLOAT NOT NULL,
    kPlancher FLOAT NOT NULL,
    typePlancher VARCHAR(100),
    batiment_id INTEGER NOT NULL REFERENCES batiment(id)
);

-- Toiture
CREATE TABLE IF NOT EXISTS toiture (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    numeroToiture VARCHAR(20) NOT NULL,
    typeToiture VARCHAR(100),
    etatToiture VARCHAR(50),
    surfaceToit FLOAT NOT NULL,
    kToiture FLOAT NOT NULL,
    batiment_id INTEGER NOT NULL REFERENCES batiment(id)
);

-- ── Données de référence ──────────────────────────────────────
INSERT INTO zone_climatique (nomZoneClimatique) VALUES
    ('Zone H1a (Nord, Île-de-France)'),
    ('Zone H1b (Nord-Est)'),
    ('Zone H1c (Centre-Ouest)'),
    ('Zone H2a (Bretagne)'),
    ('Zone H2b (Val de Loire)'),
    ('Zone H2c (Sud-Ouest)'),
    ('Zone H2d (Méditerranée)'),
    ('Zone H3 (Corse, DOM)');

INSERT INTO source_energie (nomSource, etatSource, caracteristiques) VALUES
    ('Gaz naturel', 'Actif', 'Chaudière à condensation'),
    ('Électricité', 'Actif', 'Pompe à chaleur'),
    ('Fioul', 'Actif', 'Chaudière fioul'),
    ('Bois/Biomasse', 'Actif', 'Poêle à granulés'),
    ('Solaire thermique', 'Actif', 'Panneaux solaires'),
    ('Réseau de chaleur', 'Actif', 'Chauffage urbain');

-- ── Exemple de bâtiment (données de test) ────────────────────
INSERT INTO batiment VALUES
    (1,'BAT-2024-ECO','10 Rue de la Paix, Alger','36.7538, 3.0588',
     'École',350,1050,1998,3,280,1,1);

INSERT INTO mur VALUES
    (1,'MUR-01',10,3,'Bon état',1.2,'Mur double paroi sans isolation',1),
    (2,'MUR-02',8,3,'État moyen',0.4,'Mur double paroi avec isolation',1);

INSERT INTO ouvrant VALUES
    (1,'OUV-01',1.5,2.1,'Bon état','Fenêtre double vitrage standard',1),
    (2,'OUV-02',2.0,5.8,'À rénover','Fenêtre simple vitrage',1);

INSERT INTO plancher VALUES
    (1,'PLA-01','Bon état',350,0.3,'Plancher béton avec isolation',1);

INSERT INTO toiture VALUES
    (1,'TOI-01','Toiture inclinée avec isolation','Bon état',350,0.2,1);
