// Risk Case Management System JavaScript

// Global state management
let riskCases = [];
let currentUser = {
    username: 'admin',
    role: 'admin',
    permissions: 'full'
};
let filteredCases = [];
let charts = {};

// Data storage key
const STORAGE_KEY = 'riskCaseManagement';

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
    setupEventListeners();
    loadSampleData();
    updateDashboard();
});

// Initialize application
function initializeApp() {
    // Load data from localStorage
    const savedData = localStorage.getItem(STORAGE_KEY);
    if (savedData) {
        try {
            const data = JSON.parse(savedData);
            riskCases = data.cases || [];
        } catch (e) {
            console.error('Error loading saved data:', e);
        }
    }
    
    // Set current user info
    document.getElementById('currentUser').textContent = currentUser.username;
    
    // Initialize tab system
    showTab('case-management');
    
    // Refresh case list
    refreshCaseList();
}

// Setup event listeners
function setupEventListeners() {
    // Tab navigation
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const tabId = this.getAttribute('data-tab');
            showTab(tabId);
        });
    });

    // Case form submission
    document.getElementById('caseForm').addEventListener('submit', handleCaseSubmission);
    
    // Form reset
    document.getElementById('resetForm').addEventListener('click', resetCaseForm);
    
    // Input methods
    document.getElementById('manualInputBtn').addEventListener('click', () => {
        document.getElementById('caseForm').style.display = 'block';
    });
    
    document.getElementById('batchImportBtn').addEventListener('click', () => {
        document.getElementById('fileInput').click();
    });
    
    document.getElementById('fileInput').addEventListener('change', handleFileImport);
    
    // Search functionality
    document.getElementById('searchBtn').addEventListener('click', performSearch);
    document.getElementById('searchKeyword').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            performSearch();
        }
    });
    
    // Advanced search toggle
    document.getElementById('advancedSearchToggle').addEventListener('click', toggleAdvancedSearch);
    document.getElementById('applyFilters').addEventListener('click', applyAdvancedFilters);
    document.getElementById('clearFilters').addEventListener('click', clearAdvancedFilters);
    
    // Case list controls
    document.getElementById('statusFilter').addEventListener('change', filterCasesByStatus);
    document.getElementById('refreshList').addEventListener('click', refreshCaseList);
    
    // Sort functionality
    document.getElementById('sortBy').addEventListener('change', sortSearchResults);
    
    // Knowledge generation
    document.getElementById('generateKnowledgeBtn').addEventListener('click', generateKnowledgeCards);
    
    // User management
    document.getElementById('addUserBtn').addEventListener('click', () => openModal('userModal'));
    document.getElementById('userForm').addEventListener('submit', handleUserSubmission);
    
    // Modal functionality
    document.querySelectorAll('.close').forEach(closeBtn => {
        closeBtn.addEventListener('click', function() {
            this.closest('.modal').style.display = 'none';
        });
    });
    
    // Logout
    document.getElementById('logoutBtn').addEventListener('click', handleLogout);
    
    // Audit log filters
    document.getElementById('filterLogsBtn').addEventListener('click', filterAuditLogs);
}

// Tab system
function showTab(tabId) {
    // Hide all tabs
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    
    // Remove active class from all tab buttons
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Show selected tab
    document.getElementById(tabId).classList.add('active');
    document.querySelector(`[data-tab="${tabId}"]`).classList.add('active');
    
    // Initialize tab-specific functionality
    if (tabId === 'analysis') {
        setTimeout(initializeCharts, 100);
    }
    
    // Log user action
    logUserAction('view', `查看了${getTabName(tabId)}页面`);
}

// Get tab name in Chinese
function getTabName(tabId) {
    const tabNames = {
        'case-management': '案例管理',
        'case-search': '案例查询',
        'analysis': '分析展示',
        'knowledge': '知识关联',
        'settings': '系统设置'
    };
    return tabNames[tabId] || tabId;
}

// Case form handling
function handleCaseSubmission(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const caseData = {
        id: generateCaseId(),
        caseType: document.getElementById('caseType').value,
        entityName: maskSensitiveData(document.getElementById('entityName').value),
        industry: document.getElementById('industry').value,
        region: document.getElementById('region').value,
        riskType: document.getElementById('riskType').value,
        occurDate: document.getElementById('occurDate').value,
        amount: parseFloat(document.getElementById('amount').value),
        riskLevel: document.getElementById('riskLevel').value,
        riskCause: document.getElementById('riskCause').value,
        treatment: document.getElementById('treatment').value,
        result: document.getElementById('result').value,
        summary: document.getElementById('summary').value,
        tags: document.getElementById('tags').value.split(',').map(tag => tag.trim()).filter(tag => tag),
        status: 'pending',
        createdBy: currentUser.username,
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString()
    };
    
    // Add case to array
    riskCases.push(caseData);
    
    // Save to localStorage
    saveData();
    
    // Refresh displays
    refreshCaseList();
    updateDashboard();
    
    // Reset form
    resetCaseForm();
    
    // Show success message
    showNotification('案例已成功提交，等待审核', 'success');
    
    // Log action
    logUserAction('create', `创建了${caseData.riskType}案例 #${caseData.id}`);
}

