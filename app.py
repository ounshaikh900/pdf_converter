from flask import Flask, render_template, request, send_file
import pdfplumber
import pandas as pd
import os

app = Flask(__name__)

# - Create a temporary directory to store uploaded files
# - Ensure the directory exists before starting the app
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER


@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        if 'pdf_file' not in request.files:
            return render_template('index.html', error='No file selected. Please choose a file.')

        file = request.files['pdf_file']

        if file.filename == '':
            return render_template('index.html', error='No file selected. Please choose a file.')

        if not file.filename.endswith('.pdf'):
            return render_template('index.html', error='Invalid file format. Please upload a PDF file only.')

        # - Save the uploaded file locally to allow pdfplumber to read it safely
        pdf_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(pdf_path)

        all_data = []

        try:
            # - Open the PDF and iterate through each page to look for tables
            # - Extract raw rows and add them to a central data collection array
            # - Append an empty line between distinct tables for better formatting
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    tables = page.extract_tables()
                    for table in tables:
                        if table:
                            for row in table:
                                all_data.append(row)
                            all_data.append([])  # - Add an empty row between tables

            # - Immediately delete the temporary uploaded PDF to free up server storage
            if os.path.exists(pdf_path):
                os.remove(pdf_path)

            if not all_data:
                return render_template('index.html', error='No structured tables found in this PDF.')

            # - Dynamically generate a matching Excel filename based on the source PDF
            # - Use Pandas to structure the matrix data and write it to a .xlsx spreadsheet
            excel_filename = file.filename.replace('.pdf', '.xlsx')
            excel_path = os.path.join(app.config['UPLOAD_FOLDER'], excel_filename)

            df = pd.DataFrame(all_data)
            df.to_excel(excel_path, index=False, header=False)

            # - Trigger a direct browser download attachment for the converted Excel spreadsheet
            return send_file(excel_path, as_attachment=True, download_name=excel_filename)

        except Exception as e:
            # - Fail-safe block to handle formatting mismatches or parsing errors cleanly
            return render_template('index.html', error=f"An error occurred during conversion: {str(e)}")

    return render_template('index.html', error=None)


# YAHAN SENSEI! Underscores ko double (name aur main) kar diya hai:
if __name__ == 'main':
    app.run(debug=True)