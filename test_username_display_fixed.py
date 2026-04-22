import requests
import json

# Test the username display functionality with test user
def test_username_display():
    base_url = "http://localhost:5000"
    
    # Create a session
    session = requests.Session()
    
    print("=== Testing Username Display with Test User ===")
    
    # Login with test user
    login_data = {
        'username': 'testuser',
        'password': 'testpass'
    }
    
    try:
        # First try to login
        response = session.post(f"{base_url}/login", data=login_data)
        print(f"Login response status: {response.status_code}")
        
        if response.status_code == 302:  # Redirect to home
            # Get the home page
            response = session.get(f"{base_url}/")
            print(f"Home page status: {response.status_code}")
            
            if response.status_code == 200:
                # Check if username is in the page content
                page_content = response.text
                if "Welcome," in page_content and "testuser" in page_content:
                    print("SUCCESS: Username 'testuser' is displayed correctly in welcome message")
                    return True
                else:
                    print("ISSUE: Username not found in welcome message")
                    print("Looking for 'Welcome,' in page content...")
                    welcome_start = page_content.find("Welcome,")
                    if welcome_start != -1:
                        welcome_snippet = page_content[welcome_start:welcome_start+200]
                        print(f"Welcome section found: {welcome_snippet}")
                    else:
                        print("No 'Welcome,' found in page content")
                    return False
            else:
                print(f"Failed to access home page: {response.status_code}")
                return False
        else:
            print(f"Login failed: {response.status_code}")
            if response.status_code == 200:
                print("Login returned 200, checking for error messages...")
                print(response.text[:500])  # Print first 500 chars of response
            return False
            
    except Exception as e:
        print(f"Error during test: {e}")
        return False

if __name__ == "__main__":
    test_username_display()
