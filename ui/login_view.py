import customtkinter as ctk
from PIL import Image, ImageTk
import tkinter as tk
import os


class LoginView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="#0d109e")
        self.controller = controller

        self.username_var = ctk.StringVar()
        self.password_var = ctk.StringVar()
        
        # Configure grid to fill parent
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=2)   # left: login form
        self.grid_columnconfigure(1, weight=5)   # right: background image

        # ===== TITLE AT TOP (FULL WIDTH) =====
        title_frame = ctk.CTkFrame(self, fg_color="#0d109e")
        title_frame.grid(row=0, column=0, columnspan=2, sticky="ew")
        
        title = ctk.CTkLabel(
            title_frame,
            text="SF10 SENIOR HIGH SCHOOL ENCODER",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#6366f1"
        )
        title.pack(pady=20)

        # ===== LEFT SIDE: LOGIN FORM =====
        left_frame = ctk.CTkFrame(self, fg_color="#0d109e")
        left_frame.grid(row=1, column=0, sticky="nsew", padx=0, pady=0)

        # Form container with background
        form_bg = ctk.CTkFrame(left_frame, fg_color="#f0f4f8", corner_radius=0)
        form_bg.pack(fill="both", expand=True)

        # Form title
        form_title = ctk.CTkLabel(
            form_bg,
            text="Admin Login",
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color="#0d109e"
        )
        form_title.pack(anchor="w", padx=50, pady=(60, 40))

        # Username section
        username_label = ctk.CTkLabel(
            form_bg,
            text="Username / Email",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#94a3b8"
        )
        username_label.pack(anchor="w", padx=50, pady=(0, 8))

        username_entry = ctk.CTkEntry(
            form_bg,
            textvariable=self.username_var,
            height=45,
            font=ctk.CTkFont(size=13),
            fg_color="#1e40af",
            text_color="white",
            border_color="#1e40af",
            border_width=0,
            placeholder_text="example@domain.com",
            placeholder_text_color="#94a3b8"
        )
        username_entry.pack(anchor="w", padx=50, pady=(0, 35), fill="x", ipady=12)

        # Password section
        password_label = ctk.CTkLabel(
            form_bg,
            text="Password",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#94a3b8"
        )
        password_label.pack(anchor="w", padx=50, pady=(0, 8))

        password_entry = ctk.CTkEntry(
            form_bg,
            textvariable=self.password_var,
            show="•",
            height=45,
            font=ctk.CTkFont(size=13),
            fg_color="#1e40af",
            text_color="white",
            border_color="#1e40af",
            border_width=0,
            placeholder_text="••••••••••••••••",
            placeholder_text_color="#94a3b8"
        )
        password_entry.pack(anchor="w", padx=50, pady=(0, 40), fill="x", ipady=12)

        # Login button
        login_btn = ctk.CTkButton(
            form_bg,
            text="Log In",
            command=self.attempt_login,
            height=45,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#6366f1",
            hover_color="#4f46e5",
            text_color="white",
            cursor="hand2"
        )
        login_btn.pack(anchor="w", padx=50, pady=(0, 40), fill="x")

        # Error message
        self.message = ctk.CTkLabel(
            form_bg,
            text="",
            font=ctk.CTkFont(size=11),
            text_color="#dc2626"
        )
        self.message.pack(anchor="w", padx=50, pady=(0, 20))

        # Welcome text
        welcome_label = ctk.CTkLabel(
            form_bg,
            text="Welcome Admin!",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#0d109e"
        )
        welcome_label.pack(anchor="w", padx=50, pady=(20, 60))

        # ===== RIGHT SIDE: BACKGROUND IMAGE =====
        right_frame = ctk.CTkFrame(self, fg_color="#000000")
        right_frame.grid(row=1, column=1, sticky="nsew", padx=0, pady=0)

        # Canvas for background image with dynamic scaling
        self.bg_canvas = tk.Canvas(right_frame, highlightthickness=0, bd=0, bg="#1e293b")
        self.bg_canvas.pack(fill="both", expand=True)

        self.bg_canvas.image_ref = None
        self.pil_img = None
        
        # Load and setup background image
        self._setup_background_image()
        
        # Bind canvas resize event for dynamic image scaling
        self.bg_canvas.bind("<Configure>", self._on_canvas_resize)
        
        # Schedule initial image draw after window is rendered
        self.after(100, self._update_background_image)

    def _setup_background_image(self):
        """Load the background image from assets"""
        try:
            image_path = r"C:\Users\ADMIN\OneDrive - Department of Education\Desktop\sf10_app\assets\image\editedBG.jpg"
            if os.path.exists(image_path):
                self.pil_img = Image.open(image_path)
                print(f"Image loaded successfully: {image_path}")
            else:
                print(f"Image not found: {image_path}")
        except Exception as e:
            print(f"Error loading image: {e}")

    def _update_background_image(self, event=None):
        """Update and scale the background image to fit canvas"""
        if not self.pil_img or not self.bg_canvas.winfo_exists():
            return
        
        try:
            w = self.bg_canvas.winfo_width()
            h = self.bg_canvas.winfo_height()
            
            if w < 10 or h < 10:
                # Canvas not ready yet, try again later
                self.after(100, self._update_background_image)
                return
            
            # Resize image to fit canvas
            img_resized = self.pil_img.resize((w, h), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img_resized)
            
            # Update canvas
            self.bg_canvas.delete("bg")
            self.bg_canvas.create_image(w // 2, h // 2, image=photo, anchor="center", tags="bg")
            self.bg_canvas.image_ref = photo
        except Exception as e:
            print(f"Error updating background: {e}")

    def _on_canvas_resize(self, event):
        """Handle canvas resize event"""
        self.after(100, self._update_background_image)

    def attempt_login(self):
        username = self.username_var.get()
        password = self.password_var.get()

        # Static credentials (change as needed)
        if username == "admin" and password == "admin123":
            self.message.configure(text="")
            self.controller.on_login_success()
            # reset entries if success logged
            self.username_var.set("")
            self.password_var.set("")
        else:
            self.message.configure(text="Invalid credentials")
