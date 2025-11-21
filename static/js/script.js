// Unlock Protected PDF Tool - Frontend JavaScript

let currentFile = null;

// File upload handling
document.getElementById('pdfInput').addEventListener('change', handleFileSelect);

// Drag and drop functionality
const uploadArea = document.getElementById('uploadArea');
uploadArea.addEventListener('dragover', handleDragOver);
uploadArea.addEventListener('drop', handleDrop);
uploadArea.addEventListener('dragleave', handleDragLeave);

// Enter key support for password input
document.getElementById('passwordInput')?.addEventListener('keypress', function(e) {
    if (e.key === 'Enter') {
        e.preventDefault();
        unlockPDF();
    }
});

function handleDragOver(e) {
    e.preventDefault();
    e.stopPropagation();
    uploadArea.style.borderColor = '#667eea';
    uploadArea.style.background = 'linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%)';
}

function handleDragLeave(e) {
    e.preventDefault();
    e.stopPropagation();
    uploadArea.style.borderColor = '#dee2e6';
    uploadArea.style.background = 'linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%)';
}

function handleDrop(e) {
    e.preventDefault();
    e.stopPropagation();
    uploadArea.style.borderColor = '#dee2e6';
    uploadArea.style.background = 'linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%)';
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFile(files[0]);
    }
}

function handleFileSelect(e) {
    const file = e.target.files[0];
    if (file) {
        handleFile(file);
    }
}

function handleFile(file) {
    if (!file.type.includes('pdf') && !file.name.toLowerCase().endsWith('.pdf')) {
        showError('Please select a valid PDF file.');
        return;
    }

    if (file.size > 50 * 1024 * 1024) {
        showError('File size exceeds 50MB limit.');
        return;
    }

    currentFile = file;
    
    // Show PDF info
    const fileSizeKB = (file.size / 1024).toFixed(2);
    const fileSizeMB = (file.size / (1024 * 1024)).toFixed(2);
    const sizeText = file.size > 1024 * 1024 ? `${fileSizeMB} MB` : `${fileSizeKB} KB`;
    
    document.getElementById('pdfInfoText').textContent = 
        `${file.name} • ${sizeText}`;
    
    document.getElementById('pdfInfo').classList.remove('d-none');
    document.getElementById('unlockOptions').classList.remove('d-none');
    document.getElementById('resultSection').classList.add('d-none');
    document.getElementById('errorSection').classList.add('d-none');
    
    // Focus on password input
    setTimeout(() => {
        document.getElementById('passwordInput').focus();
    }, 100);
}

function unlockPDF() {
    if (!currentFile) {
        showError('Please upload a PDF file first.');
        return;
    }
    
    const password = document.getElementById('passwordInput').value.trim();
    if (!password) {
        showError('Please enter the password to unlock the PDF.');
        document.getElementById('passwordInput').focus();
        return;
    }
    
    // Show loading
    document.getElementById('loadingSection').classList.remove('d-none');
    document.getElementById('resultSection').classList.add('d-none');
    document.getElementById('errorSection').classList.add('d-none');
    document.getElementById('unlockBtn').disabled = true;
    
    const formData = new FormData();
    formData.append('file', currentFile);
    formData.append('password', password);
    
    fetch('/unlock', {
        method: 'POST',
        body: formData
    })
    .then(async response => {
        const contentType = response.headers.get('content-type') || '';
        
        if (response.ok && contentType.includes('application/pdf')) {
            // PDF blob response
            const blob = await response.blob();
            
            // Verify blob is not empty
            if (blob.size === 0) {
                throw new Error('Downloaded file is empty');
            }
            
            // Verify blob is a PDF
            if (blob.type && !blob.type.includes('pdf')) {
                console.warn('Blob type is not PDF:', blob.type);
            }
            
            // Ensure blob has correct MIME type
            const pdfBlob = new Blob([blob], { type: 'application/pdf' });
            
            // Create download URL
            const url = window.URL.createObjectURL(pdfBlob);
            
            // Set download button
            const downloadBtn = document.getElementById('downloadBtn');
            downloadBtn.href = url;
            downloadBtn.download = currentFile.name.replace('.pdf', '') + '_unlocked.pdf';
            
            // Download automatically
            const a = document.createElement('a');
            a.href = url;
            a.download = currentFile.name.replace('.pdf', '') + '_unlocked.pdf';
            a.style.display = 'none';
            document.body.appendChild(a);
            a.click();
            
            // Clean up after a short delay
            setTimeout(() => {
                window.URL.revokeObjectURL(url);
                document.body.removeChild(a);
            }, 100);
            
            // Show success
            document.getElementById('loadingSection').classList.add('d-none');
            document.getElementById('resultSection').classList.remove('d-none');
            document.getElementById('resultInfo').textContent = 
                `PDF unlocked successfully! The unlocked file has been downloaded.`;
            document.getElementById('unlockBtn').disabled = false;
            
        } else {
            // Error response
            const data = await response.json();
            throw new Error(data.error || 'Failed to unlock PDF');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showError(error.message || 'Failed to unlock PDF. Please check the password and try again.');
        document.getElementById('loadingSection').classList.add('d-none');
        document.getElementById('unlockBtn').disabled = false;
    });
}

function resetUnlocker() {
    currentFile = null;
    
    // Hide sections
    document.getElementById('pdfInfo').classList.add('d-none');
    document.getElementById('unlockOptions').classList.add('d-none');
    document.getElementById('resultSection').classList.add('d-none');
    document.getElementById('errorSection').classList.add('d-none');
    document.getElementById('loadingSection').classList.add('d-none');
    
    // Reset form
    document.getElementById('pdfInput').value = '';
    document.getElementById('passwordInput').value = '';
    
    document.getElementById('unlockBtn').disabled = false;
}

function showError(message) {
    document.getElementById('errorText').textContent = message;
    document.getElementById('errorSection').classList.remove('d-none');
    document.getElementById('resultSection').classList.add('d-none');
    document.getElementById('loadingSection').classList.add('d-none');
}



