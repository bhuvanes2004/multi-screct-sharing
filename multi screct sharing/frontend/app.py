"""
Main Application Module
Multi-Secret Sharing Application with Steganography, Visual Cryptography, and XOR Encryption.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.steganography import Steganography
from backend.visual_crypto import VisualCryptography
from backend.xor_encryption import XOREncryption
from backend.database import Database
from backend.utils import ensure_directory, is_valid_image, validate_key, OperationResult
from frontend.components import (
    StyledFrame, StyledButton, StyledEntry, StyledLabel,
    ImagePreview, FileSelector, ProgressIndicator, StatusBar
)


class LoginWindow:
    """Login and Registration Window."""
    
    def __init__(self, parent, db, on_login_success):
        self.parent = parent
        self.db = db
        self.on_login_success = on_login_success
        
        self.window = tk.Toplevel(parent)
        self.window.title("Multi-Secret Sharing - Login")
        self.window.geometry("400x500")
        self.window.configure(bg='#2C3E50')
        self.window.resizable(False, False)
        
        # Center window
        self.window.transient(parent)
        self.window.grab_set()
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create login/register widgets."""
        # Title
        title_label = StyledLabel(
            self.window,
            text="Multi-Secret Sharing",
            font_size=24,
            font_weight='bold',
            bg_color='#2C3E50'
        )
        title_label.pack(pady=(40, 10))
        
        subtitle_label = StyledLabel(
            self.window,
            text="Secure Image Steganography & Cryptography",
            font_size=10,
            bg_color='#2C3E50',
            fg_color='#BDC3C7'
        )
        subtitle_label.pack(pady=(0, 30))
        
        # Notebook for tabs
        notebook = ttk.Notebook(self.window)
        notebook.pack(pady=10, padx=40, fill=tk.BOTH, expand=True)
        
        # Login Frame
        login_frame = StyledFrame(self.window, bg_color='#34495E')
        notebook.add(login_frame, text="Login")
        
        # Username
        StyledLabel(login_frame, text="Username", font_size=11, bg_color='#34495E').pack(pady=(20, 5), padx=20, anchor='w')
        self.login_username = StyledEntry(login_frame, width=30)
        self.login_username.pack(pady=5, padx=20)
        
        # Password
        StyledLabel(login_frame, text="Password", font_size=11, bg_color='#34495E').pack(pady=(10, 5), padx=20, anchor='w')
        self.login_password = StyledEntry(login_frame, width=30, show='*')
        self.login_password.pack(pady=5, padx=20)
        
        # Login button
        login_btn = StyledButton(login_frame, text="Login", bg_color='#27AE60', command=self._login)
        login_btn.pack(pady=20)
        
        # Register Frame
        register_frame = StyledFrame(self.window, bg_color='#34495E')
        notebook.add(register_frame, text="Register")
        
        # Username
        StyledLabel(register_frame, text="Username", font_size=11, bg_color='#34495E').pack(pady=(20, 5), padx=20, anchor='w')
        self.reg_username = StyledEntry(register_frame, width=30)
        self.reg_username.pack(pady=5, padx=20)
        
        # Password
        StyledLabel(register_frame, text="Password", font_size=11, bg_color='#34495E').pack(pady=(10, 5), padx=20, anchor='w')
        self.reg_password = StyledEntry(register_frame, width=30, show='*')
        self.reg_password.pack(pady=5, padx=20)
        
        # Confirm Password
        StyledLabel(register_frame, text="Confirm Password", font_size=11, bg_color='#34495E').pack(pady=(10, 5), padx=20, anchor='w')
        self.reg_confirm = StyledEntry(register_frame, width=30, show='*')
        self.reg_confirm.pack(pady=5, padx=20)
        
        # Register button
        register_btn = StyledButton(register_frame, text="Register", bg_color='#3498DB', command=self._register)
        register_btn.pack(pady=20)
    
    def _login(self):
        """Handle login."""
        username = self.login_username.get().strip()
        password = self.login_password.get()
        
        if not username or not password:
            messagebox.showerror("Error", "Please enter username and password")
            return
        
        user_id = self.db.authenticate_user(username, password)
        if user_id:
            self.window.destroy()
            self.on_login_success(user_id, username)
        else:
            messagebox.showerror("Error", "Invalid username or password")
    
    def _register(self):
        """Handle registration."""
        username = self.reg_username.get().strip()
        password = self.reg_password.get()
        confirm = self.reg_confirm.get()
        
        if not username or not password:
            messagebox.showerror("Error", "Please enter username and password")
            return
        
        if password != confirm:
            messagebox.showerror("Error", "Passwords do not match")
            return
        
        if len(password) < 4:
            messagebox.showerror("Error", "Password must be at least 4 characters")
            return
        
        try:
            user_id = self.db.create_user(username, password)
            messagebox.showinfo("Success", "Registration successful! Please login.")
            self.reg_username.delete(0, tk.END)
            self.reg_password.delete(0, tk.END)
            self.reg_confirm.delete(0, tk.END)
        except Exception as e:
            messagebox.showerror("Error", f"Registration failed: {str(e)}")


