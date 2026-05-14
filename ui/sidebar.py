import customtkinter as ctk
from tkinter import messagebox

class Sidebar(ctk.CTkFrame):
    def __init__(self, parent, controller_callback):
        super().__init__(parent, width=200, corner_radius=0, fg_color="#1e3a5f")  # Wider for labels
        self.controller_callback = controller_callback
        self.parent = parent

        # Logo/Title with modern styling
        self.logo_label = ctk.CTkLabel(self, text="SF10 ENCODER SHS", font=ctk.CTkFont(size=16, weight="bold"), text_color="white")
        self.logo_label.grid(row=0, column=0, padx=10, pady=(20, 15))

        # Navigation buttons - with labels
        button_style = {
            "fg_color": "#2563eb",      # Bright blue
            "hover_color": "#1d4ed8",   # Darker blue on hover
            "text_color": "white",
            "corner_radius": 8,
            "font": ctk.CTkFont(size=12),  # Smaller for text
            "width": 150,
            "height": 40
        }

        self.dashboard_btn = ctk.CTkButton(self, text="Dashboard", command=lambda: self.controller_callback("Dashboard"), **button_style)
        self.dashboard_btn.grid(row=1, column=0, padx=15, pady=5)

        self.add_student_btn = ctk.CTkButton(self, text="Add Student", command=lambda: self.controller_callback("StudentForm"), **button_style)
        self.add_student_btn.grid(row=2, column=0, padx=15, pady=5)

        self.search_btn = ctk.CTkButton(self, text="Search Student", command=lambda: self.controller_callback("SearchView"), **button_style)
        self.search_btn.grid(row=3, column=0, padx=15, pady=5)

        self.strands_btn = ctk.CTkButton(self, text="Strands", command=lambda: self.controller_callback("StrandManager"), **button_style)
        self.strands_btn.grid(row=4, column=0, padx=15, pady=5)

        self.subjects_btn = ctk.CTkButton(self, text="Subjects", command=lambda: self.controller_callback("SubjectManager"), **button_style)
        self.subjects_btn.grid(row=5, column=0, padx=15, pady=5)

        # Spacer
        self.spacer = ctk.CTkLabel(self, text="")
        self.spacer.grid(row=6, column=0, pady=20)

        # Logout button with distinct styling
        self.logOut_btn = ctk.CTkButton(
            self, 
            text="Logout", 
            command=self.logoutHandler,
            fg_color="#dc2626",         # Red color
            hover_color="#991b1b",      # Dark red on hover
            text_color="white",
            corner_radius=8,
            font=ctk.CTkFont(size=12),
            width=150,
            height=40
        )
        self.logOut_btn.grid(row=7, column=0, padx=15, pady=5)

    def logoutHandler(self):
        if messagebox.askokcancel(title="Logout from SF10 Encoder?", message="Are you sure you want to logout?"):
            self.parent.logout_handler()

    def change_appearance_mode_event(self, new_appearance_mode: str):
        ctk.set_appearance_mode(new_appearance_mode)