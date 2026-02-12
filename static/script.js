// Application State
let fieldsConfig = null;
let isAuthenticated = false;
let isProcessing = false;

// DOM Elements
const statusIndicator = document.getElementById('statusIndicator');
const statusText = document.getElementById('statusText');
const authenticateBtn = document.getElementById('authenticateBtn');
const createSheetBtn = document.getElementById('createSheetBtn');
const spreadsheetIdInput = document.getElementById('spreadsheetId');
const configSection = document.getElementById('configSection');
const processSection = document.getElementById('processSection');
const resultsSection = document.getElementById('resultsSection');
const fieldList = document.getElementById('fieldList');
const addFieldBtn = document.getElementById('addFieldBtn');
const saveFieldsBtn = document.getElementById('saveFieldsBtn');
const processBtn = document.getElementById('processBtn');
const searchQueryInput = document.getElementById('searchQuery');
const maxEmailsInput = document.getElementById('maxEmails');
const progressContainer = document.getElementById('progressContainer');
const progressFill = document.getElementById('progressFill');
const progressText = document.getElementById('progressText');
const fieldModal = document.getElementById('fieldModal');
const fieldNameInput = document.getElementById('fieldName');
const fieldDescriptionInput = document.getElementById('fieldDescription');
const fieldTypeSelect = document.getElementById('fieldType');
const cancelFieldBtn = document.getElementById('cancelFieldBtn');
const confirmFieldBtn = document.getElementById('confirmFieldBtn');

// Event Listeners
authenticateBtn.addEventListener('click', authenticate);
createSheetBtn.addEventListener('click', createSpreadsheet);
addFieldBtn.addEventListener('click', openFieldModal);
saveFieldsBtn.addEventListener('click', saveFields);
processBtn.addEventListener('click', processEmails);
cancelFieldBtn.addEventListener('click', closeFieldModal);
confirmFieldBtn.addEventListener('click', addCustomField);

// Initialize
loadFields();

// Functions
async function authenticate() {
    const spreadsheetId = spreadsheetIdInput.value.trim();
    
    authenticateBtn.disabled = true;
    authenticateBtn.textContent = 'Authenticating...';
    
    try {
        const response = await fetch('/api/authenticate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ spreadsheet_id: spreadsheetId })
        });
        
        const data = await response.json();
        
        if (data.success) {
            isAuthenticated = true;
            updateStatus(true, 'Connected');
            showSection(configSection);
            createSheetBtn.style.display = 'inline-block';
            
            // Update spreadsheet link if available
            if (data.status.spreadsheet_url) {
                document.getElementById('spreadsheetLink').href = data.status.spreadsheet_url;
            }
            
            showNotification('Authentication successful!', 'success');
        } else {
            throw new Error(data.error || 'Authentication failed');
        }
    } catch (error) {
        console.error('Authentication error:', error);
        showNotification('Authentication failed: ' + error.message, 'error');
    } finally {
        authenticateBtn.disabled = false;
        authenticateBtn.textContent = 'Authenticate with Google';
    }
}

async function createSpreadsheet() {
    createSheetBtn.disabled = true;
    createSheetBtn.textContent = 'Creating...';
    
    try {
        const response = await fetch('/api/create-spreadsheet', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({})
        });
        
        const data = await response.json();
        
        if (data.success) {
            spreadsheetIdInput.value = data.spreadsheet_id;
            document.getElementById('spreadsheetLink').href = data.url;
            showNotification('Spreadsheet created successfully!', 'success');
        } else {
            throw new Error(data.error || 'Failed to create spreadsheet');
        }
    } catch (error) {
        console.error('Create spreadsheet error:', error);
        showNotification('Failed to create spreadsheet: ' + error.message, 'error');
    } finally {
        createSheetBtn.disabled = false;
        createSheetBtn.textContent = 'Create New Spreadsheet';
    }
}

async function loadFields() {
    try {
        const response = await fetch('/api/fields');
        fieldsConfig = await response.json();
        renderFields();
    } catch (error) {
        console.error('Error loading fields:', error);
    }
}

function renderFields() {
    if (!fieldsConfig || !fieldsConfig.fields) return;
    
    fieldList.innerHTML = '';
    
    fieldsConfig.fields.forEach(field => {
        const fieldItem = document.createElement('div');
        fieldItem.className = 'field-item';
        fieldItem.innerHTML = `
            <div class="field-name">${field.name}</div>
            <div class="field-description">${field.description}</div>
            <span class="field-type">${field.type}</span>
        `;
        fieldList.appendChild(fieldItem);
    });
}

