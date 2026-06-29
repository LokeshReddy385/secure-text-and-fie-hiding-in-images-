from flask import Flask, render_template, request, jsonify, send_file, session
from flask_cors import CORS
import os
import io
import secrets
from steganography import SteganographyEngine
from detection import DetectionEngine

# Get absolute paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
TEMPLATE_FOLDER = os.path.join(BASE_DIR, 'templates')
STATIC_FOLDER = os.path.join(BASE_DIR, 'static')

app = Flask(__name__, template_folder=TEMPLATE_FOLDER, static_folder=STATIC_FOLDER)
app.config['SECRET_KEY'] = os.urandom(24)
CORS(app, origins=['http://localhost:5000'])

@app.before_request
def generate_csrf_token():
    if 'csrf_token' not in session:
        session['csrf_token'] = secrets.token_hex(16)

@app.after_request
def after_request(response):
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    return response

def validate_csrf():
    token = request.form.get('csrf_token') or request.headers.get('X-CSRF-Token')
    return token and token == session.get('csrf_token')

# Initialize engines
stego_engine = SteganographyEngine()
detect_engine = DetectionEngine()

# Upload configurations
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/project')
def project():
    return render_template('index.html')

@app.route('/hide', methods=['POST'])
def hide_data():
    if not validate_csrf():
        return jsonify({'success': False, 'message': 'Invalid CSRF token'}), 403
        
    try:
        # Get form data
        carrier_image = request.files['carrier_image']
        password = request.form['password']
        data_type = request.form['data_type']
        
        if data_type == 'text':
            secret_data = request.form['secret_text']
        else:
            secret_data = request.files['secret_file']
        
        # Process steganography
        result = stego_engine.hide_data(carrier_image, secret_data, password, data_type)
        
        return jsonify({
            'success': True,
            'message': 'Data hidden successfully!',
            'output_file': result['output_file'],
            'image_id': result['image_id']
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        })

@app.route('/extract', methods=['POST'])
def extract_data():
    if not validate_csrf():
        return jsonify({'success': False, 'message': 'Invalid CSRF token'}), 403
        
    try:
        stego_image = request.files['stego_image']
        password = request.form['password']
        
        result = stego_engine.extract_data(stego_image, password)
        
        return jsonify({
            'success': True,
            'message': 'Data extracted successfully!',
            'data_type': result['data_type'],
            'extracted_data': result['data'],
            'output_file': result.get('output_file')
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        })

@app.route('/detect', methods=['POST'])
def detect_hidden_data():
    if not validate_csrf():
        return jsonify({'success': False, 'message': 'Invalid CSRF token'}), 403
        
    try:
        image = request.files['image']
        
        result = detect_engine.analyze_image(image)
        
        return jsonify({
            'success': True,
            'has_hidden_data': result['detected'],
            'confidence': result['confidence'],
            'estimated_size': result['estimated_size'],
            'analysis': result['analysis']
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        })

@app.route('/download/<int:image_id>')
def download_file(image_id):
    try:
        # Validate image_id is positive integer
        if image_id <= 0:
            return jsonify({'error': 'Invalid image ID'}), 400
            
        image_data = stego_engine.db.get_image(image_id)
        if image_data:
            # Sanitize filename to prevent path traversal
            safe_filename = os.path.basename(image_data['filename']).replace('..', '')
            return send_file(
                io.BytesIO(image_data['image_data']),
                as_attachment=True,
                download_name=safe_filename,
                mimetype='application/octet-stream'
            )
        return jsonify({'error': 'Image not found'}), 404
    except Exception as e:
        return jsonify({'error': 'Download failed'}), 500

@app.route('/gallery')
def get_gallery():
    images = stego_engine.db.get_all_images()
    return jsonify({'images': images})

@app.route('/image/<int:image_id>')
def get_image(image_id):
    image_data = stego_engine.db.get_image(image_id)
    if image_data:
        return send_file(
            io.BytesIO(image_data['image_data']),
            mimetype='image/png'
        )
    return jsonify({'error': 'Image not found'}), 404

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)