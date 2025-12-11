from pyspark.sql import SparkSession
from pyspark.sql.functions import explode, split, lower, col, desc
from pyspark.sql.types import StructType, StructField, StringType, IntegerType
import json
import threading
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import urllib

# Global variable to store word counts
word_counts_data = []
last_update_time = time.time()

def create_spark_session():
    """Create and configure Spark session for streaming"""
    spark = SparkSession.builder \
        .appName("RealTimeWordCountWebUI") \
        .config("spark.sql.adaptive.enabled", "true") \
        .config("spark.sql.adaptive.coalescePartitions.enabled", "true") \
        .getOrCreate()
    
    # Set log level to reduce verbosity
    spark.sparkContext.setLogLevel("ERROR")
    return spark

def create_socket_stream(spark, host="localhost", port=9999):
    """Create a streaming DataFrame from socket source"""
    lines = spark \
        .readStream \
        .format("socket") \
        .option("host", host) \
        .option("port", port) \
        .load()
    
    return lines

def process_word_count(lines):
    """Process the stream to count words"""
    # Split the lines into words
    words = lines.select(
        explode(
            split(col("value"), " ")
        ).alias("word")
    )
    
    # Convert to lowercase for case-insensitive counting
    words = words.select(lower(col("word")).alias("word"))
    
    # Filter out empty strings
    words = words.filter(col("word") != "")
    
    # Generate running word counts
    wordCounts = words.groupBy("word").count().orderBy(desc("count"))
    
    return wordCounts

def update_word_counts(batch_df, batch_id):
    """Update global word counts data for web UI"""
    global word_counts_data, last_update_time
    # Collect data as a list of rows
    rows = batch_df.collect()
    # Convert to list of dictionaries
    word_counts_data = [{"word": row['word'], "count": row['count']} for row in rows]
    last_update_time = time.time()
    print(f"Updated word counts at {last_update_time}")

def start_streaming_query(wordCounts):
    """Start the streaming query with foreachBatch to update web UI data"""
    query = wordCounts.writeStream \
        .outputMode("complete") \
        .format("console") \
        .foreachBatch(update_word_counts) \
        .trigger(processingTime='5 seconds') \
        .option("truncate", False) \
        .start()
    
    return query

class WordCountHandler(BaseHTTPRequestHandler):
    """HTTP handler for serving word count data"""
    
    def do_GET(self):
        global word_counts_data, last_update_time
        
        parsed_path = urlparse(self.path)
        
        if parsed_path.path == '/':
            # Serve the main HTML page
            self.serve_html()
        elif parsed_path.path == '/api/wordcounts':
            # Serve word count data as JSON
            self.serve_json()
        elif parsed_path.path == '/api/status':
            # Serve application status
            self.serve_status()
        else:
            # Serve 404 for other paths
            self.send_error(404)
    
    def serve_html(self):
        """Serve the main HTML page"""
        html_content = """
<!DOCTYPE html>
<html>
<head>
    <title>Real-Time Word Count</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }
        h1 {
            color: #333;
            text-align: center;
        }
        #word-count-container {
            display: flex;
            justify-content: center;
        }
        table {
            border-collapse: collapse;
            width: 80%;
            background-color: white;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        th {
            background-color: #4CAF50;
            color: white;
        }
        tr:hover {
            background-color: #f5f5f5;
        }
        #status {
            text-align: center;
            margin-top: 20px;
            color: #666;
        }
        #refresh-info {
            text-align: center;
            margin-top: 10px;
            color: #888;
            font-size: 0.9em;
        }
    </style>
</head>
<body>
    <h1>Real-Time Word Count</h1>
    <div id="word-count-container">
        <table id="word-count-table">
            <thead>
                <tr>
                    <th>Word</th>
                    <th>Count</th>
                </tr>
            </thead>
            <tbody id="word-count-body">
                <!-- Data will be populated by JavaScript -->
            </tbody>
        </table>
    </div>
    <div id="status">Loading...</div>
    <div id="refresh-info">Data updates every 5 seconds</div>

    <script>
        function updateWordCounts() {
            fetch('/api/wordcounts')
                .then(response => response.json())
                .then(data => {
                    const tbody = document.getElementById('word-count-body');
                    tbody.innerHTML = '';
                    
                    data.forEach(item => {
                        const row = tbody.insertRow();
                        const wordCell = row.insertCell(0);
                        const countCell = row.insertCell(1);
                        
                        wordCell.textContent = item.word;
                        countCell.textContent = item.count;
                    });
                    
                    document.getElementById('status').textContent = 'Last updated: ' + new Date().toLocaleTimeString();
                })
                .catch(error => {
                    console.error('Error fetching word counts:', error);
                    document.getElementById('status').textContent = 'Error loading data';
                });
        }
        
        // Initial load
        updateWordCounts();
        
        // Update every 5 seconds
        setInterval(updateWordCounts, 5000);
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
        global word_counts_data
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        
        # Convert to JSON and send
        json_data = json.dumps(word_counts_data)
        self.wfile.write(json_data.encode('utf-8'))
    
    def serve_status(self):
        """Serve application status"""
        global last_update_time
        
        status_data = {
            "status": "running",
            "last_update": last_update_time,
            "formatted_time": time.ctime(last_update_time)
        }
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        
        json_data = json.dumps(status_data)
        self.wfile.write(json_data.encode('utf-8'))

def start_web_server(port=8080):
    """Start the web server in a separate thread"""
    server = HTTPServer(('localhost', port), WordCountHandler)
    print(f"Web UI server started at http://localhost:{port}")
    
    # Start server in a separate thread
    server_thread = threading.Thread(target=server.serve_forever)
    server_thread.daemon = True
    server_thread.start()
    return server, server_thread

def main():
    """Main function to orchestrate the real-time word count with web UI"""
    print("Starting Real-Time Word Count Application with Web UI...")
    print("Make sure to start your socket server on localhost:9999")
    
    # Create Spark session
    spark = create_spark_session()
    
    # Create stream from socket
    lines = create_socket_stream(spark)
    
    # Process word count
    wordCounts = process_word_count(lines)
    
    # Start web server
    web_server, web_thread = start_web_server(8080)
    
    # Start streaming query
    query = start_streaming_query(wordCounts)
    
    print("Application started successfully!")
    print("Web UI available at: http://localhost:8080")
    
    try:
        # Wait for the stream to finish
        query.awaitTermination()
    except KeyboardInterrupt:
        print("\nShutting down...")
        web_server.shutdown()
        spark.stop()

if __name__ == "__main__":
    main()