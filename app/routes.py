# app/routes.py
import base64
import io
import pathlib

import plotly.express as px
from flask import Blueprint, render_template, flash, redirect, url_for, session, request, jsonify, current_app
from matplotlib import pyplot as plt
import seaborn as sns

from demo_flask_oracle_app.app.models.models import Festival, db, Artist, Locatie, User, Bilet, BiletCategorie, \
    festival_locatie
from demo_flask_oracle_app.app.forms import FestivalForm, ArtistForm, LocatieForm, BiletForm, CumparaBiletForm
from demo_flask_oracle_app.app.user_routes import admin_required
import os
import pandas as pd
from werkzeug.utils import secure_filename


# Primul argument este numele Blueprint-ului
# Al doilea argument este numele modulului sau pachetului în care este definit Blueprint-ul (de obicei __name__)

routes_blueprint = Blueprint('routes', __name__)


@routes_blueprint.route('/')
def homepage():
    return render_template('index.html')

@routes_blueprint.route("/about")
def about():
    return render_template("about.html")


@routes_blueprint.route('/festival/<int:festival_id>')
def detalii_festival(festival_id):
    festival = Festival.query.get_or_404(festival_id)
    return render_template('festival_details.html', festival=festival)

@routes_blueprint.route('/admin/festival/add', methods=['GET', 'POST'])
@admin_required
def adauga_festival():
    form = FestivalForm()

    if form.validate_on_submit():
        festival = Festival(
            nume=form.nume.data,
            data_inceput=form.data_inceput.data,
            data_sfarsit=form.data_sfarsit.data
        )

        festival.artisti.extend(form.artisti.data)
        festival.locatii.extend(form.locatie.data)

        db.session.add(festival)
        db.session.commit()

        flash('Festival adăugat cu succes!', 'success')
        return redirect(url_for('routes.lista_festivaluri_admin'))

    return render_template('add_festival.html', form=form)

@routes_blueprint.route('/admin/festivals')
def lista_festivaluri_admin():
    festivaluri = Festival.query.order_by(Festival.data_inceput).all()
    return render_template('admin_festivaluri.html', festivaluri=festivaluri)


@routes_blueprint.route('/admin/festival/<int:festival_id>/edit', methods=['GET', 'POST'])
@admin_required
def editare_festival(festival_id):
    festival = Festival.query.get_or_404(festival_id)
    form = FestivalForm(obj=festival)

    if form.validate_on_submit():
        festival.nume = form.nume.data
        festival.data_inceput = form.data_inceput.data
        festival.data_sfarsit = form.data_sfarsit.data
        db.session.commit()
        flash('Festivalul a fost actualizat cu succes.', 'success')
        return redirect(url_for('routes.lista_festivaluri_admin'))

    return render_template('edit_festival.html', form=form, festival=festival)

@routes_blueprint.route('/admin/artists')
def lista_artisti():
    artisti = Artist.query.order_by(Artist.nume).all()
    return render_template('admin_artisti.html', artisti=artisti)

@routes_blueprint.route('/admin/artist/add', methods=['GET', 'POST'])
@admin_required
def adauga_artist():
    form = ArtistForm()
    if form.validate_on_submit():
        artist = Artist(nume=form.nume.data, gen_muzical=form.gen_muzical.data)
        db.session.add(artist)
        db.session.commit()
        flash('Artist adăugat cu succes!', 'success')
        return redirect(url_for('routes.lista_artisti'))
    return render_template('add_artist.html', form=form)

