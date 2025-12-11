import socket
import time
import threading

def send_text_data(client_socket):
    """Send sample text data to the client"""
    # Sample texts to send
    sample_texts = [
        "Hello world hello spark",
        "Apache Spark is great for big data processing",
        "Real time processing with Spark streaming",
        "Word count example using PySpark",
        "Streaming data processing in real time",
        "Big data analytics with Apache Spark",
        "Machine learning and data science",
        "Distributed computing framework",
        "Fault tolerant and scalable system",
        "In memory computing for fast processing"
    ]
    
    try:
        print("Sending text data... Press Ctrl+C to stop")
        while True:
            # Send each sample text with a delay
            for text in sample_texts:
                client_socket.send((text + "\n").encode('utf-8'))
                print(f"Sent: {text}")
                time.sleep(2)  # Wait 2 seconds between sends
    except KeyboardInterrupt:
        print("\nStopping data sending...")
    except Exception as e:
        print(f"Error sending data: {e}")

def start_socket_server(host="localhost", port=9999):
    """Start a socket server to feed data to Spark"""
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        server_socket.bind((host, port))
        server_socket.listen(1)
        print(f"Socket server listening on {host}:{port}")
        
        while True:
            print("Waiting for Spark application to connect...")
            client_socket, addr = server_socket.accept()
            print(f"Connection established with {addr}")
            
            # Start sending data in a separate thread
            sender_thread = threading.Thread(target=send_text_data, args=(client_socket,))
            sender_thread.daemon = True
            sender_thread.start()
            
            # Keep the connection alive
            try:
                sender_thread.join()
            except KeyboardInterrupt:
                print("\nServer shutting down...")
                break
                
    except Exception as e:
        print(f"Server error: {e}")
    finally:
        server_socket.close()

if __name__ == "__main__":
    start_socket_server()