"""
Test PostgreSQL Database Connection
Run this script to verify your database connection is working.

Usage: python test_db_connection.py
"""

import os
import sys
from decouple import config

# Add the project to the path
sys.path.insert(0, os.path.dirname(__file__))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'document_tracking.settings')

import django
django.setup()

from django.db import connection
from django.core.exceptions import ImproperlyConfigured

def test_connection():
    """Test database connection"""
    print("=" * 60)
    print("Testing Database Connection")
    print("=" * 60)
    
    try:
        # Get database settings
        db_settings = connection.settings_dict
        
        print(f"\n📊 Database Configuration:")
        print(f"   Engine: {db_settings['ENGINE']}")
        print(f"   Name: {db_settings['NAME']}")
        print(f"   User: {db_settings['USER']}")
        print(f"   Host: {db_settings['HOST']}")
        print(f"   Port: {db_settings['PORT']}")
        
        # Test connection
        print(f"\n🔌 Testing connection...")
        with connection.cursor() as cursor:
            cursor.execute("SELECT version();")
            version = cursor.fetchone()[0]
            print(f"✅ Connection successful!")
            print(f"   PostgreSQL version: {version}")
        
        # Check if tables exist
        print(f"\n📋 Checking tables...")
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public'
                ORDER BY table_name;
            """)
            tables = cursor.fetchall()
            
            if tables:
                print(f"   Found {len(tables)} tables:")
                for table in tables:
                    print(f"   - {table[0]}")
            else:
                print(f"   ⚠️  No tables found. Run migrations:")
                print(f"      python manage.py migrate")
        
        print(f"\n" + "=" * 60)
        print("✅ Database connection test completed successfully!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Connection failed!")
        print(f"   Error: {str(e)}")
        print(f"\n💡 Troubleshooting tips:")
        print(f"   1. Check your .env file has correct database credentials")
        print(f"   2. Verify PostgreSQL service is running")
        print(f"   3. Ensure database 'document_tracking' exists in pgAdmin")
        print(f"   4. Check if password is correct")
        print("=" * 60)
        sys.exit(1)

if __name__ == '__main__':
    test_connection()
