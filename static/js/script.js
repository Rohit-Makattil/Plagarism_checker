// Frontend JavaScript - With History & Restart Features

let file1Data = null;
let file2Data = null;
let file1Path = null;
let file2Path = null;
let analysisHistory = [];

// Load history from localStorage
function loadHistory() {
    const saved = localStorage.getItem('plagiarismHistory');
    if (saved) {
        analysisHistory = JSON.parse(saved);
        console.log(`📜 Loaded ${analysisHistory.length} previous analyses`);
    }
}

// Save history to localStorage
function saveHistory() {
    localStorage.setItem('plagiarismHistory', JSON.stringify(analysisHistory));
}

document.addEventListener('DOMContentLoaded', function() {
    console.log("🚀 Initializing Plagiarism Checker Pro...");
    loadHistory();
    setupFileUploads();
    setupDragAndDrop();
    setupAnalyzeButton();
    setupImproveButton();
    setupRewriteButton();
    setupHistoryButton();
    setupRestartButton();
});

// ========== FILE UPLOAD ==========

function setupFileUploads() {
    const file1Input = document.getElementById('file1');
    const file2Input = document.getElementById('file2');
    
    if (file1Input) file1Input.addEventListener('change', (e) => handleFileSelect(e, 1));
    if (file2Input) file2Input.addEventListener('change', (e) => handleFileSelect(e, 2));
}

async function handleFileSelect(event, fileNum) {
    const file = event.target.files[0];
    if (!file) return;
    
    console.log(`📁 File ${fileNum} selected: ${file.name}`);
    document.getElementById(`file${fileNum}Name`).textContent = `✓ ${file.name}`;
    
    if (fileNum === 1) {
        file1Data = file;
    } else {
        file2Data = file;
    }
    
    checkBothFilesSelected();
}

// ========== DRAG AND DROP ==========

function setupDragAndDrop() {
    ['dropZone1', 'dropZone2'].forEach((zoneId, index) => {
        const zone = document.getElementById(zoneId);
        const fileNum = index + 1;
        
        zone.addEventListener('dragover', (e) => {
            e.preventDefault();
            zone.classList.add('drag-over');
        });
        
        zone.addEventListener('dragleave', () => {
            zone.classList.remove('drag-over');
        });
        
        zone.addEventListener('drop', async (e) => {
            e.preventDefault();
            zone.classList.remove('drag-over');
            
            const file = e.dataTransfer.files[0];
            if (file) {
                document.getElementById(`file${fileNum}Name`).textContent = `✓ ${file.name}`;
                
                if (fileNum === 1) {
                    file1Data = file;
                } else {
                    file2Data = file;
                }
                
                checkBothFilesSelected();
            }
        });
        
        zone.addEventListener('click', () => {
            document.getElementById(`file${fileNum}`).click();
        });
    });
}

function checkBothFilesSelected() {
    const analyzeBtn = document.getElementById('analyzeBtn');
    if (file1Data && file2Data) {
        analyzeBtn.disabled = false;
        console.log("✅ Both files selected");
    }
}

// ========== ANALYZE ==========

function setupAnalyzeButton() {
    const analyzeBtn = document.getElementById('analyzeBtn');
    analyzeBtn.addEventListener('click', startAnalysis);
}

