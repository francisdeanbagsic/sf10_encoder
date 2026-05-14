import tkinter as tk
from ui.student_form import StudentForm

root = tk.Tk()
form = StudentForm(root, controller=None)
print('default_date:', form.default_date)
print('dob default ->', form._date_to_str(form.dob_entry))
from datetime import date
form.dob_entry.set_date(date(2020, 1, 1))  # use a real date object
print('dob changed ->', form._date_to_str(form.dob_entry))
root.destroy()
