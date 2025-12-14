import unittest
import json
import os
import app
import database
import ml_engine

class SmartToDoTestCase(unittest.TestCase):
    def setUp(self):
        # Configure app for testing
        app.app.config['TESTING'] = True
        self.client = app.app.test_client()
        
        # Use a separate test database
        self.test_db = 'test_tasks.db'
        database.DB_PATH = self.test_db
        database.init_db()
        
        # Reset ML model for consistent checks
        self.original_model_path = ml_engine.MODEL_PATH
        ml_engine.MODEL_PATH = 'test_model.pkl'
        ml_engine.predictor = ml_engine.TaskPredictor() # Reload with new path

    def tearDown(self):
        # Clean up
        if os.path.exists(self.test_db):
            os.remove(self.test_db)
        if os.path.exists(ml_engine.MODEL_PATH):
            os.remove(ml_engine.MODEL_PATH)
        
        # Restore global
        ml_engine.MODEL_PATH = self.original_model_path

    def test_get_tasks_empty(self):
        """Test fetching tasks when DB is empty"""
        response = self.client.get('/tasks')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(json.loads(response.data), [])

    def test_create_task(self):
        """Test creating a new task"""
        response = self.client.post('/tasks', json={'title': 'Test Task'})
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['title'], 'Test Task')
        self.assertIn('predicted_time', data)
        self.assertTrue(data['predicted_time'] > 0)

    def test_predict_endpoint(self):
        """Test the standalone prediction endpoint"""
        response = self.client.post('/predict', json={'title': 'Long Task'})
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('minutes', data)
        self.assertIn('explanation', data)

    def test_log_and_train_flow(self):
        """Test logging a task execution and verifying it triggers training"""
        # 1. Create Task
        res = self.client.post('/tasks', json={'title': 'Learning Task'})
        task_id = json.loads(res.data)['id']

        # 2. Log completion (Task took 30 mins)
        log_data = {
            'task_id': task_id,
            'start_time': '2023-01-01T10:00:00',
            'end_time': '2023-01-01T10:30:00',
            'duration': 30.0,
            'focus_level': 100
        }
        res_log = self.client.post('/log', json=log_data)
        self.assertEqual(res_log.status_code, 200)
        
        # 3. Check if task status is 'done'
        tasks = self.client.get('/tasks')
        task_data = json.loads(tasks.data)[0]
        self.assertEqual(task_data['status'], 'done')

        # 4. Verify Model file was created (proof of training)
        self.assertTrue(os.path.exists(ml_engine.MODEL_PATH))

        # 5. Verify prediction changes (or at least works) after training
        # Since we only have 1 data point, the model might just predict that value or close to it for similar text.
        pred_res = self.client.post('/predict', json={'title': 'Learning Task'})
        pred_val = json.loads(pred_res.data)['minutes']
        # Ridge regression with 1 point might not be exact 30.0 due to regularization and TF-IDF, but should be valid.
        self.assertTrue(pred_val > 0)

if __name__ == '__main__':
    unittest.main()
