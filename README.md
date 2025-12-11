# Real-Time Word Count Application

An interactive web-based application that performs real-time word counting on text input. Users can type or paste text directly into the browser and see instant word frequency analysis with a beautiful, interactive interface.

## Features

- Real-time word counting and frequency analysis
- Interactive web UI with live updates
- Submission history tracking (last 10 entries)
- Clean, responsive design with gradient background
- Built with Python and Flask for reliability
- Clear functionality to reset counts
- Keyboard shortcut support (Ctrl+Enter to submit)

## Screenshots

The application features:
- Input text area for entering text
- Real-time statistics (Unique Words, Total Count, Entries Submitted)
- Sortable word count table
- Recent submissions history

## Technologies Used

- **Python 3.x** - Core programming language
- **Flask** - Web framework for serving the application
- **HTML/CSS/JavaScript** - Frontend interface
- **Collections (defaultdict)** - Efficient word counting

## Components

1. **real_time_word_count.py** - Main Spark application that performs real-time word counting
2. **web_ui_word_count.py** - Enhanced version with web-based UI for visualization
3. **socket_server.py** - Socket server that feeds sample text data to the Spark application
4. **run_complete_demo.py** - Script that runs the complete demo with all components

## Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Sushmitha3124/Real-time-word-count.git
   cd Real-time-word-count
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Start the application:**
   ```bash
   python simple_interactive_word_count.py
   ```

2. **Open your browser:**
   - The application will automatically open at `http://localhost:5000`
   - Or manually navigate to `http://localhost:5000`

3. **Use the application:**
   - Type or paste text in the input area
   - Click "Submit Text" or press Ctrl+Enter
   - View real-time word counts in the results table
   - See your recent submissions in the history section
   - Click "Clear All Counts" to reset everything

## How It Works

1. User enters text in the web interface
2. JavaScript sends the text to the Flask backend via POST request
3. Backend processes the text and updates word counts using Python's defaultdict
4. Word counts are stored in memory and returned as JSON
5. Frontend updates the display with sorted word counts
6. History of recent submissions is maintained for reference

## Project Structure

```
Real-time-word-count/
├── simple_interactive_word_count.py   # Main Flask application
├── requirements.txt                    # Python dependencies
├── README.md                          # Project documentation
├── .gitignore                         # Git ignore rules
└── socket_server.py                   # Optional: Socket data source
```

## API Endpoints

- `GET /` - Main web interface
- `POST /api/submit` - Submit text for word counting
- `POST /api/clear` - Clear all word counts
- `GET /api/wordcounts` - Get current word counts as JSON
- `GET /api/history` - Get submission history as JSON

## Example Usage

Try entering this text:
```
Hello world hello everyone
Apache Spark is great for big data
Real time processing with streaming data
```

Results will show:
- "hello" appears 2 times
- "world", "everyone", "apache", etc. appear 1 time each

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is open source and available under the MIT License.

## Author

Sushmitha

## Acknowledgments

- Built with Flask web framework
- Inspired by Apache Spark word count examples