# tests/test_dashboard.py
import unittest
from unittest.mock import patch, MagicMock
from src.dashboard.app import app, add_alert, update_status
import json

class TestDashboard(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True
        
    def test_index_route(self):
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        
    def test_dashboard_route(self):
        response = self.app.get('/dashboard')
        self.assertEqual(response.status_code, 200)
        
    def test_alerts_route(self):
        response = self.app.get('/alerts')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIsInstance(data, list)
        
    def test_status_route(self):
        response = self.app.get('/status')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('fps', data)
        self.assertIn('objects_detected', data)
        self.assertIn('alerts_count', data)
        
    def test_add_alert(self):
        alert = add_alert('Test', 'Test message', 123)
        self.assertEqual(alert['type'], 'Test')
        self.assertEqual(alert['message'], 'Test message')
        self.assertEqual(alert['object_id'], 123)
        self.assertIn('timestamp', alert)
        
    def test_update_status(self):
        update_status(30.5, 5)
        response = self.app.get('/status')
        data = json.loads(response.data)
        self.assertEqual(data['fps'], 30.5)
        self.assertEqual(data['objects_detected'], 5)

if __name__ == '__main__':
    unittest.main()
