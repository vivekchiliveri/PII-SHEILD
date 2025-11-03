"""Flask API Server for PII Detector Desktop App"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import threading

app = Flask(__name__)
CORS(app)

# Initialize model handler
model_handler = None

def initialize_model():
    """Initialize the model handler"""
    global model_handler
    try:
        from model_handler import ModelHandler
        model_handler = ModelHandler()
        model_handler.load_model("urchade/gliner_small-v2.1")
        print("✓ Model loaded successfully")
        return True
    except Exception as e:
        print(f"✗ Error loading model: {e}")
        return False

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'success',
        'message': 'API is online',
        'model_loaded': model_handler is not None and model_handler.is_loaded
    }), 200

@app.route('/api/detect-pii', methods=['POST', 'OPTIONS'])
def detect_pii():
    """Main PII detection endpoint"""
    if request.method == 'OPTIONS':
        return '', 204

    try:
        data = request.get_json()

        if not data or 'text' not in data:
            return jsonify({
                'status': 'error',
                'error': 'Missing required field: text'
            }), 400

        text = data.get('text', '').strip()
        labels = data.get('labels', ['person', 'email', 'phone'])
        threshold = float(data.get('threshold', 0.3))
        action = data.get('action', 'detect')

        if not text:
            return jsonify({
                'status': 'error',
                'error': 'Text cannot be empty'
            }), 400

        if not model_handler or not model_handler.is_loaded:
            return jsonify({
                'status': 'error',
                'error': 'Model not loaded. Please restart the application.'
            }), 503

        # Detect entities
        entities = model_handler.detect_pii(text, labels, threshold)

        # If anonymize action requested
        if action == 'anonymize':
            anonymized_text = model_handler.anonymize_text(text, entities)
            return jsonify({
                'status': 'success',
                'entities': entities,
                'anonymized_text': anonymized_text,
                'count': len(entities)
            }), 200

        # Return detected entities
        return jsonify({
            'status': 'success',
            'entities': entities,
            'count': len(entities)
        }), 200

    except Exception as e:
        print(f"Error in detect_pii: {e}")
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/status', methods=['GET'])
def status():
    """Get application status"""
    return jsonify({
        'status': 'success',
        'model_loaded': model_handler is not None and model_handler.is_loaded,
        'model_name': model_handler.current_model_name if model_handler else None
    }), 200

def run_api_server(host='localhost', port=5000, debug=False):
    """Run the Flask API server"""
    try:
        print(f"Starting PII Detector API Server on http://{host}:{port}")
        initialize_model()
        app.run(host=host, port=port, debug=debug, use_reloader=False)
    except Exception as e:
        print(f"Error starting API server: {e}")

if __name__ == '__main__':
    run_api_server(debug=False)