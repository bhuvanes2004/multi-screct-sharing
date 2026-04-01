"""
UI Components Module
Provides reusable UI components for the application.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import os


class StyledFrame(tk.Frame):
    """
    Custom styled frame with consistent styling.
    """
    
    def __init__(self, parent, **kwargs):
        bg_color = kwargs.pop('bg_color', '#2C3E50')
        super().__init__(parent, bg=bg_color, **kwargs)


class StyledButton(tk.Button):
    """
    Custom styled button with consistent styling.
    """
    
    def __init__(self, parent, **kwargs):
        bg_color = kwargs.pop('bg_color', '#3498DB')
        fg_color = kwargs.pop('fg_color', 'white')
        font_size = kwargs.pop('font_size', 12)
        
        super().__init__(
            parent,
            bg=bg_color,
            fg=fg_color,
            font=('Arial', font_size),
            relief=tk.FLAT,
            padx=20,
            pady=10,
            cursor='hand2',
            **kwargs
        )
        
        # Bind hover effects
        self.bind('<Enter>', self._on_enter)
        self.bind('<Leave>', self._on_leave)
        self.default_bg = bg_color
    
    def _on_enter(self, event):
        self.config(bg='#2980B9')
    
    def _on_leave(self, event):
        self.config(bg=self.default_bg)


class StyledEntry(tk.Entry):
    """
    Custom styled entry widget.
    """
    
    def __init__(self, parent, **kwargs):
        fg_color = kwargs.pop('fg_color', '#34495E')
        bg_color = kwargs.pop('bg_color', 'white')
        font_size = kwargs.pop('font_size', 12)
        
        super().__init__(
            parent,
            fg=fg_color,
            bg=bg_color,
            font=('Arial', font_size),
            relief=tk.FLAT,
            bd=2,
            **kwargs
        )


class StyledLabel(tk.Label):
    """
    Custom styled label widget.
    """
    
    def __init__(self, parent, **kwargs):
        bg_color = kwargs.pop('bg_color', '#2C3E50')
        fg_color = kwargs.pop('fg_color', 'white')
        font_size = kwargs.pop('font_size', 12)
        font_weight = kwargs.pop('font_weight', 'normal')
        
        font = ('Arial', font_size)
        if font_weight == 'bold':
            font = ('Arial', font_size, 'bold')
        
        super().__init__(
            parent,
            bg=bg_color,
            fg=fg_color,
            font=font,
            **kwargs
        )


class ImagePreview(tk.Frame):
    """
    Image preview widget that displays an image.
    """
    
    def __init__(self, parent, width=300, height=300, **kwargs):
        bg_color = kwargs.pop('bg_color', '#34495E')
        super().__init__(parent, bg=bg_color, **kwargs)
        
        self.width = width
        self.height = height
        self.image = None
        self.photo = None
        
        # Create canvas
        self.canvas = tk.Canvas(
            self,
            width=width,
            height=height,
            bg='#34495E',
            highlightthickness=0
        )
        self.canvas.pack()
        
        # Add placeholder text
        self.canvas.create_text(
            width // 2, height // 2,
            text="No Image",
            fill='#7F8C8D',
            font=('Arial', 14)
        )
    
    def load_image(self, filepath):
        """
        Load and display an image.
        
        Args:
            filepath: Path to image file
        """
        if not filepath or not os.path.exists(filepath):
            return
        
        try:
            # Open and resize image
            img = Image.open(filepath)
            
            # Calculate aspect ratio preserving dimensions
            img_width, img_height = img.size
            ratio = min(self.width / img_width, self.height / img_height)
            new_size = (int(img_width * ratio), int(img_height * ratio))
            
            img = img.resize(new_size, Image.LANCZOS)
            
            # Convert to PhotoImage
            self.photo = ImageTk.PhotoImage(img)
            
            # Clear canvas
            self.canvas.delete('all')
            
            # Display image centered
            x = (self.width - new_size[0]) // 2
            y = (self.height - new_size[1]) // 2
            self.canvas.create_image(x, y, anchor=tk.NW, image=self.photo)
            
            self.image = img
            
        except Exception as e:
            print(f"Error loading image: {e}")
    
    def clear(self):
        """Clear the preview."""
        self.canvas.delete('all')
        self.canvas.create_text(
            self.width // 2, self.height // 2,
            text="No Image",
            fill='#7F8C8D',
            font=('Arial', 14)
        )
        self.image = None
        self.photo = None


class FileSelector(tk.Frame):
    """
    File selector widget with browse button.
    """
    
    def __init__(self, parent, title="Select File", file_types=None, **kwargs):
        bg_color = kwargs.pop('bg_color', '#2C3E50')
        super().__init__(parent, bg=bg_color, **kwargs)
        
        self.title = title
        self.file_types = file_types or [("All files", "*.*")]
        self.filepath = None
        
        # Label
        self.label = StyledLabel(self, text=title, font_size=11, bg_color=bg_color)
        self.label.pack(side=tk.LEFT, padx=(0, 10))
        
        # Entry
        self.entry = StyledEntry(self, width=40)
        self.entry.pack(side=tk.LEFT, padx=(0, 10))
        
        # Browse button
        self.browse_btn = StyledButton(self, text="Browse", font_size=10, bg_color='#3498DB')
        self.browse_btn.pack(side=tk.LEFT)
        self.browse_btn.config(command=self._browse)
    
    def _browse(self):
        """Open file dialog to select a file."""
        filepath = filedialog.askopenfilename(
            title=self.title,
            filetypes=self.file_types
        )
        
        if filepath:
            self.filepath = filepath
            self.entry.delete(0, tk.END)
            self.entry.insert(0, os.path.basename(filepath))
    
    def get_filepath(self):
        """Get the selected file path."""
        return self.filepath
    
    def set_filepath(self, filepath):
        """Set the file path."""
        self.filepath = filepath
        if filepath:
            self.entry.delete(0, tk.END)
            self.entry.insert(0, os.path.basename(filepath))
    
    def clear(self):
        """Clear the selection."""
        self.filepath = None
        self.entry.delete(0, tk.END)


class ProgressIndicator(tk.Frame):
    """
    Progress indicator widget.
    """
    
    def __init__(self, parent, **kwargs):
        bg_color = kwargs.pop('bg_color', '#2C3E50')
        super().__init__(parent, bg=bg_color, **kwargs)
        
        self.progress = ttk.Progressbar(self, mode='indeterminate', length=200)
        self.progress.pack(pady=10)
        
        self.label = StyledLabel(self, text="", font_size=10, bg_color=bg_color)
        self.label.pack()
        
        self.running = False
    
    def start(self, message="Processing..."):
        """Start the progress indicator."""
        self.label.config(text=message)
        self.running = True
        self.progress.start(10)
    
    def stop(self, message=""):
        """Stop the progress indicator."""
        self.progress.stop()
        self.running = False
        if message:
            self.label.config(text=message)


class StatusBar(tk.Frame):
    """
    Status bar widget.
    """
    
    def __init__(self, parent, **kwargs):
        bg_color = kwargs.pop('bg_color', '#1A252F')
        super().__init__(parent, bg=bg_color, height=30, **kwargs)
        
        self.label = StyledLabel(
            self,
            text="Ready",
            font_size=10,
            bg_color=bg_color,
            fg_color='#BDC3C7'
        )
        self.label.pack(side=tk.LEFT, padx=10)
    
    def set_status(self, message, color="#2ECC71"):
        """Set status message."""
        self.label.config(text=message, fg=color)
    
    def clear(self):
        """Clear status."""
        self.label.config(text="Ready", fg='#BDC3C7')


def test_components():
    """Test function for UI components."""
    root = tk.Tk()
    root.title("Component Test")
    root.geometry("400x300")
    root.configure(bg='#2C3E50')
    
    # Test StyledFrame
    frame = StyledFrame(root, bg_color='#34495E')
    frame.pack(pady=20, padx=20, fill=tk.BOTH)
    
    # Test StyledLabel
    label = StyledLabel(frame, text="Test Label", font_size=14, font_weight='bold')
    label.pack(pady=10)
    
    # Test StyledButton
    btn = StyledButton(frame, text="Test Button")
    btn.pack(pady=10)
    
    # Test ImagePreview
    preview = ImagePreview(frame, width=200, height=150)
    preview.pack(pady=10)
    
    # Test FileSelector
    selector = FileSelector(frame, title="Select Image", file_types=[("Images", "*.png;*.jpg;*.jpeg")])
    selector.pack(pady=10)
    
    root.mainloop()


if __name__ == "__main__":
    test_components()