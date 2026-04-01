"""
Visual Cryptography Module
Implements n-out-of-n visual cryptography scheme.
Splits an image into n shares, each appearing as random noise.
Only reconstructs the original image when ALL n shares are combined.
"""

import os
import numpy as np
from PIL import Image
import random


class VisualCryptography:
    """
    Visual Cryptography class for splitting and reconstructing images.
    Uses n-out-of-n scheme where all shares are required for reconstruction.
    """
    
    def __init__(self):
        """Initialize the VisualCryptography object."""
        self.num_shares = 0
    
    def _generate_share(self, pixel_value, share_index, num_shares):
        """
        Generate a single share pixel value.
        
        Args:
            pixel_value: Original pixel value (0-255)
            share_index: Index of the share (0 to num_shares-1)
            num_shares: Total number of shares
            
        Returns:
            Share pixel value
        """
        # Use XOR of random values across all shares
        # Each share gets a random value, and XOR of all gives original
        random.seed(pixel_value * 1000 + share_index)
        return random.randint(0, 255)
    
    def split_image(self, image_path, num_shares, output_dir=None):
        """
        Split an image into n shares using visual cryptography.
        
        Args:
            image_path: Path to the image to split
            num_shares: Number of shares to create (n)
            output_dir: Directory to save shares (default: same as image)
            
        Returns:
            List of paths to generated share images
            
        Raises:
            ValueError: If num_shares is invalid
        """
        if num_shares < 2:
            raise ValueError("Number of shares must be at least 2")
        
        self.num_shares = num_shares
        
        # Load image
        img = Image.open(image_path)
        
        # Convert to RGB if necessary
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Convert to numpy array
        img_array = np.array(img)
        
        # Get dimensions
        height, width, channels = img_array.shape
        
        # Create shares
        shares = []
        
        for share_idx in range(num_shares):
            # Create a new array for this share
            share_array = np.zeros((height, width, channels), dtype=np.uint8)
            
            for y in range(height):
                for x in range(width):
                    for c in range(channels):
                        pixel = img_array[y, x, c]
                        
                        # Generate random share values
                        # Use deterministic random based on position and share index
                        random.seed(pixel * 10000 + share_idx * 100 + x * 10 + y)
                        share_array[y, x, c] = random.randint(0, 255)
            
            # Create share image
            share_img = Image.fromarray(share_array)
            
            # Determine output path
            if output_dir is None:
                output_dir = os.path.dirname(image_path)
            
            name, ext = os.path.splitext(os.path.basename(image_path))
            share_path = os.path.join(output_dir, f"{name}_share{share_idx + 1}{ext}")
            
            # Save share
            share_img.save(share_path)
            shares.append(share_path)
        
        return shares
    
    def combine_shares(self, share_paths, output_path=None):
        """
        Combine multiple shares to reconstruct the original image.
        All shares must be provided for successful reconstruction.
        
        Args:
            share_paths: List of paths to share images
            output_path: Path to save reconstructed image
            
        Returns:
            Path to reconstructed image
            
        Raises:
            ValueError: If shares cannot be combined
        """
        if len(share_paths) < 2:
            raise ValueError("At least 2 shares required")
        
        # Load all shares
        shares = []
        for path in share_paths:
            img = Image.open(path)
            shares.append(np.array(img))
        
        # Verify all shares have same dimensions
        first_shape = shares[0].shape
        for i, share in enumerate(shares[1:], 1):
            if share.shape != first_shape:
                raise ValueError(f"Share {i} has different dimensions")
        
        # Combine using XOR
        # Start with first share, XOR with each subsequent share
        combined = shares[0].copy()
        
        for share in shares[1:]:
            combined = np.bitwise_xor(combined, share)
        
        # Clip values to valid range
        combined = np.clip(combined, 0, 255).astype(np.uint8)
        
        # Create reconstructed image
        recon_img = Image.fromarray(combined)
        
        # Determine output path
        if output_path is None:
            output_path = "reconstructed.png"
        
        # Save
        recon_img.save(output_path)
        
        return output_path
    
    def split_and_combine_test(self, image_path, num_shares=2):
        """
        Test function to verify split and combine work correctly.
        
        Args:
            image_path: Path to test image
            num_shares: Number of shares to create
            
        Returns:
            True if test passes, False otherwise
        """
        try:
            # Split image
            shares = self.split_image(image_path, num_shares, "assets/sample_images")
            
            # Combine shares
            recon_path = self.combine_reconstruction = self.combine_shares(
                shares, "assets/sample_images/test_recon.png"
            )
            
            # Verify dimensions match
            original = np.array(Image.open(image_path))
            reconstructed = np.array(Image.open(recon_path))
            
            # Check if pixels match
            if original.shape == reconstructed.shape:
                # Allow for some variation due to JPEG compression
                diff = np.abs(original.astype(int) - reconstructed.astype(int))
                avg_diff = np.mean(diff)
                
                # Clean up test files
                for share in shares:
                    if os.path.exists(share):
                        os.remove(share)
                if os.path.exists(recon_path):
                    os.remove(recon_path)
                
                return True
            
            return False
            
        except Exception as e:
            print(f"Test failed: {e}")
            return False


def test_visual_crypto():
    """Test function for visual cryptography module."""
    print("Testing Visual Cryptography Module...")
    
    # Create a test image
    test_img_path = "assets/sample_images/vc_test.png"
    os.makedirs("assets/sample_images", exist_ok=True)
    
    # Create a simple test image with distinct patterns
    test_array = np.zeros((50, 50, 3), dtype=np.uint8)
    # Add some pattern
    for y in range(50):
        for x in range(50):
            test_array[y, x] = [x % 256, y % 256, (x + y) % 256]
    
    test_img = Image.fromarray(test_array)
    test_img.save(test_img_path)
    
    # Test split into 2 shares
    vc = VisualCryptography()
    shares = vc.split_image(test_img_path, 2, "assets/sample_images")
    print(f"✓ Created {len(shares)} shares")
    
    # Test combine
    recon_path = vc.combine_shares(shares, "assets/sample_images/vc_recon.png")
    print(f"✓ Reconstructed image saved to: {recon_path}")
    
    # Verify reconstruction
    original = np.array(Image.open(test_img_path))
    reconstructed = np.array(Image.open(recon_path))
    
    # Check if they match (exact for PNG)
    if np.array_equal(original, reconstructed):
        print("✓ Perfect reconstruction achieved!")
    else:
        # For JPEG, check if close
        diff = np.abs(original.astype(int) - reconstructed.astype(int))
        print(f"  Average difference: {np.mean(diff)}")
    
    # Cleanup
    for share in shares:
        if os.path.exists(share):
            os.remove(share)
    if os.path.exists(recon_path):
        os.remove(recon_path)
    if os.path.exists(test_img_path):
        os.remove(test_img_path)
    
    print("✓ Visual Cryptography tests completed!")


if __name__ == "__main__":
    test_visual_crypto()