class SteganographyTab:
    """Steganography Tab for hiding/extracting text in images."""
    
    def __init__(self, parent, db, user_id):
        self.parent = parent
        self.db = db
        self.user_id = user_id
        self.steg = Steganography()
        
        self.frame = StyledFrame(parent, bg_color='#2C3E50')
        self._create_widgets()
    
    def _create_widgets(self):
        """Create steganography widgets."""
        # Title
        title = StyledLabel(
            self.frame,
            text="LSB Steganography",
            font_size=18,
            font_weight='bold',
            bg_color='#2C3E50'
        )
        title.pack(pady=(10, 5))
        
        subtitle = StyledLabel(
            self.frame,
            text="Hide secret text inside images using Least Significant Bit technique",
            font_size=10,
            bg_color='#2C3E50',
            fg_color='#BDC3C7'
        )
        subtitle.pack(pady=(0, 10))
        
        # Main content frame
        content_frame = StyledFrame(self.frame, bg_color='#34495E')
        content_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        # Left side - Hide text
        left_frame = StyledFrame(content_frame, bg_color='#34495E')
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        StyledLabel(left_frame, text="Hide Text in Image", font_size=14, font_weight='bold', bg_color='#34495E').pack(pady=(10, 5))
        
        # Image selector
        self.hide_selector = FileSelector(
            left_frame,
            title="Select Cover Image",
            file_types=[("Images", "*.png;*.jpg;*.jpeg;*.bmp")],
            bg_color='#34495E'
        )
        self.hide_selector.pack(pady=5, padx=10, fill=tk.X)
        
        # Secret text
        StyledLabel(left_frame, text="Secret Text:", font_size=11, bg_color='#34495E').pack(pady=(10, 5), padx=10, anchor='w')
        self.secret_text = scrolledtext.ScrolledText(left_frame, height=5, font=('Arial', 10))
        self.secret_text.pack(pady=5, padx=10, fill=tk.X)
        
        # Hide button
        hide_btn = StyledButton(left_frame, text="Hide Text", bg_color='#27AE60', command=self._hide_text)
        hide_btn.pack(pady=10)
        
        # Right side - Extract text
        right_frame = StyledFrame(content_frame, bg_color='#34495E')
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        StyledLabel(right_frame, text="Extract Text from Image", font_size=14, font_weight='bold', bg_color='#34495E').pack(pady=(10, 5))
        
        # Stego image selector
        self.extract_selector = FileSelector(
            right_frame,
            title="Select Stego Image",
            file_types=[("Images", "*.png;*.jpg;*.jpeg;*.bmp")],
            bg_color='#34495E'
        )
        self.extract_selector.pack(pady=5, padx=10, fill=tk.X)
        
        # Extract button
        extract_btn = StyledButton(right_frame, text="Extract Text", bg_color='#3498DB', command=self._extract_text)
        extract_btn.pack(pady=10)
        
        # Extracted text display
        StyledLabel(right_frame, text="Extracted Text:", font_size=11, bg_color='#34495E').pack(pady=(10, 5), padx=10, anchor='w')
        self.extracted_text = scrolledtext.ScrolledText(right_frame, height=5, font=('Arial', 10), state=tk.DISABLED)
        self.extracted_text.pack(pady=5, padx=10, fill=tk.X)
        
        # Progress indicator
        self.progress = ProgressIndicator(self.frame, bg_color='#2C3E50')
        self.progress.pack(pady=10)
    
    def _hide_text(self):
        """Hide text in image."""
        image_path = self.hide_selector.get_filepath()
        text = self.secret_text.get("1.0", tk.END).strip()
        
        if not image_path:
            messagebox.showerror("Error", "Please select an image")
            return
        
        if not text:
            messagebox.showerror("Error", "Please enter secret text")
            return
        
        if not is_valid_image(image_path):
            messagebox.showerror("Error", "Invalid image format")
            return
        
        try:
            self.progress.start("Hiding text...")
            self.frame.update()
            
            # Generate output path
            ensure_directory("output")
            output_path = os.path.join("output", f"stego_{os.path.basename(image_path)}")
            
            # Hide text
            result_path = self.steg.hide_text(image_path, text, output_path)
            
            # Save to database
            self.db.create_image(self.user_id, image_path, result_path, text)
            
            self.progress.stop("Text hidden successfully!")
            messagebox.showinfo("Success", f"Text hidden successfully!\nSaved to: {result_path}")
            
            # Clear fields
            self.secret_text.delete("1.0", tk.END)
            self.hide_selector.clear()
            
        except Exception as e:
            self.progress.stop("Error occurred")
            messagebox.showerror("Error", f"Failed to hide text: {str(e)}")
    
    def _extract_text(self):
        """Extract text from image."""
        image_path = self.extract_selector.get_filepath()
        
        if not image_path:
            messagebox.showerror("Error", "Please select a stego image")
            return
        
        if not is_valid_image(image_path):
            messagebox.showerror("Error", "Invalid image format")
            return
        
        try:
            self.progress.start("Extracting text...")
            self.frame.update()
            
            # Extract text
            extracted = self.steg.extract_text(image_path)
            
            # Display extracted text
            self.extracted_text.config(state=tk.NORMAL)
            self.extracted_text.delete("1.0", tk.END)
            self.extracted_text.insert("1.0", extracted)
            self.extracted_text.config(state=tk.DISABLED)
            
            self.progress.stop("Text extracted successfully!")
            
        except Exception as e:
            self.progress.stop("Error occurred")
            messagebox.showerror("Error", f"Failed to extract text: {str(e)}")


