"""
XOR Encryption Module
Implements XOR encryption for image shares.
Uses key cycling for enhanced security.
"""

import os
import numpy as np
from PIL import Image


class XOREncryption:
    """
    XOR Encryption class for encrypting and decrypting image data.
    Uses key cycling to extend short keys to cover all pixel data.
    """
    
    def __init__(self):
        """Initialize the XOREncryption object."""
        pass
    
    def _expand_key(self, key, length):
        """
        Expand a short key to match the required length using cycling.
        
        Args:
            key: Original encryption key (string)
            length: Required length of expanded key
            
        Returns:
            Expanded key as numpy array
        """
        # Convert key to bytes
        key_bytes = key.encode('utf-8')
        
        # Cycle the key to required length
        expanded = np.array([key_bytes[i % len(key_bytes)] for i in range(length)])
        
        return expanded
    
    def encrypt_image(self, image_path, key, output_path=None):
        """
        Encrypt an image using XOR encryption.
        
        Args:
            image_path: Path to the image to encrypt
            key: Encryption key (string)
            output_path: Path to save encrypted image
            
        Returns:
            Path to encrypted image
        """
        if not key:
            raise ValueError("Encryption key cannot be empty")
        
        # Load image
        img = Image.open(image_path)
        
        # Convert to numpy array
        img_array = np.array(img)
        
        # Flatten for processing
        flat_array = img_array.flatten()
        
        # Expand key to match data length
        expanded_key = self._expand_key(key, len(flat_array))
        
        # XOR each byte with key
        encrypted_flat = np.bitwise_xor(flat_array, expanded_key.astype(np.uint8))
        
        # Reshape back
        encrypted_array = encrypted_flat.reshape(img_array.shape).astype(np.uint8)
        
        # Create encrypted image
        encrypted_img = Image.fromarray(encrypted_array)
        
        # Determine output path
        if output_path is None:
            name, ext = os.path.splitext(image_path)
            output_path = f"{name}_encrypted{ext}"
        
        # Save
        encrypted_img.save(output_path)
        
        return output_path
    
    def decrypt_image(self, encrypted_path, key, output_path=None):
        """
        Decrypt an image using XOR encryption.
        XOR encryption is symmetric, so decryption is the same as encryption.
        
        Args:
            encrypted_path: Path to the encrypted image
            key: Decryption key (must match encryption key)
            output_path: Path to save decrypted image
            
        Returns:
            Path to decrypted image
        """
        if not key:
            raise ValueError("Decryption key cannot be empty")
        
        # Load encrypted image
        img = Image.open(encrypted_path)
        
        # Convert to numpy array
        img_array = np.array(img)
        
        # Flatten for processing
        flat_array = img_array.flatten()
        
        # Expand key to match data length
        expanded_key = self._expand_key(key, len(flat_array))
        
        # XOR each byte with key (same operation for decryption)
        decrypted_flat = np.bitwise_xor(flat_array, expanded_key.astype(np.uint8))
        
        # Reshape back
        decrypted_array = decrypted_flat.reshape(img_array.shape).astype(np.uint8)
        
        # Create decrypted image
        decrypted_img = Image.fromarray(decrypted_array)
        
        # Determine output path
        if output_path is None:
            name, ext = os.path.splitext(encrypted_path)
            output_path = f"{name}_decrypted{ext}"
        
        # Save
        decrypted_img.save(output_path)
        
        return output_path
    
    def encrypt_bytes(self, data, key):
        """
        Encrypt raw bytes using XOR.
        
        Args:
            data: Bytes to encrypt
            key: Encryption key (string)
            
        Returns:
            Encrypted bytes
        """
        if not key:
            raise ValueError("Encryption key cannot be empty")
        
        # Convert key to bytes
        key_bytes = key.encode('utf-8')
        
        # XOR each byte with cycling key
        encrypted = bytes([
            data[i] ^ key_bytes[i % len(key_bytes)] 
            for i in range(len(data))
        ])
        
        return encrypted
    
    def decrypt_bytes(self, encrypted_data, key):
        """
        Decrypt raw bytes using XOR.
        
        Args:
            encrypted_data: Encrypted bytes
            key: Decryption key (string)
            
        Returns:
            Decrypted bytes
        """
        # XOR is symmetric, so decryption is the same as encryption
        return self.encrypt_bytes(encrypted_data, key)


def test_xor_encryption():
    """Test function for XOR encryption module."""
    print("Testing XOR Encryption Module...")
    
    # Create a test image
    test_img_path = "assets/sample_images/xor_test.png"
    os.makedirs("assets/sample_images", exist_ok=True)
    
    # Create a simple test image
    test_array = np.random.randint(0, 255, (50, 50, 3), dtype=np.uint8)
    test_img = Image.fromarray(test_array)
    test_img.save(test_img_path)
    
    # Test encryption
    xor_enc = XOREncryption()
    key = "SecretKey123"
    
    encrypted_path = xor_enc.encrypt_image(test_img_path, key, "assets/sample_images/xor_enc.png")
    print(f"✓ Encrypted image saved to: {encrypted_path}")
    
    # Test decryption
    decrypted_path = xor_enc.decrypt_image(encrypted_path, key, "assets/sample_images/xor_dec.png")
    print(f"✓ Decrypted image saved to: {decrypted_path}")
    
    # Verify
    original = np.array(Image.open(test_img_path))
    decrypted = np.array(Image.open(decrypted_path))
    
    if np.array_equal(original, decrypted):
        print("✓ Perfect encryption/decryption achieved!")
    else:
        print("✗ Encryption/decryption failed!")
    
    # Cleanup
    if os.path.exists(test_img_path):
        os.remove(test_img_path)
    if os.path.exists(encrypted_path):
        os.remove(encrypted_path)
    if os.path.exists(decrypted_path):
        os.remove(decrypted_path)
    
    print("✓ XOR Encryption tests completed!")


if __name__ == "__main__":
    test_xor_encryption()