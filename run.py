from main import create_system
from src.dashboard.app import app, socketio
from flask import jsonify
import yaml

# Load configuration
with open('config/config.yaml', 'r') as f:
    config = yaml.safe_load(f)

# Create and initialize the surveillance system
surveillance_system = create_system(config)
surveillance_system.switch_to_webcam()

print("✅ AI Surveillance System initialized successfully")
print("📹 Switched to webcam mode")
print("🌐 Dashboard available at: http://localhost:5000")
print("🚀 System will auto-start detection when dashboard loads")
print("💡 Real-time status updates will begin automatically")

if __name__ == '__main__':
    print("🚀 Starting AI Surveillance System...")
    socketio.run(app, debug=config['dashboard']['debug'], 
                host=config['dashboard']['host'], 
                port=config['dashboard']['port'])