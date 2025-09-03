from flask import Flask, send_file, send_from_directory, Response, request
import pandas as pd
from io import BytesIO
import os

app = Flask(__name__)
filtered_output = BytesIO()

@app.route('/')
def serve_html():
    return send_from_directory('.', 'app.html')

@app.route('/filter')
def filter_songs():
    global filtered_output
    file_path = 'songs.xlsx'

    if not os.path.exists(file_path):
        return Response("<h2 style='color: red;'>songs.xlsx not found in the project folder.</h2>", mimetype='text/html')

    try:
        df = pd.read_excel(file_path)

        # --- Read query params ---
        genre = request.args.get('genre')
        year = request.args.get('year', type=int)
        duration = request.args.get('duration', type=int)

        # --- Apply filters conditionally ---
        if genre:
            df = df[df['Genre'] == genre]
        if year is not None:
            df = df[df['Year'] >= year]
        if duration is not None:
            df = df[df['Duration'] > duration]

        # Generate HTML table
        table_html = df.to_html(classes='table', index=False)

        # Store for download
        filtered_output = BytesIO()
        df.to_excel(filtered_output, index=False)
        filtered_output.seek(0)

        # Inject into HTML
        with open('app.html', 'r') as f:
            html_content = f.read()
        final_page = html_content + f"<div style='padding: 20px;'>{table_html}<br><a href='/download' class='download-link'>📥 Download Filtered Excel</a></div>"

        return Response(final_page, mimetype='text/html')

    except Exception as e:
        return Response(f"<h2 style='color: red;'>Error processing Excel file: {e}</h2>", mimetype='text/html')

@app.route('/download')
def download():
    global filtered_output
    if filtered_output.getbuffer().nbytes == 0:
        return "No file filtered yet. Please filter songs first."
    return send_file(filtered_output,
                     download_name="filtered_songs.xlsx",
                     as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)