async function startAnalysis() {
    if (!file1Data || !file2Data) {
        showNotification('Please select both files', 'error');
        return;
    }
    
    const progressSection = document.getElementById('progressSection');
    const resultsSection = document.getElementById('resultsSection');
    const analyzeBtn = document.getElementById('analyzeBtn');
    
    progressSection.classList.remove('hidden');
    resultsSection.classList.add('hidden');
    analyzeBtn.disabled = true;
    
    const uploadFormData = new FormData();
    uploadFormData.append('file1', file1Data);
    uploadFormData.append('file2', file2Data);
    
    try {
        console.log("📤 Uploading files...");
        
        const uploadResponse = await fetch('/upload', {
            method: 'POST',
            body: uploadFormData
        });
        
        if (!uploadResponse.ok) {
            throw new Error(`Upload failed: ${uploadResponse.status}`);
        }
        
        const uploadResult = await uploadResponse.json();
        
        if (uploadResult.status !== 'success') {
            throw new Error(uploadResult.detail || 'Upload failed');
        }
        
        file1Path = uploadResult.file1;
        file2Path = uploadResult.file2;
        console.log("✅ Files uploaded");
        
        const progressInterval = startProgressMonitoring();
        
        const analyzeFormData = new FormData();
        analyzeFormData.append('file1_path', file1Path);
        analyzeFormData.append('file2_path', file2Path);
        
        console.log("🧮 Starting analysis...");
        
        const analysisResponse = await fetch('/analyze', {
            method: 'POST',
            body: analyzeFormData
        });
        
        if (!analysisResponse.ok) {
            throw new Error(`Analysis failed: ${analysisResponse.status}`);
        }
        
        const result = await analysisResponse.json();
        console.log("Analysis result:", result);
        
        clearInterval(progressInterval);
        
        if (result.status === 'success') {
            progressSection.classList.add('hidden');
            displayResults(result);
            
            // Save to history
            addToHistory({
                timestamp: new Date().toLocaleString(),
                file1Name: file1Data.name,
                file2Name: file2Data.name,
                similarity: result.similarity_score,
                lang1: result.lang1,
                lang2: result.lang2,
                sentiment1: result.sentiment1.sentiment,
                sentiment2: result.sentiment2.sentiment
            });
            
            showNotification('✅ Analysis complete!', 'success');
        } else {
            throw new Error(result.detail || 'Analysis failed');
        }
    } catch (error) {
        console.error('Error:', error);
        showNotification('❌ ' + error.message, 'error');
        progressSection.classList.add('hidden');
    } finally {
        analyzeBtn.disabled = false;
    }
}

// ========== HISTORY MANAGEMENT ==========

function addToHistory(analysisData) {
    analysisHistory.push(analysisData);
    
    // Keep only last 50 analyses
    if (analysisHistory.length > 50) {
        analysisHistory.shift();
    }
    
    saveHistory();
    console.log(`📜 Added to history. Total: ${analysisHistory.length}`);
}

function setupHistoryButton() {
    const historyBtn = document.getElementById('historyBtn');
    if (historyBtn) {
        historyBtn.addEventListener('click', showHistory);
    }
}

function showHistory() {
    if (analysisHistory.length === 0) {
        showNotification('No analysis history yet', 'error');
        return;
    }
    
    // Create modal
    const modal = document.createElement('div');
    modal.className = 'fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50';
    modal.id = 'historyModal';
    
    const content = document.createElement('div');
    content.className = 'bg-white rounded-2xl shadow-2xl p-8 max-w-2xl max-h-[80vh] overflow-y-auto';
    
    let historyHTML = `
        <div class="flex justify-between items-center mb-6">
            <h2 class="text-2xl font-bold text-slate-800">📜 Analysis History</h2>
            <button onclick="document.getElementById('historyModal').remove()" class="text-slate-600 hover:text-slate-800 text-2xl">×</button>
        </div>
        
        <div class="space-y-4">
    `;
    
    analysisHistory.slice().reverse().forEach((item, index) => {
        const bgColor = item.similarity > 70 ? 'bg-red-50' : item.similarity > 40 ? 'bg-yellow-50' : 'bg-green-50';
        const borderColor = item.similarity > 70 ? 'border-red-200' : item.similarity > 40 ? 'border-yellow-200' : 'border-green-200';
        
        historyHTML += `
            <div class="p-4 rounded-lg border ${bgColor} ${borderColor}">
                <div class="flex justify-between items-start mb-2">
                    <div>
                        <p class="font-semibold text-slate-800">${item.file1Name} vs ${item.file2Name}</p>
                        <p class="text-xs text-slate-600">${item.timestamp}</p>
                    </div>
                    <span class="px-3 py-1 bg-blue-100 text-blue-700 rounded-full font-bold text-lg">${item.similarity}%</span>
                </div>
                <div class="grid grid-cols-2 gap-2 text-xs text-slate-600">
                    <p>Doc1: ${item.lang1.toUpperCase()} - ${item.sentiment1}</p>
                    <p>Doc2: ${item.lang2.toUpperCase()} - ${item.sentiment2}</p>
                </div>
            </div>
        `;
    });
    
    historyHTML += `
        </div>
        
        <div class="mt-6 pt-4 border-t border-slate-200">
            <button onclick="clearAllHistory()" class="w-full px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-all font-medium">
                <i class="fas fa-trash mr-2"></i>Clear All History
            </button>
        </div>
    `;
    
    content.innerHTML = historyHTML;
    modal.appendChild(content);
    document.body.appendChild(modal);
    
    // Close on background click
    modal.addEventListener('click', (e) => {
        if (e.target === modal) {
            modal.remove();
        }
    });
}

