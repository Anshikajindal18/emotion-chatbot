# run.py - Simple run script
import subprocess
import threading
import time
import webbrowser
import sys
import os

def run_web_app():
    """Run the web application"""
    print("🚀 Starting Web Application...")
    subprocess.run([sys.executable, "app.py"])

def run_mobile_app():
    """Run mobile app"""
    print("📱 Starting Mobile App...")
    subprocess.run([sys.executable, "simple_mobile.py"])

def test_emotion_detector():
    """Test emotion detector"""
    print("🧠 Testing Emotion Detector...")
    subprocess.run([sys.executable, "emotion_detector.py"])

def main():
    print("="*60)
    print("🎯 EMOTION HEALING CHATBOT")
    print("="*60)
    
    # Create necessary directories
    os.makedirs("exports", exist_ok=True)
    
    print("\n📋 Available Options:")
    print("1. 🌐 Web Application (Chatbot + Therapist Dashboard)")
    print("2. 📱 Mobile App (Console Version)")
    print("3. 🧠 Test Emotion Detector")
    print("4. 🚀 Run Everything")
    
    choice = input("\nSelect option (1-4): ").strip()
    
    if choice == '1':
        # Start web app
        web_thread = threading.Thread(target=run_web_app)
        web_thread.daemon = True
        web_thread.start()
        
        # Wait and open browser
        time.sleep(3)
        print("\n🌐 Opening web browser...")
        webbrowser.open("http://localhost:5000")
        webbrowser.open("http://localhost:5000/therapist")
        
        print("\n✅ Web application running!")
        print("• Chatbot: http://localhost:5000")
        print("• Therapist Dashboard: http://localhost:5000/therapist")
        print("\nPress Ctrl+C to stop the server")
        
        web_thread.join()
        
    elif choice == '2':
        print("\n📱 Starting Mobile App...")
        print("="*40)
        run_mobile_app()
        
    elif choice == '3':
        test_emotion_detector()
        
    elif choice == '4':
        print("\n🚀 Starting everything...")
        
        # Test emotion detector first
        test_emotion_detector()
        
        # Start web app in thread
        web_thread = threading.Thread(target=run_web_app)
        web_thread.daemon = True
        web_thread.start()
        
        # Open browser
        time.sleep(3)
        print("\n🌐 Opening web interfaces...")
        webbrowser.open("http://localhost:5000")
        webbrowser.open("http://localhost:5000/therapist")
        
        print("\n✅ All systems running!")
        print("• Web Chatbot: http://localhost:5000")
        print("• Therapist Dashboard: http://localhost:5000/therapist")
        print("• Mobile App: Run 'python simple_mobile.py' in another terminal")
        
        # Keep running
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n👋 Shutting down...")
            
    else:
        print("❌ Invalid choice. Please run again.")

if __name__ == "__main__":
    main()