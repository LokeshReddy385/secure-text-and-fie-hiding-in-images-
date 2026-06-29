#!/usr/bin/env python3
"""
Secure Steganography Tool
Run this script to start the application
"""

import os
import sys

def main():
    print("Secure Steganography Tool")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not os.path.exists('backend/app.py'):
        print("Error: Please run this script from the project root directory")
        sys.exit(1)
    
    # Check Python version
    if sys.version_info < (3, 7):
        print("Error: Python 3.7 or higher is required")
        sys.exit(1)
    
    print("Starting application...")
    print("Project directory:", os.getcwd())
    
    # Add backend directory to Python path
    sys.path.insert(0, os.path.join(os.getcwd(), 'backend'))
    
    try:
        from app import app
        print("Server starting at: http://localhost:5000")
        print("Debug mode: ON")
        print("Press Ctrl+C to stop the server")
        print("-" * 50)
        
        app.run(debug=True, host='0.0.0.0', port=5000)
        
    except ImportError as e:
        print(f"Import Error: {e}")
        print("Please install required packages:")
        print("   pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"Error starting server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()