import threading
import time
from collections import defaultdict
from http.server import HTTPServer, BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import webbrowser
import urllib.parse
import traceback

# Global variables
word_counts = defaultdict(int)
word_counts_lock = threading.Lock()
last_update_time = time.time()
text_history = []

class InteractiveWordCountHandler(BaseHTTPRequestHandler):
    """HTTP handler for interactive word counting"""
    
    def log_message(self, format, *args):
        """Suppress HTTP request logging"""
        pass
    
    def do_GET(self):
        if self.path == '/':
            self.serve_html()
        elif self.path == '/api/wordcounts':
            self.serve_json()
        elif self.path == '/api/history':
            self.serve_history()
        else:
            self.send_error(404)
    
    def do_POST(self):
        if self.path == '/api/submit':
            self.handle_submit()
        elif self.path == '/api/clear':
            self.handle_clear()
        else:
            self.send_error(404)
    
    def handle_submit(self):
        """Handle text submission"""
        global word_counts, last_update_time, text_history
        
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            if content_length == 0:
                self.send_error(400, "No content")
                return
                
            post_data = self.rfile.read(content_length).decode('utf-8')
            data = json.loads(post_data)
            
            text = data.get('text', '').strip()
            
            if text:
                # Add to history
                text_history.append({
                    'text': text,
                    'timestamp': time.strftime('%H:%M:%S')
                })
                
                # Keep only last 10 entries
                if len(text_history) > 10:
                    text_history.pop(0)
                
                # Process words
                words = text.lower().split()
                with word_counts_lock:
                    for word in words:
                        if word:
                            word_counts[word] += 1
                    last_update_time = time.time()
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'status': 'success'}).encode('utf-8'))
        except Exception as e:
            print(f"Error in handle_submit: {e}")
            traceback.print_exc()
            self.send_error(500, str(e))
    
    def handle_clear(self):
        """Clear all word counts"""
        global word_counts, text_history
        
        try:
            with word_counts_lock:
                word_counts.clear()
                text_history.clear()
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'status': 'success'}).encode('utf-8'))
        except Exception as e:
            print(f"Error in handle_clear: {e}")
            traceback.print_exc()
            self.send_error(500, str(e))
    
    def serve_html(self):
        """Serve the interactive HTML page"""
        html_content = """
<!DOCTYPE html>
<html>
<head>
    <title>Interactive Real-Time Word Count</title>
    <meta charset="UTF-8">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        
        h1 {
            color: white;
            text-align: center;
            margin-bottom: 10px;
            font-size: 2.5em;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        
        .subtitle {
            text-align: center;
            color: rgba(255,255,255,0.95);
            margin-bottom: 30px;
            font-size: 1.1em;
        }
        
        .main-content {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-bottom: 20px;
        }
        
        .input-section, .results-section {
            background: white;
            border-radius: 10px;
            padding: 25px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        }
        
        .input-section h2, .results-section h2 {
            color: #5a67d8;
            margin-bottom: 15px;
        }
        
        #text-input {
            width: 100%;
            min-height: 150px;
            padding: 15px;
            border: 2px solid #e2e8f0;
            border-radius: 8px;
            font-size: 16px;
            font-family: inherit;
            resize: vertical;
            margin-bottom: 15px;
        }
        
        #text-input:focus {
            outline: none;
            border-color: #5a67d8;
        }
        
        .button-group {
            display: flex;
            gap: 10px;
        }
        
        button {
            padding: 12px 24px;
            border: none;
            border-radius: 6px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
        }
        
        .btn-primary {
            background: #5a67d8;
            color: white;
            flex: 1;
        }
        
        .btn-primary:hover {
            background: #4c51bf;
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(90, 103, 216, 0.4);
        }
        
        .btn-secondary {
            background: #718096;
            color: white;
        }
        
        .btn-secondary:hover {
            background: #4a5568;
        }
        
        .btn-danger {
            background: #f56565;
            color: white;
        }
        
        .btn-danger:hover {
            background: #e53e3e;
        }
        
        .stats {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 15px;
            margin-bottom: 20px;
        }
        
        .stat-card {
            background: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        
        .stat-value {
            font-size: 36px;
            font-weight: bold;
            color: #5a67d8;
        }
        
        .stat-label {
            color: #718096;
            margin-top: 5px;
            font-size: 14px;
        }
        
        .word-count-table {
            max-height: 400px;
            overflow-y: auto;
        }
        
        table {
            width: 100%;
            border-collapse: collapse;
        }
        
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #e2e8f0;
        }
        
        th {
            background-color: #5a67d8;
            color: white;
            position: sticky;
            top: 0;
            z-index: 10;
        }
        
        tr:hover {
            background-color: #f7fafc;
        }
        
        .history-section {
            background: white;
            border-radius: 10px;
            padding: 20px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            margin-top: 20px;
        }
        
        .history-item {
            padding: 10px;
            background: #f7fafc;
            border-left: 3px solid #5a67d8;
            margin-bottom: 10px;
            border-radius: 4px;
        }
        
        .history-time {
            font-size: 12px;
            color: #718096;
        }
        
        #status {
            text-align: center;
            color: white;
            margin-top: 15px;
            font-size: 14px;
        }
        
        @media (max-width: 768px) {
            .main-content {
                grid-template-columns: 1fr;
            }
            .stats {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>✍️ Interactive Real-Time Word Count</h1>
        <div class="subtitle">Type your text below and see the word count update instantly!</div>
        
        <div class="stats">
            <div class="stat-card">
                <div class="stat-value" id="total-words">0</div>
                <div class="stat-label">Unique Words</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" id="total-count">0</div>
                <div class="stat-label">Total Count</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" id="entries-count">0</div>
                <div class="stat-label">Entries Submitted</div>
            </div>
        </div>
        
        <div class="main-content">
            <div class="input-section">
                <h2>📝 Input Text</h2>
                <textarea id="text-input" placeholder="Type or paste your text here...

For example:
- Hello world hello everyone
- Apache Spark is great for big data
- Real time processing with streaming data

Then click Submit to count the words!"></textarea>
                <div class="button-group">
                    <button class="btn-primary" onclick="submitText()">Submit Text</button>
                    <button class="btn-secondary" onclick="clearInput()">Clear Input</button>
                </div>
            </div>
            
            <div class="results-section">
                <h2>📊 Word Count Results</h2>
                <div class="word-count-table">
                    <table>
                        <thead>
                            <tr>
                                <th>Word</th>
                                <th>Count</th>
                            </tr>
                        </thead>
                        <tbody id="word-count-body">
                            <tr><td colspan="2" style="text-align:center; padding:40px; color:#999;">No words yet. Start typing!</td></tr>
                        </tbody>
                    </table>
                </div>
                <button class="btn-danger" onclick="clearAll()" style="margin-top: 15px; width: 100%;">Clear All Counts</button>
            </div>
        </div>
        
        <div class="history-section">
            <h2 style="color: #5a67d8; margin-bottom: 15px;">📜 Recent Submissions</h2>
            <div id="history-container">
                <p style="color: #999; text-align: center;">No submissions yet</p>
            </div>
        </div>
        
        <div id="status">Ready to count words!</div>
    </div>

    <script>
        let entriesCount = 0;
        
        function submitText() {
            const text = document.getElementById('text-input').value.trim();
            
            if (!text) {
                alert('Please enter some text first!');
                return;
            }
            
            fetch('/api/submit', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ text: text })
            })
            .then(response => {
                if (!response.ok) {
                    throw new Error('Network response was not ok');
                }
                return response.json();
            })
            .then(data => {
                console.log('Submit successful:', data);
                entriesCount++;
                document.getElementById('entries-count').textContent = entriesCount;
                document.getElementById('text-input').value = '';
                document.getElementById('text-input').focus();
                updateWordCounts();
                updateHistory();
            })
            .catch(error => {
                console.error('Error submitting:', error);
                alert('Error submitting text. Please try again.');
            });
        }
        
        function clearInput() {
            document.getElementById('text-input').value = '';
        }
        
        function clearAll() {
            if (confirm('Are you sure you want to clear all word counts?')) {
                fetch('/api/clear', { method: 'POST' })
                .then(response => response.json())
                .then(data => {
                    console.log('Clear successful:', data);
                    entriesCount = 0;
                    document.getElementById('entries-count').textContent = '0';
                    document.getElementById('total-words').textContent = '0';
                    document.getElementById('total-count').textContent = '0';
                    updateWordCounts();
                    updateHistory();
                    alert('All word counts have been cleared!');
                })
                .catch(error => {
                    console.error('Error clearing:', error);
                    alert('Error clearing word counts. Please try again.');
                });
            }
        }
        
        function updateWordCounts() {
            fetch('/api/wordcounts')
                .then(response => response.json())
                .then(data => {
                    const tbody = document.getElementById('word-count-body');
                    tbody.innerHTML = '';
                    
                    if (data.length === 0) {
                        tbody.innerHTML = '<tr><td colspan="2" style="text-align:center; padding:40px; color:#999;">No words yet. Start typing!</td></tr>';
                        document.getElementById('total-words').textContent = '0';
                        document.getElementById('total-count').textContent = '0';
                    } else {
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
                        
                        document.getElementById('total-words').textContent = data.length;
                        document.getElementById('total-count').textContent = totalCount;
                    }
                    
                    document.getElementById('status').textContent = 'Last updated: ' + new Date().toLocaleTimeString();
                })
                .catch(error => {
                    console.error('Error fetching word counts:', error);
                });
        }
        
        function updateHistory() {
            fetch('/api/history')
                .then(response => response.json())
                .then(data => {
                    const container = document.getElementById('history-container');
                    
                    if (data.length === 0) {
                        container.innerHTML = '<p style="color: #999; text-align: center;">No submissions yet</p>';
                    } else {
                        container.innerHTML = '';
                        data.reverse().forEach(item => {
                            const div = document.createElement('div');
                            div.className = 'history-item';
                            div.innerHTML = `
                                <div class="history-time">${item.timestamp}</div>
                                <div>${item.text}</div>
                            `;
                            container.appendChild(div);
                        });
                    }
                })
                .catch(error => console.error('Error fetching history:', error));
        }
        
        // Allow Enter key to submit (Ctrl+Enter for new line)
        document.getElementById('text-input').addEventListener('keydown', function(e) {
            if (e.key === 'Enter' && e.ctrlKey) {
                e.preventDefault();
                submitText();
            }
        });
        
        // Initial load
        updateWordCounts();
        updateHistory();
        
        // Auto-refresh every 2 seconds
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
    
    def serve_history(self):
        """Serve submission history"""
        global text_history
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        
        json_data = json.dumps(text_history)
        self.wfile.write(json_data.encode('utf-8'))

def start_web_server(port=8080):
    """Start the web server with threading support"""
    try:
        # Use ThreadingHTTPServer for better concurrent request handling
        server = ThreadingHTTPServer(('localhost', port), InteractiveWordCountHandler)
        server.allow_reuse_address = True
        print(f"Interactive Web UI started at http://localhost:{port}")
        server.serve_forever()
    except Exception as e:
        print(f"Server error: {e}")
        traceback.print_exc()

def main():
    print("=" * 70)
    print("Interactive Real-Time Word Count")
    print("=" * 70)
    print("\n✨ Type your own text and see word counts update in real-time!")
    print(f"\n🌐 Web UI available at: http://localhost:8080")
    print("\n📝 Features:")
    print("   - Type or paste text directly in the browser")
    print("   - See word counts update instantly")
    print("   - View submission history")
    print("   - Clear functionality")
    print("\n💡 Press Ctrl+Enter to submit text quickly")
    print("\n⛔ Press Ctrl+C to stop")
    print("=" * 70)
    
    # Open web browser after a delay
    def open_browser():
        time.sleep(2)
        print("\n🚀 Opening web browser...")
        webbrowser.open("http://localhost:8080")
    
    browser_thread = threading.Thread(target=open_browser, daemon=True)
    browser_thread.start()
    
    # Start web server (blocks)
    try:
        start_web_server(8080)
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down...")

if __name__ == "__main__":
    main()
