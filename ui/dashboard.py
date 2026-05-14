import customtkinter as ctk
from models.student import StudentModel
from datetime import datetime
import threading
import tkinter as tk

class Dashboard(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.student_model = StudentModel(controller.db_manager)
        self._refresh_in_progress = False
        self._refresh_interval = 5000  # Auto-refresh every 5 seconds (5000 ms)
        self._refresh_timer = None

        # Main scrollable frame
        self.main_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Title
        self.title_label = ctk.CTkLabel(
            self.main_frame,
            text="Dashboard",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        self.title_label.pack(pady=(0, 20))

        # Statistics Cards Frame (centered, with equal column weights)
        self.stats_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.stats_frame.pack(fill="x", pady=(0, 20), padx=10)
        for i in range(3):  # Changed from 4 to 3 (removed Form 137 exports)
            self.stats_frame.grid_columnconfigure(i, weight=1, uniform="statcols")

        # Create stat cards
        self.total_students_card = self.create_stat_card(
            self.stats_frame, "Total Students Registered", "0", 0, 0, "#4CAF50"
        )

        self.male_card = self.create_stat_card(
            self.stats_frame, "Male Students", "0", 0, 1, "#2196F3"
        )

        self.female_card = self.create_stat_card(
            self.stats_frame, "Female Students", "0", 0, 2, "#E91E63"
        )

        # Refresh button
        self.refresh_btn = ctk.CTkButton(
            self.main_frame,
            text="🔄 Refresh Statistics",
            command=self.manual_refresh,
            font=ctk.CTkFont(size=12)
        )
        self.refresh_btn.pack(pady=(20, 0), anchor="center")

    def create_stat_card(self, parent, title, value, row, col, color):
        """Create a statistics card"""
        card = ctk.CTkFrame(parent, fg_color=color, corner_radius=12)
        card.grid(row=row, column=col, padx=12, pady=12, sticky="nsew")
        try:
            card.configure(width=240, height=120)
        except Exception:
            pass

        title_lbl = ctk.CTkLabel(
            card,
            text=title,
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="white",
            justify="center"
        )
        title_lbl.pack(pady=(12, 6), padx=8)

        value_lbl = ctk.CTkLabel(
            card,
            text=value,
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color="white",
            justify="center"
        )
        value_lbl.pack(pady=(6, 12), padx=8)

        # Store reference to value label for updating
        card.value_label = value_lbl

        return card

    def refresh(self):
        """Refresh all dashboard statistics in a background thread"""
        if self._refresh_in_progress:
            return  # Skip if already refreshing
        
        self._refresh_in_progress = True
        self.refresh_btn.configure(state="disabled")
        
        def load_stats():
            try:
                # Get total students
                total_students = self.student_model.get_total_students()
                self.after(0, lambda: self.total_students_card.value_label.configure(text=str(total_students)))

                # Get gender statistics
                gender_stats = self.student_model.get_gender_stats()
                self.after(0, lambda: self.male_card.value_label.configure(text=str(gender_stats.get('MALE', 0))))
                self.after(0, lambda: self.female_card.value_label.configure(text=str(gender_stats.get('FEMALE', 0))))

            except Exception as e:
                print(f"Error refreshing dashboard: {e}")
            finally:
                self._refresh_in_progress = False
                self.after(0, lambda: self.refresh_btn.configure(state="normal"))
                # Schedule next refresh
                self._schedule_auto_refresh()

        # Run in background thread to prevent UI blocking
        thread = threading.Thread(target=load_stats, daemon=True)
        thread.start()

    def manual_refresh(self):
        """Manual refresh button - ignore if already refreshing"""
        self.refresh()

    def _schedule_auto_refresh(self):
        """Schedule the next auto-refresh"""
        if self._refresh_timer is not None:
            self.after_cancel(self._refresh_timer)
        self._refresh_timer = self.after(self._refresh_interval, self.refresh)

    def show_frame(self):
        """Called when frame is shown"""
        self.refresh()
        self._schedule_auto_refresh()

    def hide_frame(self):
        """Called when frame is hidden"""
        if self._refresh_timer is not None:
            self.after_cancel(self._refresh_timer)
            self._refresh_timer = None
