import requests
import json
import time

def test_camera_integration():
    base_url = "http://localhost:5000"
    
    print("=== Testing Camera Integration ===")
    
    # Test 1: Login first
    session = requests.Session()
    
    login_data = {
        'username': 'testuser',
        'password': 'testpass'
    }
    
    try:
        response = session.post(f"{base_url}/login", data=login_data)
        print(f"Login response: {response.status_code}")
        
        if response.status_code == 302:
            print("Login successful")
            
            # Test 2: Start camera
            response = session.get(f"{base_url}/start")
            print(f"Camera start response: {response.status_code}")
            
            if response.status_code == 200:
                try:
                    data = response.json()
                    print(f"Camera response: {data}")
                    
                    if "message" in data:
                        print("SUCCESS: Camera started successfully from web app")
                        return True
                    elif "error" in data:
                        print(f"Camera error: {data['error']}")
                        return False
                except:
                    print("Camera started (HTML response)")
                    return True
            else:
                print(f"Failed to start camera: {response.status_code}")
                return False
        else:
            print("Login failed")
            return False
            
    except Exception as e:
        print(f"Error during test: {e}")
        return False

if __name__ == "__main__":
    test_camera_integration()
