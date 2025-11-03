# app/data_routes.py
import io
import os
import uuid

from flask import Blueprint, render_template, request, send_file, current_app, flash, redirect
import pandas as pd
import matplotlib.pyplot as plt
from markupsafe import Markup
from werkzeug.utils import secure_filename
from sklearn.preprocessing import LabelEncoder
import plotly.express as px



upload_routes_blueprint = Blueprint('upload_routes', __name__)

@upload_routes_blueprint.route('/upload-form')
def upload_form():
    return render_template('upload.html')

@upload_routes_blueprint.route('/upload', methods=['POST'])
def upload_file():
    uploaded_file = request.files.get('file')
    if uploaded_file and uploaded_file.filename != '':
        file_id = str(uuid.uuid4())
        file_extension = uploaded_file.filename.rsplit('.', 1)[1].lower()
        filename = secure_filename(f"{file_id}.{file_extension}")
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)

        uploaded_file.save(filepath)

        df = pd.read_csv(filepath)


        columns = df.columns.tolist()
        return render_template('select_columns.html', columns=columns, file_id=file_id)
    return 'No file uploaded or file is missing', 400

@upload_routes_blueprint.route('/plot', methods=['POST'])
def plot():
    x_column = request.form.get('x_column')
    y_column = request.form.get('y_column')
    file_id = request.form.get('file_id')
    if not file_id:
        return "File ID is missing.", 400

    file_extension = 'csv'
    filename = f"{file_id}.{file_extension}"
    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)

    df = pd.read_csv(filepath)
    for column in df.columns:
        if df[column].dtype == 'object':
            le = LabelEncoder()
            df[column] = le.fit_transform(df[column])
    plt.figure()
    df.plot(x=x_column, y=y_column)
    img = io.BytesIO()
    plt.savefig(img, format='png')
    img.seek(0)


    return send_file(img, mimetype='image/png')


def retrieve_dataframe(file_id):
    file_extension = 'csv'
    filename = f"{file_id}.{file_extension}"
    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)

    if not os.path.exists(filepath):
        raise FileNotFoundError(f"No such file: {filepath}")


    df = pd.read_csv(filepath)

    for column in df.columns:
        if df[column].dtype == object:
            le = LabelEncoder()
            df[column] = le.fit_transform(df[column])

    return df

@upload_routes_blueprint.route('/show-plot', methods=['POST'])
def show_plot():
    try:
        file_id = request.form.get('file_id')
        x_column = request.form.get('x_column')
        y_column = request.form.get('y_column')
        plot_type = request.form.get('plot_type')

        df = retrieve_dataframe(file_id)


        if x_column not in df.columns or y_column not in df.columns:
            flash("Selected columns do not exist in the data.")
            return redirect(request.url)

        if plot_type == 'scatter':
            fig = px.scatter(df, x=x_column, y=y_column)
        elif plot_type == 'line':
            fig = px.line(df, x=x_column, y=y_column)
        elif plot_type == 'bar':
            fig = px.bar(df, x=x_column, y=y_column)
        else:
            return "Invalid plot type selected", 400

        plot_html = fig.to_html(full_html=False)
        return Markup(plot_html)

    except FileNotFoundError as e:
        return str(e), 404