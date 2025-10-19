import os
import threading
from queue import Queue

# Thread-safe queue for file paths
file_queue = Queue()
lock = threading.Lock()

def search_in_file(file_path, keyword):
    """Search for keyword in a single file."""
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
            for line_no, line in enumerate(file, start=1):
                if keyword.lower() in line.lower():
                    with lock:
                        print(f"[FOUND] {file_path} (line {line_no}): {line.strip()}")
    except Exception as e:
        with lock:
            print(f"[ERROR] Could not read {file_path}: {e}")

def worker(keyword):
    """Worker thread function."""
    while not file_queue.empty():
        file_path = file_queue.get()
        search_in_file(file_path, keyword)
        file_queue.task_done()

def find_all_files(root_folder):
    """Recursively get all files in folder."""
    for root, _, files in os.walk(root_folder):
        for file in files:
            file_queue.put(os.path.join(root, file))

def main():
    print("Advanced Multi-threaded File Search Tool")
    print("----------------------------------------")

    root_folder = input("Enter folder path to search: ").strip()
    keyword = input("Enter keyword to search for: ").strip()

    if not os.path.exists(root_folder):
        print("Error: Folder not found!")
        return

    # Step 1: Collect all file paths
    find_all_files(root_folder)
    total_files = file_queue.qsize()
    print(f"Scanning {total_files} files for '{keyword}'...\n")

    # Step 2: Create threads
    threads = []
    thread_count = min(8, os.cpu_count() or 4)  # Use up to 8 threads or CPU count

    for _ in range(thread_count):
        t = threading.Thread(target=worker, args=(keyword,))
        t.daemon = True
        t.start()
        threads.append(t)

    # Step 3: Wait for all threads to complete
    file_queue.join()

    print("\nSearch completed.")

if __name__ == "__main__":
    main()
