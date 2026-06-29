import numpy as np
import os
from PIL import Image
import scipy.stats as stats

class DetectionEngine:
    def __init__(self):
        self.delimiter = b'###END###'
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.upload_dir = os.path.join(self.base_dir, 'uploads')
    
    def _chi_square_test(self, image_array):
        """Perform chi-square test on LSBs"""
        flat_image = image_array.flatten()
        lsbs = flat_image & 1
        
        # Count 0s and 1s in LSBs
        zeros = np.sum(lsbs == 0)
        ones = np.sum(lsbs == 1)
        
        # Expected frequency (should be roughly equal)
        total = len(lsbs)
        expected = total / 2
        
        # Chi-square statistic
        chi_square = ((zeros - expected) ** 2 / expected) + ((ones - expected) ** 2 / expected)
        
        # Calculate p-value
        p_value = 1 - stats.chi2.cdf(chi_square, df=1)
        
        return chi_square, p_value
    
    def _analyze_lsb_patterns(self, image_array):
        """Analyze LSB patterns for randomness"""
        flat_image = image_array.flatten()
        lsbs = flat_image & 1
        
        # Calculate entropy
        unique, counts = np.unique(lsbs, return_counts=True)
        probabilities = counts / len(lsbs)
        entropy = -np.sum(probabilities * np.log2(probabilities + 1e-10))
        
        # Analyze consecutive bit patterns
        consecutive_changes = 0
        for i in range(1, len(lsbs)):
            if lsbs[i] != lsbs[i-1]:
                consecutive_changes += 1
        
        change_ratio = consecutive_changes / (len(lsbs) - 1)
        
        # Additional pattern analysis
        # Check for runs of same bits (natural images have more runs)
        run_lengths = []
        current_run = 1
        for i in range(1, len(lsbs)):
            if lsbs[i] == lsbs[i-1]:
                current_run += 1
            else:
                run_lengths.append(current_run)
                current_run = 1
        run_lengths.append(current_run)
        
        avg_run_length = np.mean(run_lengths) if run_lengths else 1
        
        # Check bit pair frequencies (00, 01, 10, 11)
        pair_counts = {'00': 0, '01': 0, '10': 0, '11': 0}
        for i in range(len(lsbs) - 1):
            pair = str(lsbs[i]) + str(lsbs[i+1])
            pair_counts[pair] += 1
        
        # Calculate pair distribution uniformity
        total_pairs = sum(pair_counts.values())
        pair_uniformity = 0
        if total_pairs > 0:
            expected_freq = total_pairs / 4
            pair_uniformity = sum(abs(count - expected_freq) for count in pair_counts.values()) / total_pairs
        
        return {
            'entropy': entropy,
            'change_ratio': change_ratio,
            'avg_run_length': avg_run_length,
            'pair_uniformity': pair_uniformity,
            'lsb_distribution': dict(zip(unique, counts))
        }
    
    def _check_delimiter_presence(self, image_array):
        """Check for steganography delimiter"""
        flat_image = image_array.flatten()
        
        # Extract LSBs and convert to bytes
        binary_data = ''
        check_length = min(len(flat_image), 100000)  # Check more pixels
        for i in range(check_length):
            binary_data += str(flat_image[i] & 1)
        
        # Convert to bytes
        extracted_bytes = bytearray()
        for i in range(0, len(binary_data), 8):
            byte_str = binary_data[i:i+8]
            if len(byte_str) == 8:
                extracted_bytes.append(int(byte_str, 2))
        
        # Check for our specific delimiter
        delimiter_found = self.delimiter in bytes(extracted_bytes)
        
        # Also check for common steganography patterns
        common_patterns = [b'STEG', b'HIDE', b'DATA', b'FILE']
        pattern_found = any(pattern in bytes(extracted_bytes) for pattern in common_patterns)
        
        return delimiter_found or pattern_found
    
    def _estimate_hidden_data_size(self, image_array):
        """Estimate size of hidden data"""
        flat_image = image_array.flatten()
        
        # Look for data patterns in LSBs
        binary_data = ''
        for i in range(min(len(flat_image), 100000)):  # Check first 100k pixels
            binary_data += str(flat_image[i] & 1)
        
        # Convert to bytes and look for delimiter
        extracted_bytes = bytearray()
        for i in range(0, len(binary_data), 8):
            byte_str = binary_data[i:i+8]
            if len(byte_str) == 8:
                extracted_bytes.append(int(byte_str, 2))
        
        delimiter_pos = extracted_bytes.find(self.delimiter)
        if delimiter_pos != -1:
            return delimiter_pos  # Size in bytes
        
        return 0
    
    def analyze_image(self, image_file):
        """Comprehensive steganography detection analysis"""
        # Validate file type
        allowed_types = ['image/jpeg', 'image/jpg', 'image/png', 'image/bmp', 'image/tiff']
        if hasattr(image_file, 'content_type') and image_file.content_type not in allowed_types:
            raise ValueError("Invalid file type. Only image files are allowed.")
            
        try:
            # Work directly with uploaded file
            image_file.seek(0)
            image = Image.open(image_file).convert('RGB')
            image_array = np.array(image)
        except Exception as e:
            raise ValueError(f"Invalid image file: {e}")
        
        # Perform various tests
        chi_square, p_value = self._chi_square_test(image_array)
        lsb_analysis = self._analyze_lsb_patterns(image_array)
        has_delimiter = self._check_delimiter_presence(image_array)
        estimated_size = self._estimate_hidden_data_size(image_array)
        
        # Improved detection scoring
        detection_score = 0
        
        # Chi-square test (more refined thresholds)
        if p_value < 0.001:
            detection_score += 35
        elif p_value < 0.01:
            detection_score += 25
        elif p_value < 0.05:
            detection_score += 15
        elif p_value < 0.1:
            detection_score += 5
        
        # Entropy analysis (refined suspicious ranges)
        if lsb_analysis['entropy'] > 0.995:  # Too random
            detection_score += 30
        elif lsb_analysis['entropy'] < 0.7:   # Too ordered
            detection_score += 25
        elif 0.98 <= lsb_analysis['entropy'] <= 0.995:  # Suspicious range
            detection_score += 15
        
        # Run length analysis (steganography creates shorter runs)
        if lsb_analysis['avg_run_length'] < 1.8:  # Too short runs
            detection_score += 20
        elif lsb_analysis['avg_run_length'] > 3.0:  # Natural longer runs
            detection_score = max(0, detection_score - 10)
        
        # Pair uniformity analysis (steganography creates more uniform pairs)
        if lsb_analysis['pair_uniformity'] < 0.1:  # Too uniform
            detection_score += 25
        
        # Change ratio (refined suspicious patterns)
        if 0.48 <= lsb_analysis['change_ratio'] <= 0.52:  # Too perfect
            detection_score += 25
        elif 0.45 <= lsb_analysis['change_ratio'] <= 0.55:  # Suspicious
            detection_score += 15
        
        # Delimiter presence (strongest indicator)
        if has_delimiter:
            detection_score += 50  # Strong evidence
        
        # Size estimation (refined)
        if estimated_size > 1000:  # Significant data
            detection_score += 35
        elif estimated_size > 100:
            detection_score += 20
        elif estimated_size > 0:
            detection_score += 10
        
        # Image format penalty (JPEG is less reliable)
        if hasattr(image_file, 'filename') and image_file.filename.lower().endswith(('.jpg', '.jpeg')):
            detection_score = max(0, detection_score - 20)  # Reduce confidence for JPEG
        
        # Final assessment with higher threshold
        detected = detection_score >= 60  # Higher threshold for better accuracy
        confidence = min(detection_score, 100)
        
        return {
            'detected': detected,
            'confidence': confidence,
            'estimated_size': estimated_size,
            'analysis': {
                'chi_square': chi_square,
                'p_value': p_value,
                'entropy': lsb_analysis['entropy'],
                'change_ratio': lsb_analysis['change_ratio'],
                'has_delimiter': has_delimiter,
                'detection_score': detection_score
            }
        }