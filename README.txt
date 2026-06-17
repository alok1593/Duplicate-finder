# Duplicate File Manager - Instructions

This application identifies and helps you remove duplicate photos and videos based on their content (file hash), ensuring you only keep one original copy.

## Prerequisites
- Windows OS
- Python installed

## How to Run
1. Open a terminal (PowerShell or Command Prompt).
2. Navigate to the project directory:
   cd D:\CodexProject\KRYProjects\duplicate-file-finder
3. Run the application:
   python app.py

## How to Use
1. **Select Folder**: Click "Select Folder..." and choose the directory you want to scan.
2. **Find Duplicates**: Click "Find Duplicates". The app will scan all files, calculate their digital signatures, and move any identified duplicates into a new sub-folder named `_duplicates`.
3. **Review**: Open the `_duplicates` folder in your File Explorer to review the files.
4. **Delete**: If you are satisfied, click "Delete Found Duplicates" in the app to permanently remove those copies and save space.

## Safety Note
The app identifies duplicates by file content, not name. It always leaves the first original file in its original location and only moves subsequent identical copies.
