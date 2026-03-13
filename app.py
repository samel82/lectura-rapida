from flask import Flask, render_template, request, jsonify
import fitz  # PyMuPDF
import re
import os

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 32 * 1024 * 1024  # 32 MB máximo

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload():
    if 'pdf' not in request.files:
        return jsonify({'error': 'No se recibió ningún archivo'}), 400

    archivo = request.files['pdf']
    if archivo.filename == '':
        return jsonify({'error': 'Nombre de archivo vacío'}), 400

    if not archivo.filename.lower().endswith('.pdf'):
        return jsonify({'error': 'Solo se aceptan archivos PDF'}), 400

    try:
        contenido = archivo.read()
        doc = fitz.open(stream=contenido, filetype="pdf")
        texto = ""
        for pagina in doc:
            texto += pagina.get_text()
        doc.close()

        texto = re.sub(r'\s+', ' ', texto).strip()
        palabras = [p for p in texto.split(' ') if p.strip()]

        if not palabras:
            return jsonify({'error': 'No se encontró texto en el PDF'}), 400

        return jsonify({
            'palabras': palabras,
            'total': len(palabras)
        })

    except Exception as e:
        return jsonify({'error': f'Error al procesar el PDF: {str(e)}'}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)