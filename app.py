##Author: Sanju Ghosh
from flask import Flask, flash, request, redirect, url_for, render_template
import urllib.request
import os
import pandas as pd
import difflib
from difflib import get_close_matches
from werkzeug.utils import secure_filename
import pytesseract as tess
#tess.pytesseract.tesseract_cmd = r'C:\Users\Sanju\AppData\Local\Programs\Tesseract-OCR\tesseract.exe'
tess.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
from PIL import Image
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel 

app = Flask(__name__)

## Capitalize the first letter of each word
def capitalize_after_space(input_string):
    words = input_string.split()
    capitalized_words = [word.capitalize() for word in words]
    result_string = ' '.join(capitalized_words)
    return result_string

excel_file = 'errors_list.xlsx' ## Read the Excel file where errors Name, Description, Solution Url are present
df = pd.read_excel(excel_file)
df['description'].fillna('', inplace=True)
tfidf_vectorizer = TfidfVectorizer(stop_words='english')
tfidf_matrix = tfidf_vectorizer.fit_transform(df['description'])
cosine_sim = linear_kernel(tfidf_matrix, tfidf_matrix)

# Function to return both "name" and "url"
def get_recommendations(title, cosine_sim=cosine_sim):
    title = str(title)
    df['name'] = df['name'].astype(str)
    
    closest_match = difflib.get_close_matches(title, df['name'], n=1, cutoff=0.8)
    
    if closest_match:
        closest_match = closest_match[0]
        idx = df[df['name'] == closest_match].index[0]
        sim_scores = list(enumerate(cosine_sim[idx]))
        sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
        sim_scores = sim_scores[1:11]
        error_indices = [i[0] for i in sim_scores]
        
        # Return recommended error names and URLs as dictionaries
        recommended_errors = [
            {
                'name': df['name'].iloc[i],
                'url': df['url'].iloc[i]
            }
            for i in error_indices
        ]
        
        # Also include the given error's name and URL in the recommendations
        given_error = {
            'name': closest_match,
            'url': df['url'].iloc[idx]
        }
        recommended_errors.insert(0, given_error)
        
        return recommended_errors
    else:
        return [{'name': f"404 not found in Excel for '{title}'", 'url': ''}]

UPLOAD_FOLDER = 'static/uploads/'
 
app.secret_key = "secret key"
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
 
ALLOWED_EXTENSIONS = set(['png', 'jpg', 'jpeg'])
 
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
     
 
@app.route('/')
def home():
    return render_template('index.html') 
 
@app.route('/', methods=['POST'])
def upload_image():
    if 'file' not in request.files:
        flash('No file part')
        return redirect(request.url)
    file = request.files['file']
    if file.filename == '':
        flash('No image selected for uploading')
        return redirect(request.url)
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        #file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        #print('upload_image filename: ' + filename)
        #img = Image.open('F:/Python/OCR/static/uploads/' + filename)
        
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        print('upload_image filename: ' + filename)
        img = Image.open(file_path)
        
        flash('Image successfully uploaded and displayed below')
        text = tess.image_to_string(img)
        print(text)
        result = capitalize_after_space(text)
        
        df = pd.read_excel('errors_list.xlsx', sheet_name='Sheet1')
        string_column = df['name'] 
        possibilities = string_column
        match = get_close_matches(result, possibilities, n=5, cutoff=0.2)
        try:
            print(match)
            match = match[0]
            print("Best matches:", match)
            error_name = match
            recommended_errors = get_recommendations(error_name)
            print(f"Recommended errors for '{error_name}':")
            for error in recommended_errors:
                print(error)
            return render_template('index.html', filename=filename, text=match, recommended_errors=recommended_errors) 
        except IndexError:
            print("No close match found")
            no_match = "No close match found"
            return render_template('index.html', filename=filename, text=text, no_match=no_match)
    else:
        flash('Allowed image types are - png, jpg, jpeg')
        return redirect(request.url)
 
@app.route('/display/<filename>')
def display_image(filename):
    return redirect(url_for('static', filename='uploads/' + filename), code=301)
 
if __name__ == "__main__":
    app.run()
