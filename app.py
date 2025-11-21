"""
Unlock Protected PDF Tool - Flask Backend
Unlocks password-protected PDF files using PyMuPDF
"""

import os
import logging
import tempfile
from flask import Flask, request, jsonify, render_template, Response
from werkzeug.utils import secure_filename
from datetime import datetime

try:
    import fitz  # PyMuPDF
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

# Configure logging
# Use stdout/stderr for Render.com compatibility
# File logging is optional and will fail gracefully if not writable
handlers = [logging.StreamHandler()]
try:
    handlers.append(logging.FileHandler('app.log'))
except (OSError, PermissionError):
    # File logging not available (e.g., on Render.com)
    pass

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=handlers
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Configuration
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'

# Allowed file extensions
ALLOWED_EXTENSIONS = {'pdf'}

# Create necessary directories
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)


def allowed_file(filename):
    """Check if the uploaded file has an allowed extension."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def unlock_pdf(input_path, password, output_path):
    """
    Unlock a password-protected PDF.
    
    Args:
        input_path: Path to input PDF
        password: Password to unlock the PDF
        output_path: Path to save unlocked PDF
    
    Returns:
        (success, error_message)
    """
    try:
        logger.info(f"Attempting to unlock PDF: {input_path}")
        
        # Try to open the PDF with the password
        try:
            pdf_doc = fitz.open(input_path)
            
            # Check if PDF is encrypted
            if pdf_doc.is_encrypted:
                logger.info("PDF is encrypted, attempting to authenticate...")
                
                # Try to authenticate with the password
                if not pdf_doc.authenticate(password):
                    pdf_doc.close()
                    logger.warning("Password authentication failed")
                    return False, "Invalid password. Please check the password and try again."
                
                logger.info("Password authentication successful")
            
            # Check if PDF needs saving (has encryption)
            if pdf_doc.is_encrypted:
                # Create a new unlocked PDF
                new_doc = fitz.open()
                new_doc.insert_pdf(pdf_doc)
                
                # Save without encryption
                new_doc.save(output_path, incremental=False, encryption=fitz.PDF_ENCRYPT_NONE)
                new_doc.close()
                pdf_doc.close()
                
                # Verify the unlocked PDF
                verify_doc = fitz.open(output_path)
                if len(verify_doc) == 0:
                    verify_doc.close()
                    os.remove(output_path)
                    return False, "Failed to unlock PDF. The output file is invalid."
                
                # Verify it's not encrypted
                if verify_doc.is_encrypted:
                    verify_doc.close()
                    os.remove(output_path)
                    return False, "Failed to remove encryption from PDF."
                
                verify_doc.close()
                logger.info(f"PDF unlocked successfully: {output_path}")
                return True, None
            else:
                # PDF is not encrypted, just copy it
                logger.info("PDF is not encrypted, copying as-is")
                pdf_doc.save(output_path, incremental=False, encryption=fitz.PDF_ENCRYPT_NONE)
                pdf_doc.close()
                
                # Verify the PDF
                verify_doc = fitz.open(output_path)
                if len(verify_doc) == 0:
                    verify_doc.close()
                    os.remove(output_path)
                    return False, "Failed to process PDF. The output file is invalid."
                verify_doc.close()
                
                logger.info(f"PDF processed successfully: {output_path}")
                return True, None
                
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Error unlocking PDF: {error_msg}")
            
            # Check for specific error messages
            if "password" in error_msg.lower() or "authentication" in error_msg.lower():
                return False, "Invalid password. Please check the password and try again."
            elif "encrypted" in error_msg.lower():
                return False, "PDF is encrypted but authentication failed. Please check the password."
            else:
                return False, f"Error processing PDF: {error_msg}"
                
    except Exception as e:
        logger.error(f"Unexpected error unlocking PDF: {str(e)}")
        return False, f"An unexpected error occurred: {str(e)}"


@app.route('/', methods=['GET'])
def home():
    return render_template('index.html')


@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'OK',
        'service': 'Unlock Protected PDF Tool',
        'pdf_library_available': PDF_AVAILABLE,
        'timestamp': datetime.utcnow().isoformat()
    })


@app.route('/info', methods=['GET'])
def info():
    return jsonify({
        'service': 'Unlock Protected PDF Tool',
        'version': '1.0.0',
        'supported_formats': list(ALLOWED_EXTENSIONS),
        'max_file_size_mb': app.config['MAX_CONTENT_LENGTH'] // (1024 * 1024),
        'pdf_library_available': PDF_AVAILABLE,
        'endpoints': {
            'unlock': 'POST /unlock - Unlock password-protected PDF',
            'health': 'GET /health - Health check',
            'info': 'GET /info - Service information'
        }
    })


@app.route('/unlock', methods=['POST'])
def unlock_file():
    """Unlock password-protected PDF file."""
    try:
        if 'file' not in request.files:
            logger.warning("No file uploaded")
            return jsonify({'error': 'No file uploaded'}), 400

        file = request.files['file']
        if file.filename == '':
            logger.warning("No file selected")
            return jsonify({'error': 'No file selected'}), 400

        if not allowed_file(file.filename):
            logger.warning(f"Invalid file type: {file.filename}")
            return jsonify({'error': 'Invalid file type. Only .pdf files are allowed.'}), 400

        if not PDF_AVAILABLE:
            return jsonify({'error': 'PDF library not available. Please install PyMuPDF.'}), 500

        # Get password
        password = request.form.get('password', '')
        if not password:
            return jsonify({'error': 'Password is required'}), 400

        filename = secure_filename(file.filename)
        unique_id = str(os.urandom(8).hex())[:8]
        filename = f"{unique_id}_{filename}"

        upload_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(upload_path)
        logger.info(f"File uploaded to {upload_path}")

        # Create output filename
        base_name = os.path.splitext(os.path.basename(file.filename))[0]
        output_filename = f"{base_name}_unlocked.pdf"
        output_path = os.path.join(app.config['OUTPUT_FOLDER'], f"{unique_id}_{output_filename}")

        try:
            # Unlock the PDF
            success, error_msg = unlock_pdf(upload_path, password, output_path)

            if success:
                # Verify file exists and is readable
                if not os.path.exists(output_path):
                    return jsonify({'error': 'Output file not found'}), 500
                    
                file_size = os.path.getsize(output_path)
                if file_size == 0:
                    return jsonify({'error': 'Output file is empty'}), 500

                # Verify PDF is valid before sending
                try:
                    verify_doc = fitz.open(output_path)
                    if len(verify_doc) == 0:
                        verify_doc.close()
                        os.remove(output_path)
                        return jsonify({'error': 'PDF file is invalid'}), 500
                    verify_doc.close()
                except Exception as e:
                    logger.error(f"PDF validation failed: {str(e)}")
                    if os.path.exists(output_path):
                        os.remove(output_path)
                    return jsonify({'error': 'PDF file is corrupted'}), 500

                # Read file as binary and send it
                try:
                    with open(output_path, 'rb') as f:
                        file_data = f.read()

                    # Verify we read the correct amount
                    if len(file_data) != file_size:
                        return jsonify({'error': 'File read error'}), 500

                    # Verify PDF header
                    if not file_data.startswith(b'%PDF'):
                        return jsonify({'error': 'Invalid PDF file format'}), 500

                    response = Response(
                        file_data,
                        mimetype='application/pdf',
                        headers={
                            'Content-Disposition': f'attachment; filename="{output_filename}"',
                            'Content-Length': str(file_size),
                            'Content-Type': 'application/pdf'
                        }
                    )
                    
                    # Clean up after sending
                    try:
                        if os.path.exists(output_path):
                            os.remove(output_path)
                    except Exception as e:
                        logger.warning(f"Failed to clean up output file: {str(e)}")
                    
                    return response
                except Exception as e:
                    logger.error(f"Error reading file: {str(e)}")
                    if os.path.exists(output_path):
                        os.remove(output_path)
                    return jsonify({'error': 'Failed to read output file'}), 500
            else:
                logger.error(f"Unlock failed: {error_msg}")
                return jsonify({'error': error_msg}), 400

        finally:
            # Cleanup upload file
            try:
                if os.path.exists(upload_path):
                    os.remove(upload_path)
            except Exception as e:
                logger.error(f"Cleanup upload error: {str(e)}")

    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return jsonify({'error': 'An unexpected error occurred. Please try again.'}), 500


@app.errorhandler(413)
def too_large(e):
    return jsonify({'error': 'File too large. Maximum size is 50MB.'}), 413


@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(e):
    logger.error(f"Internal server error: {str(e)}")
    return jsonify({'error': 'Internal server error. Please try again.'}), 500


if __name__ == '__main__':
    logger.info("Starting Unlock Protected PDF Tool service")
    if not PDF_AVAILABLE:
        logger.warning("PyMuPDF not available. Please install it: pip install PyMuPDF")
    port = int(os.environ.get('PORT', 5000))
    # Disable reloader on Windows to avoid conflicts
    use_reloader = False if os.name == 'nt' else True
    app.run(host='0.0.0.0', port=port, debug=False, use_reloader=use_reloader)



