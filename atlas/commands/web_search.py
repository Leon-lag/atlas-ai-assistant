"""
Atlas AI Assistant - Web Search Commands
Handles: web searches, opening URLs, getting quick info from the web.
"""
import webbrowser
import urllib.parse


def search_web(query):
    """Search Google for a query."""
    encoded = urllib.parse.quote_plus(query)
    url = f"https://www.google.com/search?q={encoded}"
    try:
        webbrowser.open(url)
        return f"Searching Google for: {query}"
    except Exception as e:
        return f"Error searching: {e}"


def search_youtube(query):
    """Search YouTube for a query."""
    encoded = urllib.parse.quote_plus(query)
    url = f"https://www.youtube.com/results?search_query={encoded}"
    try:
        webbrowser.open(url)
        return f"Searching YouTube for: {query}"
    except Exception as e:
        return f"Error searching YouTube: {e}"


def search_wikipedia(query):
    """Search Wikipedia for a query."""
    encoded = urllib.parse.quote_plus(query)
    url = f"https://en.wikipedia.org/wiki/Special:Search?search={encoded}"
    try:
        webbrowser.open(url)
        return f"Searching Wikipedia for: {query}"
    except Exception as e:
        return f"Error searching Wikipedia: {e}"


def open_url(url):
    """Open a URL in the default browser."""
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    try:
        webbrowser.open(url)
        return f"Opened: {url}"
    except Exception as e:
        return f"Error opening URL: {e}"


def search_maps(query):
    """Search Google Maps for a location."""
    encoded = urllib.parse.quote_plus(query)
    url = f"https://www.google.com/maps/search/{encoded}"
    try:
        webbrowser.open(url)
        return f"Searching Maps for: {query}"
    except Exception as e:
        return f"Error searching Maps: {e}"


def search_amazon(query):
    """Search Amazon for a product."""
    encoded = urllib.parse.quote_plus(query)
    url = f"https://www.amazon.com/s?k={encoded}"
    try:
        webbrowser.open(url)
        return f"Searching Amazon for: {query}"
    except Exception as e:
        return f"Error searching Amazon: {e}"
