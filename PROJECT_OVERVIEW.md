# Secure Text and File Hiding within Images using Advanced Steganography and AES Encryption

## Project Overview

### What is This Project?
This is a web-based **Secure Steganography System** that hides and extracts sensitive data (text or files) within images using:
- **LSB Steganography** (Least Significant Bit technique for data embedding)
- **AES-256 Encryption** (Advanced Encryption Standard for data security)
- **Steganography Detection** (Chi-square test and statistical analysis)

The web app runs on **Flask** and provides a user-friendly interface to:
- Hide text or files inside images with password protection
- Extract hidden data from steganographic images
- Detect whether an image contains hidden data
- Store and manage steganographic images securely in a database

---

## Project Phases

### Phase 1: Data Preparation & Encryption
- Accept carrier image and secret data (text/file)
- Encrypt secret data using AES-256-CBC
- Prepare encrypted payload for embedding

### Phase 2: Steganographic Embedding
- Convert encrypted data to binary format
- Embed binary data into image pixels using LSB technique
- Generate steganographic image

### Phase 3: Web Application Deployment
- Flask web server for user interaction
- Secure database storage for images
- Real-time hide/extract/detect interface

### Phase 4: Extraction & Detection
- Extract hidden data from steganographic images
- Decrypt data using password
- Detect steganography using statistical analysis

---

## Algorithms Used in Each Phase

### Phase 1: Data Encryption & Preparation

#### Algorithm: AES-256-CBC (Advanced Encryption Standard)
- **Full Form**: Advanced Encryption Standard with Cipher Block Chaining
- **Key Size**: 256 bits (32 bytes)
- **Purpose**: Encrypt secret data before embedding to ensure confidentiality
- **How it works**:
  - Password → PBKDF2 → 256-bit encryption key
  - Random IV (Initialization Vector) for CBC mode
  - Data is padded to 16-byte blocks
  - Each block is encrypted and chained to previous block

#### Algorithm: PBKDF2-HMAC-SHA256 (Key Derivation Function)
- **Full Form**: Password-Based Key Derivation Function 2 with HMAC-SHA256
- **Purpose**: Derive strong encryption key from user password
- **How it works**:
  - Takes password + random salt
  - Applies SHA-256 hash 100,000 iterations
  - Produces 256-bit cryptographic key
  - Prevents brute-force and rainbow table attacks

---

### Phase 2: Steganographic Embedding

#### Algorithm: LSB Steganography (Least Significant Bit)
- **Full Form**: Least Significant Bit Steganography
- **Purpose**: Hide encrypted data within image pixels imperceptibly
- **How it works**:
  - Each pixel has RGB values (0-255)
  - Modify only the last bit (LSB) of each pixel value
  - Human eye cannot detect 1-bit changes
  - Example: Pixel value 154 (10011010) → 155 (10011011)
  - Capacity: 1 bit per color channel = 3 bits per pixel