class VisualCryptoTab:
    """Visual Cryptography Tab for splitting/combining images."""
    
    def __init__(self, parent, db, user_id):
        self.parent = parent
        self.db = db
        self.user_id = user_id
        self.vc = VisualCryptography()
        
        self.frame = StyledFrame(parent, bg_color='#2C3E50')
        self._create_widgets()
    
    def _create_widgets(self):
        """Create visual cryptography widgets."""
        # Title
        title = StyledLabel(
            self.frame,
            text="Visual Cryptography",
            font_size=18,
            font_weight='bold',
            bg_color='#2C3E50'
        )
        title.pack(pady=(10, 5))
        
        subtitle = StyledLabel(
            self.frame,
            text="Split images into multiple shares and reconstruct them",
            font_size=10,
            bg_color='#2C3E50',
            fg_color='#BDC3C7'
        )
        subtitle.pack(pady=(0, 10))
        
        # Main content frame
        content_frame = StyledFrame(self.frame, bg_color='#34495E')
        content_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        # Left side - Split image
        left_frame = StyledFrame(content_frame, bg_color='#34495E')
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        StyledLabel(left_frame, text="Split Image into Shares", font_size=14, font_weight='bold', bg_color='#34495E').pack(pady=(10, 5))
        
        # Image selector
        self.split_selector = FileSelector(
            left_frame,
            title="Select Image",
            file_types=[("Images", "*.png;*.jpg;*.jpeg;*.bmp")],
            bg_color='#34495E'
        )
        self.split_selector.pack(pady=5, padx=10, fill=tk.X)
        
        # Number of shares
        shares_frame = StyledFrame(left_frame, bg_color='#34495E')
        shares_frame.pack(pady=10, padx=10, fill=tk.X)
        
        StyledLabel(shares_frame, text="Number of Shares:", font_size=11, bg_color='#34495E').pack(side=tk.LEFT)
        self.num_shares = tk.Spinbox(shares_frame, from_=2, to=10, width=5, font=('Arial', 11))
        self.num_shares.pack(side=tk.LEFT, padx=10)
        self.num_shares.delete(0, tk.END)
        self.num_shares.insert(0, "2")
        
        # Split button
        split_btn = StyledButton(left_frame, text="Split Image", bg_color='#27AE60', command=self._split_image)
        split_btn.pack(pady=10)
        
        # Shares display
        StyledLabel(left_frame, text="Generated Shares:", font_size=11, bg_color='#34495E').pack(pady=(10, 5), padx=10, anchor='w')
        self.shares_list = scrolledtext.ScrolledText(left_frame, height=5, font=('Arial', 10), state=tk.DISABLED)
        self.shares_list.pack(pady=5, padx=10, fill=tk.X)
        
        # Right side - Combine shares
        right_frame = StyledFrame(content_frame, bg_color='#34495E')
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        StyledLabel(right_frame, text="Combine Shares", font_size=14, font_weight='bold', bg_color='#34495E').pack(pady=(10, 5))
        
        # Share files selector
        self.share_files = []
        self.share_selectors = []
        
        for i in range(5):  # Support up to 5 shares
            selector = FileSelector(
                right_frame,
                title=f"Share {i+1}",
                file_types=[("Images", "*.png;*.jpg;*.jpeg;*.bmp")],
                bg_color='#34495E'
            )
            selector.pack(pady=3, padx=10, fill=tk.X)
            self.share_selectors.append(selector)
        
        # Combine button
        combine_btn = StyledButton(right_frame, text="Combine Shares", bg_color='#3498DB', command=self._combine_shares)
        combine_btn.pack(pady=10)
        
        # Progress indicator
        self.progress = ProgressIndicator(self.frame, bg_color='#2C3E50')
        self.progress.pack(pady=10)
    
    def _split_image(self):
        """Split image into shares."""
        image_path = self.split_selector.get_filepath()
        
        if not image_path:
            messagebox.showerror("Error", "Please select an image")
            return
        
        if not is_valid_image(image_path):
            messagebox.showerror("Error", "Invalid image format")
            return
        
        try:
            num_shares = int(self.num_shares.get())
            if num_shares < 2:
                raise ValueError("Number of shares must be at least 2")
        except ValueError as e:
            messagebox.showerror("Error", str(e))
            return
        
        try:
            self.progress.start("Splitting image...")
            self.frame.update()
            
            # Generate output directory
            ensure_directory("output/shares")
            
            # Split image
            shares = self.vc.split_image(image_path, num_shares, "output/shares")
            
            # Display shares
            self.shares_list.config(state=tk.NORMAL)
            self.shares_list.delete("1.0", tk.END)
            for i, share_path in enumerate(shares, 1):
                self.shares_list.insert(tk.END, f"Share {i}: {share_path}\n")
            self.shares_list.config(state=tk.DISABLED)
            
            self.progress.stop(f"Image split into {num_shares} shares!")
            messagebox.showinfo("Success", f"Image split into {num_shares} shares!\nSaved to: output/shares/")
            
        except Exception as e:
            self.progress.stop("Error occurred")
            messagebox.showerror("Error", f"Failed to split image: {str(e)}")
    
    def _combine_shares(self):
        """Combine shares to reconstruct image."""
        # Get selected share paths
        share_paths = []
        for selector in self.share_selectors:
            path = selector.get_filepath()
            if path:
                share_paths.append(path)
        
        if len(share_paths) < 2:
            messagebox.showerror("Error", "Please select at least 2 shares")
            return
        
        try:
            self.progress.start("Combining shares...")
            self.frame.update()
            
            # Generate output path
            ensure_directory("output")
            output_path = "output/reconstructed.png"
            
            # Combine shares
            result_path = self.vc.combine_shares(share_paths, output_path)
            
            self.progress.stop("Shares combined successfully!")
            messagebox.showinfo("Success", f"Image reconstructed!\nSaved to: {result_path}")
            
            # Clear selectors
            for selector in self.share_selectors:
                selector.clear()
            
        except Exception as e:
            self.progress.stop("Error occurred")
            messagebox.showerror("Error", f"Failed to combine shares: {str(e)}")