function clearAllHistory() {
    if (confirm('Are you sure you want to clear all history?')) {
        analysisHistory = [];
        saveHistory();
        document.getElementById('historyModal').remove();
        showNotification('✅ History cleared!', 'success');
    }
}

// ========== RESTART BUTTON ==========

function setupRestartButton() {
    const restartBtn = document.getElementById('restartBtn');
    if (restartBtn) {
        restartBtn.addEventListener('click', restartApplication);
    }
}

function restartApplication() {
    // Reset file data
    file1Data = null;
    file2Data = null;
    file1Path = null;
    file2Path = null;
    
    // Reset UI
    document.getElementById('file1').value = '';
    document.getElementById('file2').value = '';
    document.getElementById('file1Name').textContent = '';
    document.getElementById('file2Name').textContent = '';
    
    // Hide sections
    document.getElementById('resultsSection').classList.add('hidden');
    document.getElementById('progressSection').classList.add('hidden');
    
    // Clear tool sections
    document.getElementById('textToImprove').value = '';
    document.getElementById('improvedText').classList.add('hidden');
    
    document.getElementById('textToRewrite').value = '';
    document.getElementById('rewrittenText').classList.add('hidden');
    
    // Disable button
    document.getElementById('analyzeBtn').disabled = true;
    
    // Scroll to top
    window.scrollTo({ top: 0, behavior: 'smooth' });
    
    showNotification('🔄 Ready to check another pair of documents!', 'success');
}

// ========== PROGRESS BAR ==========

function startProgressMonitoring() {
    let progress = 0;
    const progressBar = document.getElementById('progressBar');
    const progressStatus = document.getElementById('progressStatus');
    
    const statuses = [
        'Uploading files...',
        'Extracting text...',
        'Detecting languages...',
        'Translating content...',
        'Calculating similarity...',
        'Analyzing sentiment...',
        'Extracting entities...',
        'Summarizing documents...',
        'Generating visualizations...',
        'Finalizing results...'
    ];
    
    return setInterval(() => {
        progress += Math.random() * 3;
        if (progress > 95) progress = 95;
        
        progressBar.style.width = progress + '%';
        
        const statusIndex = Math.floor((progress / 100) * (statuses.length - 1));
        progressStatus.textContent = statuses[statusIndex];
    }, 400);
}

// ========== DISPLAY RESULTS ==========

function displayResults(result) {
    const resultsSection = document.getElementById('resultsSection');
    resultsSection.classList.remove('hidden');
    
    setTimeout(() => {
        resultsSection.scrollIntoView({ behavior: 'smooth' });
    }, 100);
    
    // Similarity Score with Circle
    const similarityScore = result.similarity_score;
    const scoreElement = document.getElementById('similarityScore');
    scoreElement.textContent = similarityScore + '%';
    
    const circumference = 2 * Math.PI * 54;
    const offset = circumference - (similarityScore / 100) * circumference;
    document.getElementById('similarityCircle').style.strokeDashoffset = offset;
    
    // Languages
    document.getElementById('lang1').textContent = result.lang1.toUpperCase();
    document.getElementById('lang2').textContent = result.lang2.toUpperCase();
    
    // Sentiment
    displaySentiment(result.sentiment1, 'sentiment1');
    displaySentiment(result.sentiment2, 'sentiment2');
    
    // Histogram
    const histImg = document.getElementById('histogramImg');
    histImg.src = result.histogram + '?t=' + Date.now();
    
    // Entities
    displayEntities(result.entities1, 'entities1');
    displayEntities(result.entities2, 'entities2');
    
    // Summaries
    document.getElementById('summary1').textContent = result.summary1;
    document.getElementById('summary2').textContent = result.summary2;
    
    console.log("✅ Results displayed");
}

function displaySentiment(sentiment, elementId) {
    document.getElementById(`${elementId}-emoji`).textContent = sentiment.emoji;
    document.getElementById(`${elementId}-text`).textContent = sentiment.sentiment;
}

