"""
Frontend package initialization.
Exports main application class for easy import.
"""

from .app import MainApplication
from .components import (
    StyledFrame,
    StyledButton,
    StyledEntry,
    StyledLabel,
    ImagePreview,
    FileSelector,
    ProgressIndicator,
    StatusBar
)

__all__ = [
    'MainApplication',
    'StyledFrame',
    'StyledButton',
    'StyledEntry',
    'StyledLabel',
    'ImagePreview',
    'FileSelector',
    'ProgressIndicator',
    'StatusBar'
]
