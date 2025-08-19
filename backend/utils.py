# backend\utils.py

import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()  

# Database configuration using environment variables with defaults
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "urldb")
}

# -------------------------------
# Database connection utilities
# -------------------------------
def create_connection():
    """
    Create and return a MySQL database connection.
    
    Returns:
        mysql.connector.connection.MySQLConnection or None
    """
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print("DB connection error:", e)
        return None

def close_connection(conn):
    """
    Close the given MySQL connection.
    
    Args:
        conn: The connection object to close.
    """
    if conn:
        conn.close()

# -------------------------------
# Database initialization
# -------------------------------
def initialize_db():
    """
    Create the 'urls' table if it does not exist.
    Table columns:
        - id: auto-incremented primary key
        - original_url: original URL to shorten (unique)
        - short_code: encoded short code (unique)
        - click_count: number of times the short URL has been accessed
    """
    conn = create_connection()
    if not conn:
        return
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS urls (
            id INT AUTO_INCREMENT PRIMARY KEY,
            original_url VARCHAR(2083) UNIQUE,
            short_code VARCHAR(10) UNIQUE,
            click_count INT DEFAULT 0
        )
    """)
    conn.commit()
    close_connection(conn)

# -------------------------------
# General query utilities
# -------------------------------
def fetch_all(conn, query, params=None):
    """
    Execute a SELECT query and return all results.
    
    Args:
        conn: Database connection
        query: SQL query string
        params: Optional tuple of parameters
    
    Returns:
        list of tuples with query results
    """
    cursor = conn.cursor()
    cursor.execute(query, params or ())
    return cursor.fetchall()

def execute_query(conn, query, params=None):
    """
    Execute a non-SELECT query (INSERT, UPDATE, DELETE).
    
    Args:
        conn: Database connection
        query: SQL query string
        params: Optional tuple of parameters
    """
    cursor = conn.cursor()
    cursor.execute(query, params or ())
    conn.commit()

# -------------------------------
# URL-specific utilities
# -------------------------------
# Custom Base62 character set for encoding
BASE62 = "wYONLtUQ7me3xnMA5Wk8urT2G0lCDXhpRj6dioFvbzcaS4PZK9gE1HfIyVqsJB"

def encode_base62(num: int) -> str:
    """
    Convert an integer ID into a Base62-encoded string.
    
    Args:
        num (int): The numeric ID to encode. Typically the auto-incremented
                   primary key from the database.
    
    Returns:
        str: Base62-encoded string representing the ID.
    
    Example:
        >>> encode_base62(12345)
        'dnh'
    """
    if num == 0:
        # If ID is zero, return the first character in BASE62
        return BASE62[0]
    
    arr = []  # List to store the encoded characters
    while num:
        num, rem = divmod(num, 62)  # Divide by 62, get remainder
        arr.append(BASE62[rem])     # Map remainder to Base62 character
    
    arr.reverse()  # Reverse because encoding produces characters in reverse order
    return ''.join(arr)  # Return as single string

def check_url_exists(conn, original_url: str):
    """
    Check if a URL already exists in the database.
    
    Args:
        conn: Database connection
        original_url: The URL to check
    
    Returns:
        short_code if exists, else None
    """
    query = "SELECT short_code FROM urls WHERE original_url=%s"
    rows = fetch_all(conn, query, (str(original_url),))
    return rows[0][0] if rows else None

def create_short_url(conn, original_url: str):
    """
    Create a new short URL for a given original URL.
    
    Steps:
        1. Check if URL already exists → return existing short_code.
        2. Insert original URL into DB.
        3. Encode the auto-generated ID to base62 → short_code.
        4. Update the row with the generated short_code.
    
    Args:
        conn: Database connection
        original_url: The URL to shorten
    
    Returns:
        short_code (str)
    """
    original_url = str(original_url)
    
    # Check for existing short code
    existing = check_url_exists(conn, original_url)
    if existing:
        return existing

    # Get next auto-increment ID (or use a sequence if available)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT AUTO_INCREMENT FROM information_schema.TABLES "
        "WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'urls'",
        (DB_CONFIG["database"],),
    )
    url_id = cursor.fetchone()[0]
    cursor.close()

    if not url_id:
        raise ValueError("Failed to retrieve next ID for URL shortening")
    
    # Encode the ID to Base62 to create the short code
    short_code = encode_base62(url_id)

    # Insert the original URL and short code into the database
    insert_query = "INSERT INTO urls (short_code, original_url) VALUES (%s, %s)"
    execute_query(conn, insert_query, (short_code, original_url))

    return short_code