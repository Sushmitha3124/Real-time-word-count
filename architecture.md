# Real-Time Word Count Application Architecture

## System Components

```mermaid
graph TD
    A[Text Source] --> B(Socket Server)
    B --> C[Apache Spark Streaming]
    C --> D{Output Method}
    D --> E[Console Output]
    D --> F[Web UI]
    
    style A fill:#FFE4B5,stroke:#333
    style B fill:#87CEEB,stroke:#333
    style C fill:#98FB98,stroke:#333
    style E fill:#FFB6C1,stroke:#333
    style F fill:#DDA0DD,stroke:#333
```

## Data Flow

1. **Text Source**: Provides streaming text data (simulated with sample texts)
2. **Socket Server**: Listens on a port and streams text data to clients
3. **Apache Spark Streaming**: 
   - Connects to the socket server
   - Processes incoming text data in real-time
   - Splits text into words
   - Counts word occurrences
   - Updates results periodically
4. **Output Methods**:
   - Console: Displays results in terminal
   - Web UI: Serves results via HTTP for browser visualization

## Processing Steps

```mermaid
graph LR
    A[Receive Text Line] --> B[Split into Words]
    B --> C[Convert to Lowercase]
    C --> D[Filter Empty Strings]
    D --> E[Group by Word]
    E --> F[Count Occurrences]
    F --> G[Sort Results]
    G --> H[Display Results]
```

## Technologies Used

- **Apache Spark Structured Streaming**: Real-time data processing engine
- **PySpark**: Python API for Spark
- **Socket Programming**: For data streaming simulation
- **HTML/CSS/JavaScript**: For web interface
- **Python Standard Library**: Threading, HTTP server