class XOREncryptionTab:
    """XOR Encryption Tab for encrypting/decrypting images."""
    
    def __init__(self, parent, db, user_id):
        self.parent = parent
        self.db = db
        self.user_id = user_id
        self.xor = XOREncryption()
        
        self.frame = StyledFrame(parent, bg_color='#2C3E50')
        self._create_widgets()
    
    def _create_widgets(self):
        """Create XOR encryption widgets."""
        # Title
        title = StyledLabel(
            self.frame,
            text="XOR Encryption",
            font_size=18,
            font_weight='bold',
            bg_color='#2C3E50'
        )
        title.pack(pady=(10, 5))
        
        subtitle = StyledLabel(
            self.frame,
            text="Encrypt and decrypt images using XOR cipher",
            font_size=10,
            bg_color='#2C3E50',
            fg_color='#BDC3C7'
        )
        subtitle.pack(pady=(0, 10))
        
        # Main content frame
        content_frame = StyledFrame(self.frame, bg_color='#34495E')
        content_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        # Left side - Encrypt
        left_frame = StyledFrame(content_frame, bg_color='#34495E')
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        StyledLabel(left_frame, text="Encrypt Image", font_size=14, font_weight='bold', bg_color='#34495E').pack(pady=(10, 5))
        
        # Image selector
        self.encrypt_selector = FileSelector(
            left_frame,
            title="Select Image",
            file_types=[("Images", "*.png;*.jpg;*.jpeg;*.bmp")],
            bg_color='#34495E'
        )
        self.encrypt_selector.pack(pady=5, padx=10, fill=tk.X)
        
        # Encryption key
        StyledLabel(left_frame, text="Encryption Key:", font_size=11, bg_color='#34495E').pack(pady=(10, 5), padx=10, anchor='w')
        self.encrypt_key = StyledEntry(left_frame, width=30, show='*')
        self.encrypt_key.pack(pady=5, padx=10, fill=tk.X)
        
        # Encrypt button
        encrypt_btn = StyledButton(left_frame, text="Encrypt", bg_color='#27AE60', command=self._encrypt)
        encrypt_btn.pack(pady=10)
        
        # Right side - Decrypt
        right_frame = StyledFrame(content_frame, bg_color='#34495E')
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        StyledLabel(right_frame, text="Decrypt Image", font_size=14, font_weight='bold', bg_color='#34495E').pack(pady=(10, 5))
        
        # Encrypted image selector
        self.decrypt_selector = FileSelector(
            right_frame,
            title="Select Encrypted Image",
            file_types=[("Images", "*.png;*.jpg;*.jpeg;*.bmp")],
            bg_color='#34495E'
        )
        self.decrypt_selector.pack(pady=5, padx=10, fill=tk.X)
        
        # Decryption key
        StyledLabel(right_frame, text="Decryption Key:", font_size=11, bg_color='#34495E').pack(pady=(10, 5), padx=10, anchor='w')
        self.decrypt_key = StyledEntry(right_frame, width=30, show='*')
        self.decrypt_key.pack(pady=5, padx=10, fill=tk.X)
        
        # Decrypt button
        decrypt_btn = StyledButton(right_frame, text="Decrypt", bg_color='#3498DB', command=self._decrypt)
        decrypt_btn.pack(pady=10)
        
        # Progress indicator
        self.progress = ProgressIndicator(self.frame, bg_color='#2C3E50')
        self.progress.pack(pady=10)
    
    def _encrypt(self):
        """Encrypt image."""
        image_path = self.encrypt_selector.get_filepath()
        key = self.encrypt_key.get()
        
        if not image_path:
            messagebox.showerror("Error", "Please select an image")
            return
        
        if not validate_key(key):
            messagebox.showerror("Error", "Key must be at least 4 characters")
            return
        
        if not is_valid_image(image_path):
            messagebox.showerror("Error", "Invalid image format")
            return
        
        try:
            self.progress.start("Encrypting image...")
            self.frame.update()
            
            # Generate output path
            ensure_directory("output")
            output_path = os.path.join("output", f"encrypted_{os.path.basename(image_path)}")
            
            # Encrypt image
            result_path = self.xor.encrypt_image(image_path, key, output_path)
            
            self.progress.stop("Image encrypted successfully!")
            messagebox.showinfo("Success", f"Image encrypted!\nSaved to: {result_path}")
            
            # Clear fields
            self.encrypt_key.delete(0, tk.END)
            self.encrypt_selector.clear()
            
        except Exception as e:
            self.progress.stop("Error occurred")
            messagebox.showerror("Error", f"Failed to encrypt image: {str(e)}")
    
    def _decrypt(self):
        """Decrypt image."""
        image_path = self.decrypt_selector.get_filepath()
        key = self.decrypt_key.get()
        
        if not image_path:
            messagebox.showerror("Error", "Please select an encrypted image")
            return
        
        if not validate_key(key):
            messagebox.showerror("Error", "Key must be at least 4 characters")
            return
        
        if not is_valid_image(image_path):
            messagebox.showerror("Error", "Invalid image format")
            return
        
        try:
            self.progress.start("Decrypting image...")
            self.frame.update()
            
            # Generate output path
            ensure_directory("output")
            output_path = os.path.join("output", f"decrypted_{os.path.basename(image_path)}")
            
            # Decrypt image
            result_path = self.xor.decrypt_image(image_path, key, output_path)
            
            self.progress.stop("Image decrypted successfully!")
            messagebox.showinfo("Success", f"Image decrypted!\nSaved to: {result_path}")
            
            # Clear fields
            self.decrypt_key.delete(0, tk.END)
            self.decrypt_selector.clear()
            
        except Exception as e:
            self.progress.stop("Error occurred")
            messagebox.showerror("Error", f"Failed to decrypt image: {str(e)}")


