from datetime import datetime
from demo_flask_oracle_app.app.models.database import db
class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    registration_date = db.Column(db.DateTime, default=datetime.utcnow)

    tickets = db.relationship('Bilet', backref='user', lazy=True)

class Festival(db.Model):
    __tablename__ = 'festivaluri'
    id = db.Column(db.Integer, primary_key=True)
    nume = db.Column(db.String(255), nullable=False)
    data_inceput = db.Column(db.Date)
    data_sfarsit = db.Column(db.Date)

    # Relații
    bilete = db.relationship('Bilet', backref='festival', lazy=True)
    locatii = db.relationship('Locatie', secondary='festival_locatie', backref='festivaluri')
    artisti = db.relationship('Artist', secondary='festival_artist', backref='festivaluri')

class Locatie(db.Model):
    __tablename__ = 'locatii'
    id = db.Column(db.Integer, primary_key=True)
    nume = db.Column(db.String(255), nullable=False)
    oras = db.Column(db.String(255), nullable=False)
    capacitate = db.Column(db.Integer)

class Artist(db.Model):
    __tablename__ = 'artisti'
    id = db.Column(db.Integer, primary_key=True)
    nume = db.Column(db.String(255), nullable=False)
    gen_muzical = db.Column(db.String(255))

class Bilet(db.Model):
    __tablename__ = 'bilete'
    id = db.Column(db.Integer, primary_key=True)
    nume_client = db.Column(db.String(255), nullable=False)
    prenume_client = db.Column(db.String(255), nullable=False)
    festival_id = db.Column(db.Integer, db.ForeignKey('festivaluri.id'), nullable=False)
    locatie_id = db.Column(db.Integer, db.ForeignKey('locatii.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    data_cumparare = db.Column(db.DateTime, default=datetime.utcnow)
    categorie_id = db.Column(db.Integer, db.ForeignKey('bilet_categorii.id'), nullable=True)
    categorie = db.relationship('BiletCategorie')

    locatie = db.relationship('Locatie')

class BiletCategorie(db.Model):
    __tablename__ = 'bilet_categorii'
    id = db.Column(db.Integer, primary_key=True)
    nume = db.Column(db.String(50), nullable=False)
    pret = db.Column(db.Float, nullable=False)
    festival_id = db.Column(db.Integer, db.ForeignKey('festivaluri.id'), nullable=False)
    festival = db.relationship('Festival', backref=db.backref('categorii_bilete', lazy=True))

# Tabele de legatura
festival_artist = db.Table(
    'festival_artist',
    db.Column('festival_id', db.Integer, db.ForeignKey('festivaluri.id'), primary_key=True),
    db.Column('artist_id', db.Integer, db.ForeignKey('artisti.id'), primary_key=True)
)

festival_locatie = db.Table(
    'festival_locatie',
    db.Column('festival_id', db.Integer, db.ForeignKey('festivaluri.id'), primary_key=True),
    db.Column('locatie_id', db.Integer, db.ForeignKey('locatii.id'), primary_key=True)
)
