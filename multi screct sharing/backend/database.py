"""
Database Module
Handles SQLite3 database operations for the secret sharing application.
Manages users, images, and shares metadata.
"""

import sqlite3
import os
import hashlib
from datetime import datetime


class Database:
    """
    Database class for managing SQLite3 operations.
    Handles users, images, and shares tables.
    """
    
    def __init__(self, db_path="database/app.db"):
        """
        Initialize the Database object.
        
        Args:
            db_path: Path to the SQLite database file
        """
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self):
        """Initialize the database and create tables if they don't exist."""
        # Create database directory if it doesn't exist
        db_dir = os.path.dirname(self.db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir, exist_ok=True)
        
        # Connect to database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create images table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS images (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                original_image_path TEXT,
                stego_image_path TEXT,
                secret_text TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        
        # Create shares table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS shares (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                image_id INTEGER,
                share_path TEXT NOT NULL,
                encryption_key TEXT NOT NULL,
                share_index INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (image_id) REFERENCES images(id)
            )
        """)
        
        conn.commit()
        conn.close()
    
    def _get_connection(self):
        """Get a database connection."""
        return sqlite3.connect(self.db_path)
    
    def _hash_password(self, password):
        """
        Hash a password using SHA-256.
        
        Args:
            password: Plain text password
            
        Returns:
            Hashed password
        """
        return hashlib.sha256(password.encode()).hexdigest()
    
    # User operations
    
    def create_user(self, username, password):
        """
        Create a new user.
        
        Args:
            username: Username
            password: Plain text password
            
        Returns:
            User ID
            
        Raises:
            sqlite3.IntegrityError: If username already exists
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        hashed_password = self._hash_password(password)
        
        cursor.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, hashed_password)
        )
        
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return user_id
    
    def authenticate_user(self, username, password):
        """
        Authenticate a user.
        
        Args:
            username: Username
            password: Plain text password
            
        Returns:
            User ID if authenticated, None otherwise
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        hashed_password = self._hash_password(password)
        
        cursor.execute(
            "SELECT id FROM users WHERE username = ? AND password = ?",
            (username, hashed_password)
        )
        
        result = cursor.fetchone()
        conn.close()
        
        return result[0] if result else None
    
    def get_user(self, user_id):
        """
        Get user by ID.
        
        Args:
            user_id: User ID
            
        Returns:
            User data as tuple or None
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT id, username, created_at FROM users WHERE id = ?", (user_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        return result
    
    # Image operations
    
    def create_image(self, user_id, original_path, stego_path, secret_text):
        """
        Record a new image entry.
        
        Args:
            user_id: User ID
            original_path: Path to original image
            stego_path: Path to stego image
            secret_text: Hidden secret text
            
        Returns:
            Image ID
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            """INSERT INTO images 
               (user_id, original_image_path, stego_image_path, secret_text) 
               VALUES (?, ?, ?, ?)""",
            (user_id, original_path, stego_path, secret_text)
        )
        
        image_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return image_id
    
    def get_image(self, image_id):
        """
        Get image by ID.
        
        Args:
            image_id: Image ID
            
        Returns:
            Image data as tuple or None
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            """SELECT id, user_id, original_image_path, stego_image_path, 
               secret_text, created_at FROM images WHERE id = ?""",
            (image_id,)
        )
        
        result = cursor.fetchone()
        conn.close()
        
        return result
    
    def get_user_images(self, user_id):
        """
        Get all images for a user.
        
        Args:
            user_id: User ID
            
        Returns:
            List of image records
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            """SELECT id, stego_image_path, secret_text, created_at 
               FROM images WHERE user_id = ? ORDER BY created_at DESC""",
            (user_id,)
        )
        
        results = cursor.fetchall()
        conn.close()
        
        return results
    
    # Share operations
    
    def create_share(self, image_id, share_path, encryption_key, share_index):
        """
        Record a new share.
        
        Args:
            image_id: Image ID
            share_path: Path to share file
            encryption_key: XOR encryption key
            share_index: Index of the share
            
        Returns:
            Share ID
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            """INSERT INTO shares 
               (image_id, share_path, encryption_key, share_index) 
               VALUES (?, ?, ?, ?)""",
            (image_id, share_path, encryption_key, share_index)
        )
        
        share_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return share_id
    
    def get_shares(self, image_id):
        """
        Get all shares for an image.
        
        Args:
            image_id: Image ID
            
        Returns:
            List of share records
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            """SELECT id, share_path, encryption_key, share_index 
               FROM shares WHERE image_id = ? ORDER BY share_index""",
            (image_id,)
        )
        
        results = cursor.fetchall()
        conn.close()
        
        return results
    
    def delete_image(self, image_id):
        """
        Delete an image and its shares.
        
        Args:
            image_id: Image ID
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Delete shares first
        cursor.execute("DELETE FROM shares WHERE image_id = ?", (image_id,))
        
        # Delete image
        cursor.execute("DELETE FROM images WHERE id = ?", (image_id,))
        
        conn.commit()
        conn.close()
    
    def get_all_images(self):
        """
        Get all images.
        
        Returns:
            List of all image records
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            """SELECT id, user_id, original_image_path, stego_image_path, 
               secret_text, created_at FROM images ORDER BY created_at DESC"""
        )
        
        results = cursor.fetchall()
        conn.close()
        
        return results


def test_database():
    """Test function for database module."""
    print("Testing Database Module...")
    
    # Create test database
    test_db = Database("database/test.db")
    
    # Test user creation
    user_id = test_db.create_user("testuser", "testpass123")
    print(f"✓ Created user with ID: {user_id}")
    
    # Test user authentication
    auth_id = test_db.authenticate_user("testuser", "testpass123")
    print(f"✓ Authenticated user with ID: {auth_id}")
    
    # Test image creation
    image_id = test_db.create_image(
        user_id, 
        "test_original.png", 
        "test_stego.png", 
        "Secret message"
    )
    print(f"✓ Created image with ID: {image_id}")
    
    # Test share creation
    share_id = test_db.create_share(
        image_id,
        "share1.png",
        "mykey123",
        1
    )
    print(f"✓ Created share with ID: {share_id}")
    
    # Test retrieving shares
    shares = test_db.get_shares(image_id)
    print(f"✓ Retrieved {len(shares)} share(s)")
    
    # Test retrieving image
    image = test_db.get_image(image_id)
    print(f"✓ Retrieved image: {image[3]}")
    
    # Test retrieving user images
    user_images = test_db.get_user_images(user_id)
    print(f"✓ Retrieved {len(user_images)} image(s) for user")
    
    # Cleanup
    if os.path.exists("database/test.db"):
        os.remove("database/test.db")
    
    print("✓ Database tests completed!")


if __name__ == "__main__":
    test_database()