// Generate unique case ID
function generateCaseId() {
    const timestamp = Date.now();
    const random = Math.floor(Math.random() * 1000);
    return `${timestamp}${random}`.slice(-8);
}

// Data masking for sensitive information
function maskSensitiveData(data) {
    if (document.getElementById('enableDataMasking').checked) {
        // Simple masking - replace middle characters with asterisks
        if (data.length > 4) {
            const start = data.substring(0, 2);
            const end = data.substring(data.length - 2);
            const middle = '*'.repeat(data.length - 4);
            return start + middle + end;
        }
    }
    return data;
}

// Reset form
function resetCaseForm() {
    document.getElementById('caseForm').reset();
}

// File import handling
function handleFileImport(e) {
    const file = e.target.files[0];
    if (!file) return;
    
    const reader = new FileReader();
    reader.onload = function(event) {
        try {
            let importedData = [];
            
            if (file.name.endsWith('.csv')) {
                importedData = parseCSV(event.target.result);
            } else if (file.name.endsWith('.xlsx')) {
                // For demo purposes, show message about Excel support
                showNotification('Excel文件导入功能需要额外的库支持', 'info');
                return;
            }
            
            // Process imported data
            importedData.forEach(row => {
                if (validateImportData(row)) {
                    const caseData = mapImportDataToCase(row);
                    riskCases.push(caseData);
                }
            });
            
            saveData();
            refreshCaseList();
            updateDashboard();
            showNotification(`成功导入 ${importedData.length} 条案例`, 'success');
            
            logUserAction('import', `批量导入了 ${importedData.length} 条案例`);
            
        } catch (error) {
            console.error('Import error:', error);
            showNotification('文件导入失败，请检查文件格式', 'error');
        }
    };
    
    reader.readAsText(file);
    e.target.value = ''; // Reset file input
}

// Parse CSV data
function parseCSV(csvText) {
    const lines = csvText.split('\n');
    const headers = lines[0].split(',');
    const data = [];
    
    for (let i = 1; i < lines.length; i++) {
        if (lines[i].trim()) {
            const values = lines[i].split(',');
            const row = {};
            headers.forEach((header, index) => {
                row[header.trim()] = values[index] ? values[index].trim() : '';
            });
            data.push(row);
        }
    }
    
    return data;
}

// Validate import data
function validateImportData(row) {
    const required = ['entityName', 'riskType', 'amount', 'occurDate'];
    return required.every(field => row[field] && row[field].trim());
}

// Map import data to case object
function mapImportDataToCase(row) {
    return {
        id: generateCaseId(),
        caseType: row.caseType || 'enterprise',
        entityName: maskSensitiveData(row.entityName),
        industry: row.industry || 'other',
        region: row.region || 'other',
        riskType: row.riskType,
        occurDate: row.occurDate,
        amount: parseFloat(row.amount) || 0,
        riskLevel: row.riskLevel || 'medium',
        riskCause: row.riskCause || '',
        treatment: row.treatment || '',
        result: row.result || '',
        summary: row.summary || '',
        tags: row.tags ? row.tags.split(',').map(tag => tag.trim()) : [],
        status: 'pending',
        createdBy: currentUser.username,
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString()
    };
}

