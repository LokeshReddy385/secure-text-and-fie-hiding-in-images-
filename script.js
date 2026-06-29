// Tab functionality
function showTab(tabName) {
    // Hide all tabs
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    
    // Remove active class from all buttons
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Show selected tab
    document.getElementById(tabName + '-tab').classList.add('active');
    event.target.classList.add('active');
}

// Toggle data input based on type
function toggleDataInput() {
    const dataType = document.getElementById('data-type').value;
    const textInput = document.getElementById('text-input');
    const fileInput = document.getElementById('file-input');
    
    if (dataType === 'text') {
        textInput.classList.remove('hidden');
        fileInput.classList.add('hidden');
        document.getElementById('secret-file').required = false;
        document.getElementById('secret-text').required = true;
    } else {
        textInput.classList.add('hidden');
        fileInput.classList.remove('hidden');
        document.getElementById('secret-file').required = true;
        document.getElementById('secret-text').required = false;
    }
}

// File info display with image preview
function displayFileInfo(input, infoElementId, previewElementId) {
    const file = input.files[0];
    const infoElement = document.getElementById(infoElementId);
    const previewElement = document.getElementById(previewElementId);
    
    if (file) {
        const size = (file.size / 1024).toFixed(2);
        const safeName = file.name.replace(/[<>"'&]/g, '');
        const safeType = file.type.replace(/[<>"'&]/g, '');
        
        // Calculate storage capacity for images
        let capacityInfo = '';
        if (file.type.startsWith('image/')) {
            // Estimate capacity: roughly 1 bit per pixel for LSB steganography
            // Assume average image has 3 channels (RGB), so 3 bits per pixel
            // Rough estimate: file_size_bytes * 0.125 (1/8) for capacity
            const estimatedCapacity = (file.size * 0.125 / 1024).toFixed(2);
            capacityInfo = `<br><strong>Est. Capacity:</strong> ${estimatedCapacity} KB`;
        }
        
        infoElement.innerHTML = `
            <strong>File:</strong> ${safeName}<br>
            <strong>Size:</strong> ${size} KB<br>
            <strong>Type:</strong> ${safeType}${capacityInfo}
        `;
        infoElement.style.display = 'block';
        
        // Show image preview
        if (file.type.startsWith('image/')) {
            const reader = new FileReader();
            reader.onload = function(e) {
                try {
                    const img = document.createElement('img');
                    img.src = e.target.result;
                    img.alt = 'Preview';
                    img.style.cssText = 'max-width: 300px; max-height: 200px; border-radius: 8px; margin-top: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);';
                    previewElement.innerHTML = '';
                    previewElement.appendChild(img);
                } catch (error) {
                    console.error('Preview error:', error);
                    previewElement.innerHTML = '<p>Preview unavailable</p>';
                }
            };
            reader.onerror = function() {
                previewElement.innerHTML = '<p>Preview failed</p>';
            };
            reader.readAsDataURL(file);
        } else {
            previewElement.innerHTML = '';
        }
    } else {
        infoElement.style.display = 'none';
        previewElement.innerHTML = '';
    }
}

// Show/hide loading overlay
function showLoading() {
    document.getElementById('loading').classList.remove('hidden');
}

function hideLoading() {
    document.getElementById('loading').classList.add('hidden');
}

// Show message
function showMessage(text, type = 'success') {
    const messageEl = document.getElementById('message');
    messageEl.textContent = text;
    messageEl.className = `message ${type}`;
    messageEl.classList.remove('hidden');
    
    setTimeout(() => {
        messageEl.classList.add('hidden');
    }, 5000);
}

// Hide Data Form Handler
document.getElementById('hide-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const dataType = formData.get('data_type');
    
    // Validate inputs
    if (!formData.get('carrier_image')) {
        showMessage('Please select a carrier image', 'error');
        return;
    }
    
    if (dataType === 'text' && !formData.get('secret_text').trim()) {
        showMessage('Please enter secret text', 'error');
        return;
    }
    
    if (dataType === 'file' && !formData.get('secret_file')) {
        showMessage('Please select a secret file', 'error');
        return;
    }
    
    if (!formData.get('password')) {
        showMessage('Please enter a password', 'error');
        return;
    }
    
    showLoading();
    
    try {
        const response = await fetch('/hide', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.success) {
            showMessage('Data hidden successfully!');
            
            // Clear form data
            e.target.reset();
            document.getElementById('carrier-info').style.display = 'none';
            document.getElementById('carrier-preview').innerHTML = '';
            document.getElementById('secret-info').style.display = 'none';
            document.getElementById('text-input').classList.remove('hidden');
            document.getElementById('file-input').classList.add('hidden');
            
            // Show result image preview
            const resultDiv = document.createElement('div');
            resultDiv.innerHTML = `
                <div style="margin-top: 20px; padding: 20px; background: rgba(255,255,255,0.1); border-radius: 10px; text-align: center;">
                    <h3>Result Image</h3>
                    <img src="/image/${result.image_id}" alt="Result" style="max-width: 300px; max-height: 200px; border-radius: 8px; margin: 10px 0; box-shadow: 0 2px 8px rgba(0,0,0,0.3);">
                    <br>
                    <a href="/download/${result.image_id}" class="download-btn" download>Download Result</a>
                </div>
            `;
            
            // Remove any existing result and add new one
            const existingResult = e.target.querySelector('.result-preview');
            if (existingResult) existingResult.remove();
            resultDiv.className = 'result-preview';
            e.target.appendChild(resultDiv);
        } else {
            showMessage(result.message, 'error');
        }
    } catch (error) {
        showMessage('Network error occurred', 'error');
        console.error('Error:', error);
    }
    
    hideLoading();
});

// Extract Data Form Handler
document.getElementById('extract-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    
    if (!formData.get('stego_image')) {
        showMessage('Please select a steganographic image', 'error');
        return;
    }
    
    if (!formData.get('password')) {
        showMessage('Please enter the password', 'error');
        return;
    }
    
    showLoading();
    
    try {
        const response = await fetch('/extract', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.success) {
            showMessage('Data extracted successfully!');
            
            const resultBox = document.getElementById('extracted-result');
            const contentDiv = document.getElementById('extracted-content');
            
            if (result.data_type === 'text') {
                const statItem = document.createElement('div');
                statItem.className = 'stat-item';
                
                const label = document.createElement('div');
                label.className = 'stat-label';
                label.textContent = 'Extracted Text:';
                
                const textDiv = document.createElement('div');
                textDiv.style.cssText = 'background: #ffffff; padding: 15px; border-radius: 5px; margin-top: 10px; word-wrap: break-word; color: #000000; font-weight: bold; font-size: 16px; border: 2px solid #333; font-family: Arial, sans-serif;';
                textDiv.textContent = result.extracted_data;
                
                statItem.appendChild(label);
                statItem.appendChild(textDiv);
                contentDiv.innerHTML = '';
                contentDiv.appendChild(statItem);
            } else {
                contentDiv.innerHTML = `
                    <div class="stat-item">
                        <div class="stat-label">Extracted File:</div>
                        <div style="margin-top: 10px;">
                            ${result.extracted_data}<br>
                            <a href="/download/${result.image_id}" class="download-btn" download>Download File</a>
                        </div>
                    </div>
                `;
            }
            
            resultBox.classList.remove('hidden');
        } else {
            showMessage(result.message, 'error');
        }
    } catch (error) {
        showMessage('Network error occurred', 'error');
        console.error('Error:', error);
    }
    
    hideLoading();
});

// Detect Hidden Data Form Handler
document.getElementById('detect-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    
    if (!formData.get('image')) {
        showMessage('Please select an image to analyze', 'error');
        return;
    }
    
    showLoading();
    
    try {
        const response = await fetch('/detect', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.success) {
            showMessage('Analysis completed!');
            
            const resultBox = document.getElementById('detection-result');
            const contentDiv = document.getElementById('detection-content');
            
            const status = result.has_hidden_data ? 'DETECTED' : 'NOT DETECTED';
            const statusColor = result.has_hidden_data ? '#dc3545' : '#28a745';
            
            contentDiv.innerHTML = `
                <div class="detection-stats">
                    <div class="stat-item">
                        <div class="stat-value" style="color: ${statusColor};">${status}</div>
                        <div class="stat-label">Hidden Data Status</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-value">${result.confidence}%</div>
                        <div class="stat-label">Detection Confidence</div>
                        <div class="confidence-bar">
                            <div class="confidence-fill" style="width: ${result.confidence}%;"></div>
                        </div>
                    </div>

                </div>
                
                <div style="margin-top: 20px; padding: 15px; background: white; border-radius: 8px;">
                    <h4>Technical Analysis:</h4>
                    <ul style="margin-top: 10px; padding-left: 20px;">
                        <li><strong>Chi-Square:</strong> ${result.analysis.chi_square.toFixed(4)}</li>
                        <li><strong>P-Value:</strong> ${result.analysis.p_value.toFixed(6)}</li>
                        <li><strong>LSB Entropy:</strong> ${result.analysis.entropy.toFixed(4)}</li>
                        <li><strong>Change Ratio:</strong> ${result.analysis.change_ratio.toFixed(4)}</li>
                        <li><strong>Delimiter Found:</strong> ${result.analysis.has_delimiter ? 'Yes' : 'No'}</li>
                        <li><strong>Detection Score:</strong> ${result.analysis.detection_score}/100</li>
                    </ul>
                </div>
            `;
            
            resultBox.classList.remove('hidden');
        } else {
            showMessage(result.message, 'error');
        }
    } catch (error) {
        showMessage('Network error occurred', 'error');
        console.error('Error:', error);
    }
    
    hideLoading();
});

// File input event listeners
document.getElementById('carrier-image').addEventListener('change', function() {
    displayFileInfo(this, 'carrier-info', 'carrier-preview');
});

document.getElementById('secret-file').addEventListener('change', function() {
    displayFileInfo(this, 'secret-info');
});

document.getElementById('stego-image').addEventListener('change', function() {
    displayFileInfo(this, 'stego-info', 'stego-preview');
});

document.getElementById('detect-image').addEventListener('change', function() {
    displayFileInfo(this, 'detect-info', 'detect-preview');
});

// Check authentication
document.addEventListener('DOMContentLoaded', function() {
    if (!sessionStorage.getItem('authenticated')) {
        window.location.href = '/login';
    }
});

// Logout function
function logout() {
    sessionStorage.removeItem('authenticated');
    sessionStorage.removeItem('username');
    window.location.href = '/';
}

// Gallery functions
let allImages = [];

async function loadGallery() {
    try {
        const response = await fetch('/gallery');
        const result = await response.json();
        allImages = result.images;
        displayGallery(allImages);
    } catch (error) {
        showMessage('Error loading gallery', 'error');
    }
}

function displayGallery(images) {
    const grid = document.getElementById('gallery-grid');
    
    if (images.length === 0) {
        grid.innerHTML = '<p style="text-align: center; color: #6c757d;">No images found</p>';
        return;
    }
    
    grid.innerHTML = images.map(image => `
        <div class="gallery-item">
            <img src="/image/${image.id}" alt="${image.filename}" class="gallery-image" 
                 onclick="viewImage(${image.id})" onerror="this.src='data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjAwIiBoZWlnaHQ9IjE1MCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMTAwJSIgaGVpZ2h0PSIxMDAlIiBmaWxsPSIjZjhmOWZhIi8+PHRleHQgeD0iNTAlIiB5PSI1MCUiIGZvbnQtZmFtaWx5PSJBcmlhbCIgZm9udC1zaXplPSIxNCIgZmlsbD0iIzZjNzU3ZCIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZHk9Ii4zZW0iPkZpbGU8L3RleHQ+PC9zdmc+'">
            <div class="gallery-filename">${image.filename}</div>
            <div class="gallery-type type-${image.image_type}">${image.image_type.replace('_', ' ')}</div>
            <div class="gallery-info">
                <div>Size: ${(image.file_size / 1024).toFixed(1)} KB</div>
                <div>Created: ${new Date(image.created_at).toLocaleDateString()}</div>
                ${image.has_hidden_data ? '<div style="color: #dc3545;">Has Hidden Data</div>' : ''}
            </div>
            <div class="gallery-actions">
                <a href="/download/${image.id}" class="btn-small btn-download" download>Download</a>
                <button onclick="viewImage(${image.id})" class="btn-small btn-view">View</button>
            </div>
        </div>
    `).join('');
}

function filterGallery() {
    const filterType = document.getElementById('filter-type').value;
    
    if (filterType === 'all') {
        displayGallery(allImages);
    } else {
        const filtered = allImages.filter(img => img.image_type === filterType);
        displayGallery(filtered);
    }
}

function viewImage(imageId) {
    window.open(`/image/${imageId}`, '_blank');
}

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    toggleDataInput(); // Set initial state
    
    // Load gallery when gallery tab is clicked
    const galleryBtn = document.querySelector('[onclick="showTab(\'gallery\')"]');
    if (galleryBtn) {
        galleryBtn.addEventListener('click', function() {
            setTimeout(loadGallery, 100); // Small delay to ensure tab is shown
        });
    }
});