async function saveFields() {
    saveFieldsBtn.disabled = true;
    saveFieldsBtn.textContent = 'Saving...';
    
    try {
        const response = await fetch('/api/fields', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(fieldsConfig)
        });
        
        const data = await response.json();
        
        if (data.success) {
            showSection(processSection);
            showNotification('Field configuration saved!', 'success');
        } else {
            throw new Error(data.error || 'Failed to save fields');
        }
    } catch (error) {
        console.error('Save fields error:', error);
        showNotification('Failed to save fields: ' + error.message, 'error');
    } finally {
        saveFieldsBtn.disabled = false;
        saveFieldsBtn.textContent = 'Save Configuration';
    }
}

async function processEmails() {
    if (isProcessing) return;
    
    const searchQuery = searchQueryInput.value.trim();
    const maxEmails = parseInt(maxEmailsInput.value);
    
    if (!searchQuery) {
        showNotification('Please enter a search query', 'error');
        return;
    }
    
    processBtn.disabled = true;
    processBtn.textContent = 'Processing...';
    isProcessing = true;
    progressContainer.style.display = 'block';
    progressFill.style.width = '0%';
    
    try {
        const response = await fetch('/api/process', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                search_query: searchQuery,
                max_emails: maxEmails
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showNotification('Processing started!', 'success');
            startStatusPolling();
        } else {
            throw new Error(data.error || 'Failed to start processing');
        }
    } catch (error) {
        console.error('Process error:', error);
        showNotification('Failed to process: ' + error.message, 'error');
        isProcessing = false;
        processBtn.disabled = false;
        processBtn.textContent = 'Start Processing';
        progressContainer.style.display = 'none';
    }
}

function startStatusPolling() {
    const interval = setInterval(async () => {
        try {
            const response = await fetch('/api/status');
            const data = await response.json();
            
            if (data.processing) {
                progressText.textContent = data.processing.status_message || 'Processing...';
                
                if (!data.processing.is_processing) {
                    clearInterval(interval);
                    isProcessing = false;
                    processBtn.disabled = false;
                    processBtn.textContent = 'Start Processing';
                    progressFill.style.width = '100%';
                    showSection(resultsSection);
                    showNotification('Processing complete!', 'success');
                }
            }
        } catch (error) {
            console.error('Status polling error:', error);
            clearInterval(interval);
        }
    }, 2000);
}

function openFieldModal() {
    fieldModal.classList.add('active');
    fieldNameInput.value = '';
    fieldDescriptionInput.value = '';
    fieldTypeSelect.value = 'string';
}

function closeFieldModal() {
    fieldModal.classList.remove('active');
}

function addCustomField() {
    const name = fieldNameInput.value.trim();
    const description = fieldDescriptionInput.value.trim();
    const type = fieldTypeSelect.value;
    
    if (!name || !description) {
        showNotification('Please fill in all fields', 'error');
        return;
    }
    
    if (!fieldsConfig.fields) {
        fieldsConfig.fields = [];
    }
    
    fieldsConfig.fields.push({
        name: name,
        description: description,
        type: type,
        required: false
    });
    
    renderFields();
    closeFieldModal();
    showNotification('Field added! Remember to save configuration.', 'success');
}

function updateStatus(connected, message) {
    if (connected) {
        statusIndicator.classList.add('connected');
        statusText.textContent = message || 'Connected';
    } else {
        statusIndicator.classList.remove('connected');
        statusText.textContent = message || 'Not Connected';
    }
}

function showSection(section) {
    section.style.display = 'block';
    section.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.textContent = message;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 1rem 1.5rem;
        background: ${type === 'success' ? '#10b981' : type === 'error' ? '#ef4444' : '#6366f1'};
        color: white;
        border-radius: 8px;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.5);
        z-index: 10000;
        animation: slideInRight 0.3s ease-out;
        max-width: 400px;
    `;
    
    document.body.appendChild(notification);
    
    // Remove after 5 seconds
    setTimeout(() => {
        notification.style.animation = 'slideOutRight 0.3s ease-out';
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 300);
    }, 5000);
}

// Add notification animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideInRight {
        from {
            opacity: 0;
            transform: translateX(100px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    @keyframes slideOutRight {
        from {
            opacity: 1;
            transform: translateX(0);
        }
        to {
            opacity: 0;
            transform: translateX(100px);
        }
    }
`;
document.head.appendChild(style);