// Refresh case list display
function refreshCaseList() {
    const caseList = document.getElementById('caseList');
    const statusFilter = document.getElementById('statusFilter').value;
    
    let casesToShow = riskCases;
    if (statusFilter) {
        casesToShow = riskCases.filter(case_ => case_.status === statusFilter);
    }
    
    if (casesToShow.length === 0) {
        caseList.innerHTML = '<div class="case-item" style="grid-template-columns: 1fr; text-align: center; color: #6c757d;">暂无案例数据</div>';
        return;
    }
    
    caseList.innerHTML = casesToShow.map(case_ => `
        <div class="case-item">
            <div>
                <div class="case-title">${case_.entityName}</div>
                <div class="case-meta">${case_.riskType} | ${case_.industry}</div>
            </div>
            <div class="case-meta">${case_.occurDate}</div>
            <div class="case-meta">${case_.amount.toLocaleString()}万元</div>
            <div class="case-meta">${getRiskLevelText(case_.riskLevel)}</div>
            <div>
                <span class="case-status ${case_.status}">${getStatusText(case_.status)}</span>
            </div>
            <div class="case-actions">
                <button class="btn small" onclick="viewCaseDetail('${case_.id}')">查看</button>
                <button class="btn small" onclick="editCase('${case_.id}')">编辑</button>
                ${case_.status === 'pending' ? `<button class="btn small" onclick="approveCase('${case_.id}')">审核</button>` : ''}
            </div>
        </div>
    `).join('');
}

// Get risk level text
function getRiskLevelText(level) {
    const levels = {
        'low': '低风险',
        'medium': '中风险',
        'high': '高风险',
        'critical': '极高风险'
    };
    return levels[level] || level;
}

// Get status text
function getStatusText(status) {
    const statuses = {
        'pending': '待审核',
        'approved': '已审核',
        'rejected': '已拒绝'
    };
    return statuses[status] || status;
}

// Filter cases by status
function filterCasesByStatus() {
    refreshCaseList();
}

// Search functionality
function performSearch() {
    const keyword = document.getElementById('searchKeyword').value.trim();
    if (!keyword) {
        showNotification('请输入搜索关键词', 'warning');
        return;
    }
    
    // Perform full-text search
    const results = riskCases.filter(case_ => {
        const searchFields = [
            case_.entityName,
            case_.riskCause,
            case_.treatment,
            case_.result,
            case_.summary,
            case_.tags.join(' ')
        ].join(' ').toLowerCase();
        
        return searchFields.includes(keyword.toLowerCase());
    });
    
    displaySearchResults(results, keyword);
    
    // Find similar cases
    const similarCases = findSimilarCases(results[0]);
    if (similarCases.length > 0) {
        displaySimilarCases(similarCases);
    }
    
    logUserAction('search', `搜索关键词: ${keyword}`);
}

// Display search results
function displaySearchResults(results, keyword) {
    const resultsCount = document.getElementById('resultsCount');
    const resultsList = document.getElementById('resultsList');
    
    resultsCount.textContent = `搜索结果: ${results.length} 条`;
    
    if (results.length === 0) {
        resultsList.innerHTML = '<div style="padding: 2rem; text-align: center; color: #6c757d;">未找到相关案例</div>';
        return;
    }
    
    resultsList.innerHTML = results.map(case_ => `
        <div class="result-item" onclick="viewCaseDetail('${case_.id}')">
            <div class="result-title">${case_.entityName} - ${case_.riskType}</div>
            <div class="result-snippet">${highlightKeyword(case_.summary || case_.riskCause, keyword)}</div>
            <div class="result-meta">
                <span>${case_.industry}</span>
                <span>${case_.occurDate}</span>
                <span>${case_.amount.toLocaleString()}万元</span>
                <span>${getRiskLevelText(case_.riskLevel)}</span>
            </div>
        </div>
    `).join('');
    
    filteredCases = results;
}

// Highlight search keyword
function highlightKeyword(text, keyword) {
    if (!text || !keyword) return text;
    const regex = new RegExp(`(${keyword})`, 'gi');
    return text.replace(regex, '<mark>$1</mark>');
}

// Toggle advanced search
function toggleAdvancedSearch() {
    const advancedSearch = document.getElementById('advancedSearch');
    const isVisible = advancedSearch.style.display !== 'none';
    advancedSearch.style.display = isVisible ? 'none' : 'block';
}

// Apply advanced filters
function applyAdvancedFilters() {
    const filters = {
        industry: document.getElementById('searchIndustry').value,
        riskType: document.getElementById('searchRiskType').value,
        dateFrom: document.getElementById('searchDateFrom').value,
        dateTo: document.getElementById('searchDateTo').value,
        amountMin: parseFloat(document.getElementById('searchAmountMin').value) || 0,
        amountMax: parseFloat(document.getElementById('searchAmountMax').value) || Infinity
    };
    
    let results = riskCases.filter(case_ => {
        let match = true;
        
        if (filters.industry && case_.industry !== filters.industry) match = false;
        if (filters.riskType && case_.riskType !== filters.riskType) match = false;
        if (filters.dateFrom && case_.occurDate < filters.dateFrom) match = false;
        if (filters.dateTo && case_.occurDate > filters.dateTo) match = false;
        if (case_.amount < filters.amountMin || case_.amount > filters.amountMax) match = false;
        
        return match;
    });
    
    displaySearchResults(results, '高级筛选');
    logUserAction('filter', `应用了高级筛选条件`);
}

