# WSGI file for PythonAnywhere deployment
import sys
import os

# Add your project directory to Python path
project_home = '/home/yourusername/mysite'  # Change this to your actual path
if project_home not in sys.path:
    sys.path = [project_home] + sys.path

# Import Flask app
from app import app as application

if __name__ == "__main__":
    application.run()