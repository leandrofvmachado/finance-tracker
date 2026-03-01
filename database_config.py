"""Database configuration and connection management."""
import os
import sqlite3
from typing import Optional
import streamlit as st

# Try to import PostgreSQL support (optional)
try:
    import psycopg2
    from psycopg2 import pool
    PSYCOPG2_AVAILABLE = True
except ImportError:
    PSYCOPG2_AVAILABLE = False

# Database type: 'sqlite' or 'postgresql'
DB_TYPE = os.getenv('DB_TYPE', 'sqlite').lower()

# SQLite configuration
SQLITE_DB_PATH = os.getenv('SQLITE_DB_PATH', 'finance.db')

# PostgreSQL/Supabase configuration (from Streamlit secrets)
def get_postgres_config():
    """Get PostgreSQL configuration from Streamlit secrets or environment variables."""
    try:
        # Try Streamlit secrets first
        if hasattr(st, 'secrets') and 'postgres' in st.secrets:
            return {
                'host': st.secrets['postgres']['host'],
                'port': st.secrets['postgres'].get('port', 5432),
                'database': st.secrets['postgres']['database'],
                'user': st.secrets['postgres']['user'],
                'password': st.secrets['postgres']['password'],
            }
    except Exception:
        pass
    
    # Fallback to environment variables
    return {
        'host': os.getenv('POSTGRES_HOST'),
        'port': int(os.getenv('POSTGRES_PORT', 5432)),
        'database': os.getenv('POSTGRES_DATABASE'),
        'user': os.getenv('POSTGRES_USER'),
        'password': os.getenv('POSTGRES_PASSWORD'),
    }

def get_connection():
    """
    Get a database connection based on DB_TYPE.
    Returns SQLite connection or PostgreSQL connection pool.
    """
    if DB_TYPE == 'postgresql' and PSYCOPG2_AVAILABLE:
        config = get_postgres_config()
        if all(config.values()):
            # Create connection pool (reuse connections)
            if not hasattr(get_connection, 'pool'):
                get_connection.pool = psycopg2.pool.SimpleConnectionPool(
                    1, 10,
                    host=config['host'],
                    port=config['port'],
                    database=config['database'],
                    user=config['user'],
                    password=config['password']
                )
            return get_connection.pool.getconn()
        else:
            # Fallback to SQLite if PostgreSQL config is incomplete
            return sqlite3.connect(SQLITE_DB_PATH)
    else:
        # Default to SQLite
        return sqlite3.connect(SQLITE_DB_PATH)

def close_connection(conn):
    """Close database connection properly."""
    if DB_TYPE == 'postgresql' and PSYCOPG2_AVAILABLE and hasattr(get_connection, 'pool'):
        get_connection.pool.putconn(conn)
    else:
        conn.close()

def get_db_type():
    """Get current database type."""
    return DB_TYPE
