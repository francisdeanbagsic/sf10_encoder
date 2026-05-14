import customtkinter as ctk
from ui.sidebar import Sidebar
from ui.dashboard import Dashboard
from ui.student_form import StudentForm
from ui.search_view import SearchView
from ui.login_view import LoginView
from ui.subject_manager import SubjectManager
from ui.strand_manager import StrandManager
from database.db_manager import DatabaseManager
class SF10App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("SHS SF10 Encoding System")
        self.geometry("1100x600")

        # Initialize Database
        self.db_manager = DatabaseManager()
        self.db_manager.initialize_db()
        try:
            self.db_manager.ensure_curriculum_years()
        except Exception:
            pass
        print("Database manager initialized.")
        # Note: In a real environment, you'd need a running MySQL server.
        # For this demo, we assume the connection parameters are set.
        
        # Set appearance
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")

        # Configure grid layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Main Content Area
        self.container = ctk.CTkFrame(self)
        self.container.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.container.grid_columnconfigure(0, weight=1)
        self.container.grid_rowconfigure(0, weight=1)
        
        # Sidebar (hidden until admin logs in)
        self.sidebar = None

        self.frames = {}
        for F in (LoginView, Dashboard, StudentForm, SearchView, SubjectManager, StrandManager):
            page_name = F.__name__
            frame = F(parent=self.container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("LoginView")
        
        # Center window on screen
        self.after(500, self._center_window)

    def _center_window(self):
        """Center the window on the screen"""
        self.update_idletasks()
        
        # Get window dimensions
        window_width = self.winfo_width()
        window_height = self.winfo_height()
        
        # Get screen dimensions
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        
        # Calculate center position
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 5
        
        # Set the geometry
        self.geometry(f"{window_width}x{window_height}+{x}+{y}")

    def show_frame(self, page_name):
        # Forcefully close any open dropdowns BEFORE switching pages
        try:
            # Check all existing frames for dropdown cleanup
            for frame_name, frame in self.frames.items():
                if hasattr(frame, '_close_all_dropdowns'):
                    try:
                        frame._close_all_dropdowns()
                    except Exception:
                        pass
                
                # Also close SearchableComboBox and ScrollableComboBox dropdowns recursively
                self._close_custom_combobox_dropdowns(frame)
            
            # Also destroy any floating toplevel windows (dropdown menus)
            root = self
            if root:
                for child in list(root.winfo_children()):
                    try:
                        if child.winfo_class() in ['Toplevel', 'Menu'] and child != self.sidebar:
                            child.destroy()
                    except Exception:
                        pass
        except Exception as e:
            print(f"Error closing dropdowns on page switch: {e}")
        
        # Now switch to the new page
        frame = self.frames[page_name]
        frame.tkraise()
        if hasattr(frame, "refresh"):
            frame.refresh()
    
    def _close_custom_combobox_dropdowns(self, widget):
        """Recursively close all SearchableComboBox and ScrollableComboBox dropdowns."""
        try:
            from ui.scrollable_combobox import SearchableComboBox, ScrollableComboBox
            
            if isinstance(widget, (SearchableComboBox, ScrollableComboBox)):
                if hasattr(widget, 'close_dropdown'):
                    try:
                        widget.close_dropdown()
                    except Exception:
                        pass
            
            # Recursively check child widgets
            if hasattr(widget, 'winfo_children'):
                for child in widget.winfo_children():
                    self._close_custom_combobox_dropdowns(child)
        except Exception:
            pass
    def on_login_success(self):
        # Recreate sidebar if it was destroyed during logout
        if self.sidebar is None or not self.sidebar.winfo_exists():
            self.sidebar = Sidebar(self, self.show_frame)
        
        # Display sidebar and go to dashboard
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.show_frame("Dashboard")
        self.attributes("-fullscreen", True)
    
    def logout_handler(self):
        """Handle logout - reset UI state."""
        # Destroy sidebar if it exists
        if self.sidebar is not None and self.sidebar.winfo_exists():
            self.sidebar.destroy()
            self.sidebar = None
        
        # Reset to normal window mode
        self.attributes("-fullscreen", False)
        self.geometry("1100x700")
        
        # Show login view
        self.show_frame("LoginView")
if __name__ == "__main__":
    app = SF10App()
    app.mainloop()
