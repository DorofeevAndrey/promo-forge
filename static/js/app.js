// PromoForge - Frontend JavaScript

// API endpoints
const API = {
    generate: '/api/generate',
    validate: '/api/validate',
    list: '/api/promo-codes'
};

// DOM elements
const generateForm = document.getElementById('generateForm');
const validateForm = document.getElementById('validateForm');
const refreshBtn = document.getElementById('refreshBtn');
const copyBtn = document.getElementById('copyBtn');
const generatedCodeSection = document.getElementById('generatedCodeSection');
const generatedCode = document.getElementById('generatedCode');
const codeDetails = document.getElementById('codeDetails');
const validationResult = document.getElementById('validationResult');
const promoCodesList = document.getElementById('promoCodesList');
const toast = document.getElementById('toast');

// Set minimum date to today for expiration date input
const expirationDateInput = document.getElementById('expirationDate');
const today = new Date().toISOString().split('T')[0];
expirationDateInput.setAttribute('min', today);

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    loadPromoCodes();
});

// Generate promo code form submission
generateForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    const formData = {
        discount_percent: parseInt(document.getElementById('discountPercent').value),
        expiration_date: document.getElementById('expirationDate').value,
        usage_limit: parseInt(document.getElementById('usageLimit').value)
    };

    try {
        const response = await fetch(API.generate, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to generate promo code');
        }

        const data = await response.json();
        displayGeneratedCode(data);
        showToast('Promo code generated successfully!');
        loadPromoCodes(); // Refresh the list
        generateForm.reset();
    } catch (error) {
        showToast(error.message, 'error');
    }
});

// Validate promo code form submission
validateForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    const code = document.getElementById('promoCode').value.trim().toUpperCase();

    try {
        const response = await fetch(API.validate, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ code })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to validate promo code');
        }

        const data = await response.json();
        displayValidationResult(data);
    } catch (error) {
        showToast(error.message, 'error');
    }
});

// Refresh promo codes list
refreshBtn.addEventListener('click', () => {
    loadPromoCodes();
    showToast('Promo codes refreshed');
});

// Copy promo code to clipboard
copyBtn.addEventListener('click', () => {
    const code = generatedCode.textContent;
    navigator.clipboard.writeText(code).then(() => {
        showToast('Code copied to clipboard!');
        copyBtn.textContent = 'Copied!';
        setTimeout(() => {
            copyBtn.textContent = 'Copy';
        }, 2000);
    }).catch(() => {
        showToast('Failed to copy code', 'error');
    });
});

// Display generated promo code
function displayGeneratedCode(data) {
    generatedCode.textContent = data.code;
    codeDetails.innerHTML = `
        <strong>Discount:</strong> ${data.discount_percent}%<br>
        <strong>Expires:</strong> ${formatDate(data.expiration_date)}<br>
        <strong>Usage Limit:</strong> ${data.usage_limit} times<br>
        <strong>Status:</strong> <span style="color: var(--success-color)">Active</span>
    `;
    generatedCodeSection.style.display = 'block';

    // Scroll to generated code
    generatedCodeSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// Display validation result
function displayValidationResult(data) {
    const isValid = data.valid;
    const className = isValid ? 'validation-success' : 'validation-error';
    const icon = isValid ? '✅' : '❌';

    let detailsHTML = '';
    if (data.discount_percent !== null) {
        detailsHTML += `<strong>Discount:</strong> ${data.discount_percent}%<br>`;
    }
    if (data.remaining_uses !== null) {
        detailsHTML += `<strong>Remaining Uses:</strong> ${data.remaining_uses}`;
    }

    validationResult.className = className;
    validationResult.innerHTML = `
        <div class="validation-icon">${icon}</div>
        <div class="validation-message">${data.message}</div>
        ${detailsHTML ? `<div class="validation-details">${detailsHTML}</div>` : ''}
    `;
    validationResult.style.display = 'block';

    // Scroll to validation result
    validationResult.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// Load all promo codes
async function loadPromoCodes() {
    promoCodesList.innerHTML = '<p class="loading">Loading promo codes...</p>';

    try {
        const response = await fetch(API.list);

        if (!response.ok) {
            throw new Error('Failed to load promo codes');
        }

        const data = await response.json();
        displayPromoCodes(data);
    } catch (error) {
        promoCodesList.innerHTML = `<p class="empty-state">Failed to load promo codes: ${error.message}</p>`;
    }
}

// Display promo codes list
function displayPromoCodes(codes) {
    if (codes.length === 0) {
        promoCodesList.innerHTML = '<p class="empty-state">No promo codes yet. Generate your first one!</p>';
        return;
    }

    promoCodesList.innerHTML = codes.map(code => {
        const statusClass = code.is_active ? 'status-active' : 'status-inactive';
        const statusText = code.is_active ? 'Active' : 'Inactive';
        const itemClass = code.is_active ? '' : 'inactive';

        return `
            <div class="promo-item ${itemClass}">
                <div class="promo-item-header">
                    <span class="promo-item-code">${code.code}</span>
                    <span class="promo-item-status ${statusClass}">${statusText}</span>
                </div>
                <div class="promo-item-details">
                    <span>💰 <strong>${code.discount_percent}%</strong> discount</span>
                    <span>📅 Expires: <strong>${formatDate(code.expiration_date)}</strong></span>
                    <span>🔢 Used: <strong>${code.times_used}/${code.usage_limit}</strong></span>
                    <span>⏰ Created: <strong>${formatDateTime(code.created_at)}</strong></span>
                </div>
            </div>
        `;
    }).join('');
}

// Format date (YYYY-MM-DD to readable format)
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    });
}

// Format datetime (ISO to readable format)
function formatDateTime(isoString) {
    const date = new Date(isoString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Show toast notification
function showToast(message, type = 'success') {
    toast.textContent = message;
    toast.className = 'toast show';

    if (type === 'error') {
        toast.classList.add('error');
    }

    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}
