from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, DateField, SelectField
from wtforms.fields.numeric import FloatField
from wtforms.validators import DataRequired, Email, Length
from wtforms_sqlalchemy.fields import QuerySelectField, QuerySelectMultipleField
from demo_flask_oracle_app.app.models.models import Artist, Locatie


class UserForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=50)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6, max=80)])
    submit = SubmitField('Sign Up')


def get_all_locations():
    return Locatie.query.all()


def get_all_artists():
    return Artist.query.all()


class FestivalForm(FlaskForm):
    nume = StringField('Nume', validators=[DataRequired()])
    data_inceput = DateField('Data început', validators=[DataRequired()])
    data_sfarsit = DateField('Data sfârșit', validators=[DataRequired()])
    artisti = QuerySelectMultipleField(
        'Artiști',
        query_factory=lambda: Artist.query.all(),
        get_label='nume',
        get_pk=lambda a: a.id
    )

    locatie = QuerySelectMultipleField(
        'Locații',
        query_factory=lambda: Locatie.query.all(),
        get_label='nume',
        get_pk=lambda l: l.id
    )
    submit = SubmitField('Salvează')

class ArtistForm(FlaskForm):
    nume = StringField('Nume artist', validators=[DataRequired(), Length(min=2, max=100)])
    gen_muzical = StringField('Gen muzical', validators=[DataRequired()])
    submit = SubmitField('Salvează artist')

class LocatieForm(FlaskForm):
    nume = StringField('Nume locație', validators=[DataRequired(), Length(min=2, max=100)])
    oras = StringField('Oraș', validators=[DataRequired(), Length(min=2, max=100)])
    capacitate = StringField('Capacitate', validators=[DataRequired()])
    submit = SubmitField('Salvează locația')

class BiletForm(FlaskForm):
    festival_id = SelectField('Festival', coerce=int, validators=[DataRequired()])
    locatie_id = SelectField('Locație', coerce=int, validators=[DataRequired()])
    categorie_id = SelectField('Categorie Bilet', coerce=int, validators=[DataRequired()])
    nume_client = StringField('Nume', validators=[DataRequired()])
    prenume_client = StringField('Prenume', validators=[DataRequired()])
    submit = SubmitField('Cumpără bilet')


class CumparaBiletForm(FlaskForm):
    festival_id = SelectField('Festival', coerce=int)
    locatie_id = SelectField('Locație', coerce=int)
    categorie_id = SelectField('Categorie Bilet', coerce=int)
    nume_client = StringField('Nume', validators=[DataRequired()])
    prenume_client = StringField('Prenume', validators=[DataRequired()])
    submit = SubmitField('Cumpără bilet')


class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Parolă', validators=[DataRequired()])
    submit = SubmitField('Autentificare')