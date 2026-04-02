import os
from flask import Flask, request, jsonify
from main import start_full_audit_pipeline

app = Flask(__name__)

@app.route('/')
def home():
    return "MediClear Engine is Online! Send a POST request to /audit with an image."

@app.route('/audit', methods=['POST'])
def audit():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    
    file = request.files['file']
    file_path = os.path.join("data/test_claims", file.filename)
    file.save(file_path)
    
    # Run your amazing pipeline!
    try:
        result = start_full_audit_pipeline(file_path)
        return jsonify({"status": "Success", "verdict": "Check your console for the result!"})
    except Exception as e:
        return jsonify({"status": "Error", "message": str(e)}), 500

if __name__ == "__main__":
    # Render provides a PORT environment variable we must use
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)