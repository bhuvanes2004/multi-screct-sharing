"""
Utility Module
Provides common utility functions for the secret sharing application.
"""

import os
import hashlib
import json
from datetime import datetime


def ensure_directory(path):
    """
    Ensure a directory exists, create if it doesn't.
    
    Args:
        path: Directory path
    """
    if not os.path.exists(path):
        os.makedirs(path)


def get_file_extension(filename):
    """
    Get the file extension from a filename.
    
    Args:
        filename: Filename
        
    Returns:
        Extension including the dot
    """
    return os.path.splitext(filename)[1].lower()


def is_valid_image(filename):
    """
    Check if a file is a valid image format.
    
    Args:
        filename: Filename to check
        
    Returns:
        True if valid image format, False otherwise
    """
    valid_extensions = ['.png', '.jpg', '.jpeg', '.bmp', '.gif', '.tiff', '.webp']
    return get_file_extension(filename) in valid_extensions


def generate_unique_filename(prefix, extension):
    """
    Generate a unique filename with timestamp.
    
    Args:
        prefix: Filename prefix
        extension: File extension
        
    Returns:
        Unique filename
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{timestamp}{extension}"


def hash_string(text):
    """
    Generate SHA-256 hash of a string.
    
    Args:
        text: String to hash
        
    Returns:
        Hexadecimal hash string
    """
    return hashlib.sha256(text.encode()).hexdigest()


def validate_key(key):
    """
    Validate encryption key.
    
    Args:
        key: Encryption key
        
    Returns:
        True if valid, False otherwise
    """
    if not key or len(key) < 4:
        return False
    return True


def format_size(size_bytes):
    """
    Format file size in human-readable format.
    
    Args:
        size_bytes: Size in bytes
        
    Returns:
        Formatted size string
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.2f} TB"


def get_file_size(filepath):
    """
    Get file size in bytes.
    
    Args:
        filepath: Path to file
        
    Returns:
        File size in bytes
    """
    return os.path.getsize(filepath)


def save_json(data, filepath):
    """
    Save data to JSON file.
    
    Args:
        data: Data to save
        filepath: Path to JSON file
    """
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)


def load_json(filepath):
    """
    Load data from JSON file.
    
    Args:
        filepath: Path to JSON file
        
    Returns:
        Loaded data
    """
    with open(filepath, 'r') as f:
        return json.load(f)


def get_timestamp():
    """
    Get current timestamp as formatted string.
    
    Returns:
        Formatted timestamp
    """
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def cleanup_temp_files(filepaths):
    """
    Remove temporary files.
    
    Args:
        filepaths: List of file paths to remove
    """
    for filepath in filepaths:
        if filepath and os.path.exists(filepath):
            try:
                os.remove(filepath)
            except Exception as e:
                print(f"Warning: Could not remove {filepath}: {e}")


class OperationResult:
    """
    Class to represent operation results.
    """
    
    def __init__(self, success, message=None, data=None):
        """
        Initialize operation result.
        
        Args:
            success: Boolean indicating success
            message: Optional message
            data: Optional data
        """
        self.success = success
        self.message = message or ("Success" if success else "Failed")
        self.data = data
    
    def to_dict(self):
        """Convert to dictionary."""
        return {
            'success': self.success,
            'message': self.message,
            'data': self.data
        }
    
    def __repr__(self):
        return f"OperationResult(success={self.success}, message='{self.message}')"


def test_utils():
    """Test function for utility module."""
    print("Testing Utility Module...")
    
    # Test ensure_directory
    ensure_directory("test_dir")
    assert os.path.exists("test_dir")
    print("✓ ensure_directory works")
    
    # Test get_file_extension
    ext = get_file_extension("image.png")
    assert ext == ".png"
    print("✓ get_file_extension works")
    
    # Test is_valid_image
    assert is_valid_image("test.png") == True
    assert is_valid_image("test.txt") == False
    print("✓ is_valid_image works")
    
    # Test validate_key
    assert validate_key("short") == False
    assert validate_key("longenoughkey") == True
    print("✓ validate_key works")
    
    # Test format_size
    size = format_size(1024)
    assert "1.00 KB" in size
    print("✓ format_size works")
    
    # Test hash_string
    hashed = hash_string("test")
    assert len(hashed) == 64
    print("✓ hash_string works")
    
    # Test cleanup
    test_file = "test_dir/test.txt"
    with open(test_file, 'w') as f:
        f.write("test")
    cleanup_temp_files([test_file])
    assert not os.path.exists(test_file)
    print("✓ cleanup_temp_files works")
    
    # Test OperationResult
    result = OperationResult(True, "Test passed", {"key": "value"})
    assert result.success == True
    assert result.message == "Test passed"
    assert result.data["key"] == "value"
    print("✓ OperationResult works")
    
    # Cleanup
    if os.path.exists("test_dir"):
        os.rmdir("test_dir")
    
    print("✓ Utility tests completed!")


if __name__ == "__main__":
    test_utils()