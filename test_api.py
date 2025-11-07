"""
Test script for Chatbot API
Run this after starting the server to test the endpoints
"""
import requests
import json

BASE_URL = "http://localhost:8000/api"

def test_chatbot():
    """Test chatbot endpoint"""
    print("\n🤖 Testing Chatbot Endpoint...")
    print("=" * 50)
    
    url = f"{BASE_URL}/chatbot/chat"
    payload = {
        "message": "Hello! Can you recommend some relaxing music for studying?",
        "conversation_history": []
    }
    
    try:
        response = requests.post(url, json=payload)
        if response.status_code == 200:
            data = response.json()
            print("✅ Success!")
            print(f"Response: {data['response'][:200]}...")
            print(f"Tokens used: {data.get('usage', {}).get('total_tokens', 'N/A')}")
        else:
            print(f"❌ Error: {response.status_code}")
            print(response.json())
    except Exception as e:
        print(f"❌ Exception: {str(e)}")


def test_spotify_search_tracks():
    """Test Spotify track search"""
    print("\n🎵 Testing Spotify Track Search...")
    print("=" * 50)
    
    url = f"{BASE_URL}/spotify/tracks/search"
    payload = {
        "query": "The Beatles",
        "limit": 5
    }
    
    try:
        response = requests.post(url, json=payload)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Success! Found {data['total']} tracks")
            print("\nTop 5 results:")
            for i, track in enumerate(data['tracks'][:5], 1):
                print(f"{i}. {track['name']} - {', '.join(track['artists'])}")
        else:
            print(f"❌ Error: {response.status_code}")
            print(response.json())
    except Exception as e:
        print(f"❌ Exception: {str(e)}")


def test_spotify_search_artists():
    """Test Spotify artist search"""
    print("\n🎤 Testing Spotify Artist Search...")
    print("=" * 50)
    
    url = f"{BASE_URL}/spotify/artists/search"
    payload = {
        "query": "Queen",
        "limit": 3
    }
    
    try:
        response = requests.post(url, json=payload)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Success! Found {data['total']} artists")
            print("\nTop 3 results:")
            for i, artist in enumerate(data['artists'][:3], 1):
                print(f"{i}. {artist['name']}")
                print(f"   Genres: {', '.join(artist['genres'][:3]) if artist['genres'] else 'N/A'}")
                print(f"   Popularity: {artist['popularity']}")
        else:
            print(f"❌ Error: {response.status_code}")
            print(response.json())
    except Exception as e:
        print(f"❌ Exception: {str(e)}")


def test_combined_workflow():
    """Test combined chatbot + Spotify workflow"""
    print("\n🎭 Testing Combined Workflow...")
    print("=" * 50)
    
    # Step 1: Ask chatbot for music recommendation
    print("\n1️⃣ Asking chatbot for recommendation...")
    chat_url = f"{BASE_URL}/chatbot/chat"
    chat_payload = {
        "message": "Recommend me a good rock band from the 70s",
        "conversation_history": []
    }
    
    try:
        chat_response = requests.post(chat_url, json=chat_payload)
        if chat_response.status_code == 200:
            chat_data = chat_response.json()
            print(f"Chatbot says: {chat_data['response'][:150]}...")
            
            # Step 2: Search for recommended music on Spotify
            print("\n2️⃣ Searching on Spotify for 'Queen'...")
            spotify_url = f"{BASE_URL}/spotify/tracks/search"
            spotify_payload = {
                "query": "Queen Bohemian Rhapsody",
                "limit": 3
            }
            
            spotify_response = requests.post(spotify_url, json=spotify_payload)
            if spotify_response.status_code == 200:
                spotify_data = spotify_response.json()
                print(f"✅ Found {len(spotify_data['tracks'])} tracks!")
                for track in spotify_data['tracks'][:3]:
                    print(f"  🎵 {track['name']} - {', '.join(track['artists'])}")
                    print(f"     Listen: {track['spotify_url']}")
            else:
                print(f"❌ Spotify Error: {spotify_response.status_code}")
        else:
            print(f"❌ Chatbot Error: {chat_response.status_code}")
    except Exception as e:
        print(f"❌ Exception: {str(e)}")


def test_healthcheck():
    """Test health check endpoint"""
    print("\n💚 Testing Health Check...")
    print("=" * 50)
    
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ Server is healthy!")
            print(response.json())
        else:
            print(f"❌ Health check failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Exception: {str(e)}")


if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("🚀 Starting API Tests")
    print("=" * 50)
    print("\nMake sure the server is running at http://localhost:8000")
    print("And you have configured OPENAI_API_KEY and SPOTIFY credentials in .env")
    
    # Run tests
    test_healthcheck()
    test_chatbot()
    test_spotify_search_tracks()
    test_spotify_search_artists()
    test_combined_workflow()
    
    print("\n" + "=" * 50)
    print("✨ Tests completed!")
    print("=" * 50)
    print("\nVisit http://localhost:8000/docs for full API documentation")
