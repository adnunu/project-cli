import json
import os
from datetime import datetime
from models import User, Project, Task

DATA_FILE = "data/data.json"

def save_data(users):
    """Save all users to JSON file"""
    try:
        # Create data directory if it doesn't exist
        os.makedirs("data", exist_ok=True)
        
        data = {
            'users': [user.to_dict() for user in users],
            'last_updated': datetime.now().isoformat()
        }
        
        with open(DATA_FILE, 'w') as f:
            json.dump(data, f, indent=2)
        
        return True
    except Exception as e:
        print(f"Error saving data: {e}")
        return False

def load_data():
    """Load all users from JSON file"""
    if not os.path.exists(DATA_FILE):
        return []
    
    try:
        with open(DATA_FILE, 'r') as f:
            data = json.load(f)
        
        users = []
        for user_data in data.get('users', []):
            users.append(User.from_dict(user_data))
        
        return users
    except Exception as e:
        print(f"Error loading data: {e}")
        return []

def find_user_by_name(users, name):
    """Find a user by name (case-insensitive, partial match)"""
    name = name.lower()
    for user in users:
        if user.name.lower() == name or user.name.lower().startswith(name):
            return user
    return None

def find_project_by_title(users, title):
    """Find a project by title across all users"""
    title = title.lower()
    for user in users:
        for project in user.projects:
            if project.title.lower() == title or project.title.lower().startswith(title):
                return user, project
    return None, None

def format_date(date_string):
    """Format date for display"""
    if not date_string:
        return "No due date"
    try:
        date_obj = datetime.fromisoformat(date_string)
        return date_obj.strftime("%Y-%m-%d")
    except:
        return date_string