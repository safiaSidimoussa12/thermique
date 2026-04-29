from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from models import db, Batiment, Mur, Ouvrant, Plancher, Toiture, ZoneClimatique, SourceEnergie
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'thermique-sia-2026-secret'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///thermique.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

def init_db():
    with app.app_context():
        db.create_all()
        # Seed zones climatiques
        if ZoneClimatique.query.count() == 0:
            zones = ['Zone H1a (Nord, Île-de-France)', 'Zone H1b (Nord-Est)', 'Zone H1c (Centre-Ouest)',
                     'Zone H2a (Bretagne)', 'Zone H2b (Val de Loire)', 'Zone H2c (Sud-Ouest)',
                     'Zone H2d (Méditerranée)', 'Zone H3 (Corse, DOM)']
            for z in zones:
                db.session.add(ZoneClimatique(nomZoneClimatique=z))
        # Seed sources d'énergie
        if SourceEnergie.query.count() == 0:
            sources = [
                ('Gaz naturel', 'Actif', 'Chaudière à condensation'),
                ('Électricité', 'Actif', 'Pompe à chaleur'),
                ('Fioul', 'Actif', 'Chaudière fioul'),
                ('Bois/Biomasse', 'Actif', 'Poêle à granulés'),
                ('Solaire thermique', 'Actif', 'Panneaux solaires'),
                ('Réseau de chaleur', 'Actif', 'Chauffage urbain'),
            ]
            for nom, etat, carac in sources:
                db.session.add(SourceEnergie(nomSource=nom, etatSource=etat, caracteristiques=carac))
        db.session.commit()

# ── Routes ──────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    batiments = Batiment.query.all()
    return render_template('index.html', batiments=batiments)

@app.route('/batiment/new', methods=['GET', 'POST'])
def new_batiment():
    zones = ZoneClimatique.query.all()
    sources = SourceEnergie.query.all()
    if request.method == 'POST':
        b = Batiment(
            codeBatiment=request.form['codeBatiment'],
            adresseBatiment=request.form['adresseBatiment'],
            coordonneesGeographiques=request.form.get('coordonneesGeographiques', ''),
            typeBatiment=request.form['typeBatiment'],
            surface=float(request.form['surface']),
            volume=float(request.form['volume']),
            anneeConstruction=int(request.form['anneeConstruction']),
            nombreNiveaux=int(request.form['nombreNiveaux']),
            nombreOccupants=int(request.form['nombreOccupants']),
            zoneClimatique_id=int(request.form['zone_id']),
            sourceEnergie_id=int(request.form['source_id'])
        )
        db.session.add(b)
        db.session.commit()
        flash('Bâtiment créé avec succès !', 'success')
        return redirect(url_for('batiment_detail', id=b.id))
    return render_template('batiment_form.html', zones=zones, sources=sources)

@app.route('/batiment/<int:id>')
def batiment_detail(id):
    b = Batiment.query.get_or_404(id)
    result = b.calculerDeperdition()
    return render_template('batiment_detail.html', batiment=b, result=result)

@app.route('/batiment/<int:id>/delete', methods=['POST'])
def delete_batiment(id):
    b = Batiment.query.get_or_404(id)
    db.session.delete(b)
    db.session.commit()
    flash('Bâtiment supprimé.', 'info')
    return redirect(url_for('index'))

# ── Mur ─────────────────────────────────────────────────────────────────────
MUR_TYPES = {
    'Mur double paroi avec isolation': 0.40,
    'Mur double paroi sans isolation': 1.20,
    'Mur béton armé 20cm': 3.10,
    'Mur brique creuse 20cm': 1.50,
    'Mur brique pleine 22cm': 2.00,
    'Mur ossature bois isolé': 0.30,
    'Mur pierre 50cm': 1.80,
}

OUVRANT_TYPES = {
    'Fenêtre double vitrage argon': 1.40,
    'Fenêtre double vitrage standard': 2.10,
    'Fenêtre simple vitrage': 5.80,
    'Porte d\'entrée isolée': 1.50,
    'Porte d\'entrée standard': 3.00,
    'Porte-fenêtre double vitrage': 2.00,
    'Velux double vitrage': 1.60,
}

PLANCHER_TYPES = {
    'Plancher béton avec isolation': 0.30,
    'Plancher béton sans isolation': 2.50,
    'Plancher bois isolé': 0.40,
    'Plancher parquet sur béton': 0.50,
    'Plancher dalle flottante': 0.35,
    'Plancher terre-plein isolé': 0.25,
}

TOITURE_TYPES = {
    'Toiture terrasse isolée': 0.25,
    'Toiture inclinée avec isolation': 0.20,
    'Toiture inclinée sans isolation': 2.00,
    'Toiture plate non isolée': 3.50,
    'Charpente bois avec laine de verre': 0.22,
    'Toiture végétalisée': 0.18,
}

