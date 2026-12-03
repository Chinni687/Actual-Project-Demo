import tkinter as tk
from tkinter import ttk, messagebox
import csv, glob, os, re, subprocess, sys

root = tk.Tk()
root.title("LinkedIn Auto-Apply & Interview Tracker")
root.geometry("980x650")

# --- TOP SECTION: LINKEDIN & SELENIUM CONTROLS ---
tk.Label(root, text="LinkedIn Auto-Apply Bot & Interview Tracker", font=("Arial", 16, "bold")).pack(pady=8)

form_frame = tk.LabelFrame(root, text="Auto-Apply Settings", font=("Arial", 10, "bold"), padx=15, pady=10)
form_frame.pack(fill="x", padx=15, pady=5)

# Row 0: LinkedIn Email & Password
tk.Label(form_frame, text="LinkedIn Email:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
email_entry = tk.Entry(form_frame, width=32)
email_entry.grid(row=0, column=1, padx=5, pady=5)

tk.Label(form_frame, text="LinkedIn Password:").grid(row=0, column=2, sticky="w", padx=5, pady=5)
pass_entry = tk.Entry(form_frame, width=32, show="*")
pass_entry.grid(row=0, column=3, padx=5, pady=5)

# Row 1: Job Role & Location
tk.Label(form_frame, text="Job to Apply:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
job_entry = tk.Entry(form_frame, width=32)
job_entry.insert(0, "Software Engineer")
job_entry.grid(row=1, column=1, padx=5, pady=5)

tk.Label(form_frame, text="Location:").grid(row=1, column=2, sticky="w", padx=5, pady=5)
loc_entry = tk.Entry(form_frame, width=32)
loc_entry.insert(0, "India")
loc_entry.grid(row=1, column=3, padx=5, pady=5)

status_label = tk.Label(form_frame, text="Status: Ready", fg="blue", font=("Arial", 9, "italic"))
status_label.grid(row=2, column=0, columnspan=4, sticky="w", padx=5, pady=4)

def update_config_and_run():
    email = email_entry.get().strip()
    password = pass_entry.get().strip()
    job_role = job_entry.get().strip()
    location = loc_entry.get().strip()

    if not email or not password or not job_role or not location:
        messagebox.showwarning("Missing Details", "Please fill in Email, Password, Job Role, and Location!")
        return

    # 1. Update config/secrets.py (LinkedIn credentials)
    secrets_path = os.path.join("config", "secrets.py")
    if os.path.exists(secrets_path):
        with open(secrets_path, "r", encoding="utf-8") as f:
            content = f.read()
        content = re.sub(r'username\s*=\s*["\'].*?["\']', f'username = "{email}"', content)
        content = re.sub(r'password\s*=\s*["\'].*?["\']', f'password = "{password}"', content)
        with open(secrets_path, "w", encoding="utf-8") as f:
            f.write(content)

    # 2. Update config/search.py (Job role & location)
    search_path = os.path.join("config", "search.py")
    if os.path.exists(search_path):
        with open(search_path, "r", encoding="utf-8") as f:
            s_content = f.read()
        s_content = re.sub(r'search_terms\s*=\s*\[.*?\]', f'search_terms = ["{job_role}"]', s_content, flags=re.DOTALL)
        s_content = re.sub(r'search_location\s*=\s*["\'].*?["\']', f'search_location = "{location}"', s_content)
        with open(search_path, "w", encoding="utf-8") as f:
            f.write(s_content)

    # 3. Launch Selenium backend (runAiBot.py) without freezing Tkinter
    if os.path.exists("runAiBot.py"):
        status_label.config(text=f"Status: Running Selenium Bot for '{job_role}' in '{location}'...", fg="green")
        subprocess.Popen([sys.executable, "runAiBot.py"])
    else:
        messagebox.showerror("File Not Found", "runAiBot.py was not found in the current folder!")

# --- MIDDLE SECTION: APPLIED & INTERVIEW TABLE ---
table_frame = tk.Frame(root)
table_frame.pack(fill="both", expand=True, padx=15, pady=5)

columns = ("Job ID", "Role", "Company", "Status")
tree = ttk.Treeview(table_frame, columns=columns, show="headings")
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=225)
tree.pack(fill="both", expand=True)

def load_jobs():
    for item in tree.get_children():
        tree.delete(item)
    csv_files = glob.glob(os.path.join("all excels", "*.csv"))
    if csv_files:
        with open(csv_files[0], mode="r", encoding="utf-8", errors="ignore") as f:
            reader = list(csv.reader(f))
            for row in reader[1:]:
                if not row:
                    continue
                job_id = row[0] if len(row) > 0 else "N/A"
                role = row[1] if len(row) > 1 else "N/A"
                company = row[2] if len(row) > 2 else "N/A"
                status = row[-1] if len(row) > 3 else "Applied"
                tree.insert("", "end", values=(job_id, role, company, status))

def mark_interview():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Select a Job", "Click a job row first!")
        return
    for item in selected:
        vals = list(tree.item(item, "values"))
        vals[3] = "Interview Scheduled"
        tree.item(item, values=vals)

# --- BOTTOM BUTTONS ---
btn_frame = tk.Frame(root)
btn_frame.pack(pady=10)

tk.Button(btn_frame, text="Start Auto Apply (Selenium)", font=("Arial", 11, "bold"), bg="#0073b1", fg="white", padx=12, command=update_config_and_run).pack(side="left", padx=8)
tk.Button(btn_frame, text="Refresh Applied List", font=("Arial", 11, "bold"), bg="#6c757d", fg="white", padx=12, command=load_jobs).pack(side="left", padx=8)
tk.Button(btn_frame, text="Mark Selected as Interview", font=("Arial", 11, "bold"), bg="#28a745", fg="white", padx=12, command=mark_interview).pack(side="left", padx=8)

load_jobs()
root.mainloop()