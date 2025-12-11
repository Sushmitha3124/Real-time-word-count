import socket
import threading
import time
from collections import defaultdict
from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import webbrowser

# Global variables
word_counts = defaultdict(int)
word_counts_lock = threading.Lock()
last_update_time = time.time()

def socket_listener(host="localhost", port=9999):
    """Listen to socket and count words"""
    global word_counts, last_update_time
    
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        server_socket.bind((host, port))
        server_socket.listen(1)
        print(f"Listening for socket connections on {host}:{port}")
        
        while True:
            print("Waiting for data source to connect...")
            client_socket, addr = server_socket.accept()
            print(f"Connected to {addr}")
            
            buffer = ""
            while True:
                try:
                    data = client_socket.recv(1024).decode('utf-8')
                    if not data:
                        break
                    
                    buffer += data
                    lines = buffer.split('\n')
                    buffer = lines[-1]  # Keep incomplete line in buffer
                    
                    for line in lines[:-1]:
                        if line.strip():
                            # Process the line
                            words = line.lower().split()
                            with word_counts_lock:
                                for word in words:
                                    if word:  # Ignore empty strings
                                        word_counts[word] += 1
                                last_update_time = time.time()
                            print(f"Processed: {line[:50]}...")
                except Exception as e:
                    print(f"Error receiving data: {e}")
                    break
            
            client_socket.close()
            print("Connection closed")
    except Exception as e:
        print(f"Socket listener error: {e}")
    finally:
        server_socket.close()

class WordCountHandler(BaseHTTPRequestHandler):
    """HTTP handler for serving word count data"""
    
    def log_message(self, format, *args):
        """Suppress HTTP request logging"""
        pass
    
    def do_GET(self):
        global word_counts, last_update_time
        
        if self.path == '/':
            self.serve_html()
        elif self.path == '/api/wordcounts':
            self.serve_json()
        else:
            self.send_error(404)
    
    def serve_html(self):
        """Serve the main HTML page"""
        html_content = """
<!DOCTYPE html>
<html>
<head>
    <title>Real-Time Word Count (Python-Only)</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
        }
        h1 {
            color: white;
            text-align: center;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        .subtitle {
            text-align: center;
            color: rgba(255,255,255,0.9);
            margin-bottom: 30px;
        }
        #word-count-container {
            background: white;
            border-radius: 10px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            overflow: hidden;
        }
        table {
            width: 100%;
            border-collapse: collapse;
        }
        th, td {
            padding: 15px;
            text-align: left;
        }
        th {
            background-color: #5a67d8;
            color: white;
            font-weight: 600;
            position: sticky;
            top: 0;
        }
        tr:nth-child(even) {
            background-color: #f7fafc;
        }
        tr:hover {
            background-color: #edf2f7;
        }
        td:first-child {
            font-weight: 500;
            color: #2d3748;
        }
        td:last-child {
            color: #5a67d8;
            font-weight: 600;
        }
        #status {
            text-align: center;
            margin-top: 20px;
            color: white;
            font-size: 14px;
        }
        .stats {
            display: flex;
            justify-content: space-around;
            margin-bottom: 20px;
        }
        .stat-card {
            background: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            min-width: 150px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        .stat-value {
            font-size: 32px;
            font-weight: bold;
            color: #5a67d8;
        }
        .stat-label {
            color: #718096;
            margin-top: 5px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 Real-Time Word Count</h1>
        <div class="subtitle">Python-Only Implementation (No Spark Required)</div>
        
        <div class="stats">
            <div class="stat-card">
                <div class="stat-value" id="total-words">0</div>
                <div class="stat-label">Unique Words</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" id="total-count">0</div>
                <div class="stat-label">Total Count</div>
            </div>
        </div>
        
        <div id="word-count-container">
            <table id="word-count-table">
                <thead>
                    <tr>
                        <th>Word</th>
                        <th>Count</th>
                    </tr>
                </thead>
                <tbody id="word-count-body">
                    <tr><td colspan="2" style="text-align:center; padding:40px; color:#999;">Waiting for data...</td></tr>
                </tbody>
            </table>
        </div>
        
        <div id="status">Loading...</div>
    </div>

    <script>
        function updateWordCounts() {
            fetch('/api/wordcounts')
                .then(response => response.json())
                .then(data => {
                    const tbody = document.getElementById('word-count-body');
                    tbody.innerHTML = '';
                    
                    if (data.length === 0) {
                        tbody.innerHTML = '<tr><td colspan="2" style="text-align:center; padding:40px; color:#999;">No data yet. Make sure the socket server is sending data.</td></tr>';
                    } else {
                        // Sort by count descending
                        data.sort((a, b) => b.count - a.count);
                        
                        let totalCount = 0;
                        data.forEach(item => {
                            const row = tbody.insertRow();
                            const wordCell = row.insertCell(0);
                            const countCell = row.insertCell(1);
                            
                            wordCell.textContent = item.word;
                            countCell.textContent = item.count;
                            totalCount += item.count;
                        });
                        
                        // Update stats
                        document.getElementById('total-words').textContent = data.length;
                        document.getElementById('total-count').textContent = totalCount;
                    }
                    
                    document.getElementById('status').textContent = 'Last updated: ' + new Date().toLocaleTimeString();
                })
                .catch(error => {
                    console.error('Error fetching word counts:', error);
                    document.getElementById('status').textContent = 'Error loading data';
                });
        }
        
        // Initial load
        updateWordCounts();
        
        // Update every 2 seconds
        setInterval(updateWordCounts, 2000);
    </script>
</body>
</html>
        """
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(html_content.encode('utf-8'))
    
    def serve_json(self):
        """Serve word count data as JSON"""
        global word_counts
        
        with word_counts_lock:
            data = [{"word": word, "count": count} for word, count in word_counts.items()]
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        
        json_data = json.dumps(data)
        self.wfile.write(json_data.encode('utf-8'))

def start_web_server(port=8080):
    """Start the web server"""
    server = HTTPServer(('localhost', port), WordCountHandler)
    print(f"Web UI server started at http://localhost:{port}")
    server.serve_forever()

def main():
    print("=" * 60)
    print("Real-Time Word Count (Python-Only - No Spark Needed)")
    print("=" * 60)
    print("\nThis application listens for streaming data and counts words.")
    print(f"Web UI will be available at: http://localhost:8080")
    print("\nMake sure to run socket_server.py to send data!")
    print("\nPress Ctrl+C to stop")
    print("=" * 60)
    
    # Start socket listener in a separate thread
    socket_thread = threading.Thread(target=socket_listener, daemon=True)
    socket_thread.start()
    
    # Give socket listener time to start
    time.sleep(1)
    
    # Open web browser after a delay
    def open_browser():
        time.sleep(2)
        print("\nOpening web browser...")
        webbrowser.open("http://localhost:8080")
    
    browser_thread = threading.Thread(target=open_browser, daemon=True)
    browser_thread.start()
    
    # Start web server (blocks)
    try:
        start_web_server(8080)
    except KeyboardInterrupt:
        print("\n\nShutting down...")

if __name__ == "__main__":
    main()