// Clear advanced filters
function clearAdvancedFilters() {
    document.getElementById('searchIndustry').value = '';
    document.getElementById('searchRiskType').value = '';
    document.getElementById('searchDateFrom').value = '';
    document.getElementById('searchDateTo').value = '';
    document.getElementById('searchAmountMin').value = '';
    document.getElementById('searchAmountMax').value = '';
    
    displaySearchResults(riskCases, '');
}

// Sort search results
function sortSearchResults() {
    const sortBy = document.getElementById('sortBy').value;
    const currentResults = filteredCases.length > 0 ? filteredCases : riskCases;
    
    let sortedResults = [...currentResults];
    
    switch (sortBy) {
        case 'date':
            sortedResults.sort((a, b) => new Date(b.occurDate) - new Date(a.occurDate));
            break;
        case 'amount':
            sortedResults.sort((a, b) => b.amount - a.amount);
            break;
        case 'relevance':
            // Keep current order for relevance
            break;
    }
    
    displaySearchResults(sortedResults, '');
}

// Find similar cases
function findSimilarCases(targetCase) {
    if (!targetCase) return [];
    
    const similar = riskCases.filter(case_ => {
        if (case_.id === targetCase.id) return false;
        
        let score = 0;
        if (case_.riskType === targetCase.riskType) score += 3;
        if (case_.industry === targetCase.industry) score += 2;
        if (case_.riskLevel === targetCase.riskLevel) score += 1;
        
        // Check tag similarity
        const commonTags = case_.tags.filter(tag => targetCase.tags.includes(tag));
        score += commonTags.length;
        
        return score >= 2; // Threshold for similarity
    });
    
    return similar.slice(0, 5); // Return top 5 similar cases
}

// Display similar cases
function displaySimilarCases(similarCases) {
    const similarCasesDiv = document.getElementById('similarCases');
    const similarCasesList = document.getElementById('similarCasesList');
    
    if (similarCases.length === 0) {
        similarCasesDiv.style.display = 'none';
        return;
    }
    
    similarCasesDiv.style.display = 'block';
    similarCasesList.innerHTML = similarCases.map(case_ => `
        <div class="similar-case-item" onclick="viewCaseDetail('${case_.id}')">
            <div style="font-weight: 600;">${case_.entityName}</div>
            <div style="color: #6c757d; font-size: 0.9rem;">${case_.riskType} | ${case_.industry} | ${case_.amount.toLocaleString()}万元</div>
        </div>
    `).join('');
}

// Dashboard and analytics
function updateDashboard() {
    // Update statistics
    const totalCases = riskCases.length;
    const totalAmount = riskCases.reduce((sum, case_) => sum + case_.amount, 0);
    const highRiskCases = riskCases.filter(case_ => case_.riskLevel === 'high' || case_.riskLevel === 'critical').length;
    
    const currentMonth = new Date().getMonth();
    const currentYear = new Date().getFullYear();
    const monthlyNew = riskCases.filter(case_ => {
        const caseDate = new Date(case_.createdAt);
        return caseDate.getMonth() === currentMonth && caseDate.getFullYear() === currentYear;
    }).length;
    
    document.getElementById('totalCases').textContent = totalCases.toLocaleString();
    document.getElementById('totalAmount').textContent = totalAmount.toLocaleString() + '万元';
    document.getElementById('highRiskCases').textContent = highRiskCases.toLocaleString();
    document.getElementById('monthlyNew').textContent = monthlyNew.toLocaleString();
}

// Initialize charts
function initializeCharts() {
    initializeRiskTypeChart();
    initializeIndustryChart();
    initializeTrendChart();
    initializeRegionChart();
}

// Initialize risk type chart
function initializeRiskTypeChart() {
    const ctx = document.getElementById('riskTypeChart');
    if (!ctx) return;
    
    const riskTypeData = {};
    riskCases.forEach(case_ => {
        riskTypeData[case_.riskType] = (riskTypeData[case_.riskType] || 0) + 1;
    });
    
    const riskTypeLabels = {
        'credit': '信用风险',
        'market': '市场风险',
        'operational': '操作风险',
        'compliance': '合规风险',
        'liquidity': '流动性风险',
        'reputation': '声誉风险'
    };
    
    if (charts.riskType) {
        charts.riskType.destroy();
    }
    
    charts.riskType = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: Object.keys(riskTypeData).map(key => riskTypeLabels[key] || key),
            datasets: [{
                data: Object.values(riskTypeData),
                backgroundColor: [
                    '#FF6384',
                    '#36A2EB',
                    '#FFCE56',
                    '#4BC0C0',
                    '#9966FF',
                    '#FF9F40'
                ]
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            }
        }
    });
}

