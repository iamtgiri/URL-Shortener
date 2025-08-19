# backend\main.py

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.responses import RedirectResponse
from backend.utils import (
    create_connection,
    close_connection,
    create_short_url,
    fetch_all,
    execute_query,
    initialize_db
)
from contextlib import asynccontextmanager
import os

# -------------------------------
# Lifespan context manager
# -------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for FastAPI app.
    This runs once at startup and ensures database initialization.
    """
    # Initialize the database when the app starts
    initialize_db()
    # Yield control to the app while it's running
    yield
    # Any teardown code can be added here (runs on shutdown)

# -------------------------------
# FastAPI app instance
# -------------------------------
app = FastAPI(title="URL Shortener", lifespan=lifespan)

# -------------------------------
# Pydantic model for request validation
# -------------------------------
class URLItem(BaseModel):
    """
    Pydantic model to validate incoming POST requests
    containing the original URL to shorten.
    """
    original_url: str

# -------------------------------
# Root endpoint
# -------------------------------
@app.get("/")
def read_root():
    """
    Health check endpoint.
    Returns a message indicating that the API is running.
    """
    return {"message": "URL Shortener API is running!"}

# -------------------------------
# Shorten URL endpoint
# -------------------------------
@app.post("/shorten")
def shorten_url(url_item: URLItem):
    """
    Endpoint to create a shortened URL.
    
    Args:
        url_item (URLItem): JSON body containing the original URL.
    
    Returns:
        dict: A dictionary with the short code and full short URL.
    
    Raises:
        HTTPException: If database connection fails or short URL creation fails.
    """
    # Create a database connection
    conn = create_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database connection failed")
    
    try:
        # Clean up the original URL
        original_url = str(url_item.original_url).strip()
        # Generate a short code and save to database
        short_code = create_short_url(conn, original_url)
        if not short_code:
            raise HTTPException(status_code=400, detail="Failed to create short URL")
        
        # Get host from environment variables or use default
        host = os.getenv("HOST", "http://127.0.0.1:8000")
        
        # Return the short code and full short URL
        return {
            "short_code": short_code, 
            "short_url": f"{host}/{short_code}"
        }
    finally:
        # Close the database connection
        close_connection(conn)

# -------------------------------
# Redirect endpoint
# -------------------------------
@app.get("/{short_code}")
def redirect_url(short_code: str):
    """
    Endpoint to redirect a short URL to its original URL.
    
    Args:
        short_code (str): The short code corresponding to the original URL.
    
    Returns:
        RedirectResponse: Redirects to the original URL.
    
    Raises:
        HTTPException: If database connection fails or short code is not found.
    """
    # Create a database connection
    conn = create_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database connection failed")
    
    try:
        # Fetch original URL and click count from the database
        query = "SELECT original_url, click_count FROM urls WHERE short_code=%s"
        rows = fetch_all(conn, query, (short_code,))
        if not rows:
            raise HTTPException(status_code=404, detail="Short URL not found")
        
        original_url, click_count = rows[0]
        
        # Increment the click count
        execute_query(conn, "UPDATE urls SET click_count = click_count + 1 WHERE short_code=%s", (short_code,))
        
        # Redirect the user to the original URL
        return RedirectResponse(original_url)
    finally:
        # Close the database connection
        close_connection(conn)
