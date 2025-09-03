# main_organizer.py

import argparse
import logging
import shutil
from pathlib import Path

# --- Configuration Section ---

# 1. Define categories by mapping extensions to folder names.
#    Extensions should be lowercase and include the dot.
CATEGORIES = {
    # Images
    ".jpg": "Images", ".jpeg": "Images", ".png": "Images", ".gif": "Images",
    ".bmp": "Images", ".svg": "Images", ".webp": "Images",
    # Documents
    ".pdf": "Documents", ".docx": "Documents", ".doc": "Documents",
    ".txt": "Documents", ".rtf": "Documents", ".pptx": "Documents",
    ".xlsx": "Documents",
    # Code
    ".py": "Code", ".js": "Code", ".html": "Code", ".css": "Code",
    ".java": "Code", ".cs": "Code", ".c": "Code", ".cpp": "Code",
    # Archives
    ".zip": "Archives", ".rar": "Archives", ".7z": "Archives", ".tar": "Archives",
    # Audio
    ".mp3": "Audio", ".wav": "Audio", ".flac": "Audio", ".m4a": "Audio",
}

# 2. Configure logging to record all operations.
LOG_FILE = "file_organizer.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler() # Also print logs to the console
    ]
)

# --- Core Logic ---

def organize_directory(source_path: Path, dry_run: bool):
    """
    Scans a source directory and organizes files into categorized subfolders.

    Args:
        source_path (Path): The directory to organize.
        dry_run (bool): If True, preview changes without moving files.
    """
    logging.info(f"--- Starting File Organizer ---")
    logging.info(f"Source Directory: {source_path}")
    if dry_run:
        logging.warning("Dry Run Mode is ENABLED. No files will be moved.")
    
    summary = {"files_moved": 0, "errors": 0}

    # Use rglob to recursively find all files in the source directory
    for file_path in source_path.rglob("*"):
        # Skip directories and the script/log file itself
        if not file_path.is_file() or file_path.name == __file__ or file_path.name == LOG_FILE:
            continue

        try:
            # Determine the target directory based on file extension
            extension = file_path.suffix.lower()
            category = CATEGORIES.get(extension, "Other")
            target_dir = source_path / category

            # Create the category folder if it doesn't exist
            if not target_dir.exists():
                logging.info(f"[CREATE] Directory: '{target_dir}'")
                if not dry_run:
                    target_dir.mkdir(parents=True, exist_ok=True)
            
            # Handle filename conflicts
            target_path = target_dir / file_path.name
            counter = 1
            while target_path.exists():
                # Create a new name like 'filename(1).ext'
                new_name = f"{file_path.stem}({counter}){file_path.suffix}"
                target_path = target_dir / new_name
                counter += 1
            
            # Move the file
            logging.info(f"[MOVE] '{file_path}' -> '{target_path}'")
            if not dry_run:
                shutil.move(str(file_path), str(target_path))
            
            summary["files_moved"] += 1

        except PermissionError:
            logging.error(f"[ERROR] Permission denied for file: '{file_path}'")
            summary["errors"] += 1
        except Exception as e:
            logging.error(f"[ERROR] Failed to process '{file_path}': {e}")
            summary["errors"] += 1

    # --- Summary Report ---
    logging.info("--- Organization Complete ---")
    print("\n---------- Summary Report ----------")
    print(f"Total files processed: {summary['files_moved']}")
    print(f"Errors encountered: {summary['errors']}")
    print(f"For a detailed log, see '{LOG_FILE}'")
    print("----------------------------------")

# --- Command-Line Interface ---

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Automated File Organizer Script.",
        epilog="Example: python main_organizer.py /path/to/your/folder --dry-run"
    )
    
    parser.add_argument(
        "source_dir",
        type=str,
        help="The source directory to organize."
    )
    
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview the changes without actually moving any files."
    )
    
    args = parser.parse_args()
    source_directory = Path(args.source_dir)

    if not source_directory.is_dir():
        logging.error(f"Error: The provided path '{source_directory}' is not a valid directory.")
    else:
        organize_directory(source_directory, args.dry_run)