#### Algorithm: Binary Encoding
- **Purpose**: Convert encrypted bytes to binary string for embedding
- **How it works**:
  - Each byte → 8-bit binary representation
  - Binary string embedded sequentially into image LSBs
  - Delimiter (###END###) marks end of hidden data

---

### Phase 3: Database Security

#### Algorithm: Master Key Encryption
- **Purpose**: Encrypt passwords stored in database
- **How it works**:
  - Generate random 256-bit master key (stored in .master_key file)
  - Encrypt user passwords with master key before database storage
  - Decrypt only when needed for verification
  - Prevents password exposure if database is compromised

#### Algorithm: SQLite Database Management
- **Full Form**: Structured Query Language Lite
- **Purpose**: Store images, metadata, and operation logs
- **Tables**:
  - `images`: Stores carrier, steganographic, and extracted images
  - `operations`: Logs all hide/extract/detect operations

---

### Phase 4: Steganography Detection

#### Algorithm: Chi-Square Test (χ² Test)
- **Full Form**: Chi-Square Statistical Test
- **Purpose**: Detect presence of hidden data by analyzing LSB distribution
- **How it works**:
  - Extract LSBs from all pixels
  - Count frequency of 0s and 1s
  - Natural images: uneven distribution (more 0s or 1s)
  - Steganographic images: more uniform distribution (50/50)
  - Calculate χ² statistic and p-value
  - Low p-value (< 0.05) indicates hidden data

#### Algorithm: Entropy Analysis
- **Full Form**: Shannon Entropy
- **Purpose**: Measure randomness in LSB patterns
- **How it works**:
  - Calculate entropy: H = -Σ(p(x) × log₂(p(x)))
  - Natural images: entropy ≈ 0.7-0.9
  - Steganographic images: entropy ≈ 0.98-1.0 (more random)
  - High entropy indicates encrypted data presence

#### Algorithm: Run Length Analysis
- **Purpose**: Detect unnatural bit patterns
- **How it works**:
  - Count consecutive runs of same bits (0000 or 1111)
  - Natural images: longer runs (avg 2-3 bits)
  - Steganographic images: shorter runs (avg < 2 bits)
  - Encrypted data creates more alternating patterns

#### Algorithm: Bit Pair Frequency Analysis
- **Purpose**: Analyze distribution of bit pairs (00, 01, 10, 11)
- **How it works**:
  - Count occurrences of each bit pair
  - Natural images: uneven distribution
  - Steganographic images: uniform distribution (25% each)
  - Uniformity score > 0.9 indicates hidden data

#### Algorithm: Delimiter Detection
- **Purpose**: Search for steganography markers
- **How it works**:
  - Extract LSBs and convert to bytes
  - Search for delimiter pattern (###END###)
  - Search for common steganography signatures
  - Presence confirms steganographic content

---

## How the Web App Works (Step-by-Step)

### 1. User Access
```
User opens browser → http://localhost:5000 → Flask serves home.html
```

### 2. Mode Selection
- **Hide Mode**: User uploads carrier image + secret data (text/file) + password
- **Extract Mode**: User uploads steganographic image + password
- **Detect Mode**: User uploads image for analysis

### 3. Backend Processing

#### For Hiding Data:
```
Upload carrier image + secret data + password →
Create metadata (type, filename) →
Encrypt data with AES-256-CBC →
Add delimiter (###END###) →
Convert to binary →
Embed in image LSBs →
Save steganographic image to database →
Return download link
```

#### For Extracting Data:
```
Upload steganographic image + password →
Extract LSBs from pixels →
Convert binary to bytes →
Find delimiter position →
Decrypt data with AES-256-CBC →
Parse metadata →
Return extracted text/file
```

#### For Detection:
```
Upload image →
Perform Chi-Square Test →
Analyze LSB Entropy →
Check Run Lengths →
Analyze Bit Pair Frequencies →
Search for Delimiter →
Calculate Detection Score →
Return detection result + confidence
```

### 4. Result Display
- **Hide**: Download link for steganographic image
- **Extract**: Display extracted text or file download link
- **Detect**: Detection result (Yes/No) + confidence percentage + analysis details

---

## Key Algorithms Summary

| Algorithm | Full Form | Purpose | Phase |
|-----------|-----------|---------|-------|
| **AES-256-CBC** | Advanced Encryption Standard 256-bit Cipher Block Chaining | Encrypt secret data | Encryption |
| **PBKDF2** | Password-Based Key Derivation Function 2 | Derive encryption key from password | Key Generation |
| **LSB** | Least Significant Bit Steganography | Hide data in image pixels | Embedding |
| **Chi-Square Test** | Chi-Square Statistical Test | Detect hidden data | Detection |
| **Shannon Entropy** | Shannon Entropy | Measure LSB randomness | Detection |
| **Run Length Analysis** | Run Length Encoding Analysis | Detect bit patterns | Detection |
| **HMAC-SHA256** | Hash-based Message Authentication Code with SHA-256 | Secure key derivation | Encryption |
| **CBC Mode** | Cipher Block Chaining | Block cipher mode | Encryption |
| **PKCS7 Padding** | Public Key Cryptography Standard #7 | Pad data to block size | Encryption |

---

## Technology Stack

### Backend
- **Flask**: Python web framework for HTTP server and routing
- **SQLite**: Lightweight database for image and metadata storage
- **Cryptography**: Python library for AES encryption and key derivation

### Image Processing
- **Pillow (PIL)**: Python Imaging Library for image manipulation
- **NumPy**: Numerical computing for pixel array operations

### Statistical Analysis
- **SciPy**: Scientific computing library for chi-square test
- **NumPy**: Statistical calculations (entropy, distributions)

### Frontend
- **HTML5**: Structure and forms
- **CSS3**: Styling and responsive design
- **JavaScript**: Client-side validation and AJAX requests

### Security
- **CSRF Protection**: Token-based request validation
- **Password Hashing**: PBKDF2 with 100,000 iterations
- **Master Key Encryption**: Database password protection
- **Input Validation**: File type and size restrictions

---

## Security Features

### 1. Encryption Security
- **AES-256**: Military-grade encryption standard
- **Random IV**: Unique initialization vector for each encryption
- **Random Salt**: Unique salt for each password derivation
- **100,000 Iterations**: PBKDF2 iterations prevent brute-force

### 2. Web Security
- **CSRF Tokens**: Prevent cross-site request forgery
- **File Validation**: Restrict file types and sizes
- **Path Traversal Prevention**: Sanitize filenames
- **Secure Headers**: X-Content-Type-Options, X-Frame-Options, X-XSS-Protection

### 3. Database Security
- **Master Key Encryption**: Passwords encrypted before storage
- **Secure Key Storage**: Master key stored in separate file
- **Operation Logging**: Audit trail for all operations

---

## Detection Scoring System

The detection engine uses a multi-factor scoring system (0-100):

| Factor | Weight | Threshold |
|--------|--------|-----------|
| Chi-Square p-value < 0.001 | +35 | High suspicion |
| Entropy > 0.995 | +30 | Too random |
| Delimiter Found | +50 | Strong evidence |
| Estimated Size > 1KB | +35 | Significant data |
| Run Length < 1.8 | +20 | Unnatural patterns |
| Pair Uniformity < 0.1 | +25 | Too uniform |
| Change Ratio 0.48-0.52 | +25 | Too perfect |

**Detection Threshold**: Score ≥ 60 → Hidden data detected

---

## File Structure

```
project/
├── backend/
│   ├── app.py              # Flask routes and server
│   ├── steganography.py    # LSB + AES implementation
│   ├── detection.py        # Statistical detection algorithms
│   └── database.py         # SQLite database management
├── templates/
│   ├── home.html           # Landing page
│   ├── login.html          # Authentication page
│   └── index.html          # Main application interface
├── static/
│   ├── css/                # Stylesheets
│   └── js/                 # Client-side scripts
├── requirements.txt        # Python dependencies
├── run.py                  # Application launcher
└── secure_images.db        # SQLite database
```

---

## Usage Example

### Hiding Data
1. Navigate to http://localhost:5000
2. Select "Hide Data" mode
3. Upload carrier image (PNG/JPG)
4. Enter secret text or upload file
5. Set password
6. Click "Hide Data"
7. Download steganographic image

### Extracting Data
1. Select "Extract Data" mode
2. Upload steganographic image
3. Enter password
4. Click "Extract Data"
5. View/download extracted content

### Detecting Steganography
1. Select "Detect" mode
2. Upload suspicious image
3. Click "Analyze"
4. View detection results and confidence score

---

## Mathematical Foundations

### LSB Embedding Capacity
```
Capacity (bytes) = (Width × Height × 3) / 8
Example: 1920×1080 image = 777,600 bytes ≈ 760 KB
```

### Chi-Square Statistic
```
χ² = Σ((Observed - Expected)² / Expected)
For LSBs: χ² = ((zeros - n/2)² / (n/2)) + ((ones - n/2)² / (n/2))
```

### Shannon Entropy
```
H(X) = -Σ(p(xi) × log₂(p(xi)))
Range: 0 (perfectly ordered) to 1 (perfectly random)
```

### PBKDF2 Key Derivation
```
DK = PBKDF2(PRF, Password, Salt, Iterations, KeyLength)
PRF = HMAC-SHA256
Iterations = 100,000
KeyLength = 32 bytes (256 bits)
```

---

## Performance Characteristics

| Operation | Time Complexity | Space Complexity |
|-----------|----------------|------------------|
| LSB Embedding | O(n) | O(n) |
| LSB Extraction | O(n) | O(n) |
| AES Encryption | O(n) | O(n) |
| Chi-Square Test | O(n) | O(1) |
| Entropy Analysis | O(n) | O(1) |

*where n = number of pixels*

---

## Advantages

1. **Imperceptible**: LSB changes invisible to human eye
2. **Secure**: Military-grade AES-256 encryption
3. **Flexible**: Supports text and file hiding
4. **Detectable**: Built-in detection algorithms
5. **User-Friendly**: Web-based interface
6. **Auditable**: Complete operation logging
7. **Scalable**: Database storage for multiple images

---

## Limitations

1. **Capacity**: Limited by image size (3 bits per pixel)
2. **Format Sensitivity**: JPEG compression may destroy hidden data
3. **Detection**: Statistical analysis can detect presence (but not content)
4. **Password Dependency**: Lost password = lost data
5. **File Size**: Steganographic image slightly larger than original

---

## Best Practices

1. **Use PNG format**: Lossless compression preserves hidden data
2. **Strong passwords**: Minimum 12 characters with mixed case/numbers/symbols
3. **Large carrier images**: More capacity and better concealment
4. **Avoid compression**: Don't re-compress steganographic images
5. **Secure transmission**: Use HTTPS when uploading/downloading
6. **Regular backups**: Keep copies of steganographic images

---

## Future Enhancements

1. **Advanced Embedding**: DCT-based steganography for JPEG
2. **Multi-Layer Security**: Combine with digital watermarking
3. **Blockchain Integration**: Immutable audit trail
4. **Machine Learning Detection**: Neural network-based analysis
5. **Mobile App**: iOS/Android native applications
6. **Cloud Storage**: Encrypted cloud backup integration

---

## Conclusion

This project demonstrates a complete steganography system combining:
- **Cryptography** (AES-256, PBKDF2)
- **Image Processing** (LSB embedding)
- **Statistical Analysis** (Chi-square, entropy)
- **Web Development** (Flask, SQLite)
- **Security Engineering** (CSRF, encryption, validation)

The system provides a practical solution for covert communication while maintaining strong security through encryption and offering detection capabilities for security analysis.
