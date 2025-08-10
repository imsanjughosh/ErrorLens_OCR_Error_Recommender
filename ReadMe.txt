To install all python library:
pip install -r requirements.txt

-------------------------------------------------
The pytesseract library is only a Python wrapper.
You still need Tesseract OCR installed on the system and its path set in the code:
tess.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

Where to get:
https://github.com/UB-Mannheim/tesseract/wiki
-------------------------------------------------

errors_list.xlsx contains the error and respective solution URLs