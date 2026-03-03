import mysql.connector
from mysql.connector import Error
from utils.config import settings
import logging

logger = logging.getLogger(__name__)

class DatabaseConnector:
    def __init__(self):
        self.conn = None
        
    def connect(self):
        """Establish database connection with SSL disabled for localhost"""
        try:
            # Close existing connection if any
            if self.conn and self.conn.is_connected():
                self.conn.close()
            
            self.conn = mysql.connector.connect(
                host=settings.DATABASE_HOST,
                port=settings.DATABASE_PORT,
                database=settings.DATABASE_NAME,
                user=settings.DATABASE_USER,
                password=settings.DATABASE_PASSWORD,
                ssl_disabled=True,  # Disable SSL for localhost to prevent protocol errors
                autocommit=False,
                connection_timeout=60,
                use_pure=True,  # Use pure Python implementation (more stable)
                get_warnings=True
            )
            logger.info("Database connection established")
            return self.conn
        except Error as e:
            logger.error(f"Database connection failed: {e}")
            raise
    
    def get_cursor(self):
        """Get database cursor with connection validation"""
        try:
            # Check if connection exists and is alive
            if not self.conn or not self.conn.is_connected():
                logger.warning("Connection lost, reconnecting...")
                self.connect()
            
            # Ping to ensure connection is truly alive
            self.conn.ping(reconnect=True, attempts=3, delay=1)
            return self.conn.cursor(dictionary=True, buffered=True)
        except Error as e:
            logger.error(f"Failed to get cursor: {e}. Attempting reconnect...")
            try:
                self.connect()
                return self.conn.cursor(dictionary=True, buffered=True)
            except:
                logger.error("Reconnection failed")
                raise
    
    def close(self):
        """Close database connection"""
        if self.conn and self.conn.is_connected():
            self.conn.close()

    def _clean_params(self, params):
        """Recursively convert numpy types to Python native types"""
        if params is None:
            return None
        if isinstance(params, (list, tuple)):
            return [self._clean_params(p) for p in params]
        if isinstance(params, dict):
            return {k: self._clean_params(v) for k, v in params.items()}
        
        # Check for numpy types safely
        if hasattr(params, 'item') and callable(params.item): 
            # Most numpy scalars (int64, float64) have .item() which returns python native type
            try:
                return params.item()
            except:
                return params
        return params

    def execute_query(self, query, params=None):
        """Execute a query and return results with retry for table definition changes"""
        cleaned_params = self._clean_params(params)
        retries = 3
        while retries > 0:
            cursor = self.get_cursor()
            try:
                cursor.execute(query, cleaned_params)
                if cursor.with_rows:
                    return cursor.fetchall()
                else:
                    self.conn.commit()
                    return cursor.rowcount
            except Error as e:
                # 1412: Table definition has changed
                if e.errno == 1412 and retries > 1:
                    logger.warning(f"Table definition changed during query. Retrying... ({retries-1} left)")
                    self.conn.rollback()
                    retries -= 1
                    cursor.close()
                    continue
                
                self.conn.rollback()
                logger.error(f"Query execution failed: {e}")
                raise
            finally:
                try:
                    cursor.close()
                except:
                    pass
        return None

    def execute_many(self, query, params_list):
        """Execute many queries and return rowcount with retry"""
        cleaned_params_list = [self._clean_params(p) for p in params_list]
        retries = 3
        while retries > 0:
            cursor = self.get_cursor()
            try:
                cursor.executemany(query, cleaned_params_list)
                self.conn.commit()
                return cursor.rowcount
            except Error as e:
                # 1412: Table definition has changed
                if e.errno == 1412 and retries > 1:
                    logger.warning(f"Table definition changed during batch execution. Retrying... ({retries-1} left)")
                    self.conn.rollback()
                    retries -= 1
                    cursor.close()
                    continue
                    
                self.conn.rollback()
                logger.error(f"Batch execution failed: {e}")
                raise
            finally:
                try:
                    cursor.close()
                except:
                    pass
        return 0

# Singleton instance
db = DatabaseConnector()
