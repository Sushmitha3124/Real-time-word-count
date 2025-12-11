from pyspark.sql import SparkSession
from pyspark.sql.functions import explode, split, lower, col
from pyspark.sql.types import StructType, StructField, StringType

def create_spark_session():
    """Create and configure Spark session for streaming"""
    spark = SparkSession.builder \
        .appName("RealTimeWordCount") \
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
    wordCounts = words.groupBy("word").count().orderBy("word")
    
    return wordCounts

def start_streaming_query(wordCounts, output_mode="complete"):
    """Start the streaming query to console"""
    query = wordCounts.writeStream \
        .outputMode(output_mode) \
        .format("console") \
        .trigger(processingTime='2 seconds') \
        .option("truncate", False) \
        .start()
    
    return query

def main():
    """Main function to orchestrate the real-time word count"""
    print("Starting Real-Time Word Count Application...")
    print("Make sure to start your socket server on localhost:9999")
    
    # Create Spark session
    spark = create_spark_session()
    
    # Create stream from socket
    lines = create_socket_stream(spark)
    
    # Process word count
    wordCounts = process_word_count(lines)
    
    # Start streaming query
    query = start_streaming_query(wordCounts)
    
    # Wait for the stream to finish
    query.awaitTermination()

if __name__ == "__main__":
    main()