@routes_blueprint.route('/admin/artist/<int:artist_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_artist(artist_id):
    artist = Artist.query.get_or_404(artist_id)
    form = ArtistForm(obj=artist)
    if form.validate_on_submit():
        artist.nume = form.nume.data
        artist.gen_muzical = form.gen_muzical.data
        db.session.commit()
        flash('Artistul a fost actualizat!', 'success')
        return redirect(url_for('routes.lista_artisti'))
    return render_template('edit_artist.html', form=form, artist=artist)

@routes_blueprint.route('/admin/locations')
def lista_locatii():
    locatii = Locatie.query.order_by(Locatie.oras).all()
    return render_template('admin_locatii.html', locatii=locatii)

@routes_blueprint.route('/admin/import_locatii', methods=['GET', 'POST'])
@admin_required
def importa_locatii():
    if request.method == 'POST':
        file = request.files['file']
        if file and file.filename.endswith('.csv'):
            filename = secure_filename(file.filename)
            filepath = os.path.join('uploads', filename)
            os.makedirs('uploads', exist_ok=True)
            file.save(filepath)

            try:
                df = pd.read_csv(filepath)

                for _, row in df.iterrows():
                    locatie = Locatie(
                        nume=row['nume'],
                        oras=row['oras'],
                        capacitate=row['capacitate']
                    )
                    db.session.add(locatie)

                db.session.commit()
                flash('Locațiile au fost importate cu succes!', 'success')
                return redirect(url_for('routes.lista_locatii'))

            except Exception as e:
                db.session.rollback()
                flash(f'Eroare la import: {e}', 'danger')
        else:
            flash('Te rog încarcă un fișier CSV valid.', 'warning')

    return render_template('import_locatii.html')

@routes_blueprint.route('/admin/location/add', methods=['GET', 'POST'])
def adauga_locatie():
    form = LocatieForm()
    if form.validate_on_submit():
        locatie = Locatie(
            nume=form.nume.data,
            oras=form.oras.data,
            capacitate=int(form.capacitate.data)
        )
        db.session.add(locatie)
        db.session.commit()
        flash('Locație adăugată cu succes!', 'success')
        return redirect(url_for('routes.lista_locatii'))
    return render_template('add_locatie.html', form=form)

@routes_blueprint.route('/admin/location/<int:locatie_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_locatie(locatie_id):
    locatie = Locatie.query.get_or_404(locatie_id)
    form = LocatieForm(obj=locatie)
    if form.validate_on_submit():
        locatie.nume = form.nume.data
        locatie.oras = form.oras.data
        locatie.capacitate = int(form.capacitate.data)
        db.session.commit()
        flash('Locația a fost actualizată!', 'success')
        return redirect(url_for('routes.lista_locatii'))
    return render_template('edit_locatie.html', form=form, locatie=locatie)


@routes_blueprint.route('/admin/festival/<int:festival_id>/delete', methods=['POST'])
@admin_required
def sterge_festival(festival_id):
    festival = Festival.query.get_or_404(festival_id)

    try:
        Bilet.query.filter_by(festival_id=festival_id).delete()
        db.session.commit()

        BiletCategorie.query.filter_by(festival_id=festival_id).delete()
        db.session.commit()

        db.session.execute(text('DELETE FROM festival_artist WHERE festival_id = :festival_id'),
                           {'festival_id': festival_id})
        db.session.execute(text('DELETE FROM festival_locatie WHERE festival_id = :festival_id'),
                           {'festival_id': festival_id})
        db.session.commit()

        db.session.delete(festival)
        db.session.commit()

        flash('Festivalul și toate datele asociate au fost șterse cu succes!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Eroare la ștergerea festivalului: {e}', 'danger')

    return redirect(url_for('routes.lista_festivaluri_admin'))

@routes_blueprint.route('/admin/artist/<int:artist_id>/delete', methods=['POST'])
@admin_required
def sterge_artist(artist_id):
    artist = Artist.query.get_or_404(artist_id)

    try:
        db.session.delete(artist)
        db.session.commit()
        flash('Artistul a fost șters cu succes!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Eroare la ștergerea artistului: {e}', 'danger')

    return redirect(url_for('routes.lista_artisti'))

@routes_blueprint.route('/admin/locatie/<int:locatie_id>/delete', methods=['POST'])
@admin_required
def sterge_locatie(locatie_id):
    locatie = Locatie.query.get_or_404(locatie_id)

    try:
        db.session.delete(locatie)
        db.session.commit()
        flash('Locația a fost șters cu succes!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Eroare la ștergerea locației: {e}', 'danger')

    return redirect(url_for('routes.lista_locatii'))

@routes_blueprint.route('/add-to-cart/<int:festival_id>/<int:locatie_id>', methods=['POST'])
def add_to_cart_route(festival_id, locatie_id):
    quantity = int(request.form.get('quantity', 1))
    cart = session.get('cart', [])

    for item in cart:
        if item['festival_id'] == festival_id and item['locatie_id'] == locatie_id:
            item['quantity'] += quantity
            break
    else:
        cart.append({
            'festival_id': festival_id,
            'locatie_id': locatie_id,
            'quantity': quantity
        })

    session['cart'] = cart
    flash('Biletele au fost adăugate în coș!', 'success')
    return redirect(url_for('routes.detalii_festival', festival_id=festival_id))


from sqlalchemy import text

@routes_blueprint.route('/admin/import_festivals', methods=['GET', 'POST'])
def importa_festivaluri():
    if request.method == 'POST':
        file = request.files['file']
        if file and file.filename.endswith('.csv'):
            filename = secure_filename(file.filename)
            filepath = os.path.join('uploads', filename)
            os.makedirs('uploads', exist_ok=True)
            file.save(filepath)

            try:
                from demo_flask_oracle_app.app.models.models import Bilet  # evită import circular

                Bilet.query.delete()
                BiletCategorie.query.delete()
                db.session.execute(text("DELETE FROM festival_artist"))
                db.session.execute(text("DELETE FROM festival_locatie"))
                Festival.query.delete()
                db.session.commit()

                # Încarcă CSV
                df = pd.read_csv(filepath)

                for _, row in df.iterrows():
                    festival = Festival(
                        nume=row['nume'],
                        data_inceput=pd.to_datetime(row['data_inceput']).date(),
                        data_sfarsit=pd.to_datetime(row['data_sfarsit']).date()
                    )
                    db.session.add(festival)
                    db.session.flush()

                    last_id = db.session.query(db.func.max(BiletCategorie.id)).scalar() or 0

                    categorii = [
                        BiletCategorie(id=last_id + 1, nume='General', pret=row['pret_general'], festival_id=festival.id),
                        BiletCategorie(id=last_id + 2, nume='VIP', pret=row['pret_vip'], festival_id=festival.id),
                        BiletCategorie(id=last_id + 3, nume='Backstage', pret=row['pret_backstage'], festival_id=festival.id)
                    ]
                    db.session.add_all(categorii)
                    last_id += 3

                db.session.commit()
                flash('Festivalurile și categoriile au fost importate cu succes!', 'success')
                return redirect(url_for('routes.lista_festivaluri_admin'))

            except Exception as e:
                db.session.rollback()
                flash(f'Eroare la import: {e}', 'danger')
        else:
            flash('Te rog încarcă un fișier CSV valid.', 'warning')

    return render_template('import_festivaluri.html')


@routes_blueprint.route('/get-locatii/<int:festival_id>')
def get_locatii(festival_id):
    locatii = Locatie.query.join(festival_locatie).filter(festival_locatie.c.festival_id == festival_id).all()

    result = [{'id': l.id, 'nume': l.nume, 'oras': l.oras} for l in locatii]
    return jsonify(result)


@routes_blueprint.route('/bilet/add', methods=['GET', 'POST'])
def adauga_bilet():
    if 'user_id' not in session:
        flash('Trebuie să fii autentificat pentru a cumpăra bilet.', 'warning')
        return redirect(url_for('user_routes.login'))

    form = CumparaBiletForm()

    form.festival_id.choices = [(f.id, f.nume) for f in Festival.query.all()]

    form.locatie_id.choices = [(l.id, f"{l.nume} - {l.oras}") for l in Locatie.query.all()]

    form.categorie_id.choices = []

    if request.method == 'POST' and form.festival_id.data:
        festival_id = form.festival_id.data

        form.categorie_id.choices = [
            (c.id, f"{c.nume} - {c.pret} RON")
            for c in BiletCategorie.query.filter_by(festival_id=festival_id).all()
        ]

    if form.validate_on_submit():
        bilet = Bilet(
            nume_client=form.nume_client.data,
            prenume_client=form.prenume_client.data,
            user_id=session['user_id'],
            festival_id=form.festival_id.data,
            locatie_id=form.locatie_id.data,
            categorie_id=form.categorie_id.data
        )
        db.session.add(bilet)
        db.session.commit()
        flash('Bilet cumpărat cu succes!', 'success')
        return redirect(url_for('routes.homepage'))

    return render_template('add_bilet.html', form=form)


@routes_blueprint.route('/get-categorii/<int:festival_id>')
def get_categorii(festival_id):
    categorii = BiletCategorie.query.filter_by(festival_id=festival_id).all()
    result = [{'id': c.id, 'nume': c.nume, 'pret': c.pret} for c in categorii]
    return jsonify(result)


@routes_blueprint.route("/admin/festivals/analiza", methods=["GET", "POST"])
def analiza_festivaluri():
    csv_path = os.path.join("uploads", "festivaluri.csv")
    if not os.path.exists(csv_path):
        flash("Fișierul CSV nu a fost găsit!", "danger")
        return redirect(url_for("routes.lista_festivaluri_admin"))

    # --- citim datele
    df = pd.read_csv(csv_path)
    head_html, describe_html = (
        df.head().to_html(classes="table table-striped", index=False),
        df.describe(include="all").fillna("-").to_html(classes="table table-bordered", index=True),
    )
    buf = io.StringIO(); df.info(buf=buf); info_str = buf.getvalue()
    missing_html = (
        df.isnull().sum().to_frame("Valori lipsă")
        .to_html(classes="table table-sm", index=True)
    )

    # --- formular nou
    numeric_columns  = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
    selected_column  = request.form.get("column")
    chart_type       = request.form.get("chart_type", "hist")
    bins             = int(request.form.get("bins") or 10)

    # --- grafic PNG + Plotly
    plot_url = None
    plotly_iframe = None

    graph_dir = pathlib.Path(current_app.static_folder) / "graphs"
    graph_dir.mkdir(parents=True, exist_ok=True)

    if selected_column and selected_column in numeric_columns:
        fig, ax = plt.subplots()
        if chart_type == "scatter":
            ax.scatter(df.index, df[selected_column], color="#1f77b4", alpha=0.8)
            ax.set_xlabel("Index")
        elif chart_type == "box":
            sns.boxplot(y=df[selected_column], ax=ax, color="#4e79a7")
            ax.set_xticks([])
        else:  # hist
            sns.histplot(df[selected_column], bins=bins, kde=False, ax=ax, color="#4e79a7")
            ax.set_xlabel(selected_column)
        ax.set_title(f"{chart_type.capitalize()} – {selected_column}")
        ax.set_ylabel("Frecvență / Valoare")
        plt.tight_layout()

        png_path = graph_dir / f"{selected_column}_{chart_type}.png"
        fig.savefig(png_path, dpi=100)
        plt.close(fig)
        with open(png_path, "rb") as f:
            plot_url = "data:image/png;base64," + base64.b64encode(f.read()).decode()

        if chart_type == "scatter":
            fig_p = px.scatter(df, x=df.index, y=selected_column,
                               title=f"Scatter – {selected_column}")
        elif chart_type == "box":
            fig_p = px.box(df, y=selected_column, points="all",
                           title=f"Box Plot – {selected_column}")
        else:  # hist
            fig_p = px.histogram(df, x=selected_column, nbins=bins,
                                 title=f"Histogramă – {selected_column}")
        plotly_path = graph_dir / f"{selected_column}_{chart_type}.html"
        fig_p.update_layout(margin=dict(t=40, l=20, r=20, b=30))
        fig_p.write_html(plotly_path, full_html=False)

        plotly_iframe = url_for("static", filename=f"graphs/{plotly_path.name}")

    all_columns      = df.columns.tolist()
    selected_columns = request.form.getlist("columns")
    selected_html, chart_data = "", None
    if selected_columns:
        df_sel = df[["nume"] + selected_columns]
        selected_html = df_sel.to_html(classes="table table-hover", index=False)
        palette = ["#4e79a7","#f28e2c","#e15759","#76b7b2","#59a14f","#af7aa1"]
        chart_data = {
            "labels": df_sel["nume"].tolist(),
            "datasets": [
                {"label": col,
                 "data": df_sel[col].tolist(),
                 "color": palette[i % len(palette)]}
                for i, col in enumerate(selected_columns)
            ],
        }



    return render_template(
        "analiza_festivaluri.html",
        head_html=head_html, describe_html=describe_html,
        info_str=info_str, missing_html=missing_html,
        numeric_columns=numeric_columns,
        selected_column=selected_column, chart_type=chart_type, bins=bins,
        plot_url=plot_url, plotly_iframe=plotly_iframe,
        columns=all_columns, selected_columns=selected_columns,
        selected_html=selected_html, chart_data=chart_data
    )