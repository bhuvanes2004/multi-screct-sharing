"""
LSB Steganography Module
Hides secret text inside an image using Least Significant Bit steganography.
Extracts hidden data without loss.
"""

import os
import numpy as np
from PIL import Image


class Steganography:
    """
    LSB Steganography class for hiding and extracting text from images.
    """
    
    def __init__(self):
        """Initialize the Steganography object."""
        self.max_bytes = 0
    
    def _prepare_text(self, text):
        """
        Prepare text for embedding by adding length header.
        
        Args:
            text: Secret text to hide
            
        Returns:
            Binary representation of text with length header
        """
        # Add length of text as header (32-bit integer)
        text_length = len(text)
        length_bytes = text_length.to_bytes(4, byteorder='big')
        
        # Convert text to bytes and add length header
        text_bytes = text.encode('utf-8')
        combined = length_bytes + text_bytes
        
        # Convert to binary string
        binary = ''.join(format(byte, '08b') for byte in combined)
        
        return binary
    
    def _extract_text(self, binary_data):
        """
        Extract text from binary data.
        
        Args:
            binary_data: Binary string from image
            
        Returns:
            Extracted text
        """
        # Extract length from first 32 bits
        length = int(binary_data[:32], 2)
        
        # Extract text bytes
        text_bytes = binary_data[32:32 + (length * 8)]
        
        # Convert binary to bytes
        bytes_list = []
        for i in range(0, len(text_bytes), 8):
            byte = text_bytes[i:i+8]
            bytes_list.append(int(byte, 2))
        
        return bytes(bytes_list).decode('utf-8')
    
    def hide_text(self, image_path, text, output_path=None):
        """
        Hide text inside an image using LSB steganography.
        
        Args:
            image_path: Path to the cover image
            text: Secret text to hide
            output_path: Path to save stego image (default: adds '_stego' suffix)
            
        Returns:
            Path to the stego image
            
        Raises:
            ValueError: If text is too large for the image
        """
        # Load image
        img = Image.open(image_path)
        
        # Convert to RGB if necessary
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Get image dimensions
        width, height = img.size
        
        # Calculate maximum bytes that can be hidden
        self.max_bytes = (width * height * 3) // 8
        
        # Prepare binary data
        binary_data = self._prepare_text(text)
        
        # Check if text fits
        if len(binary_data) > self.max_bytes:
            raise ValueError(
                f"Text too large for image. Maximum: {self.max_bytes} bytes, "
                f"Required: {len(binary_data) // 8} bytes"
            )
        
        # Convert image to numpy array
        img_array = np.array(img)
        
        # Flatten the array for easier processing
        flat_array = img_array.flatten()
        
        # Embed binary data into LSB of each pixel
        for i, bit in enumerate(binary_data):
            # Clear LSB and set new bit
            flat_array[i] = (flat_array[i] & 0xFE) | int(bit)
        
        # Reshape back to original dimensions
        stego_array = flat_array.reshape(img_array.shape)
        
        # Create stego image
        stego_img = Image.fromarray(stego_array.astype(np.uint8))
        
        # Determine output path
        if output_path is None:
            name, ext = os.path.splitext(image_path)
            output_path = f"{name}_stego{ext}"
        
        # Save stego image
        stego_img.save(output_path)
        
        return output_path
    
    def extract_text(self, stego_image_path):
        """
        Extract hidden text from a stego image.
        
        Args:
            stego_image_path: Path to the stego image
            
        Returns:
            Extracted secret text
            
        Raises:
            ValueError: If no hidden data found
        """
        # Load stego image
        img = Image.open(stego_image_path)
        
        # Convert to numpy array
        img_array = np.array(img)
        
        # Flatten the array
        flat_array = img_array.flatten()
        
        # Extract LSB from each pixel
        binary_data = ''.join(str(pixel & 1) for pixel in flat_array[:len(flat_array)])
        
        # Try to extract text
        try:
            # First get the length from first 32 bits
            length = int(binary_data[:32], 2)
            
            # Validate length
            if length <= 0 or length > self.max_bytes:
                raise ValueError("No hidden data found or data corrupted")
            
            # Extract the text
            text = self._extract_text(binary_data)
            return text
            
        except (ValueError, UnicodeDecodeError) as e:
            raise ValueError("No hidden data found in this image")
    
    def calculate_capacity(self, image_path):
        """
        Calculate the maximum bytes that can be hidden in an image.
        
        Args:
            image_path: Path to the image
            
        Returns:
            Maximum bytes that can be hidden
        """
        img = Image.open(image_path)
        width, height = img.size
        return (width * height * 3) // 8


def test_steganography():
    """Test function for steganography module."""
    print("Testing Steganography Module...")
    
    # Create a test image
    test_img_path = "assets/sample_images/test_cover.png"
    os.makedirs("assets/sample_images", exist_ok=True)
    
    # Create a simple test image
    test_array = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
    test_img = Image.fromarray(test_array)
    test_img.save(test_img_path)
    
    # Test hide text
    secret_text = "Hello, Secret World!"
    stego_path = "assets/sample_images/test_stego.png"
    
    steg = Steganography()
    result_path = steg.hide_text(test_img_path, secret_text, stego_path)
    print(f"✓ Text hidden successfully in: {result_path}")
    
    # Test extract text
    extracted = steg.extract_text(stego_path)
    print(f"✓ Extracted text: {extracted}")
    
    # Verify
    assert extracted == secret_text, "Text mismatch!"
    print("✓ All tests passed!")
    
    # Cleanup
    if os.path.exists(test_img_path):
        os.remove(test_img_path)
    if os.path.exists(stego_path):
        os.remove(stego_path)


if __name__ == "__main__":
    test_steganography()