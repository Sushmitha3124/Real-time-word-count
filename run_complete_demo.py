import subprocess
import sys
import time
import threading
import webbrowser
import os

def run_socket_server():
    """Run the socket server in a separate process"""
    try:
        print("Starting Socket Server...")
        socket_process = subprocess.Popen([sys.executable, "socket_server.py"])
        return socket_process
    except Exception as e:
        print(f"Error starting socket server: {e}")
        return None

def run_spark_application():
    """Run the Spark application with web UI"""
    try:
        print("Starting Spark Application with Web UI...")
        spark_process = subprocess.Popen([sys.executable, "web_ui_word_count.py"])
        return spark_process
    except Exception as e:
        print(f"Error starting Spark application: {e}")
        return None

def open_web_browser():
    """Open web browser after a delay to allow services to start"""
    time.sleep(8)  # Wait for services to start
    try:
        print("Opening web browser to http://localhost:8080")
        webbrowser.open("http://localhost:8080")
    except Exception as e:
        print(f"Could not open browser automatically: {e}")
        print("Please manually open http://localhost:8080 in your browser")

def main():
    """Main function to run the complete demo"""
    print("=" * 50)
    print("Real-Time Word Count Demo")
    print("=" * 50)
    print("This script will start:")
    print("1. Socket server (data source)")
    print("2. Spark application with web UI")
    print("3. Open your web browser to view results")
    print("\nPress Ctrl+C to stop all processes")
    print("=" * 50)
    
    # Change to the script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    # Start socket server
    socket_process = run_socket_server()
    if not socket_process:
        print("Failed to start socket server. Exiting.")
        return
    
    # Small delay before starting Spark app
    time.sleep(2)
    
    # Start Spark application
    spark_process = run_spark_application()
    if not spark_process:
        print("Failed to start Spark application. Exiting.")
        socket_process.terminate()
        return
    
    # Open web browser in a separate thread
    browser_thread = threading.Thread(target=open_web_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    try:
        # Wait for processes to complete (they won't unless there's an error)
        socket_process.wait()
        spark_process.wait()
    except KeyboardInterrupt:
        print("\n\nShutting down demo...")
        # Terminate both processes
        if socket_process:
            socket_process.terminate()
        if spark_process:
            spark_process.terminate()
        print("Demo stopped.")

if __name__ == "__main__":
    main()