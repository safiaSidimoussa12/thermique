from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class ZoneClimatique(db.Model):
    __tablename__ = 'zone_climatique'
    id = db.Column(db.Integer, primary_key=True)
    nomZoneClimatique = db.Column(db.String(100), nullable=False)
    batiments = db.relationship('Batiment', backref='zone', lazy=True)

class SourceEnergie(db.Model):
    __tablename__ = 'source_energie'
    id = db.Column(db.Integer, primary_key=True)
    nomSource = db.Column(db.String(100), nullable=False)
    etatSource = db.Column(db.String(50))
    caracteristiques = db.Column(db.String(200))
    batiments = db.relationship('Batiment', backref='source', lazy=True)

class Batiment(db.Model):
    __tablename__ = 'batiment'
    id = db.Column(db.Integer, primary_key=True)
    codeBatiment = db.Column(db.String(50), unique=True, nullable=False)
    adresseBatiment = db.Column(db.String(200), nullable=False)
    coordonneesGeographiques = db.Column(db.String(100))
    typeBatiment = db.Column(db.String(50), nullable=False)
    surface = db.Column(db.Float, nullable=False)
    volume = db.Column(db.Float, nullable=False)
    anneeConstruction = db.Column(db.Integer)
    nombreNiveaux = db.Column(db.Integer)
    nombreOccupants = db.Column(db.Integer)
    zoneClimatique_id = db.Column(db.Integer, db.ForeignKey('zone_climatique.id'))
    sourceEnergie_id = db.Column(db.Integer, db.ForeignKey('source_energie.id'))

    murs = db.relationship('Mur', backref='batiment', lazy=True, cascade='all, delete-orphan')
    ouvrants = db.relationship('Ouvrant', backref='batiment', lazy=True, cascade='all, delete-orphan')
    planchers = db.relationship('Plancher', backref='batiment', lazy=True, cascade='all, delete-orphan')
    toitures = db.relationship('Toiture', backref='batiment', lazy=True, cascade='all, delete-orphan')

    def calculerDeperdition(self):
        dep_murs = sum(m.calculerDeperditionMur() for m in self.murs)
        dep_planchers = sum(p.calculerDeperditionPlancher() for p in self.planchers)
        dep_ouvrants = sum(o.calculerDeperditionOuvrant() for o in self.ouvrants)
        dep_toitures = sum(t.calculerDeperditionToiture() for t in self.toitures)
        total = dep_murs + dep_planchers + dep_ouvrants + dep_toitures
        consommation = (total / self.surface) if self.surface > 0 else 0
        classe = self._classifier(consommation)
        return {
            'dep_murs': round(dep_murs, 2),
            'dep_planchers': round(dep_planchers, 2),
            'dep_ouvrants': round(dep_ouvrants, 2),
            'dep_toitures': round(dep_toitures, 2),
            'total': round(total, 2),
            'consommation': round(consommation, 2),
            'classe': classe,
        }

    def _classifier(self, conso):
        if conso <= 70:   return 'A'
        if conso <= 110:  return 'B'
        if conso <= 180:  return 'C'
        if conso <= 250:  return 'D'
        if conso <= 330:  return 'E'
        if conso <= 420:  return 'F'
        return 'G'


class Mur(db.Model):
    __tablename__ = 'mur'
    id = db.Column(db.Integer, primary_key=True)
    numeroMur = db.Column(db.String(20), nullable=False)
    longueurMur = db.Column(db.Float, nullable=False)
    hauteurMur = db.Column(db.Float, nullable=False)
    etatMur = db.Column(db.String(50))
    kMur = db.Column(db.Float, nullable=False)
    typeMur = db.Column(db.String(100))
    batiment_id = db.Column(db.Integer, db.ForeignKey('batiment.id'), nullable=False)

    def calculerDeperditionMur(self):
        return self.longueurMur * self.hauteurMur * self.kMur


class Ouvrant(db.Model):
    __tablename__ = 'ouvrant'
    id = db.Column(db.Integer, primary_key=True)
    numeroOuvrant = db.Column(db.String(20), nullable=False)
    surfaceOuvrant = db.Column(db.Float, nullable=False)
    kOuvrant = db.Column(db.Float, nullable=False)
    etatOuvrant = db.Column(db.String(50))
    typeOuvrant = db.Column(db.String(100))
    batiment_id = db.Column(db.Integer, db.ForeignKey('batiment.id'), nullable=False)

    def calculerDeperditionOuvrant(self):
        return self.surfaceOuvrant * self.kOuvrant


class Plancher(db.Model):
    __tablename__ = 'plancher'
    id = db.Column(db.Integer, primary_key=True)
    numeroPlancher = db.Column(db.String(20), nullable=False)
    etatPlancher = db.Column(db.String(50))
    surfacePlancher = db.Column(db.Float, nullable=False)
    kPlancher = db.Column(db.Float, nullable=False)
    typePlancher = db.Column(db.String(100))
    batiment_id = db.Column(db.Integer, db.ForeignKey('batiment.id'), nullable=False)

    def calculerDeperditionPlancher(self):
        return self.surfacePlancher * self.kPlancher


class Toiture(db.Model):
    __tablename__ = 'toiture'
    id = db.Column(db.Integer, primary_key=True)
    numeroToiture = db.Column(db.String(20), nullable=False)
    typeToiture = db.Column(db.String(100))
    etatToiture = db.Column(db.String(50))
    surfaceToit = db.Column(db.Float, nullable=False)
    kToiture = db.Column(db.Float, nullable=False)
    batiment_id = db.Column(db.Integer, db.ForeignKey('batiment.id'), nullable=False)

    def calculerDeperditionToiture(self):
        return self.surfaceToit * self.kToiture
