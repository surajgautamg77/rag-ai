import os
import json

def helper_function():
    """A simple helper function for the bot module."""
    return "This is a helper function for the bot module."

def ensure_directories_exist(directories):
    """Ensure that all specified directories exist."""
    for dir_path in directories:
        os.makedirs(dir_path, exist_ok=True)
        
def load_json_file(file_path, default=None):
    """
    Load and parse a JSON file.
    
    Args:
        file_path: Path to the JSON file
        default: Value to return if loading fails
    
    Returns:
        Parsed JSON content or default value on failure
    """
    if not os.path.exists(file_path):
        return default
        
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            return json.load(file)
    except (json.JSONDecodeError, IOError) as e:
        print(f"Error loading {file_path}: {str(e)}")
        return default

def save_json_file(file_path, data):
    """
    Save data to a JSON file.
    
    Args:
        file_path: Path where to save the JSON file
        data: Data to save (must be JSON serializable)
    
    Returns:
        True if successful, False otherwise
    """
    try:
        # Make sure the directory exists
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        with open(file_path, 'w', encoding='utf-8') as file:
            json.dump(data, file, indent=2)
        return True
    except Exception as e:
        print(f"Error saving {file_path}: {str(e)}")
        return False