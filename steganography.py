import os
import numpy as np
from PIL import Image
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
import secrets
import json
import base64
import io
from database import SecureDatabase

class SteganographyEngine:
    def __init__(self):
        self.delimiter = b'###END###'
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.upload_dir = os.path.join(self.base_dir, 'uploads')
        self.db = SecureDatabase()
        
    def _derive_key(self, password, salt):
        """Derive AES key from password using PBKDF2"""
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        return kdf.derive(password.encode())
    
    def _encrypt_data(self, data, password):
        """Encrypt data using AES-256-CBC"""
        salt = secrets.token_bytes(16)
        key = self._derive_key(password, salt)
        iv = secrets.token_bytes(16)
        
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
        encryptor = cipher.encryptor()
        
        # Pad data to 16-byte boundary
        padding_length = 16 - (len(data) % 16)
        padded_data = data + bytes([padding_length] * padding_length)
        
        encrypted_data = encryptor.update(padded_data) + encryptor.finalize()
        
        return salt + iv + encrypted_data
    
    def _decrypt_data(self, encrypted_data, password):
        """Decrypt data using AES-256-CBC"""
        salt = encrypted_data[:16]
        iv = encrypted_data[16:32]
        ciphertext = encrypted_data[32:]
        
        key = self._derive_key(password, salt)
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
        decryptor = cipher.decryptor()
        
        padded_data = decryptor.update(ciphertext) + decryptor.finalize()
        
        # Remove padding
        padding_length = padded_data[-1]
        return padded_data[:-padding_length]
    
    def _text_to_binary(self, text):
        """Convert text to binary string"""
        return ''.join(format(ord(char), '08b') for char in text)
    
    def _binary_to_text(self, binary):
        """Convert binary string to text"""
        chars = []
        for i in range(0, len(binary), 8):
            byte = binary[i:i+8]
            if len(byte) == 8:
                chars.append(chr(int(byte, 2)))
        return ''.join(chars)
    
    def _embed_lsb(self, image_array, data_binary):
        """Embed binary data using LSB technique"""
        flat_image = image_array.flatten()
        
        if len(data_binary) > len(flat_image):
            raise ValueError("Image too small to hide this amount of data")
        
        # Embed data
        for i, bit in enumerate(data_binary):
            flat_image[i] = (flat_image[i] & 0xFE) | int(bit)
        
        return flat_image.reshape(image_array.shape)
    
    def _extract_lsb(self, image_array, data_length):
        """Extract binary data using LSB technique"""
        flat_image = image_array.flatten()
        binary_data = ''
        
        for i in range(min(data_length, len(flat_image))):
            binary_data += str(flat_image[i] & 1)
        
        return binary_data
    
    def hide_data(self, carrier_image, secret_data, password, data_type):
        """Hide data in image with encryption"""
        try:
            # Validate inputs
            if not carrier_image or not password:
                raise ValueError("Carrier image and password are required")
                
            # Read image data directly from upload
            carrier_image.seek(0)
            carrier_data = carrier_image.read()
            
            if len(carrier_data) == 0:
                raise ValueError("Invalid or empty image file")
            
            # Store original carrier image in database
            carrier_id = self.db.store_image(
                filename=carrier_image.filename,
                image_data=carrier_data,
                image_type='carrier',
                password=None,
                has_hidden_data=False
            )
            
            # Load image for processing
            carrier_image.seek(0)
            try:
                image = Image.open(carrier_image).convert('RGB')
                image_array = np.array(image)
            except Exception as e:
                raise ValueError(f"Invalid image format: {e}")
            
            # Prepare data based on type
            if data_type == 'text':
                data_bytes = secret_data.encode('utf-8')
                metadata = {'type': 'text', 'filename': None}
            else:
                # Handle file upload
                secret_data.seek(0)
                data_bytes = secret_data.read()
                metadata = {'type': 'file', 'filename': secret_data.filename}
            
            # Create payload with metadata
            payload = json.dumps(metadata).encode('utf-8') + b'|||' + data_bytes
            
            # Encrypt payload
            encrypted_payload = self._encrypt_data(payload, password)
            
            # Add delimiter
            final_data = encrypted_payload + self.delimiter
            
            # Convert to binary
            data_binary = ''.join(format(byte, '08b') for byte in final_data)
            
            # Embed in image
            stego_image_array = self._embed_lsb(image_array, data_binary)
            
            # Save result to database
            stego_image = Image.fromarray(stego_image_array.astype(np.uint8))
            # Sanitize filename to prevent path traversal
            safe_filename = os.path.basename(carrier_image.filename).replace('..', '')
            output_filename = f"hidden_{safe_filename}"
            
            # Convert image to bytes
            img_buffer = io.BytesIO()
            stego_image.save(img_buffer, format='PNG')
            stego_data = img_buffer.getvalue()
            
            # Store steganographic image in database
            stego_id = self.db.store_image(
                filename=output_filename,
                image_data=stego_data,
                image_type='steganographic',
                password=password,
                has_hidden_data=True
            )
            
            # Log operation
            self.db.log_operation('hide', carrier_id, stego_id, True, f'Hidden {data_type} data')
            
            return {'output_file': output_filename, 'image_id': stego_id}
        except Exception as e:
            raise RuntimeError(f"Steganography operation failed: {e}")
    
    def extract_data(self, stego_image, password):
        """Extract and decrypt data from image"""
        # Read image data directly
        stego_image.seek(0)
        stego_data = stego_image.read()
        
        # Store uploaded steganographic image in database
        stego_id = self.db.store_image(
            filename=stego_image.filename,
            image_data=stego_data,
            image_type='uploaded_stego',
            password=password,
            has_hidden_data=True
        )
        
        # Load image for processing
        stego_image.seek(0)
        image = Image.open(stego_image).convert('RGB')
        image_array = np.array(image)
        
        # Extract binary data (use actual image size)
        max_bits = image_array.size
        binary_data = self._extract_lsb(image_array, max_bits)
        
        # Convert to bytes and find delimiter
        extracted_bytes = bytearray()
        for i in range(0, len(binary_data), 8):
            byte_str = binary_data[i:i+8]
            if len(byte_str) == 8:
                extracted_bytes.append(int(byte_str, 2))
        
        # Find delimiter
        delimiter_pos = extracted_bytes.find(self.delimiter)
        if delimiter_pos == -1:
            raise ValueError("No hidden data found or wrong password")
        
        encrypted_data = bytes(extracted_bytes[:delimiter_pos])
        
        # Decrypt data
        decrypted_payload = self._decrypt_data(encrypted_data, password)
        
        # Parse metadata and data
        separator_pos = decrypted_payload.find(b'|||')
        metadata_bytes = decrypted_payload[:separator_pos]
        data_bytes = decrypted_payload[separator_pos + 3:]
        
        metadata = json.loads(metadata_bytes.decode('utf-8'))
        
        if metadata['type'] == 'text':
            # Log successful extraction
            self.db.log_operation('extract', stego_id, None, True, 'Extracted text data')
            
            return {
                'data_type': 'text',
                'data': data_bytes.decode('utf-8')
            }
        else:
            # Store extracted file in database
            output_filename = f"extracted_{metadata['filename']}"
            extracted_id = self.db.store_image(
                filename=output_filename,
                image_data=data_bytes,
                image_type='extracted_file',
                password=None,
                has_hidden_data=False
            )
            
            # Log successful extraction
            self.db.log_operation('extract', stego_id, extracted_id, True, f'Extracted file: {metadata["filename"]}')
            
            return {
                'data_type': 'file',
                'data': f"File extracted: {metadata['filename']}",
                'output_file': output_filename,
                'image_id': extracted_id
            }