// Initialize industry chart
function initializeIndustryChart() {
    const ctx = document.getElementById('industryChart');
    if (!ctx) return;
    
    const industryData = {};
    riskCases.forEach(case_ => {
        industryData[case_.industry] = (industryData[case_.industry] || 0) + 1;
    });
    
    const industryLabels = {
        'finance': '金融业',
        'manufacturing': '制造业',
        'retail': '零售业',
        'technology': '科技业',
        'real-estate': '房地产',
        'other': '其他'
    };
    
    if (charts.industry) {
        charts.industry.destroy();
    }
    
    charts.industry = new Chart(ctx, {
        type: 'pie',
        data: {
            labels: Object.keys(industryData).map(key => industryLabels[key] || key),
            datasets: [{
                data: Object.values(industryData),
                backgroundColor: [
                    '#FF6384',
                    '#36A2EB',
                    '#FFCE56',
                    '#4BC0C0',
                    '#9966FF',
                    '#FF9F40'
                ]
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            }
        }
    });
}

// Initialize trend chart
function initializeTrendChart() {
    const trendChart = document.getElementById('trendChart');
    if (!trendChart) return;
    
    // Group cases by month
    const monthlyData = {};
    riskCases.forEach(case_ => {
        const date = new Date(case_.occurDate);
        const monthKey = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`;
        monthlyData[monthKey] = (monthlyData[monthKey] || 0) + 1;
    });
    
    const sortedMonths = Object.keys(monthlyData).sort();
    const trendData = sortedMonths.map(month => ({
        month: month,
        count: monthlyData[month]
    }));
    
    if (charts.trend) {
        charts.trend.dispose();
    }
    
    charts.trend = echarts.init(trendChart);
    
    const option = {
        title: {
            text: '风险事件月度趋势',
            left: 'center'
        },
        tooltip: {
            trigger: 'axis'
        },
        xAxis: {
            type: 'category',
            data: trendData.map(item => item.month)
        },
        yAxis: {
            type: 'value'
        },
        series: [{
            data: trendData.map(item => item.count),
            type: 'line',
            smooth: true,
            areaStyle: {
                opacity: 0.3
            }
        }]
    };
    
    charts.trend.setOption(option);
}

// Initialize region chart
function initializeRegionChart() {
    const regionChart = document.getElementById('regionChart');
    if (!regionChart) return;
    
    const regionData = {};
    riskCases.forEach(case_ => {
        regionData[case_.region] = (regionData[case_.region] || 0) + 1;
    });
    
    const regionLabels = {
        'beijing': '北京',
        'shanghai': '上海',
        'guangzhou': '广州',
        'shenzhen': '深圳',
        'other': '其他'
    };
    
    if (charts.region) {
        charts.region.dispose();
    }
    
    charts.region = echarts.init(regionChart);
    
    const option = {
        title: {
            text: '地区分布',
            left: 'center'
        },
        tooltip: {
            trigger: 'item'
        },
        series: [{
            type: 'pie',
            radius: '60%',
            data: Object.keys(regionData).map(key => ({
                name: regionLabels[key] || key,
                value: regionData[key]
            })),
            emphasis: {
                itemStyle: {
                    shadowBlur: 10,
                    shadowOffsetX: 0,
                    shadowColor: 'rgba(0, 0, 0, 0.5)'
                }
            }
        }]
    };
    
    charts.region.setOption(option);
}

// Knowledge management
function generateKnowledgeCards() {
    const knowledgeCards = document.getElementById('knowledgeCards');
    
    // Analyze cases to generate knowledge
    const knowledge = analyzeRiskPatterns();
    
    knowledgeCards.innerHTML = knowledge.map(item => `
        <div class="knowledge-card">
            <h4>${item.title}</h4>
            <p>${item.content}</p>
        </div>
    `).join('');
    
    showNotification('知识卡片已生成', 'success');
    logUserAction('generate', '生成了知识卡片');
}

// Analyze risk patterns
function analyzeRiskPatterns() {
    const knowledge = [];
    
    // Risk type analysis
    const riskTypeCount = {};
    riskCases.forEach(case_ => {
        riskTypeCount[case_.riskType] = (riskTypeCount[case_.riskType] || 0) + 1;
    });
    
    const mostCommonRisk = Object.keys(riskTypeCount).reduce((a, b) => 
        riskTypeCount[a] > riskTypeCount[b] ? a : b
    );
    
    knowledge.push({
        title: '主要风险类型',
        content: `当前最常见的风险类型是${getRiskTypeText(mostCommonRisk)}，占总案例的${Math.round(riskTypeCount[mostCommonRisk] / riskCases.length * 100)}%。建议加强对此类风险的防控措施。`
    });
    
    // Industry analysis
    const industryRisks = {};
    riskCases.forEach(case_ => {
        if (!industryRisks[case_.industry]) {
            industryRisks[case_.industry] = {};
        }
        industryRisks[case_.industry][case_.riskType] = (industryRisks[case_.industry][case_.riskType] || 0) + 1;
    });
    
    Object.keys(industryRisks).forEach(industry => {
        const topRisk = Object.keys(industryRisks[industry]).reduce((a, b) => 
            industryRisks[industry][a] > industryRisks[industry][b] ? a : b
        );
        
        knowledge.push({
            title: `${getIndustryText(industry)}风险特征`,
            content: `${getIndustryText(industry)}最容易发生${getRiskTypeText(topRisk)}，建议重点关注相关风险指标。`
        });
    });
    
    // Amount analysis
    const avgAmount = riskCases.reduce((sum, case_) => sum + case_.amount, 0) / riskCases.length;
    knowledge.push({
        title: '金额分析',
        content: `平均涉案金额为${avgAmount.toFixed(2)}万元。超过此金额的案例需要特别关注。`
    });
    
    return knowledge;
}

// Get risk type text
function getRiskTypeText(type) {
    const types = {
        'credit': '信用风险',
        'market': '市场风险',
        'operational': '操作风险',
        'compliance': '合规风险',
        'liquidity': '流动性风险',
        'reputation': '声誉风险'
    };
    return types[type] || type;
}

// Get industry text
function getIndustryText(industry) {
    const industries = {
        'finance': '金融业',
        'manufacturing': '制造业',
        'retail': '零售业',
        'technology': '科技业',
        'real-estate': '房地产业',
        'other': '其他行业'
    };
    return industries[industry] || industry;
}

// Case detail modal
function viewCaseDetail(caseId) {
    const case_ = riskCases.find(c => c.id === caseId);
    if (!case_) return;
    
    const caseDetails = document.getElementById('caseDetails');
    caseDetails.innerHTML = `
        <div class="form-grid">
            <div class="form-section">
                <h3>基本信息</h3>
                <p><strong>案例ID:</strong> ${case_.id}</p>
                <p><strong>类型:</strong> ${case_.caseType === 'enterprise' ? '企业' : '个人'}</p>
                <p><strong>名称:</strong> ${case_.entityName}</p>
                <p><strong>行业:</strong> ${getIndustryText(case_.industry)}</p>
                <p><strong>地区:</strong> ${case_.region}</p>
            </div>
            <div class="form-section">
                <h3>风险信息</h3>
                <p><strong>风险类型:</strong> ${getRiskTypeText(case_.riskType)}</p>
                <p><strong>发生时间:</strong> ${case_.occurDate}</p>
                <p><strong>涉案金额:</strong> ${case_.amount.toLocaleString()}万元</p>
                <p><strong>风险等级:</strong> ${getRiskLevelText(case_.riskLevel)}</p>
                <p><strong>状态:</strong> ${getStatusText(case_.status)}</p>
            </div>
            <div class="form-section full-width">
                <h3>详细信息</h3>
                <p><strong>风险成因:</strong><br>${case_.riskCause}</p>
                <p><strong>处理措施:</strong><br>${case_.treatment}</p>
                <p><strong>处理结果:</strong><br>${case_.result}</p>
                <p><strong>经验总结:</strong><br>${case_.summary}</p>
                <p><strong>标签:</strong> ${case_.tags.join(', ')}</p>
            </div>
        </div>
    `;
    
    openModal('caseModal');
    logUserAction('view', `查看了案例详情 #${caseId}`);
}

// Edit case
function editCase(caseId) {
    const case_ = riskCases.find(c => c.id === caseId);
    if (!case_) return;
    
    // Populate form with case data
    document.getElementById('caseType').value = case_.caseType;
    document.getElementById('entityName').value = case_.entityName;
    document.getElementById('industry').value = case_.industry;
    document.getElementById('region').value = case_.region;
    document.getElementById('riskType').value = case_.riskType;
    document.getElementById('occurDate').value = case_.occurDate;
    document.getElementById('amount').value = case_.amount;
    document.getElementById('riskLevel').value = case_.riskLevel;
    document.getElementById('riskCause').value = case_.riskCause;
    document.getElementById('treatment').value = case_.treatment;
    document.getElementById('result').value = case_.result;
    document.getElementById('summary').value = case_.summary;
    document.getElementById('tags').value = case_.tags.join(', ');
    
    // Switch to case management tab
    showTab('case-management');
    
    // Add edit mode indicator
    const form = document.getElementById('caseForm');
    form.setAttribute('data-edit-id', caseId);
    
    logUserAction('edit', `开始编辑案例 #${caseId}`);
}

// Approve case
function approveCase(caseId) {
    const case_ = riskCases.find(c => c.id === caseId);
    if (!case_) return;
    
    case_.status = 'approved';
    case_.updatedAt = new Date().toISOString();
    
    saveData();
    refreshCaseList();
    updateDashboard();
    
    showNotification('案例已审核通过', 'success');
    logUserAction('approve', `审核通过了案例 #${caseId}`);
}

// User management
function handleUserSubmission(e) {
    e.preventDefault();
    
    const userData = {
        username: document.getElementById('username').value,
        role: document.getElementById('userRole').value,
        permission: document.getElementById('userPermission').value,
        status: 'active',
        createdAt: new Date().toISOString()
    };
    
    // Add to user table (in a real app, this would save to database)
    addUserToTable(userData);
    
    closeModal('userModal');
    document.getElementById('userForm').reset();
    
    showNotification('用户已成功添加', 'success');
    logUserAction('create', `添加了用户 ${userData.username}`);
}

// Add user to table
function addUserToTable(userData) {
    const tbody = document.getElementById('userTableBody');
    const row = document.createElement('tr');
    
    row.innerHTML = `
        <td>${userData.username}</td>
        <td>${getRoleText(userData.role)}</td>
        <td>${getPermissionText(userData.permission)}</td>
        <td>活跃</td>
        <td>
            <button class="btn small">编辑</button>
            <button class="btn small danger">禁用</button>
        </td>
    `;
    
    tbody.appendChild(row);
}

// Get role text
function getRoleText(role) {
    const roles = {
        'admin': '系统管理员',
        'analyst': '风险分析师',
        'viewer': '查看者'
    };
    return roles[role] || role;
}

// Get permission text
function getPermissionText(permission) {
    const permissions = {
        'full': '完全权限',
        'read-write': '读写权限',
        'read-only': '只读权限'
    };
    return permissions[permission] || permission;
}

// Audit log management
function logUserAction(action, detail) {
    if (!document.getElementById('enableAuditLog').checked) return;
    
    const logEntry = {
        timestamp: new Date().toISOString(),
        user: currentUser.username,
        action: action,
        detail: detail
    };
    
    // Add to audit log display
    addAuditLogEntry(logEntry);
}

// Add audit log entry
function addAuditLogEntry(logEntry) {
    const auditLogList = document.getElementById('auditLogList');
    const entryDiv = document.createElement('div');
    entryDiv.className = 'log-entry';
    
    const actionText = {
        'create': '新建',
        'edit': '编辑',
        'view': '查看',
        'delete': '删除',
        'approve': '审核',
        'search': '搜索',
        'filter': '筛选',
        'import': '导入',
        'generate': '生成'
    };
    
    entryDiv.innerHTML = `
        <span class="log-time">${new Date(logEntry.timestamp).toLocaleString()}</span>
        <span class="log-user">${logEntry.user}</span>
        <span class="log-action">${actionText[logEntry.action] || logEntry.action}</span>
        <span class="log-detail">${logEntry.detail}</span>
    `;
    
    auditLogList.insertBefore(entryDiv, auditLogList.firstChild);
    
    // Keep only recent 100 entries
    const entries = auditLogList.querySelectorAll('.log-entry');
    if (entries.length > 100) {
        entries[entries.length - 1].remove();
    }
}

// Filter audit logs
function filterAuditLogs() {
    const userFilter = document.getElementById('logUserFilter').value;
    const actionFilter = document.getElementById('logActionFilter').value;
    
    const entries = document.querySelectorAll('.log-entry');
    
    entries.forEach(entry => {
        const user = entry.querySelector('.log-user').textContent;
        const action = entry.querySelector('.log-action').textContent;
        
        let show = true;
        if (userFilter && user !== userFilter) show = false;
        if (actionFilter && !action.includes(actionFilter)) show = false;
        
        entry.style.display = show ? 'grid' : 'none';
    });
}

// Modal management
function openModal(modalId) {
    document.getElementById(modalId).style.display = 'block';
}

function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
}

// Notification system
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 1rem 1.5rem;
        background: ${type === 'success' ? '#d4edda' : type === 'error' ? '#f8d7da' : type === 'warning' ? '#fff3cd' : '#d1ecf1'};
        color: ${type === 'success' ? '#155724' : type === 'error' ? '#721c24' : type === 'warning' ? '#856404' : '#0c5460'};
        border: 1px solid ${type === 'success' ? '#c3e6cb' : type === 'error' ? '#f5c6cb' : type === 'warning' ? '#ffeaa7' : '#bee5eb'};
        border-radius: 4px;
        z-index: 1001;
        animation: slideInRight 0.3s ease;
        max-width: 300px;
    `;
    notification.textContent = message;
    
    document.body.appendChild(notification);
    
    // Auto remove after 3 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.remove();
        }
    }, 3000);
}

// Data persistence
function saveData() {
    const data = {
        cases: riskCases,
        timestamp: new Date().toISOString()
    };
    
    try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(data));
    } catch (e) {
        console.error('Error saving data:', e);
        showNotification('数据保存失败', 'error');
    }
}

// Load sample data for demonstration
function loadSampleData() {
    if (riskCases.length > 0) return; // Don't load if data already exists
    
    const sampleCases = [
        {
            id: '00001001',
            caseType: 'enterprise',
            entityName: '某制造有限公司',
            industry: 'manufacturing',
            region: 'beijing',
            riskType: 'credit',
            occurDate: '2024-01-15',
            amount: 500,
            riskLevel: 'high',
            riskCause: '企业资金链断裂，无法偿还银行贷款',
            treatment: '启动风险处置程序，要求企业提供担保',
            result: '通过资产抵押方式部分收回损失',
            summary: '应加强对制造业企业的财务监控，定期评估资金链状况',
            tags: ['资金链', '制造业', '银行贷款'],
            status: 'approved',
            createdBy: 'admin',
            createdAt: '2024-01-15T10:30:00Z',
            updatedAt: '2024-01-15T11:00:00Z'
        },
        {
            id: '00001002',
            caseType: 'enterprise',
            entityName: '某科技股份公司',
            industry: 'technology',
            region: 'shanghai',
            riskType: 'market',
            occurDate: '2024-01-20',
            amount: 800,
            riskLevel: 'medium',
            riskCause: '市场价格波动导致投资损失',
            treatment: '调整投资策略，降低风险敞口',
            result: '及时止损，避免更大损失',
            summary: '建议建立更完善的市场风险预警机制',
            tags: ['市场波动', '投资损失', '科技行业'],
            status: 'approved',
            createdBy: 'analyst',
            createdAt: '2024-01-20T14:20:00Z',
            updatedAt: '2024-01-20T14:50:00Z'
        },
        {
            id: '00001003',
            caseType: 'individual',
            entityName: '张某某',
            industry: 'finance',
            region: 'guangzhou',
            riskType: 'operational',
            occurDate: '2024-01-25',
            amount: 200,
            riskLevel: 'low',
            riskCause: '操作失误导致的账务差错',
            treatment: '立即纠正错误，完善操作流程',
            result: '已完成整改，建立双重核查机制',
            summary: '需要加强员工培训，提高操作规范性',
            tags: ['操作风险', '员工培训', '流程完善'],
            status: 'approved',
            createdBy: 'admin',
            createdAt: '2024-01-25T09:15:00Z',
            updatedAt: '2024-01-25T10:00:00Z'
        }
    ];
    
    riskCases = sampleCases;
    saveData();
}

// Logout functionality
function handleLogout() {
    if (confirm('确定要退出系统吗？')) {
        // In a real app, this would clear session and redirect to login
        showNotification('已安全退出系统', 'info');
        logUserAction('logout', '用户退出系统');
        
        // Reset to initial state
        setTimeout(() => {
            location.reload();
        }, 1000);
    }
}

// Window resize handler for charts
window.addEventListener('resize', function() {
    if (charts.trend && charts.trend.resize) {
        charts.trend.resize();
    }
    if (charts.region && charts.region.resize) {
        charts.region.resize();
    }
});

// Export functionality (for future enhancement)
function exportData(format) {
    // This would implement data export functionality
    showNotification(`数据导出功能正在开发中`, 'info');
}

// Print functionality (for future enhancement)
function printReport() {
    // This would implement report printing functionality
    showNotification(`报告打印功能正在开发中`, 'info');
}
