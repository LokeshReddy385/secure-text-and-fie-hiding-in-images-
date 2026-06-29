# 🔐 Secure Steganography System

Hide text and files inside images using advanced LSB steganography and AES-256 encryption.

![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0.0-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 🌟 Features

- **Hide Data**: Embed text or files inside images invisibly
- **Extract Data**: Retrieve hidden content with password
- **Detect Steganography**: Analyze images for hidden data using statistical tests
- **AES-256 Encryption**: Military-grade security for your secrets
- **Secure Database**: Encrypted storage for images and metadata
- **Web Interface**: User-friendly Flask-based UI

## 🚀 Quick Start

### Prerequisites

- Python 3.7 or higher
- pip package manager

### Installation

1. **Clone or download the project**
```bash
cd "secure text and file hiding within images using advanced steganography and AES encryption- Source code"
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Run the application**
```bash
python run.py
```

4. **Open your browser**
```
http://localhost:5000
```

## 📖 Usage

### Hide Data in Image

1. Navigate to the web interface
2. Select **"Hide Data"** mode
3. Upload a carrier image (PNG/JPG/BMP)
4. Enter secret text OR upload a file
5. Set a strong password
6. Click **"Hide Data"**
7. Download the steganographic image

### Extract Hidden Data

1. Select **"Extract Data"** mode
2. Upload the steganographic image
3. Enter the password
4. Click **"Extract Data"**
5. View or download the extracted content

### Detect Steganography

1. Select **"Detect"** mode
2. Upload an image to analyze
3. Click **"Analyze"**
4. View detection results and confidence score

## 🔧 Technology Stack

| Component | Technology |
|-----------|-----------|
| Backend | Flask 3.0.0 |
| Encryption | AES-256-CBC |
| Key Derivation | PBKDF2-HMAC-SHA256 |
| Steganography | LSB (Least Significant Bit) |
| Image Processing | Pillow 10.2.0 |
| Database | SQLite3 |
| Statistical Analysis | SciPy 1.11.4 |
| Numerical Computing | NumPy 1.26.0 |

## 🛡️ Security Features

- **AES-256 Encryption**: Industry-standard encryption
- **PBKDF2 Key Derivation**: 100,000 iterations
- **Random IV & Salt**: Unique for each encryption
- **CSRF Protection**: Token-based validation
- **Master Key Encryption**: Database password protection
- **Input Validation**: File type and size restrictions
- **Secure Headers**: XSS, clickjacking protection

## 📊 Detection Algorithms

The system uses multiple statistical methods to detect hidden data:

- **Chi-Square Test**: Analyzes LSB distribution uniformity
- **Entropy Analysis**: Measures randomness in bit patterns
- **Run Length Analysis**: Detects unnatural consecutive bits
- **Bit Pair Frequency**: Checks distribution of bit pairs
- **Delimiter Detection**: Searches for steganography markers

## 📁 Project Structure

```
project/
├── backend/
│   ├── app.py              # Flask routes and API
│   ├── steganography.py    # LSB + AES implementation
│   ├── detection.py        # Statistical detection
│   └── database.py         # SQLite management
├── templates/
│   ├── home.html           # Landing page
│   ├── login.html          # Authentication
│   └── index.html          # Main interface
├── static/
│   ├── css/                # Stylesheets
│   └── js/                 # Client scripts
├── requirements.txt        # Dependencies
├── run.py                  # Application launcher
└── README.md              # This file
```

## 🔬 How It Works

### Hiding Process
```
Secret Data → AES-256 Encryption → Binary Conversion → 
LSB Embedding → Steganographic Image
```

### Extraction Process
```
Steganographic Image → LSB Extraction → Binary to Bytes → 
AES-256 Decryption → Original Data
```

### Detection Process
```
Image → LSB Analysis → Statistical Tests → 
Detection Score → Result (Yes/No + Confidence)
```

## 📝 Requirements

```
Flask==3.0.0
Flask-CORS==4.0.1
Pillow==10.2.0
numpy==1.26.0
cryptography==41.0.8
scipy==1.11.4
```

## ⚙️ Configuration

- **Max File Size**: 16 MB
- **Supported Image Formats**: PNG, JPG, JPEG, BMP, TIFF
- **Server Port**: 5000
- **Debug Mode**: Enabled (disable in production)

## 🎯 Use Cases

- **Secure Communication**: Send confidential messages hidden in images
- **Digital Watermarking**: Embed copyright information
- **Data Exfiltration Testing**: Security research and penetration testing
- **Privacy Protection**: Hide sensitive documents in plain sight
- **Forensic Analysis**: Detect steganography in suspicious images

## ⚠️ Important Notes

1. **Use PNG format** for best results (lossless compression)
2. **Avoid JPEG** for steganographic images (lossy compression destroys data)
3. **Strong passwords** are essential (min 12 characters recommended)
4. **Don't re-compress** steganographic images
5. **Keep backups** of steganographic images

## 🧮 Capacity Calculation

```
Maximum Capacity = (Image Width × Height × 3) / 8 bytes

Example:
1920×1080 image = 777,600 bytes ≈ 760 KB
```

## 🐛 Troubleshooting

### Issue: "Module not found" error
**Solution**: Install dependencies with `pip install -r requirements.txt`

### Issue: "Image too small" error
**Solution**: Use a larger carrier image or reduce data size

### Issue: "Wrong password" error
**Solution**: Ensure you're using the exact password used during hiding

### Issue: Port 5000 already in use
**Solution**: Change port in `app.py` or stop conflicting service

## 🔒 Security Recommendations

1. Use strong, unique passwords (12+ characters)
2. Never share steganographic images and passwords together
3. Use HTTPS in production environments
4. Regularly update dependencies for security patches
5. Don't use the same carrier image multiple times
6. Disable debug mode in production

## 📚 Additional Resources

- [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md) - Detailed technical documentation
- [LSB Steganography](https://en.wikipedia.org/wiki/Steganography)
- [AES Encryption](https://en.wikipedia.org/wiki/Advanced_Encryption_Standard)
- [Flask Documentation](https://flask.palletsprojects.com/)

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a pull request

## 📄 License

This project is licensed under the MIT License.

## ⚖️ Legal Disclaimer

This tool is for educational and research purposes only. Users are responsible for complying with applicable laws and regulations. The authors are not responsible for misuse of this software.

## 👨‍💻 Author

Developed as part of Week 2 projects - Advanced Steganography Research

## 🙏 Acknowledgments

- Flask framework for web development
- Pillow library for image processing
- Cryptography library for AES implementation
- SciPy for statistical analysis

---

**⭐ If you find this project useful, please star it!**

For detailed technical documentation, see [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md)