class HistoryTab:
    """History Tab for viewing past operations."""
    
    def __init__(self, parent, db, user_id):
        self.parent = parent
        self.db = db
        self.user_id = user_id
        
        self.frame = StyledFrame(parent, bg_color='#2C3E50')
        self._create_widgets()
    
    def _create_widgets(self):
        """Create history widgets."""
        # Title
        title = StyledLabel(
            self.frame,
            text="Operation History",
            font_size=18,
            font_weight='bold',
            bg_color='#2C3E50'
        )
        title.pack(pady=(10, 5))
        
        subtitle = StyledLabel(
            self.frame,
            text="View your steganography operations",
            font_size=10,
            bg_color='#2C3E50',
            fg_color='#BDC3C7'
        )
        subtitle.pack(pady=(0, 10))
        
        # Refresh button
        refresh_btn = StyledButton(self.frame, text="Refresh", bg_color='#3498DB', command=self._load_history)
        refresh_btn.pack(pady=10)
        
        # History list
        self.history_text = scrolledtext.ScrolledText(
            self.frame,
            font=('Courier', 10),
            state=tk.DISABLED
        )
        self.history_text.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        # Load initial history
        self._load_history()
    
    def _load_history(self):
        """Load operation history from database."""
        try:
            images = self.db.get_user_images(self.user_id)
            
            self.history_text.config(state=tk.NORMAL)
            self.history_text.delete("1.0", tk.END)
            
            if not images:
                self.history_text.insert(tk.END, "No operations recorded yet.\n")
            else:
                self.history_text.insert(tk.END, f"{'ID':<5} {'Date':<20} {'Stego Image':<30} {'Secret Text'}\n")
                self.history_text.insert(tk.END, "=" * 80 + "\n")
                
                for img in images:
                    img_id, stego_path, secret_text, created_at = img
                    # Truncate long paths and text
                    stego_display = os.path.basename(stego_path) if stego_path else "N/A"
                    secret_display = (secret_text[:30] + "...") if secret_text and len(secret_text) > 30 else (secret_text or "N/A")
                    
                    self.history_text.insert(tk.END, f"{img_id:<5} {created_at:<20} {stego_display:<30} {secret_display}\n")
            
            self.history_text.config(state=tk.DISABLED)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load history: {str(e)}")


