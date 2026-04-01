"""
Backend package initialization.
Exports main classes for easy import.
"""

from .steganography import Steganography
from .visual_crypto import VisualCryptography
from .xor_encryption import XOREncryption
from .database import Database
from .utils import (
    ensure_directory,
    get_file_extension,
    is_valid_image,
    generate_unique_filename,
    validate_key,
    format_size,
    get_file_size,
    OperationResult
)

__all__ = [
    'Steganography',
    'VisualCryptography',
    'XOREncryption',
    'Database',
    'ensure_directory',
    'get_file_extension',
    'is_valid_image',
    'generate_unique_filename',
    'validate_key',
    'format_size',
    'get_file_size',
    'OperationResult'
]