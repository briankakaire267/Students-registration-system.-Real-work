import tkinter as tk
from tkinter import messagebox, ttk
import csv
import os

class StudentRegistry:
    def __init__(self, root):
        self.root = root
        self.root.title("STUDENT'S REGISTRATION SYSTEM")
        self.root.geometry("1000x600") # Fixed geometry specifier

        # 1. Heading
        title = tk.Label(self.root, text="STUDENT'S REGISTRATION SYSTEM", 
                         font=("Arial", 18, "bold"), pady=20)
        title.pack()

        # 2. Data Fields Setup
        self.fields = [
            "Student ID", "Name", "Age", "Gender", "Class", 
            "Email", "Contact", "Parent Name", "Parent Contact", 
            "Tribe", "Address"
        ]
        self.vars = {field: tk.StringVar() for field in self.fields}
        self.file_name = "students_data.csv"

        self._setup_ui()
        self.refresh_table()

    def _setup_ui(self):
        # Left Panel: Registration Form
        form_frame = tk.LabelFrame(self.root, text="Input Deck", padx=10, pady=10)
        form_frame.pack(side="left", fill="y", padx=10, pady=10)

        for i, field in enumerate(self.fields):
            tk.Label(form_frame, text=f"{field}:").grid(row=i, column=0, sticky="w", pady=2)
            tk.Entry(form_frame, textvariable=self.vars[field], width=25).grid(row=i, column=1, pady=2)

        # 3. Action Options (1, 2, 3)
        btn_frame = tk.LabelFrame(form_frame, text="Options", pady=10)
        btn_frame.grid(row=len(self.fields), columnspan=2, pady=15, sticky="ew")
        
        tk.Button(btn_frame, text="1. Add Student", command=self.add_student, bg="#4CAF50", fg="white", width=15).pack(pady=2)
        tk.Button(btn_frame, text="2. Remove/Delete", command=self.delete_by_id, bg="#f44336", fg="white", width=15).pack(pady=2)
        tk.Button(btn_frame, text="3. Update Data", command=self.update_student, bg="#2196F3", fg="white", width=15).pack(pady=2)
        tk.Button(btn_frame, text="Clear Form", command=self.clear_fields).pack(pady=5)

        # Right Panel: Data View
        list_frame = tk.Frame(self.root)
        list_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        # Table with Scrollbar
        scroll_y = tk.Scrollbar(list_frame, orient="vertical")
        self.tree = ttk.Treeview(list_frame, columns=self.fields, show='headings', yscrollcommand=scroll_y.set)
        scroll_y.config(command=self.tree.yview)
        scroll_y.pack(side="right", fill="y")
        
        for field in self.fields:
            self.tree.heading(field, text=field)
            self.tree.column(field, width=100)
        
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.load_selected)

    # --- FUNCTIONALITY ---

    def add_student(self):
        data = {f: self.vars[f].get() for f in self.fields}
        if not data["Student ID"] or not data["Name"]:
            messagebox.showwarning("Required", "Please enter Student ID and Name")
            return
        
        all_data = self.get_all_records()
        if data["Student ID"] in all_data:
            messagebox.showerror("Error", "ID already exists. Use 'Update' to change data.")
            return

        all_data[data["Student ID"]] = data
        self.save_and_refresh(all_data)
        messagebox.showinfo("Success", "Student Added Successfully")

    def delete_by_id(self):
        target_id = self.vars["Student ID"].get()
        if not target_id:
            messagebox.showwarning("ID Required", "Enter the Student ID to remove.")
            return

        all_data = self.get_all_records()
        if target_id in all_data:
            confirm = messagebox.askyesno("Confirm", f"Delete student {target_id}?")
            if confirm:
                del all_data[target_id]
                self.save_and_refresh(all_data)
                self.clear_fields()
        else:
            messagebox.showerror("Not Found", "Student ID not found in records.")

    def update_student(self):
        target_id = self.vars["Student ID"].get()
        all_data = self.get_all_records()
        
        if target_id in all_data:
            all_data[target_id] = {f: self.vars[f].get() for f in self.fields}
            self.save_and_refresh(all_data)
            messagebox.showinfo("Success", "Record Updated")
        else:
            messagebox.showerror("Error", "ID not found. Use 'Add' for new students.")

    # --- DATA HELPERS ---

    def get_all_records(self):
        records = {}
        if not os.path.exists(self.file_name): return records
        with open(self.file_name, mode='r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                records[row["Student ID"]] = row
        return records

    def save_and_refresh(self, data_dict):
        # Alphabetical sort by Name
        sorted_list = sorted(data_dict.values(), key=lambda x: x['Name'].lower())
        with open(self.file_name, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=self.fields)
            writer.writeheader()
            writer.writerows(sorted_list)
        self.refresh_table()

    def refresh_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        if os.path.exists(self.file_name):
            with open(self.file_name, mode='r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    self.tree.insert("", "end", values=[row[f] for f in self.fields])

    def load_selected(self, event):
        selected = self.tree.focus()
        if not selected: return
        values = self.tree.item(selected)['values']
        for i, field in enumerate(self.fields):
            self.vars[field].set(values[i])

    def clear_fields(self):
        for var in self.vars.values():
            var.set("")

if __name__ == "__main__":
    root = tk.Tk()
    app = StudentRegistry(root)
    root.mainloop()