from flask import Flask, request, jsonify, send_from_directory
from tasks import upscale_task, UPLOAD_FOLDER, PROCESSED_FOLDER
import uuid, os

app = Flask(__name__)

@app.route('/upscale', methods=['POST'])
def start_upscale():
    file = request.files.get('image')
    if not file:
        return jsonify({'error': 'No image provided'}), 400

    filename = f"{uuid.uuid4()}.png"
    input_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(input_path)

    task = upscale_task.delay(input_path)
    return jsonify({'task_id': task.id}), 202

@app.route('/tasks/<task_id>', methods=['GET'])
def get_task_status(task_id):
    task = upscale_task.AsyncResult(task_id)
    if task.state == 'SUCCESS':
        return jsonify({'status': 'done', 'file_url': f'/processed/{task.result}'})
    elif task.state == 'FAILURE':
        return jsonify({'status': 'failed', 'error': str(task.info)}), 500
    else:
        return jsonify({'status': task.state.lower()})

@app.route('/processed/<filename>', methods=['GET'])
def get_processed_file(filename):
    return send_from_directory(PROCESSED_FOLDER, filename)

if __name__ == '__main__':
    app.run(debug=True)
