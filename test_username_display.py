import requests
import json

# Test the username display functionality
def test_username_display():
    base_url = "http://localhost:5000"
    
    # Create a session
    session = requests.Session()
    
    # Test 1: Login and check if username is displayed
    print("=== Testing Username Display ===")
    
    # Login
    login_data = {
        'username': 'admin',
        'password': 'password'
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
                if "Welcome," in page_content and "admin" in page_content:
                    print("SUCCESS: Username is displayed correctly in welcome message")
                    return True
                else:
                    print("ISSUE: Username not found in welcome message")
                    print("Page content snippet:")
                    # Find the welcome section
                    welcome_start = page_content.find("Welcome,")
                    if welcome_start != -1:
                        welcome_snippet = page_content[welcome_start:welcome_start+100]
                        print(welcome_snippet)
                    return False
            else:
                print(f"Failed to access home page: {response.status_code}")
                return False
        else:
            print(f"Login failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"Error during test: {e}")
        return False

if __name__ == "__main__":
    test_username_display()