class MainApplication:
    """Main Application Window."""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Multi-Secret Sharing Application")
        self.root.geometry("1200x800")
        self.root.configure(bg='#2C3E50')
        
        # Initialize database
        self.db = Database()
        
        # User info
        self.user_id = None
        self.username = None
        
        # Show login window
        self._show_login()
    
    def _show_login(self):
        """Show login window."""
        LoginWindow(self.root, self.db, self._on_login_success)
    
    def _on_login_success(self, user_id, username):
        """Handle successful login."""
        self.user_id = user_id
        self.username = username
        self._create_main_ui()
    
    def _create_main_ui(self):
        """Create main application UI."""
        # Clear window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Header
        header_frame = StyledFrame(self.root, bg_color='#1A252F')
        header_frame.pack(fill=tk.X)
        
        title_label = StyledLabel(
            header_frame,
            text="Multi-Secret Sharing Application",
            font_size=20,
            font_weight='bold',
            bg_color='#1A252F'
        )
        title_label.pack(side=tk.LEFT, padx=20, pady=10)
        
        user_label = StyledLabel(
            header_frame,
            text=f"User: {self.username}",
            font_size=12,
            bg_color='#1A252F',
            fg_color='#BDC3C7'
        )
        user_label.pack(side=tk.RIGHT, padx=20, pady=10)
        
        # Logout button
        logout_btn = StyledButton(
            header_frame,
            text="Logout",
            bg_color='#E74C3C',
            font_size=10,
            command=self._logout
        )
        logout_btn.pack(side=tk.RIGHT, pady=10)
        
        # Notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        # Create tabs
        self.steg_tab = SteganographyTab(self.notebook, self.db, self.user_id)
        self.notebook.add(self.steg_tab.frame, text="Steganography")
        
        self.vc_tab = VisualCryptoTab(self.notebook, self.db, self.user_id)
        self.notebook.add(self.vc_tab.frame, text="Visual Cryptography")
        
        self.xor_tab = XOREncryptionTab(self.notebook, self.db, self.user_id)
        self.notebook.add(self.xor_tab.frame, text="XOR Encryption")
        
        self.history_tab = HistoryTab(self.notebook, self.db, self.user_id)
        self.notebook.add(self.history_tab.frame, text="History")
        
        # Status bar
        self.status_bar = StatusBar(self.root)
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        self.status_bar.set_status(f"Logged in as {self.username}")
    
    def _logout(self):
        """Handle logout."""
        self.user_id = None
        self.username = None
        
        # Clear window and show login
        for widget in self.root.winfo_children():
            widget.destroy()
        
        self._show_login()
    
    def run(self):
        """Run the application."""
        self.root.mainloop()


def main():
    """Main entry point."""
    # Ensure output directories exist
    ensure_directory("output")
    ensure_directory("output/shares")
    
    # Create and run application
    app = MainApplication()
    app.run()


if __name__ == "__main__":
    main()