@app.route('/batiment/<int:id>/mur/add', methods=['GET', 'POST'])
def add_mur(id):
    b = Batiment.query.get_or_404(id)
    if request.method == 'POST':
        type_mur = request.form['typeMur']
        k = MUR_TYPES.get(type_mur, float(request.form.get('kMur', 1.0)))
        m = Mur(
            numeroMur=request.form['numeroMur'],
            longueurMur=float(request.form['longueurMur']),
            hauteurMur=float(request.form['hauteurMur']),
            etatMur=request.form['etatMur'],
            kMur=k,
            typeMur=type_mur,
            batiment_id=id
        )
        db.session.add(m)
        db.session.commit()
        flash('Mur ajouté.', 'success')
        return redirect(url_for('batiment_detail', id=id))
    return render_template('add_element.html', batiment=b, element='mur',
                           types=MUR_TYPES, title='Ajouter un Mur')

@app.route('/batiment/<int:id>/ouvrant/add', methods=['GET', 'POST'])
def add_ouvrant(id):
    b = Batiment.query.get_or_404(id)
    if request.method == 'POST':
        type_ouv = request.form['typeOuvrant']
        k = OUVRANT_TYPES.get(type_ouv, float(request.form.get('kOuvrant', 1.0)))
        o = Ouvrant(
            numeroOuvrant=request.form['numeroOuvrant'],
            surfaceOuvrant=float(request.form['surfaceOuvrant']),
            kOuvrant=k,
            etatOuvrant=request.form['etatOuvrant'],
            typeOuvrant=type_ouv,
            batiment_id=id
        )
        db.session.add(o)
        db.session.commit()
        flash('Ouvrant ajouté.', 'success')
        return redirect(url_for('batiment_detail', id=id))
    return render_template('add_element.html', batiment=b, element='ouvrant',
                           types=OUVRANT_TYPES, title='Ajouter un Ouvrant')

@app.route('/batiment/<int:id>/plancher/add', methods=['GET', 'POST'])
def add_plancher(id):
    b = Batiment.query.get_or_404(id)
    if request.method == 'POST':
        type_pl = request.form['typePlancher']
        k = PLANCHER_TYPES.get(type_pl, float(request.form.get('kPlancher', 1.0)))
        p = Plancher(
            numeroPlancher=request.form['numeroPlancher'],
            etatPlancher=request.form['etatPlancher'],
            surfacePlancher=float(request.form['surfacePlancher']),
            kPlancher=k,
            typePlancher=type_pl,
            batiment_id=id
        )
        db.session.add(p)
        db.session.commit()
        flash('Plancher ajouté.', 'success')
        return redirect(url_for('batiment_detail', id=id))
    return render_template('add_element.html', batiment=b, element='plancher',
                           types=PLANCHER_TYPES, title='Ajouter un Plancher')

@app.route('/batiment/<int:id>/toiture/add', methods=['GET', 'POST'])
def add_toiture(id):
    b = Batiment.query.get_or_404(id)
    if request.method == 'POST':
        type_t = request.form['typeToiture']
        k = TOITURE_TYPES.get(type_t, float(request.form.get('kToiture', 1.0)))
        t = Toiture(
            numeroToiture=request.form['numeroToiture'],
            typeToiture=type_t,
            etatToiture=request.form['etatToiture'],
            surfaceToit=float(request.form['surfaceToit']),
            kToiture=k,
            batiment_id=id
        )
        db.session.add(t)
        db.session.commit()
        flash('Toiture ajoutée.', 'success')
        return redirect(url_for('batiment_detail', id=id))
    return render_template('add_element.html', batiment=b, element='toiture',
                           types=TOITURE_TYPES, title='Ajouter une Toiture')

# ── Delete elements ──────────────────────────────────────────────────────────
@app.route('/mur/<int:id>/delete', methods=['POST'])
def delete_mur(id):
    m = Mur.query.get_or_404(id)
    bid = m.batiment_id
    db.session.delete(m)
    db.session.commit()
    return redirect(url_for('batiment_detail', id=bid))

@app.route('/ouvrant/<int:id>/delete', methods=['POST'])
def delete_ouvrant(id):
    o = Ouvrant.query.get_or_404(id)
    bid = o.batiment_id
    db.session.delete(o)
    db.session.commit()
    return redirect(url_for('batiment_detail', id=bid))

@app.route('/plancher/<int:id>/delete', methods=['POST'])
def delete_plancher(id):
    p = Plancher.query.get_or_404(id)
    bid = p.batiment_id
    db.session.delete(p)
    db.session.commit()
    return redirect(url_for('batiment_detail', id=bid))

@app.route('/toiture/<int:id>/delete', methods=['POST'])
def delete_toiture(id):
    t = Toiture.query.get_or_404(id)
    bid = t.batiment_id
    db.session.delete(t)
    db.session.commit()
    return redirect(url_for('batiment_detail', id=bid))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
