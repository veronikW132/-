from flask import Flask, request, jsonify, render_template
import os
from datetime import datetime
from detector import GuestDetector
from database import save_history, get_history

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads/'
app.config['OUTPUT_FOLDER'] = 'static/outputs/'

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

detector = GuestDetector(confidence_threshold=0.5)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/process', methods=['POST'])
def process_image():
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    upload_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(upload_path)
    
    boxes, scores = detector.predict(upload_path)
    guest_count = len(boxes)
    
    output_filename = f'result_{datetime.now().strftime("%Y%m%d_%H%M%S")}.jpg'
    output_path = os.path.join(app.config['OUTPUT_FOLDER'], output_filename)
    detector.visualize(upload_path, boxes, output_path)
    
    result_data = {
        'filename': file.filename,
        'guest_count': guest_count,
        'timestamp': datetime.now().isoformat(),
        'boxes': boxes.tolist() if len(boxes) > 0 else [],
        'scores': scores.tolist() if len(scores) > 0 else []
    }
    save_history(result_data)
    
    return jsonify({
        'count': guest_count,
        'result_image': f'/static/outputs/{output_filename}',
        'timestamp': result_data['timestamp']
    })

@app.route('/history', methods=['GET'])
def get_history_route():
    history = get_history()
    return jsonify(history)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)