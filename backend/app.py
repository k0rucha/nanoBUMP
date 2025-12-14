from flask import Flask, request, jsonify
from flask_cors import CORS
import database
import ml_engine

app = Flask(__name__)
CORS(app)

# Initialize
database.init_db()

# Re-train on startup if logs exist (optional, but good)
logs = database.get_all_logs()
if logs:
    ml_engine.predictor.train(logs)

@app.route('/predict', methods=['POST'])
def predict_route():
    data = request.json
    title = data.get('title', '')
    prediction = ml_engine.predictor.predict(title)
    explanation = ml_engine.predictor.explain(title)
    return jsonify({
        'minutes': prediction,
        'explanation': explanation
    })

@app.route('/tasks', methods=['GET'])
def get_tasks_route():
    tasks = database.get_tasks()
    return jsonify(tasks)

@app.route('/tasks', methods=['POST'])
def create_task_route():
    data = request.json
    title = data.get('title')
    # Auto-predict if not provided, or store the specific prediction?
    # Let's re-predict execution to be sure, or trust UI?
    # Better to predict here so we save it in DB.
    prediction = ml_engine.predictor.predict(title)
    
    task_id = database.add_task(title, prediction)
    return jsonify({'id': task_id, 'title': title, 'predicted_time': prediction})

@app.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task_route(task_id):
    database.delete_task(task_id)
    # Trigger Re-training because we might have deleted logs
    all_logs = database.get_all_logs()
    ml_engine.predictor.train(all_logs)
    return jsonify({'status': 'deleted'})

@app.route('/log', methods=['POST'])
def log_route():
    data = request.json
    task_id = data.get('task_id')
    start = data.get('start_time')
    end = data.get('end_time')
    duration = data.get('duration') # in minutes
    focus = data.get('focus_level')
    
    database.log_attempt(task_id, start, end, duration, focus)
    database.update_task_status(task_id, 'done')
    
    # Trigger Re-training
    all_logs = database.get_all_logs()
    ml_engine.predictor.train(all_logs)
    
    return jsonify({'status': 'logged and retrained'})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
