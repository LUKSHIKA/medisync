#!/usr/bin/env python
"""
MediSync - Smart Healthcare Appointment System
Convenient local application runner script.
"""

import os
import sys
from app import app
import database

def main():
    print("=" * 70)
    print("  🏥 MediSync – Smart Healthcare Appointment System")
    print("  🎓 B.Tech Data Science Capstone Project")
    print("=" * 70)
    
    # Initialize / verify database
    database.init_db()
    backend = database.get_active_backend()
    
    print(f"\n  [Database Status]: Active Storage -> {backend.upper()}")
    if backend == 'mysql':
        print(f"  [MySQL Info]: Connected to database '{database.Config.MYSQL_DB}' at {database.Config.MYSQL_HOST}:{database.Config.MYSQL_PORT}")
    else:
        print(f"  [Zero-Config Info]: Running on SQLite database at: {database.Config.SQLITE_PATH}")
        print("  💡 (To switch to MySQL, import schema_mysql.sql into phpMyAdmin and start XAMPP MySQL)")
        
    print("\n  🔑 Default Demo Login Credentials:")
    print("  -------------------------------------------------------------")
    print("  • System Admin:  Username: admin                   | Pass: admin123")
    print("  • Doctor Portal: Email:    sarah.jenkins@medisync.com | Pass: doctor123")
    print("  • Patient Portal: Email:    aarav.sharma@example.com   | Pass: patient123")
    print("  -------------------------------------------------------------")
    print("\n  🚀 Starting MediSync Web Application on http://127.0.0.1:5000 ...")
    print("  Press Ctrl+C to stop the local server.\n" + "=" * 70)
    
    app.run(host='127.0.0.1', port=5000, debug=True)

if __name__ == '__main__':
    main()
