# app.py - MAIN Flask Application (put in ROOT folder)
from flask import Flask, request, jsonify, render_template, send_file
from flask_cors import CORS
import json
import datetime
import os
import csv

app = Flask(__name__, 
           static_folder='static',
           template_folder='templates')
app.secret_key = os.urandom(24)
CORS(app)

# Import emotion detector from same directory
try:
    from emotion_detector import HybridEmotionDetector
    emotion_detector = HybridEmotionDetector()
    print("✅ Emotion detector loaded successfully")
except Exception as e:
    print(f"⚠️  Could not load emotion detector: {e}")
    emotion_detector = None

class ChatbotAPI:
    def __init__(self):
        self.sessions = {}
        self.chat_history = []
    
    def get_therapeutic_response(self, emotion):
        """Get therapeutic response for detected emotion"""
        responses = {
            'happy': {
                'message': "That's wonderful! 🎉 Keep spreading the positivity!",
                'activities': [
                    "Share your joy with someone",
                    "Do something creative",
                    "Write down what made you happy",
                    "Celebrate this moment"
                ],
                'music': ["Upbeat pop", "Feel-good indie", "Celebration playlist"],
                'breathing': "Mindful breathing: Just observe your natural breath",
                'color': '#4CAF50'
            },
            'sad': {
                'message': "I'm here for you. It's okay to feel sad. 💙",
                'activities': [
                    "Gentle stretching",
                    "Write in a journal",
                    "Talk to a friend",
                    "Watch comforting TV"
                ],
                'music': ["Soft piano", "Comforting acoustic", "Calm classical"],
                'breathing': "4-7-8 breathing: Inhale 4s, hold 7s, exhale 8s",
                'color': '#2196F3'
            },
            'angry': {
                'message': "Your feelings are valid. Let's find a healthy outlet. 🔥",
                'activities': [
                    "Punch a pillow",
                    "Go for a brisk walk",
                    "Write an angry letter (don't send)",
                    "Do intense exercise"
                ],
                'music': ["Heavy metal", "Intense classical", "Aggression release"],
                'breathing': "Cooling breath: Inhale through mouth, exhale through nose",
                'color': '#F44336'
            },
            'stressed': {
                'message': "Let's release some of that tension together. 🧘‍♂️",
                'activities': [
                    "5-4-3-2-1 grounding",
                    "Progressive muscle relaxation",
                    "Take a warm shower",
                    "Declutter one small space"
                ],
                'music': ["Nature sounds", "Meditation music", "Ambient sounds"],
                'breathing': "Box breathing: Inhale 4s, hold 4s, exhale 4s, hold 4s",
                'color': '#FF9800'
            },
            'anxious': {
                'message': "You're safe in this moment. Let's calm your nervous system. 🌊",
                'activities': [
                    "Sensory grounding exercise",
                    "Make a cup of tea mindfully",
                    "Listen to calming music",
                    "Name objects around you"
                ],
                'music': ["Binaural beats", "Calm ambient", "White noise"],
                'breathing': "Diaphragmatic breathing: Breathe into your belly",
                'color': '#9C27B0'
            },
            'neutral': {
                'message': "Thank you for sharing. How can I support you today? 💭",
                'activities': [
                    "Take a short walk",
                    "Listen to your favorite music",
                    "Read something inspiring",
                    "Practice gratitude"
                ],
                'music': ["Your favorite playlist", "Instrumental music", "Lo-fi beats"],
                'breathing': "Deep breathing: Inhale slowly, exhale slowly",
                'color': '#757575'
            }
        }
        
        return responses.get(emotion, responses['neutral'])

chatbot = ChatbotAPI()

# ============ HTML TEMPLATES ============

