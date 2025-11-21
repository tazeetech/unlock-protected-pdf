# Unlock Protected PDF Tool

A modern, responsive Flask-based web application for unlocking password-protected PDF files. This tool allows users to remove encryption from PDF documents by providing the correct password.

## Features

- **Remove PDF Password Protection**: Unlock encrypted PDF files with the correct password
- **Secure Processing**: All files are processed securely and deleted immediately after processing
- **Modern UI**: Responsive design matching the image-to-JPG converter tool appearance
- **Drag & Drop Support**: Easy file upload with drag and drop functionality
- **Instant Download**: Download unlocked PDF files immediately after processing
- **Error Handling**: Comprehensive error messages for invalid passwords and other issues

## Requirements

- Python 3.7 or higher
- Flask 3.0.0 or higher
- PyMuPDF 1.23.8 or higher
- Werkzeug 3.0.1 or higher

## Installation

1. Install the required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Start the Flask application:
```bash
python app.py
```

2. Open your web browser and navigate to:
```
http://localhost:5000
```

3. Upload a password-protected PDF file
4. Enter the password used to protect the PDF
5. Click "Unlock PDF" to remove the protection
6. Download the unlocked PDF file

## API Endpoints

### `GET /`
Renders the main application page.

### `POST /unlock`
Unlocks a password-protected PDF file.

**Request:**
- Method: POST
- Content-Type: multipart/form-data
- Parameters:
  - `file`: PDF file (required)
  - `password`: Password to unlock the PDF (required)

**Response:**
- Success: PDF file download
- Error: JSON with error message

### `GET /health`
Health check endpoint.

**Response:**
```json
{
  "status": "OK",
  "service": "Unlock Protected PDF Tool",
  "pdf_library_available": true,
  "timestamp": "2024-01-01T00:00:00.000000"
}
```

### `GET /info`
Service information endpoint.

**Response:**
```json
{
  "service": "Unlock Protected PDF Tool",
  "version": "1.0.0",
  "supported_formats": ["pdf"],
  "max_file_size_mb": 50,
  "pdf_library_available": true,
  "endpoints": {
    "unlock": "POST /unlock - Unlock password-protected PDF",
    "health": "GET /health - Health check",
    "info": "GET /info - Service information"
  }
}
```

## Configuration

- Maximum file size: 50MB (configurable in `app.py`)
- Upload folder: `uploads/` (created automatically)
- Output folder: `outputs/` (created automatically)

## Security Notes

- All uploaded files are automatically deleted after processing
- Password is never stored or logged
- Files are processed in temporary locations and cleaned up immediately
- The tool only unlocks PDFs if the correct password is provided

## Troubleshooting

### Error: "Invalid password"
- Ensure you're entering the correct password that was used to protect the PDF
- Check for typos and case sensitivity

### Error: "PDF library not available"
- Install PyMuPDF: `pip install PyMuPDF`

### Error: "File too large"
- Maximum file size is 50MB
- Reduce the PDF file size or split it into smaller files

### PermissionError on Windows
- The reloader is automatically disabled on Windows to avoid conflicts
- This is normal and the application will work correctly

## License

This project is part of the Toolverse suite of online tools.



