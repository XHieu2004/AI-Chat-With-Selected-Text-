import tkinter as tk
import threading
import queue
import sys
import os

# Ensure the current directory is in the path so imports work
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import config
import gemini_client
import http_server
import gui_app

def main():
    # 1. Initialize Configuration and Gemini
    print("Initializing Gemini Client...")
    gemini_client.initialize_gemini()

    # 2. Create Shared Queue
    # This queue will be used for communication between the HTTP server thread and the GUI thread
    app_queue = queue.Queue()

    # 3. Start HTTP Server in a separate thread
    print(f"Starting HTTP Server on {config.SERVER_HOST}:{config.SERVER_PORT}...")
    server_thread = threading.Thread(
        target=http_server.run_server,
        args=(app_queue, config.SERVER_HOST, config.SERVER_PORT),
        daemon=True # Daemon thread will exit when the main program exits
    )
    server_thread.start()

    # 4. Initialize and Run GUI
    print("Starting GUI...")
    root = tk.Tk()
    # Hide the main root window since we are using a Toplevel pop-up
    root.withdraw()
    
    app = gui_app.AIApp(root, app_queue)
    
    # Handle window closing
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    
    # Start the main event loop
    root.mainloop()

if __name__ == "__main__":
    main()