@app.route('/')
def index():
    """Main chat interface"""
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Emotion Healing Chatbot</title>
        <meta charset="utf-8">
        <style>
            body {
                font-family: Arial, sans-serif;
                max-width: 800px;
                margin: 0 auto;
                padding: 20px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
            }
            .container {
                background: white;
                border-radius: 15px;
                padding: 30px;
                box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            }
            h1 {
                color: #333;
                text-align: center;
                margin-bottom: 30px;
            }
            .chat-container {
                border: 1px solid #ddd;
                border-radius: 10px;
                padding: 20px;
                height: 400px;
                overflow-y: auto;
                margin-bottom: 20px;
                background: #f9f9f9;
            }
            .message {
                margin: 10px 0;
                padding: 10px 15px;
                border-radius: 15px;
                max-width: 70%;
                word-wrap: break-word;
            }
            .user-message {
                background: #667eea;
                color: white;
                margin-left: auto;
                border-bottom-right-radius: 5px;
            }
            .bot-message {
                background: #e0e0e0;
                color: #333;
                border-bottom-left-radius: 5px;
            }
            .input-area {
                display: flex;
                gap: 10px;
            }
            #messageInput {
                flex: 1;
                padding: 12px;
                border: 2px solid #ddd;
                border-radius: 8px;
                font-size: 16px;
            }
            #messageInput:focus {
                outline: none;
                border-color: #667eea;
            }
            button {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border: none;
                padding: 12px 25px;
                border-radius: 8px;
                cursor: pointer;
                font-size: 16px;
                font-weight: bold;
            }
            button:hover {
                transform: translateY(-2px);
                box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
            }
            .emotion-badge {
                display: inline-block;
                padding: 3px 10px;
                border-radius: 20px;
                font-size: 12px;
                font-weight: bold;
                margin-bottom: 5px;
            }
            .happy { background: #4CAF50; color: white; }
            .sad { background: #2196F3; color: white; }
            .angry { background: #F44336; color: white; }
            .stressed { background: #FF9800; color: white; }
            .anxious { background: #9C27B0; color: white; }
            .neutral { background: #757575; color: white; }
            .quick-buttons {
                display: flex;
                gap: 10px;
                margin-top: 15px;
                flex-wrap: wrap;
            }
            .quick-btn {
                padding: 8px 15px;
                border: 2px solid #667eea;
                background: white;
                color: #667eea;
                border-radius: 20px;
                cursor: pointer;
                font-size: 14px;
            }
            .quick-btn:hover {
                background: #667eea;
                color: white;
            }
            .response-card {
                background: #f0f7ff;
                border-left: 4px solid #667eea;
                padding: 15px;
                margin: 15px 0;
                border-radius: 8px;
            }
            .loading {
                text-align: center;
                color: #666;
                font-style: italic;
            }
            .disclaimer {
                background: #fff3cd;
                border-left: 4px solid #ffc107;
                padding: 10px;
                margin: 20px 0;
                border-radius: 5px;
                font-size: 14px;
            }
            .tools {
                display: flex;
                gap: 10px;
                margin-top: 20px;
                flex-wrap: wrap;
            }
            .tool-btn {
                flex: 1;
                padding: 10px;
                background: #f8f9fa;
                border: 2px solid #dee2e6;
                border-radius: 8px;
                cursor: pointer;
                text-align: center;
                min-width: 120px;
            }
            .tool-btn:hover {
                background: #e9ecef;
                border-color: #667eea;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🌷 Emotion Healing Chatbot</h1>
            
            <div class="disclaimer">
                ⚠️ <strong>Important:</strong> I am not a therapist. 
                If you're in crisis, please seek professional help.
            </div>
            
            <div class="chat-container" id="chatContainer">
                <div class="message bot-message">
                    Hello! I'm your emotional healing assistant. 
                    How are you feeling today?
                </div>
            </div>
            
            <div class="input-area">
                <input type="text" id="messageInput" 
                       placeholder="Type how you're feeling..." 
                       autocomplete="off">
                <button onclick="sendMessage()">Send</button>
            </div>
            
            <div class="quick-buttons">
                <span>Quick feelings:</span>
                <button class="quick-btn" onclick="quickFeeling('happy')">😊 Happy</button>
                <button class="quick-btn" onclick="quickFeeling('sad')">😢 Sad</button>
                <button class="quick-btn" onclick="quickFeeling('angry')">😠 Angry</button>
                <button class="quick-btn" onclick="quickFeeling('stressed')">😰 Stressed</button>
                <button class="quick-btn" onclick="quickFeeling('anxious')">😨 Anxious</button>
            </div>
            
            <div class="tools">
                <button class="tool-btn" onclick="getMusic()">🎵 Music</button>
                <button class="tool-btn" onclick="startBreathing()">🧘 Breathing</button>
                <button class="tool-btn" onclick="viewAnalytics()">📊 Analytics</button>
                <button class="tool-btn" onclick="exportData()">💾 Export</button>
            </div>
        </div>
        
        <script>
            let chatHistory = [];
            
            function addMessage(text, isUser = false, emotion = null) {
                const container = document.getElementById('chatContainer');
                const messageDiv = document.createElement('div');
                messageDiv.className = `message ${isUser ? 'user-message' : 'bot-message'}`;
                
                let emotionBadge = '';
                if (emotion && !isUser) {
                    emotionBadge = `<div class="emotion-badge ${emotion}">${emotion.toUpperCase()}</div>`;
                }
                
                messageDiv.innerHTML = emotionBadge + text;
                container.appendChild(messageDiv);
                container.scrollTop = container.scrollHeight;
                
                // Store in history
                chatHistory.push({text, isUser, emotion, time: new Date()});
            }
            
            function sendMessage() {
                const input = document.getElementById('messageInput');
                const message = input.value.trim();
                
                if (!message) return;
                
                // Add user message
                addMessage(message, true);
                input.value = '';
                
                // Show loading
                const loadingDiv = document.createElement('div');
                loadingDiv.className = 'loading';
                loadingDiv.id = 'loading';
                loadingDiv.textContent = 'Thinking...';
                document.getElementById('chatContainer').appendChild(loadingDiv);
                
                // Send to API
                fetch('/api/chat', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({message: message})
                })
                .then(response => response.json())
                .then(data => {
                    // Remove loading
                    document.getElementById('loading')?.remove();
                    
                    if (data.success) {
                        // Add bot response
                        addMessage(data.response, false, data.emotion);
                        
                        // Add response card with suggestions
                        const cardDiv = document.createElement('div');
                        cardDiv.className = 'response-card';
                        cardDiv.innerHTML = `
                            <strong>💡 Suggestions:</strong><br>
                            ${data.activities.map(a => `• ${a}`).join('<br>')}<br><br>
                            <strong>🎵 Music:</strong> ${data.music}<br>
                            <strong>🌬️ Breathing:</strong> ${data.breathing}
                        `;
                        document.getElementById('chatContainer').appendChild(cardDiv);
                    } else {
                        addMessage("Sorry, I encountered an error. Please try again.", false);
                    }
                })
                .catch(error => {
                    document.getElementById('loading')?.remove();
                    addMessage("Connection error. Please try again.", false);
                });
            }
            
            function quickFeeling(feeling) {
                const messages = {
                    'happy': "I'm feeling happy today!",
                    'sad': "I'm feeling sad...",
                    'angry': "I'm feeling angry right now",
                    'stressed': "I'm feeling stressed out",
                    'anxious': "I'm feeling anxious"
                };
                document.getElementById('messageInput').value = messages[feeling];
                sendMessage();
            }
            
            function getMusic() {
                addMessage("What type of music would you like? You can say 'calm music', 'happy music', etc.", false);
            }
            
            function startBreathing() {
                addMessage("Let's do a breathing exercise. Try 4-7-8 breathing: Inhale 4s, hold 7s, exhale 8s. Repeat 4 times.", false);
            }
            
            function viewAnalytics() {
                if (chatHistory.length === 0) {
                    addMessage("No chat history yet. Start chatting to see analytics!", false);
                    return;
                }
                
                // Count emotions
                const emotions = {};
                chatHistory.forEach(msg => {
                    if (msg.emotion) {
                        emotions[msg.emotion] = (emotions[msg.emotion] || 0) + 1;
                    }
                });
                
                let analyticsText = "📊 Your Emotion Analytics:<br>";
                for (const [emotion, count] of Object.entries(emotions)) {
                    const percentage = (count / chatHistory.length * 100).toFixed(1);
                    analyticsText += `${emotion.toUpperCase()}: ${count} times (${percentage}%)<br>`;
                }
                
                addMessage(analyticsText, false);
            }
            
            function exportData() {
                if (chatHistory.length === 0) {
                    addMessage("No data to export yet.", false);
                    return;
                }
                
                fetch('/api/export')
                    .then(response => response.blob())
                    .then(blob => {
                        const url = window.URL.createObjectURL(blob);
                        const a = document.createElement('a');
                        a.href = url;
                        a.download = `emotion-chat-${new Date().toISOString().split('T')[0]}.csv`;
                        document.body.appendChild(a);
                        a.click();
                        window.URL.revokeObjectURL(url);
                        a.remove();
                        addMessage("✅ Data exported successfully!", false);
                    })
                    .catch(() => {
                        addMessage("Failed to export data.", false);
                    });
            }
            
            // Allow Enter key to send message
            document.getElementById('messageInput').addEventListener('keypress', function(e) {
                if (e.key === 'Enter') {
                    sendMessage();
                }
            });
        </script>
    </body>
    </html>
    '''

@app.route('/therapist')
def therapist():
    """Therapist dashboard"""
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Therapist Dashboard</title>
        <meta charset="utf-8">
        <style>
            body {
                font-family: Arial, sans-serif;
                margin: 0;
                padding: 20px;
                background: #f5f5f5;
            }
            .container {
                max-width: 1200px;
                margin: 0 auto;
            }
            header {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 20px;
                border-radius: 10px;
                margin-bottom: 20px;
            }
            .cards {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                gap: 20px;
                margin-bottom: 20px;
            }
            .card {
                background: white;
                padding: 20px;
                border-radius: 10px;
                box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            }
            table {
                width: 100%;
                border-collapse: collapse;
                margin-top: 10px;
            }
            th, td {
                padding: 12px;
                text-align: left;
                border-bottom: 1px solid #ddd;
            }
            th {
                background: #f8f9fa;
                font-weight: bold;
            }
            .stats {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 15px;
                margin-bottom: 20px;
            }
            .stat-card {
                background: white;
                padding: 20px;
                border-radius: 10px;
                text-align: center;
                box-shadow: 0 3px 10px rgba(0,0,0,0.1);
            }
            .stat-value {
                font-size: 2rem;
                font-weight: bold;
                color: #667eea;
                margin: 10px 0;
            }
            .stat-label {
                color: #666;
                font-size: 0.9rem;
            }
            button {
                background: #667eea;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                cursor: pointer;
                margin: 5px;
            }
            button:hover {
                background: #5a6fd8;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <header>
                <h1>👨‍⚕️ Therapist Dashboard</h1>
                <p>Monitor patient emotions and provide support</p>
            </header>
            
            <div class="stats">
                <div class="stat-card">
                    <div class="stat-value" id="totalChats">0</div>
                    <div class="stat-label">Total Chats</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value" id="avgConfidence">0%</div>
                    <div class="stat-label">Avg. Confidence</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value" id="commonEmotion">-</div>
                    <div class="stat-label">Most Common Emotion</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value" id="lastActivity">-</div>
                    <div class="stat-label">Last Activity</div>
                </div>
            </div>
            
            <div class="cards">
                <div class="card">
                    <h3>📊 Emotion Distribution</h3>
                    <div id="emotionChart">
                        <p>Loading chart...</p>
                    </div>
                </div>
                
                <div class="card">
                    <h3>📝 Recent Chats</h3>
                    <table id="chatTable">
                        <thead>
                            <tr>
                                <th>Time</th>
                                <th>Emotion</th>
                                <th>Message</th>
                            </tr>
                        </thead>
                        <tbody id="chatTableBody">
                            <tr><td colspan="3">Loading...</td></tr>
                        </tbody>
                    </table>
                </div>
            </div>
            
            <div class="card">
                <h3>🛠️ Tools</h3>
                <div>
                    <button onclick="refreshData()">🔄 Refresh Data</button>
                    <button onclick="exportAllData()">📥 Export All Data</button>
                    <button onclick="viewTrends()">📈 View Trends</button>
                    <button onclick="clearData()">🗑️ Clear Data</button>
                </div>
            </div>
        </div>
        
        <script>
            function loadData() {
                fetch('/api/analytics')
                    .then(response => response.json())
                    .then(data => {
                        if (data.success) {
                            const analytics = data.analytics;
                            
                            // Update stats
                            document.getElementById('totalChats').textContent = analytics.total_messages;
                            
                            // Calculate average confidence
                            let totalConfidence = 0;
                            let count = 0;
                            analytics.recent_messages.forEach(msg => {
                                if (msg.confidence) {
                                    totalConfidence += msg.confidence;
                                    count++;
                                }
                            });
                            const avgConf = count > 0 ? (totalConfidence / count * 100).toFixed(1) : 0;
                            document.getElementById('avgConfidence').textContent = avgConf + '%';
                            
                            // Most common emotion
                            const mostCommon = analytics.most_common_emotion || '-';
                            document.getElementById('commonEmotion').textContent = mostCommon.toUpperCase();
                            
                            // Last activity
                            if (analytics.recent_messages.length > 0) {
                                const lastMsg = analytics.recent_messages[analytics.recent_messages.length - 1];
                                const time = new Date(lastMsg.timestamp).toLocaleTimeString();
                                document.getElementById('lastActivity').textContent = time;
                            }
                            
                            // Update emotion chart
                            updateEmotionChart(analytics.emotion_distribution);
                            
                            // Update chat table
                            updateChatTable(analytics.recent_messages);
                        }
                    })
                    .catch(error => {
                        console.error('Error loading data:', error);
                    });
            }
            
            function updateEmotionChart(distribution) {
                const chartDiv = document.getElementById('emotionChart');
                let html = '';
                
                for (const [emotion, percentage] of Object.entries(distribution)) {
                    const width = Math.max(percentage, 10); // Minimum 10% for visibility
                    html += `
                        <div style="margin: 10px 0;">
                            <div style="display: flex; justify-content: space-between;">
                                <span>${emotion.toUpperCase()}</span>
                                <span>${percentage.toFixed(1)}%</span>
                            </div>
                            <div style="background: #e0e0e0; border-radius: 5px; height: 20px; overflow: hidden;">
                                <div style="background: #667eea; width: ${width}%; height: 100%; 
                                     border-radius: 5px;"></div>
                            </div>
                        </div>
                    `;
                }
                
                chartDiv.innerHTML = html || '<p>No data available</p>';
            }
            
            function updateChatTable(messages) {
                const tbody = document.getElementById('chatTableBody');
                tbody.innerHTML = '';
                
                // Show last 10 messages
                const recentMessages = messages.slice(-10).reverse();
                
                if (recentMessages.length === 0) {
                    tbody.innerHTML = '<tr><td colspan="3">No chat data yet</td></tr>';
                    return;
                }
                
                recentMessages.forEach(msg => {
                    const time = new Date(msg.timestamp).toLocaleTimeString();
                    const shortMessage = msg.message.length > 50 ? 
                        msg.message.substring(0, 50) + '...' : msg.message;
                    
                    const row = document.createElement('tr');
                    row.innerHTML = `
                        <td>${time}</td>
                        <td><span style="color: ${getEmotionColor(msg.emotion)}">${msg.emotion?.toUpperCase() || '-'}</span></td>
                        <td>${shortMessage}</td>
                    `;
                    tbody.appendChild(row);
                });
            }
            
            function getEmotionColor(emotion) {
                const colors = {
                    'happy': '#4CAF50',
                    'sad': '#2196F3',
                    'angry': '#F44336',
                    'stressed': '#FF9800',
                    'anxious': '#9C27B0',
                    'neutral': '#757575'
                };
                return colors[emotion] || '#757575';
            }
            
            function refreshData() {
                loadData();
                alert('Data refreshed!');
            }
            
            function exportAllData() {
                fetch('/api/export')
                    .then(response => response.blob())
                    .then(blob => {
                        const url = window.URL.createObjectURL(blob);
                        const a = document.createElement('a');
                        a.href = url;
                        a.download = `therapist-data-${new Date().toISOString().split('T')[0]}.csv`;
                        document.body.appendChild(a);
                        a.click();
                        window.URL.revokeObjectURL(url);
                        a.remove();
                    })
                    .catch(() => {
                        alert('Failed to export data');
                    });
            }
            
            function viewTrends() {
                alert('Trend analysis feature coming soon!');
            }
            
            function clearData() {
                if (confirm('Are you sure you want to clear all chat data? This cannot be undone.')) {
                    // In a real app, this would call an API endpoint
                    alert('Data cleared! (Note: This is a demo - in production, this would clear the database)');
                }
            }
            
            // Load data on page load
            document.addEventListener('DOMContentLoaded', loadData);
            
            // Auto-refresh every 30 seconds
            setInterval(loadData, 30000);
        </script>
    </body>
    </html>
    '''

# ============ API ROUTES ============

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    message = data.get('message', '').strip()
    
    if not message:
        return jsonify({'error': 'No message provided'}), 400
    
    # Detect emotion
    if emotion_detector:
        emotion_result = emotion_detector.detect(message)
        emotion = emotion_result['emotion']
        confidence = emotion_result['confidence']
    else:
        # Fallback if detector not available
        emotion = 'neutral'
        confidence = 0.5
    
    # Get therapeutic response
    response = chatbot.get_therapeutic_response(emotion)
    
    # Store in history
    chat_entry = {
        'timestamp': datetime.datetime.now().isoformat(),
        'message': message,
        'emotion': emotion,
        'confidence': confidence,
        'response': response['message'],
        'activities': response['activities']
    }
    chatbot.chat_history.append(chat_entry)
    
    return jsonify({
        'success': True,
        'emotion': emotion,
        'confidence': float(confidence),
        'response': response['message'],
        'activities': response['activities'][:3],
        'music': response['music'][0] if response['music'] else "Calm instrumental music",
        'breathing': response['breathing'],
        'color': response['color'],
        'timestamp': datetime.datetime.now().isoformat()
    })

@app.route('/api/analytics', methods=['GET'])
def get_analytics():
    """Get analytics for therapist dashboard"""
    if not chatbot.chat_history:
        return jsonify({'success': False, 'error': 'No data available'})
    
    # Calculate emotion distribution
    emotion_counts = {}
    for entry in chatbot.chat_history:
        emotion = entry['emotion']
        emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
    
    total = len(chatbot.chat_history)
    percentages = {}
    for emotion, count in emotion_counts.items():
        percentages[emotion] = (count / total) * 100
    
    # Get recent messages
    recent_messages = chatbot.chat_history[-10:] if len(chatbot.chat_history) >= 10 else chatbot.chat_history
    
    return jsonify({
        'success': True,
        'analytics': {
            'total_messages': total,
            'emotion_distribution': percentages,
            'most_common_emotion': max(emotion_counts.items(), key=lambda x: x[1])[0] if emotion_counts else 'neutral',
            'recent_messages': recent_messages
        }
    })

@app.route('/api/export', methods=['GET'])
def export_data():
    """Export chat data as CSV"""
    if not chatbot.chat_history:
        return jsonify({'error': 'No data to export'}), 404
    
    # Create CSV
    filename = f'chat_export_{datetime.datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
    filepath = f'exports/{filename}'
    
    os.makedirs('exports', exist_ok=True)
    
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Timestamp', 'Message', 'Emotion', 'Confidence', 'Response', 'Activities'])
        
        for entry in chatbot.chat_history:
            writer.writerow([
                entry['timestamp'],
                entry['message'],
                entry['emotion'],
                entry['confidence'],
                entry['response'],
                '; '.join(entry['activities'])
            ])
    
    return send_file(filepath, as_attachment=True)

@app.route('/api/music/recommend', methods=['POST'])
def recommend_music():
    data = request.json
    emotion = data.get('emotion', 'calm')
    
    music_db = {
        'happy': [
            {'title': 'Happy - Pharrell Williams', 'url': 'https://youtube.com/watch?v=ZbZSe6N_BXs', 'genre': 'Pop'},
            {'title': "Don't Stop Me Now - Queen", 'url': 'https://youtube.com/watch?v=HgzGwKwLmgM', 'genre': 'Rock'}
        ],
        'sad': [
            {'title': 'Someone Like You - Adele', 'url': 'https://youtube.com/watch?v=hLQl3WQQoQ0', 'genre': 'Pop'},
            {'title': 'Hurt - Johnny Cash', 'url': 'https://youtube.com/watch?v=vt1Pwfnh5pc', 'genre': 'Country'}
        ],
        'stressed': [
            {'title': 'Weightless - Marconi Union', 'url': 'https://youtube.com/watch?v=UfcAVejslrU', 'genre': 'Ambient'},
            {'title': 'Clair de Lune - Debussy', 'url': 'https://youtube.com/watch?v=CvFH_6DNRCY', 'genre': 'Classical'}
        ]
    }
    
    recommendations = music_db.get(emotion, music_db['stressed'])
    
    return jsonify({
        'success': True,
        'emotion': emotion,
        'recommendations': recommendations
    })

if __name__ == '__main__':
    import os
    
    # Create necessary directories
    os.makedirs('exports', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    os.makedirs('templates', exist_ok=True)
    
    # Get port from environment variable (Render provides this)
    port = int(os.environ.get("PORT", 5000))
    
    print("="*60)
    print("🚀 EMOTION HEALING CHATBOT")
    print("="*60)
    print(f"\n🌐 Starting server on port {port}")
    
    # Run without debug mode for production
    app.run(host='0.0.0.0', port=port, debug=False)