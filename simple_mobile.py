# simple_mobile.py - Console mobile app
import requests
import json
import time
import sys

class MobileChatbot:
    def __init__(self):
        self.api_url = "http://localhost:5000/api"
        self.chat_history = []
    
    def run(self):
        """Run the mobile chatbot"""
        print("\n" + "="*50)
        print("📱 MOBILE EMOTION CHATBOT")
        print("="*50)
        print("\nHello! I'm your emotional healing assistant.")
        print("Type 'quit' to exit, 'help' for commands.")
        
        while True:
            print("\n" + "="*30)
            print("MAIN MENU")
            print("="*30)
            print("1. 💬 Start Chat")
            print("2. 🎵 Get Music Recommendations")
            print("3. 🧘 Breathing Exercise")
            print("4. 📊 View Chat History")
            print("5. 🚨 Emergency Resources")
            print("6. ❌ Exit")
            print("="*30)
            
            choice = input("\nChoose option (1-6): ").strip()
            
            if choice == '1':
                self.start_chat()
            elif choice == '2':
                self.get_music()
            elif choice == '3':
                self.breathing_exercise()
            elif choice == '4':
                self.view_history()
            elif choice == '5':
                self.emergency_resources()
            elif choice == '6':
                print("\n👋 Goodbye! Take care of yourself. 💖")
                break
            else:
                print("❌ Invalid choice. Please try again.")
    
    def start_chat(self):
        """Start chat session"""
        print("\n" + "="*30)
        print("💬 CHAT MODE")
        print("="*30)
        print("\nShare how you're feeling...")
        print("Type 'back' to return to menu")
        print("="*30)
        
        while True:
            message = input("\nYou: ").strip()
            
            if message.lower() == 'back':
                break
            
            if not message:
                continue
            
            try:
                # Send to API
                response = requests.post(f"{self.api_url}/chat", 
                                       json={"message": message},
                                       timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    print(f"\n🤖 Bot: {data['response']}")
                    print(f"   Emotion detected: {data['emotion'].upper()}")
                    print(f"   Confidence: {data['confidence']:.1%}")
                    
                    # Store in history
                    self.chat_history.append({
                        'time': time.strftime("%H:%M"),
                        'message': message,
                        'emotion': data['emotion'],
                        'response': data['response']
                    })
                    
                    # Show suggestions
                    print("\n💡 Suggestions:")
                    for i, activity in enumerate(data['activities'], 1):
                        print(f"   {i}. {activity}")
                    
                    print(f"\n🎵 Music: {data['music']}")
                    print(f"🌬️  Breathing: {data['breathing']}")
                    
                else:
                    print("❌ Sorry, I'm having trouble connecting.")
                    
            except requests.exceptions.ConnectionError:
                print("❌ Cannot connect to server. Make sure the web app is running!")
                print("   Run: python app.py")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
    
    def get_music(self):
        """Get music recommendations"""
        print("\n" + "="*30)
        print("🎵 MUSIC RECOMMENDATIONS")
        print("="*30)
        
        print("\nHow are you feeling?")
        print("1. Happy")
        print("2. Sad")
        print("3. Angry")
        print("4. Stressed")
        print("5. Anxious")
        
        choice = input("\nChoose feeling (1-5): ").strip()
        
        emotion_map = {
            '1': 'happy',
            '2': 'sad', 
            '3': 'angry',
            '4': 'stressed',
            '5': 'anxious'
        }
        
        emotion = emotion_map.get(choice, 'calm')
        
        try:
            response = requests.post(f"{self.api_url}/music/recommend",
                                   json={"emotion": emotion},
                                   timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                
                print(f"\n🎧 Music for {emotion}:")
                print("="*30)
                
                for i, track in enumerate(data['recommendations'], 1):
                    print(f"\n{i}. {track['title']}")
                    print(f"   Genre: {track['genre']}")
                    print(f"   URL: {track['url']}")
            else:
                print("❌ Could not get recommendations.")
                
        except:
            print("❌ Connection failed. Here are some suggestions:")
            print("\n• Calm piano music")
            print("• Nature sounds")
            print("• Lo-fi beats")
            print("• Classical music")
    
    def breathing_exercise(self):
        """Guide breathing exercise"""
        print("\n" + "="*30)
        print("🧘 BREATHING EXERCISE")
        print("="*30)
        
        print("\nLet's practice 4-7-8 breathing:")
        print("• Inhale through nose for 4 seconds")
        print("• Hold breath for 7 seconds")
        print("• Exhale through mouth for 8 seconds")
        print("• Repeat 4 times\n")
        
        input("Press Enter when ready to begin...")
        
        print("\nGet comfortable and focus on your breath...\n")
        
        for i in range(4):
            print(f"🌀 Cycle {i+1}/4")
            print("  🎯 INHALE... 4")
            time.sleep(4)
            print("  🤫 HOLD... 7")
            time.sleep(7)
            print("  💨 EXHALE... 8")
            time.sleep(8)
            print()
        
        print("✅ Exercise complete!")
        print("Notice how you feel. Practice this daily for stress relief.")
    
    def view_history(self):
        """View chat history"""
        if not self.chat_history:
            print("\n📭 No chat history yet.")
            return
        
        print("\n" + "="*30)
        print("📊 CHAT HISTORY")
        print("="*30)
        
        for i, chat in enumerate(self.chat_history, 1):
            print(f"\n{i}. {chat['time']}")
            print(f"   You: {chat['message']}")
            print(f"   Emotion: {chat['emotion'].upper()}")
            print(f"   Bot: {chat['response'][:50]}...")
    
    def emergency_resources(self):
        """Show emergency resources"""
        print("\n" + "="*30)
        print("🚨 EMERGENCY RESOURCES")
        print("="*30)
        
        print("\nIf you're in crisis, please contact:")
        print("\n🌍 International:")
        print("• Crisis Text Line: Text HOME to 741741")
        print("• International Association for Suicide Prevention: https://www.iasp.info")
        
        print("\n🇺🇸 United States:")
        print("• National Suicide Prevention Lifeline: 988 or 1-800-273-8255")
        print("• Crisis Text Line: Text HOME to 741741")
        
        print("\n🇮🇳 India:")
        print("• Vandrevala Foundation: 1860-2662-345 / 1800-2333-330")
        print("• iCall: +91-9152987821")
        
        print("\n🇬🇧 United Kingdom:")
        print("• Samaritans: 116 123")
        print("• CALM: 0800 58 58 58")
        
        print("\n💖 Remember: You are not alone. Help is available.")
        print("Your mental health matters.")

def main():
    """Main function"""
    chatbot = MobileChatbot()
    
    try:
        chatbot.run()
    except KeyboardInterrupt:
        print("\n\n👋 Session ended. Take care!")
    except Exception as e:
        print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    main()