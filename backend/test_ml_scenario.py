import unittest
import json
import os
import app
import database
import ml_engine
import time

class MLScenarioTestCase(unittest.TestCase):
    def setUp(self):
        # Setup similar to unit tests
        app.app.config['TESTING'] = True
        self.client = app.app.test_client()
        self.test_db = 'scenario_tasks.db'
        database.DB_PATH = self.test_db
        database.init_db()
        
        # Reset ML model
        self.original_model_path = ml_engine.MODEL_PATH
        ml_engine.MODEL_PATH = 'scenario_model.pkl'
        # Force re-initialization
        ml_engine.predictor = ml_engine.TaskPredictor()

    def tearDown(self):
        if os.path.exists(self.test_db):
            os.remove(self.test_db)
        if os.path.exists(ml_engine.MODEL_PATH):
            os.remove(ml_engine.MODEL_PATH)
        ml_engine.MODEL_PATH = self.original_model_path

    def _log_task(self, title, duration, focus=100):
        """Helper to create and log a task"""
        # 1. Create
        res = self.client.post('/tasks', json={'title': title})
        task_id = json.loads(res.data)['id']
        
        # 2. Log
        # Mock times doesn't matter for the ML engine, only 'duration' and 'focus' are used for training
        self.client.post('/log', json={
            'task_id': task_id,
            'start_time': '2025-01-01T10:00:00',
            'end_time': '2025-01-01T11:00:00',
            'duration': duration,
            'focus_level': focus
        })

    def test_learning_capability(self):
        print("\n=== Starting ML Scenario Test ===")
        
        # --- Phase 1: Training ---
        print("Training with history data...")
        
        # Group A: Short tasks (Emails/Comms) - around 5-10 mins
        short_tasks = [
            ("メール返信", 5),
            ("上司に連絡", 8),
            ("Slack確認", 3),
            ("客先へメール", 10),
            ("日程調整メール", 6)
        ]
        
        # Group B: Long tasks (Development/Docs) - around 60-90 mins
        long_tasks = [
            ("要件定義書作成", 60),
            ("Python実装", 90),
            ("バグ修正", 45),
            ("定例レポート作成", 60),
            ("プレゼン資料作成", 120)
        ]

        # Log all tasks
        for title, duration in short_tasks + long_tasks:
            self._log_task(title, duration)
            
        print("Training complete.")

        # --- Phase 2: Prediction Verification ---
        print("Verifying predictions...")

        # Case 1: Similar to Short tasks
        # "同僚にメール" -> Should be close to "メール" tasks (~5-10 mins)
        res_email = self.client.post('/predict', json={'title': '同僚にメール'})
        pred_email = json.loads(res_email.data)['minutes']
        print(f"Prediction for '同僚にメール': {pred_email:.2f} min")

        # Case 2: Similar to Long tasks
        # "設計書作成" -> Should be close to "作成" tasks (~60 mins)
        res_report = self.client.post('/predict', json={'title': '設計書作成'})
        pred_report = json.loads(res_report.data)['minutes']
        print(f"Prediction for '設計書作成': {pred_report:.2f} min")
        
        # Case 3: Mixed/Ambiguous (might fall in between or lean towards one)
        # "資料確認" -> '資料'(Long) + '確認'(Short). 
        # '資料作成' was 120, 'Slack確認' was 3. History has '資料作成' (Long).
        # Depending on weights, it might be in middle.
        res_check = self.client.post('/predict', json={'title': '資料確認'})
        pred_check = json.loads(res_check.data)['minutes']
        print(f"Prediction for '資料確認': {pred_check:.2f} min")

        # --- Assertions ---
        
        # 1. Distinguishability: Short task should be predicted shorter than Long task
        self.assertLess(pred_email, pred_report, "Error: Email task predicted longer than Report task!")
        
        # 2. Reasonable Range validation
        # Email should be roughly < 20 mins
        self.assertLess(pred_email, 25.0, "Error: Email predicted too long!")
        # Report should be roughly > 30 mins
        self.assertGreater(pred_report, 30.0, "Error: Report predicted too short!")

        print("=== Test Passed: AI successfully distinguished between task types! ===")

    def test_outlier_resistance(self):
        print("\n=== Starting Outlier Resistance Test ===")
        # Train with consistent short tasks
        for _ in range(6):
            self._log_task("ルーチン作業", 10)
            
        # Verify baseline
        res1 = self.client.post('/predict', json={'title': 'ルーチン作業'})
        base_pred = json.loads(res1.data)['minutes']
        print(f"Baseline prediction: {base_pred:.2f}")
        
        # Inject massive outlier (e.g., user left timer running for 5 hours)
        print("Injecting outlier (300 mins)...")
        self._log_task("ルーチン作業", 300)
        
        # Verify prediction ignores it (or isn't dragged too far)
        res2 = self.client.post('/predict', json={'title': 'ルーチン作業'})
        new_pred = json.loads(res2.data)['minutes']
        print(f"New prediction: {new_pred:.2f}")
        
        # Prediction should not jump to ~50 mins. It should stay close to 10.
        # With 6x10 and 1x300. Average is ~51. Outlier removal should drop the 300.
        # So it should remain ~10.
        self.assertLess(new_pred, 20.0, "Error: Outlier significantly skewed the prediction!")
        print("=== Test Passed: Outlier was ignored! ===")

if __name__ == '__main__':
    unittest.main()