function displayEntities(entities, elementId) {
    const container = document.getElementById(elementId);
    container.innerHTML = '';
    
    if (!entities || Object.keys(entities).length === 0) {
        container.innerHTML = '<p class="text-slate-500 text-sm">No entities found</p>';
        return;
    }
    
    for (const [type, values] of Object.entries(entities)) {
        const entityDiv = document.createElement('div');
        entityDiv.className = 'mb-3';
        
        const typeLabel = document.createElement('p');
        typeLabel.className = 'text-xs font-semibold text-slate-600 mb-2 uppercase tracking-wider';
        typeLabel.textContent = type;
        
        const valuesList = document.createElement('div');
        valuesList.className = 'flex flex-wrap gap-2';
        
        values.forEach(value => {
            const badge = document.createElement('span');
            badge.className = 'bg-blue-100 text-blue-700 px-3 py-1 rounded-full text-xs font-medium';
            badge.textContent = value;
            valuesList.appendChild(badge);
        });
        
        entityDiv.appendChild(typeLabel);
        entityDiv.appendChild(valuesList);
        container.appendChild(entityDiv);
    }
}

// ========== AI WRITING ASSISTANT ==========

function setupImproveButton() {
    const improveBtn = document.getElementById('improveBtn');
    if (improveBtn) {
        improveBtn.addEventListener('click', improveText);
    }
}

async function improveText() {
    const textInput = document.getElementById('textToImprove');
    const text = textInput.value.trim();
    
    if (!text) {
        showNotification('Please enter text to improve', 'error');
        return;
    }
    
    const improveBtn = document.getElementById('improveBtn');
    improveBtn.disabled = true;
    improveBtn.innerHTML = '<i class="fas fa-spinner fa-spin mr-2"></i>Improving...';
    
    const formData = new FormData();
    formData.append('text', text);
    
    try {
        const response = await fetch('/improve', {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            throw new Error(`Failed: ${response.status}`);
        }
        
        const result = await response.json();
        
        if (result.status === 'success') {
            const improvedDiv = document.getElementById('improvedText');
            improvedDiv.querySelector('p').textContent = result.improved;
            improvedDiv.classList.remove('hidden');
            showNotification('✅ Text improved!', 'success');
        } else {
            throw new Error('Improvement failed');
        }
    } catch (error) {
        console.error('Error:', error);
        showNotification('❌ ' + error.message, 'error');
    } finally {
        improveBtn.disabled = false;
        improveBtn.innerHTML = '<i class="fas fa-sparkles mr-2"></i>Improve Writing';
    }
}

// ========== AI REWRITER ==========

function setupRewriteButton() {
    const rewriteBtn = document.getElementById('rewriteBtn');
    if (rewriteBtn) {
        rewriteBtn.addEventListener('click', rewriteText);
    }
}

async function rewriteText() {
    const textInput = document.getElementById('textToRewrite');
    const text = textInput.value.trim();
    
    if (!text) {
        showNotification('Please enter text to rewrite', 'error');
        return;
    }
    
    const rewriteBtn = document.getElementById('rewriteBtn');
    rewriteBtn.disabled = true;
    rewriteBtn.innerHTML = '<i class="fas fa-spinner fa-spin mr-2"></i>Rewriting...';
    
    const formData = new FormData();
    formData.append('text', text);
    
    try {
        const response = await fetch('/rewrite', {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            throw new Error(`Failed: ${response.status}`);
        }
        
        const result = await response.json();
        
        if (result.status === 'success') {
            const rewrittenDiv = document.getElementById('rewrittenText');
            rewrittenDiv.querySelector('p').textContent = result.rewritten;
            rewrittenDiv.classList.remove('hidden');
            showNotification('✅ Text rewritten!', 'success');
        } else {
            throw new Error('Rewrite failed');
        }
    } catch (error) {
        console.error('Error:', error);
        showNotification('❌ ' + error.message, 'error');
    } finally {
        rewriteBtn.disabled = false;
        rewriteBtn.innerHTML = '<i class="fas fa-redo mr-2"></i>Rewrite Text';
    }
}

// ========== NOTIFICATIONS ==========

function showNotification(message, type) {
    const notification = document.createElement('div');
    notification.className = `fixed top-4 right-4 px-6 py-3 rounded-lg shadow-lg z-50 animate-slide-in font-medium text-sm`;
    
    if (type === 'success') {
        notification.className += ' bg-green-500 text-white';
    } else if (type === 'error') {
        notification.className += ' bg-red-500 text-white';
    } else {
        notification.className += ' bg-yellow-500 text-white';
    }
    
    notification.textContent = message;
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.remove();
    }, 4000);
}
