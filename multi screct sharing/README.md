# Multi-Secret Sharing Application

A secure image steganography and cryptography application that allows you to hide secret text in images, split images into multiple shares, and encrypt/decrypt images using XOR cipher.

## Features

### 1. LSB Steganography
- **Hide Text**: Embed secret text inside images using Least Significant Bit technique
- **Extract Text**: Extract hidden text from stego images
- Supports PNG, JPG, JPEG, BMP formats

### 2. Visual Cryptography
- **Split Image**: Divide an image into multiple shares (2-10 shares)
- **Combine Shares**: Reconstruct original image from all shares
- Each share appears as random noise individually

### 3. XOR Encryption
- **Encrypt Image**: Encrypt images using XOR cipher with a secret key
- **Decrypt Image**: Decrypt encrypted images using the same key
- Key cycling for enhanced security

### 4. User Management
- User registration and authentication
- Operation history tracking
- Secure password hashing

## Installation

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Install Dependencies

```bash
pip install -r requirements.txt
```

Or install manually:

```bash
pip install numpy Pillow
```

## Usage

### Running the Application

```bash
python frontend/app.py
```

### First Time Setup

1. Launch the application
2. Click "Register" tab to create a new account
3. Enter username and password (minimum 4 characters)
4. Click "Register" button
5. Switch to "Login" tab and login with your credentials

### Using Steganography

1. **Hide Text in Image**:
   - Select "Steganography" tab
   - Click "Browse" to select a cover image
   - Enter the secret text you want to hide
   - Click "Hide Text" button
   - The stego image will be saved in `output/` directory

2. **Extract Text from Image**:
   - Select "Steganography" tab
   - Click "Browse" to select a stego image
   - Click "Extract Text" button
   - The hidden text will be displayed in the text area

### Using Visual Cryptography

1. **Split Image into Shares**:
   - Select "Visual Cryptography" tab
   - Click "Browse" to select an image
   - Set the number of shares (2-10)
   - Click "Split Image" button
   - Shares will be saved in `output/shares/` directory

2. **Combine Shares**:
   - Select "Visual Cryptography" tab
   - Click "Browse" for each share file (at least 2 shares required)
   - Click "Combine Shares" button
   - Reconstructed image will be saved as `output/reconstructed.png`

### Using XOR Encryption

1. **Encrypt Image**:
   - Select "XOR Encryption" tab
   - Click "Browse" to select an image
   - Enter encryption key (minimum 4 characters)
   - Click "Encrypt" button
   - Encrypted image will be saved in `output/` directory

2. **Decrypt Image**:
   - Select "XOR Encryption" tab
   - Click "Browse" to select an encrypted image
   - Enter the same key used for encryption
   - Click "Decrypt" button
   - Decrypted image will be saved in `output/` directory

### Viewing History

- Select "History" tab to view all your steganography operations
- Click "Refresh" to update the history list

## Project Structure

```
multi-secret-sharing/
├── backend/
│   ├── __init__.py          # Backend package initialization
│   ├── steganography.py     # LSB steganography implementation
│   ├── visual_crypto.py     # Visual cryptography implementation
│   ├── xor_encryption.py    # XOR encryption implementation
│   ├── database.py          # SQLite database operations
│   └── utils.py             # Utility functions
├── frontend/
│   ├── __init__.py          # Frontend package initialization
│   ├── app.py               # Main application with GUI
│   └── components.py        # Reusable UI components
├── database/                # SQLite database directory
├── output/                  # Generated output files
│   └── shares/              # Visual cryptography shares
├── assets/
│   └── sample_images/       # Sample images for testing
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## Technical Details

### Steganography
- Uses Least Significant Bit (LSB) technique
- Embeds text in the least significant bits of pixel values
- Includes length header for reliable extraction
- Supports RGB images

### Visual Cryptography
- Implements n-out-of-n scheme
- All shares required for reconstruction
- Uses XOR operation for combining shares
- Each share appears as random noise

### XOR Encryption
- Symmetric encryption using XOR operation
- Key cycling to extend short keys
- Works on raw pixel data
- Same key for encryption and decryption

### Database
- SQLite3 for data persistence
- Stores user credentials (hashed)
- Records steganography operations
- Tracks image and share metadata

## Security Notes

- Passwords are hashed using SHA-256
- XOR encryption is symmetric - keep your key secret
- Visual cryptography shares should be distributed separately
- Stego images look identical to original images

## Troubleshooting

### Application won't start
- Ensure Python 3.7+ is installed
- Install required dependencies: `pip install -r requirements.txt`
- Check if tkinter is available (usually included with Python)

### Image loading errors
- Verify image format is supported (PNG, JPG, JPEG, BMP)
- Check if image file exists and is not corrupted
- Ensure sufficient disk space for output files

### Database errors
- Check if `database/` directory exists
- Verify write permissions in the project directory
- Delete `database/app.db` to reset the database

## License

This project is for educational purposes.

## Author

Multi-Secret Sharing Application
