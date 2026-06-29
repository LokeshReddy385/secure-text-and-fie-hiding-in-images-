import sqlite3
import os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
import secrets
import hashlib
from datetime import datetime

class SecureDatabase:
    def __init__(self):
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.db_path = os.path.join(self.base_dir, 'secure_images.db')
        self.master_key = self._get_master_key()
        self.init_database()
    
    def _get_master_key(self):
        """Generate or load master encryption key"""
        key_file = os.path.join(self.base_dir, '.master_key')
        if os.path.exists(key_file):
            with open(key_file, 'rb') as f:
                return f.read()
        else:
            key = secrets.token_bytes(32)
            with open(key_file, 'wb') as f:
                f.write(key)
            return key
    
    def _encrypt_data(self, data):
        """Encrypt data using master key"""
        iv = secrets.token_bytes(16)
        cipher = Cipher(algorithms.AES(self.master_key), modes.CBC(iv))
        encryptor = cipher.encryptor()
        
        # Pad data
        padding_length = 16 - (len(data) % 16)
        padded_data = data + bytes([padding_length] * padding_length)
        
        encrypted_data = encryptor.update(padded_data) + encryptor.finalize()
        return iv + encrypted_data
    
    def _decrypt_data(self, encrypted_data):
        """Decrypt data using master key"""
        iv = encrypted_data[:16]
        ciphertext = encrypted_data[16:]
        
        cipher = Cipher(algorithms.AES(self.master_key), modes.CBC(iv))
        decryptor = cipher.decryptor()
        
        padded_data = decryptor.update(ciphertext) + decryptor.finalize()
        padding_length = padded_data[-1]
        return padded_data[:-padding_length]
    
    def init_database(self):
        """Initialize database tables with migration"""
        conn = None
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create new table with correct schema
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS images (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    filename TEXT NOT NULL,
                    image_data BLOB NOT NULL,
                    image_type TEXT NOT NULL DEFAULT 'steganographic',
                    encrypted_password BLOB NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    has_hidden_data BOOLEAN DEFAULT 1
                )
            ''')
            
            # Check if image_type column exists, if not add it
            cursor.execute("PRAGMA table_info(images)")
            columns = [column[1] for column in cursor.fetchall()]
            
            if 'image_type' not in columns:
                cursor.execute('ALTER TABLE images ADD COLUMN image_type TEXT DEFAULT "steganographic"')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS operations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    operation_type TEXT NOT NULL,
                    input_image_id INTEGER,
                    output_image_id INTEGER,
                    success BOOLEAN,
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.commit()
        except sqlite3.Error as e:
            if conn:
                conn.rollback()
            raise RuntimeError(f"Database initialization failed: {e}")
        finally:
            if conn:
                conn.close()
    
    def store_image(self, filename, image_data, image_type, password=None, has_hidden_data=False):
        """Store image with optional encrypted password"""
        conn = None
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Encrypt password if provided
            encrypted_password = None
            if password:
                encrypted_password = self._encrypt_data(password.encode())
            
            cursor.execute('''
                INSERT INTO images (filename, image_data, image_type, encrypted_password, has_hidden_data)
                VALUES (?, ?, ?, ?, ?)
            ''', (filename, image_data, image_type, encrypted_password, has_hidden_data))
            
            image_id = cursor.lastrowid
            conn.commit()
            return image_id
        except sqlite3.Error as e:
            if conn:
                conn.rollback()
            raise RuntimeError(f"Failed to store image: {e}")
        finally:
            if conn:
                conn.close()
    
    def get_image(self, image_id):
        """Retrieve image from database"""
        conn = None
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM images WHERE id = ?', (image_id,))
            row = cursor.fetchone()
            
            if row:
                return {
                    'id': row[0],
                    'filename': row[1],
                    'image_data': row[2],
                    'image_type': row[3],
                    'encrypted_password': row[4],
                    'created_at': row[5],
                    'has_hidden_data': row[6]
                }
            return None
        except sqlite3.Error as e:
            raise RuntimeError(f"Failed to retrieve image: {e}")
        finally:
            if conn:
                conn.close()
    
    def get_all_images(self):
        """Get all images metadata"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, filename, image_type, created_at, has_hidden_data 
            FROM images ORDER BY created_at DESC
        ''')
        
        images = []
        for row in cursor.fetchall():
            images.append({
                'id': row[0],
                'filename': row[1],
                'image_type': row[2],
                'created_at': row[3],
                'has_hidden_data': row[4]
            })
        
        conn.close()
        return images
    
    def log_operation(self, operation_type, input_image_id=None, output_image_id=None, success=True, notes=None):
        """Log operation in database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO operations (operation_type, input_image_id, output_image_id, success, notes)
            VALUES (?, ?, ?, ?, ?)
        ''', (operation_type, input_image_id, output_image_id, success, notes))
        
        conn.commit()
        conn.close()
    
    def verify_password(self, image_id, password):
        """Verify password for extraction"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT encrypted_password FROM images WHERE id = ?', (image_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            try:
                decrypted_password = self._decrypt_data(row[0]).decode()
                return decrypted_password == password
            except:
                return False
        return False