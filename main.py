import tkinter as tk
import threading
import time
from api_server import run_api_server
from gui import ModernPIIDetectorGUI

def main():
    """Main entry point with API server"""
    
    # Start API server in background
    print("Starting PII Shield API Server...")
    api_thread = threading.Thread(
        target=run_api_server,
        kwargs={'host': 'localhost', 'port': 5000, 'debug': False},
        daemon=True
    )
    api_thread.start()
    
    # Give API time to start
    time.sleep(2)
    
    # Start GUI
    print("Starting GUI...")
    root = tk.Tk()
    app = ModernPIIDetectorGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()