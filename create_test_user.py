import json
from werkzeug.security import generate_password_hash

# Create a simple test user with known credentials
users = {}

# Add test user with simple password
users['testuser'] = generate_password_hash('testpass')

# Save to users file
with open('users.json', 'w') as f:
    json.dump(users, f, indent=2)

print("Test user created:")
print("Username: testuser")
print("Password: testpass")
print("You can now login with these credentials.")
