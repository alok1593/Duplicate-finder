import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
import hashlib
import threading
import shutil

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Duplicate File Manager")
        self.root.geometry("600x400")
        self.root.minsize(500, 350)

        self.target_folder = ""
        self.duplicates_folder = ""

        # --- UI Layout ---
        main_frame = ttk.Frame(root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Folder Selection
        folder_frame = ttk.LabelFrame(main_frame, text="Step 1: Select Folder", padding="10")
        folder_frame.pack(fill=tk.X, pady=5)
        
        self.folder_label = ttk.Label(folder_frame, text="No folder selected.", font=("TkDefaultFont", 10))
        self.folder_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        self.select_button = ttk.Button(folder_frame, text="Select Folder...", command=self.select_folder)
        self.select_button.pack(side=tk.RIGHT)

        # Actions
        action_frame = ttk.LabelFrame(main_frame, text="Step 2: Find & Delete", padding="10")
        action_frame.pack(fill=tk.X, pady=10)

        self.find_button = ttk.Button(action_frame, text="Find Duplicates", command=self.run_find_duplicates_thread, state=tk.DISABLED)
        self.find_button.pack(pady=5, fill=tk.X)

        self.delete_button = ttk.Button(action_frame, text="Delete Found Duplicates", command=self.delete_duplicates, state=tk.DISABLED)
        self.delete_button.pack(pady=5, fill=tk.X)
        
        # Status & Progress
        status_frame = ttk.LabelFrame(main_frame, text="Status", padding="10")
        status_frame.pack(fill=tk.BOTH, expand=True)

        self.status_label = ttk.Label(status_frame, text="Welcome! Please select a folder to scan.", anchor="w")
        self.status_label.pack(fill=tk.X, pady=5)

        self.progress_bar = ttk.Progressbar(status_frame, orient="horizontal", mode="determinate")
        self.progress_bar.pack(fill=tk.X, pady=5)

    def select_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.target_folder = folder
            self.duplicates_folder = os.path.join(self.target_folder, "_duplicates")
            self.folder_label.config(text=self.target_folder)
            self.status_label.config(text=f"Folder selected. Ready to find duplicates.")
            self.find_button.config(state=tk.NORMAL)
            self.delete_button.config(state=tk.DISABLED)

    def run_find_duplicates_thread(self):
        self.select_button.config(state=tk.DISABLED)
        self.find_button.config(state=tk.DISABLED)
        self.delete_button.config(state=tk.DISABLED)
        self.progress_bar["value"] = 0
        threading.Thread(target=self._find_duplicates_worker, daemon=True).start()

    def _find_duplicates_worker(self):
        hashes = {}
        duplicates_found = 0
        files_to_scan = []

        self.update_status("Phase 1/3: Counting files to scan...")
        for dirpath, _, filenames in os.walk(self.target_folder):
            # Skip the duplicates folder itself
            if dirpath == self.duplicates_folder:
                continue
            for filename in filenames:
                files_to_scan.append(os.path.join(dirpath, filename))
        
        total_files = len(files_to_scan)
        if total_files == 0:
            self.update_status("No files found in the selected folder.")
            self.reset_ui()
            return
            
        self.progress_bar["maximum"] = total_files

        self.update_status("Phase 2/3: Hashing files and finding duplicates...")
        for i, filepath in enumerate(files_to_scan):
            try:
                file_hash = self.calculate_hash(filepath)
                if file_hash in hashes:
                    duplicates_found += 1
                    self.move_duplicate(filepath)
                else:
                    hashes[file_hash] = filepath
            except Exception as e:
                print(f"Could not process file {filepath}: {e}") # Log error to console
            
            self.update_progress(i + 1)
        
        self.update_status(f"Phase 3/3: Complete. Found and moved {duplicates_found} duplicate file(s).")
        
        self.root.after(0, self.on_scan_complete, duplicates_found)

    def calculate_hash(self, filepath, block_size=65536):
        sha256 = hashlib.sha256()
        with open(filepath, 'rb') as f:
            for block in iter(lambda: f.read(block_size), b''):
                sha256.update(block)
        return sha256.hexdigest()

    def move_duplicate(self, filepath):
        if not os.path.exists(self.duplicates_folder):
            os.makedirs(self.duplicates_folder)
        
        # To avoid name collisions in the duplicates folder
        base, filename = os.path.split(filepath)
        new_name = filename
        counter = 1
        while os.path.exists(os.path.join(self.duplicates_folder, new_name)):
            name, ext = os.path.splitext(filename)
            new_name = f"{name}_{counter}{ext}"
            counter += 1
        
        shutil.move(filepath, os.path.join(self.duplicates_folder, new_name))

    def delete_duplicates(self):
        if not os.path.exists(self.duplicates_folder):
            messagebox.showinfo("Info", "Duplicates folder not found. Nothing to delete.")
            return

        if not os.listdir(self.duplicates_folder):
            messagebox.showinfo("Info", "Duplicates folder is already empty.")
            shutil.rmtree(self.duplicates_folder)
            self.delete_button.config(state=tk.DISABLED)
            return

        msg = f"Are you sure you want to permanently delete all files in the '{self.duplicates_folder}' folder?"
        if messagebox.askyesno("Confirm Deletion", msg):
            try:
                shutil.rmtree(self.duplicates_folder)
                messagebox.showinfo("Success", "All duplicate files have been deleted.")
                self.delete_button.config(state=tk.DISABLED)
                self.status_label.config(text="Duplicates deleted. Select a folder to start again.")
            except Exception as e:
                messagebox.showerror("Error", f"Could not delete folder. Please check permissions.\n\nDetails: {e}")

    def update_status(self, text):
        self.root.after(0, lambda: self.status_label.config(text=text))
    
    def update_progress(self, value):
        self.root.after(0, lambda: self.progress_bar.config(value=value))

    def on_scan_complete(self, duplicates_found):
        if duplicates_found > 0:
            self.delete_button.config(state=tk.NORMAL)
            messagebox.showinfo("Scan Complete", f"Found and moved {duplicates_found} duplicate files to the '_duplicates' sub-folder.")
        else:
            messagebox.showinfo("Scan Complete", "No duplicate files were found.")
        
        self.reset_ui()

    def reset_ui(self):
        self.select_button.config(state=tk.NORMAL)
        self.find_button.config(state=tk.NORMAL)


if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()
