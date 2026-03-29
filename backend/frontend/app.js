// API Configuration - use relative URL if served from same origin
const isLocalFile = window.location.protocol === 'file:';
const API_BASE_URL = isLocalFile
    ? 'http://127.0.0.1:8000/api'
    : '/api';

console.log('API Base URL:', API_BASE_URL);

// State
let currentData = null;
let currentUser = null;

// Translations
const translations = {
    en: {
        app: {
            title: "AI Personal Finance Agent"
        },
        nav: {
            dashboard: "Dashboard",
            transactions: "Transactions",
            insights: "Insights",
            security: "Security",
            budget: "Budget",
            splits: "Split Expenses"
        },
        risk: "Risk: Low",
        dashboard: {
            totalIncome: "Total Income",
            totalSpent: "Total Spent",
            netFlow: "Net Flow",
            vsLastMonth: "vs Last Month",
            spendingByCategory: "Spending by Category",
            upcomingExpenses: "Upcoming Expenses",
            recentTransactions: "Recent Transactions",
            alerts: "Alerts & Anomalies",
            noUpcoming: "No upcoming expenses",
            noTransactions: "No transactions yet",
            noAlerts: "No alerts at the moment"
        },
        transactions: {
            addTransaction: "Add Transaction",
            date: "Date",
            type: "Type",
            expense: "Expense",
            income: "Income",
            merchant: "Merchant / Description",
            merchantPlaceholder: "e.g., Starbucks, Amazon, Salary",
            category: "Category",
            selectCategory: "Select category...",
            amount: "Amount",
            reset: "Reset",
            importCSV: "Import from CSV",
            uploadCSV: "Click to upload CSV file",
            dragDrop: "or drag and drop",
            downloadTemplate: "Download Template",
            dataManagement: "Data Management",
            clearAll: "Clear All Data",
            allTransactions: "All Transactions",
            transactions: "transactions"
        },
        categories: {
            food: "Food & Dining",
            transport: "Transportation",
            shopping: "Shopping",
            entertainment: "Entertainment",
            utilities: "Utilities",
            healthcare: "Healthcare",
            education: "Education",
            travel: "Travel",
            other: "Other",
            income: "Income"
        },
        insights: {
            title: "Spending Insights",
            noInsights: "Add more transactions to get insights"
        },
        security: {
            title: "Fraud Risk Assessment",
            noAlerts: "No security alerts"
        },
        budget: {
            title: "Recommended Budget Plan (50/30/20)",
            aiSuggestions: "AI Budget Suggestions",
            needs: "Needs (50%)",
            wants: "Wants (30%)",
            savings: "Savings (20%)",
            monthlyIncome: "Monthly Income",
            potentialSavings: "Potential Savings",
            current: "Current",
            suggested: "Suggested",
            saveMonthly: "Save"
        },
        chat: {
            welcome: "Hello! I'm your AI Finance Assistant. Ask me anything about your spending, budgets, or financial health!",
            quickQuery1: "Why did my spending increase?",
            quickQuery2: "Top spending categories",
            quickQuery3: "Check for fraud",
            quickQuery4: "Monthly savings tips",
            quickQuery5: "Income vs expenses",
            quickQuery6: "Top merchants",
            query1: "Why did my spending increase this month?",
            query2: "Show me my top spending categories",
            query3: "Any suspicious transactions?",
            query4: "How can I save more money each month?",
            query5: "Compare my income and expenses",
            query6: "Which merchants do I spend the most at?"
        },
        splits: {
            summary: "Split Expenses Summary",
            groups: "Groups",
            youAreOwed: "You are owed",
            youOwe: "You owe",
            netCredit: "Net Credit",
            netDebt: "Net Debt",
            createGroup: "Create Group",
            groupName: "Group Name",
            description: "Description (Optional)",
            descriptionPlaceholder: "Brief description",
            members: "Members (comma-separated names)",
            membersPlaceholder: "John, Jane, Mike",
            quickSplit: "Quick Split",
            splitDescription: "Description",
            splitDescriptionPlaceholder: "e.g., Dinner, Taxi ride",
            splitType: "Split Type",
            equal: "Equal",
            percentage: "Percentage",
            exact: "Exact Amount",
            splitWith: "Split With (comma-separated names)",
            youPaid: "You paid for this",
            peopleSummary: "People Summary",
            myGroups: "My Groups",
            noGroups: "No groups yet. Create one to start splitting expenses!",
            addExpense: "Add Expense",
            settleUp: "Settle Up",
            deleteGroup: "Delete Group",
            activityFeed: "Activity Feed",
            expenses: "Expenses",
            noExpenses: "No expenses yet. Click \"Add Expense\" to add one!",
            balances: "Balances",
            suggestedSettlements: "Suggested Settlements",
            recordSettlement: "Record Settlement",
            from: "From (Who is paying)",
            to: "To (Who is receiving)",
            notes: "Notes (Optional)",
            notesPlaceholder: "e.g., Cash payment, Bank transfer",
            remove: "Remove",
            owesYou: "owes you",
            youOweThem: "you owe",
            settled: "settled",
            noPeople: "No people yet. Create groups or splits to see summaries!",
            paidBy: "Paid By",
            participants: "Participants",
            category: "Category",
            selectPayer: "Select who paid...",
            addedExpense: "added expense",
            settledTo: "settled to",
            loading: "Loading..."
        },
        common: {
            save: "Save",
            cancel: "Cancel",
            delete: "Delete",
            edit: "Edit",
            create: "Create",
            add: "Add",
            submit: "Submit",
            close: "Close",
            loading: "Loading...",
            error: "Error",
            success: "Success",
            warning: "Warning",
            noData: "No data available"
        }
    },
    hi: {
        app: {
            title: "AI व्यक्तिगत वित्त एजेंट"
        },
        nav: {
            dashboard: "डैशबोर्ड",
            transactions: "लेन-देन",
            insights: "अंतर्दृष्टि",
            security: "सुरक्षा",
            budget: "बजट",
            splits: "व्यय विभाजन"
        },
        risk: "जोखिम: कम",
        dashboard: {
            totalIncome: "कुल आय",
            totalSpent: "कुल खर्च",
            netFlow: "शुद्ध प्रवाह",
            vsLastMonth: "पिछले महीने की तुलना में",
            spendingByCategory: "श्रेणी के अनुसार खर्च",
            upcomingExpenses: "आगामी व्यय",
            recentTransactions: "हाल के लेन-देन",
            alerts: "अलर्ट और असामान्यताएं",
            noUpcoming: "कोई आगामी व्यय नहीं",
            noTransactions: "अभी तक कोई लेन-देन नहीं",
            noAlerts: "इस समय कोई अलर्ट नहीं"
        },
        transactions: {
            addTransaction: "लेन-देन जोड़ें",
            date: "तारीख",
            type: "प्रकार",
            expense: "व्यय",
            income: "आय",
            merchant: "व्यापारी / विवरण",
            merchantPlaceholder: "जैसे, स्टारबक्स, अमेज़न, सैलरी",
            category: "श्रेणी",
            selectCategory: "श्रेणी चुनें...",
            amount: "राशि",
            reset: "रीसेट",
            importCSV: "CSV से आयात करें",
            uploadCSV: "CSV फ़ाइल अपलोड करने के लिए क्लिक करें",
            dragDrop: "या खींचें और छोड़ें",
            downloadTemplate: "टेम्पलेट डाउनलोड करें",
            dataManagement: "डेटा प्रबंधन",
            clearAll: "सभी डेटा साफ़ करें",
            allTransactions: "सभी लेन-देन",
            transactions: "लेन-देन"
        },
        categories: {
            food: "भोजन और भोजनालय",
            transport: "परिवहन",
            shopping: "खरीदारी",
            entertainment: "मनोरंजन",
            utilities: "उपयोगिताएं",
            healthcare: "स्वास्थ्य सेवा",
            education: "शिक्षा",
            travel: "यात्रा",
            other: "अन्य",
            income: "आय"
        },
        insights: {
            title: "खर्च अंतर्दृष्टि",
            noInsights: "अंतर्दृष्टि प्राप्त करने के लिए और लेन-देन जोड़ें"
        },
        security: {
            title: "धोखाधड़ी जोखिम मूल्यांकन",
            noAlerts: "कोई सुरक्षा अलर्ट नहीं"
        },
        budget: {
            title: "अनुशंसित बजट योजना (50/30/20)",
            aiSuggestions: "AI बजट सुझाव",
            needs: "आवश्यकताएं (50%)",
            wants: "इच्छाएं (30%)",
            savings: "बचत (20%)",
            monthlyIncome: "मासिक आय",
            potentialSavings: "संभावित बचत",
            current: "वर्तमान",
            suggested: "सुझाया गया",
            saveMonthly: "बचाएं"
        },
        chat: {
            welcome: "नमस्ते! मैं आपका AI वित्त सहायक हूं। अपने खर्च, बजट या वित्तीय स्वास्थ्य के बारे में कुछ भी पूछें!",
            quickQuery1: "मेरे खर्च में वृद्धि क्यों हुई?",
            quickQuery2: "शीर्ष खर्च श्रेणियां",
            quickQuery3: "धोखाधड़ी की जांच करें",
            quickQuery4: "मासिक बचत युक्तियां",
            quickQuery5: "आय बनाम व्यय",
            quickQuery6: "शीर्ष व्यापारी",
            query1: "इस महीने मेरे खर्च में वृद्धि क्यों हुई?",
            query2: "मेरी शीर्ष खर्च श्रेणियां दिखाएं",
            query3: "कोई संदिग्ध लेन-देन?",
            query4: "मैं हर महीने और पैसे कैसे बचा सकता हूं?",
            query5: "मेरी आय और व्यय की तुलना करें",
            query6: "मैं किन व्यापारियों पर सबसे ज्यादा खर्च करता हूं?"
        },
        splits: {
            summary: "व्यय विभाजन सारांश",
            groups: "समूह",
            youAreOwed: "आपको देय",
            youOwe: "आपका देय",
            netCredit: "नेट क्रेडिट",
            netDebt: "नेट डेब्ट",
            createGroup: "समूह बनाएं",
            groupName: "समूह का नाम",
            description: "विवरण (वैकल्पिक)",
            descriptionPlaceholder: "संक्षिप्त विवरण",
            members: "सदस्य (अल्पविराम से अलग नाम)",
            membersPlaceholder: "राम, श्याम, गीता",
            quickSplit: "त्वरित विभाजन",
            splitDescription: "विवरण",
            splitDescriptionPlaceholder: "जैसे, डिनर, टैक्सी",
            splitType: "विभाजन प्रकार",
            equal: "समान",
            percentage: "प्रतिशत",
            exact: "सटीक राशि",
            splitWith: "विभाजन करें (अल्पविराम से अलग नाम)",
            youPaid: "आपने इसके लिए भुगतान किया",
            peopleSummary: "लोगों का सारांश",
            myGroups: "मेरे समूह",
            noGroups: "अभी तक कोई समूह नहीं। व्यय विभाजन शुरू करने के लिए एक बनाएं!",
            addExpense: "व्यय जोड़ें",
            settleUp: "निपटान करें",
            deleteGroup: "समूह हटाएं",
            activityFeed: "गतिविधि फ़ीड",
            expenses: "व्यय",
            noExpenses: "अभी तक कोई व्यय नहीं। \"व्यय जोड़ें\" पर क्लिक करें!",
            balances: "शेष राशि",
            suggestedSettlements: "सुझाए गए निपटान",
            recordSettlement: "निपटान दर्ज करें",
            from: "से (कौन भुगतान कर रहा है)",
            to: "को (कौन प्राप्त कर रहा है)",
            notes: "नोट्स (वैकल्पिक)",
            notesPlaceholder: "जैसे, नकद भुगतान, बैंक ट्रांसफर",
            remove: "हटाएं",
            owesYou: "आपको देता है",
            youOweThem: "आप देते हैं",
            settled: "निपटान हो गया",
            noPeople: "अभी तक कोई लोग नहीं। सारांश देखने के लिए समूह या विभाजन बनाएं!",
            paidBy: "द्वारा भुगतान",
            participants: "प्रतिभागी",
            category: "श्रेणी",
            selectPayer: "भुगतान करने वाले का चयन करें...",
            addedExpense: "व्यह जोड़ा",
            settledTo: "को निपटान किया",
            loading: "लोड हो रहा है..."
        },
        common: {
            save: "सहेजें",
            cancel: "रद्द करें",
            delete: "हटाएं",
            edit: "संपादित करें",
            create: "बनाएं",
            add: "जोड़ें",
            submit: "सबमिट करें",
            close: "बंद करें",
            loading: "लोड हो रहा है...",
            error: "त्रुटि",
            success: "सफल",
            warning: "चेतावनी",
            noData: "कोई डेटा उपलब्ध नहीं"
        }
    }
};

let currentLanguage = localStorage.getItem('language') || 'en';

// Change language
function changeLanguage(lang) {
    currentLanguage = lang;
    localStorage.setItem('language', lang);
    applyTranslations();
    document.getElementById('languageSelect').value = lang;
}

// Get translation
function t(key) {
    const keys = key.split('.');
    let value = translations[currentLanguage];
    for (const k of keys) {
        if (value && value[k] !== undefined) {
            value = value[k];
        } else {
            // Fallback to English
            let fallback = translations['en'];
            for (const fk of keys) {
                if (fallback && fallback[fk] !== undefined) {
                    fallback = fallback[fk];
                } else {
                    return key;
                }
            }
            return fallback;
        }
    }
    return value;
}

// Apply translations to all elements with data-i18n attribute
function applyTranslations() {
    document.querySelectorAll('[data-i18n]').forEach(el => {
        const key = el.getAttribute('data-i18n');
        const translated = t(key);
        // Only update text content, preserve child elements like icons
        if (el.classList.contains('i18n-text')) {
            el.textContent = translated;
        } else if (el.tagName === 'OPTION') {
            el.textContent = translated;
        } else if (el.children.length === 0) {
            el.textContent = translated;
        }
    });

    // Update placeholders
    document.querySelectorAll('[data-i18n-placeholder]').forEach(el => {
        const key = el.getAttribute('data-i18n-placeholder');
        el.placeholder = t(key);
    });

    // Update chat quick query buttons onclick handlers
    document.querySelectorAll('.quick-query').forEach(btn => {
        const queryKey = btn.getAttribute('data-query-key');
        if (queryKey) {
            btn.onclick = () => askQuery(t(queryKey));
        }
    });

    // Refresh dynamic content
    loadDashboard();
    loadBudget();
    loadSplitSummary();
    loadMyGroups();
    loadPeopleSummary();
}

// ============ Authentication ============

// Get token from storage
function getToken() {
    let token = localStorage.getItem('access_token');
    if (!token) {
        token = sessionStorage.getItem('access_token');
    }
    return token;
}

// Get auth headers for API requests
function getAuthHeaders() {
    const token = getToken();
    return {
        'Content-Type': 'application/json',
        ...(token && { 'Authorization': `Bearer ${token}` })
    };
}

// Check if user is authenticated
function isAuthenticated() {
    return !!getToken();
}

// Redirect to login if not authenticated
function requireAuth() {
    if (!isAuthenticated()) {
        window.location.href = '/static/auth.html';
        return false;
    }
    return true;
}

// Logout function
function logout() {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('user');
    sessionStorage.removeItem('access_token');
    sessionStorage.removeItem('refresh_token');
    sessionStorage.removeItem('user');
    window.location.href = '/static/auth.html';
}

// Fetch with auth - wrapper that adds auth headers
async function fetchWithAuth(url, options = {}) {
    const headers = {
        ...getAuthHeaders(),
        ...(options.headers || {})
    };

    const response = await fetch(url, {
        ...options,
        headers
    });

    // Handle 401 - token expired or invalid
    if (response.status === 401) {
        logout();
        return null;
    }

    return response;
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initializeApp();
    setupEventListeners();
    applyTranslations();
    document.getElementById('languageSelect').value = currentLanguage;
    loadDashboard();
});

// Setup event listeners
function setupEventListeners() {
    // Check authentication on load
    if (!isAuthenticated()) {
        window.location.href = '/static/auth.html';
        return;
    }

    // Load user info
    loadUserInfo();

    // Close user dropdown when clicking outside
    document.addEventListener('click', (e) => {
        const userMenu = document.getElementById('userMenu');
        if (userMenu && !userMenu.contains(e.target)) {
            document.getElementById('userDropdown')?.classList.remove('show');
        }
    });
    // Navigation
    document.querySelectorAll('.nav-item').forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            const section = item.dataset.section;
            switchSection(section);
            updateActiveNav(item);

            // Initialize transaction form when going to transactions section
            if (section === 'transactions') {
                setTimeout(() => {
                    // Reset flag when switching to allow re-init if needed
                    transactionFormInitialized = false;
                    initTransactionForm();
                    updateTransactionCount();
                }, 100);
            }
        });
    });

    // Chat input
    const chatInput = document.getElementById('chatInput');
    chatInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            sendMessage();
        }
    });

    document.getElementById('sendBtn').addEventListener('click', sendMessage);
}

// Initialize app
async function initializeApp() {
    // Check authentication
    if (!requireAuth()) return;

    try {
        console.log('Fetching dashboard from:', `${API_BASE_URL}/transactions/dashboard/summary`);
        const response = await fetchWithAuth(`${API_BASE_URL}/transactions/dashboard/summary`);

        if (!response) return; // Auth failed, redirected

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        currentData = await response.json();
        console.log('Dashboard loaded:', currentData);
        updateDashboard(currentData);
    } catch (error) {
        console.error('Failed to initialize app:', error);
        showError('Failed to connect to the server. Please make sure the backend is running on port 8000. Error: ' + error.message);
    }
}

// Load dashboard data
async function loadDashboard() {
    if (!currentData) {
        await initializeApp();
    }
}

// Switch section
function switchSection(section) {
    document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
    document.getElementById(`${section}-section`).classList.add('active');

    // Load section-specific data
    switch(section) {
        case 'transactions':
            loadTransactions();
            break;
        case 'insights':
            loadInsights();
            break;
        case 'security':
            loadSecurity();
            break;
        case 'budget':
            loadBudget();
            break;
        case 'splits':
            loadSplitExpenses();
            break;
    }
}

// Update active nav item
function updateActiveNav(activeItem) {
    document.querySelectorAll('.nav-item').forEach(item => item.classList.remove('active'));
    activeItem.classList.add('active');
}

// Update dashboard with data
function updateDashboard(data) {
    console.log('Dashboard data:', data); // Debug logging

    // Update stats from summary
    const summary = data.summary || {};
    document.getElementById('totalIncome').textContent = formatCurrency(summary.total_income_this_month || 0);
    document.getElementById('totalSpent').textContent = formatCurrency(summary.total_spent_this_month || 0);
    document.getElementById('netFlow').textContent = formatCurrency(summary.net_flow || 0);

    const momElement = document.getElementById('momChange');
    const spendingAnalysis = data.spending_analysis || {};
    const momChange = spendingAnalysis.month_over_month_change || 0;
    momElement.textContent = (momChange > 0 ? '+' : '') + momChange.toFixed(1) + '%';
    momElement.style.color = momChange > 0 ? '#ef4444' : '#10b981';

    // Update risk indicator from security
    const security = data.security || {};
    const riskLevel = security.risk_level || 'low';
    const riskIndicator = document.getElementById('riskIndicator');
    riskIndicator.className = `risk-indicator ${riskLevel}`;
    riskIndicator.innerHTML = `
        <i class="fas fa-shield-alt"></i>
        <span>Risk: ${riskLevel.charAt(0).toUpperCase() + riskLevel.slice(1)}</span>
    `;

    // Update category breakdown
    const categoryBreakdown = spendingAnalysis.category_breakdown || [];
    renderCategoryBreakdownNew(categoryBreakdown);

    // Update upcoming expenses from budget suggestions
    const budget = data.budget || {};
    renderUpcomingExpensesFromBudget(budget);

    // Update recent transactions
    renderRecentTransactions(data.recent_transactions || []);

    // Update alerts from security
    renderAlertsNew(security.alerts || []);
}

// Render category breakdown (new format)
function renderCategoryBreakdownNew(categories) {
    const container = document.getElementById('categoryChart');
    if (!categories || categories.length === 0) {
        container.innerHTML = '<div class="empty-state">No category data</div>';
        return;
    }

    const categoryIcons = {
        food: 'fa-utensils',
        transport: 'fa-car',
        shopping: 'fa-shopping-bag',
        entertainment: 'fa-film',
        utilities: 'fa-bolt',
        healthcare: 'fa-heartbeat',
        education: 'fa-graduation-cap',
        other: 'fa-ellipsis-h',
        income: 'fa-arrow-down'
    };

    const sortedCategories = categories.slice(0, 6);
    const total = sortedCategories.reduce((sum, cat) => sum + (cat.amount || 0), 0);

    container.innerHTML = sortedCategories.map((cat) => {
        const category = cat.category || 'other';
        const amount = cat.amount || 0;
        let percentage = 0;
        if (cat.percentage !== undefined && cat.percentage !== null && !isNaN(cat.percentage)) {
            percentage = parseFloat(cat.percentage);
        } else if (total > 0) {
            percentage = (amount / total * 100);
        }
        percentage = isNaN(percentage) ? 0 : percentage.toFixed(1);
        const icon = categoryIcons[category.toLowerCase()] || 'fa-circle';

        return `
            <div class="category-item">
                <div class="category-icon category-${category.toLowerCase()}">
                    <i class="fas ${icon}"></i>
                </div>
                <div class="category-info">
                    <div class="category-name">${category}</div>
                    <div class="category-bar">
                        <div class="category-fill" style="width: ${percentage}%"></div>
                    </div>
                </div>
                <div class="category-amount">${formatCurrency(amount)}</div>
            </div>
        `;
    }).join('');
}

// Render category breakdown (old format for compatibility)
function renderCategoryBreakdown(categories) {
    if (Array.isArray(categories)) {
        return renderCategoryBreakdownNew(categories);
    }
    const container = document.getElementById('categoryChart');
    const total = Object.values(categories).reduce((a, b) => a + b, 0);

    const categoryIcons = {
        food: 'fa-utensils',
        transport: 'fa-car',
        shopping: 'fa-shopping-bag',
        entertainment: 'fa-film',
        utilities: 'fa-bolt',
        healthcare: 'fa-heartbeat',
        education: 'fa-graduation-cap',
        other: 'fa-ellipsis-h'
    };

    const sortedCategories = Object.entries(categories)
        .sort((a, b) => b[1] - a[1])
        .slice(0, 6);

    container.innerHTML = sortedCategories.map(([category, amount]) => {
        const percentage = (amount / total * 100).toFixed(1);
        const icon = categoryIcons[category] || 'fa-circle';

        return `
            <div class="category-item">
                <div class="category-icon category-${category}">
                    <i class="fas ${icon}"></i>
                </div>
                <div class="category-info">
                    <div class="category-name">${category}</div>
                    <div class="category-bar">
                        <div class="category-fill" style="width: ${percentage}%"></div>
                    </div>
                </div>
                <div class="category-amount">${formatCurrency(amount)}</div>
            </div>
        `;
    }).join('');
}

// Render upcoming expenses from budget suggestions
function renderUpcomingExpensesFromBudget(budget) {
    const container = document.getElementById('upcomingExpenses');

    // Create upcoming expenses from budget categories
    const suggestions = budget.suggestions || [];

    if (suggestions.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-calendar-check"></i>
                <p>${t('dashboard.noUpcoming')}</p>
            </div>
        `;
        return;
    }

    container.innerHTML = suggestions.slice(0, 5).map((suggestion, index) => {
        const futureDate = new Date();
        futureDate.setDate(futureDate.getDate() + (index * 5) + 5);

        return `
            <div class="expense-item">
                <div class="expense-date">
                    <div class="expense-day">${futureDate.getDate()}</div>
                    <div class="expense-month">${futureDate.toLocaleString('default', { month: 'short' })}</div>
                </div>
                <div class="expense-info">
                    <div class="expense-merchant">${suggestion}</div>
                    <div class="expense-category">Budget Alert</div>
                </div>
                <div class="expense-amount">
                    ${formatCurrency(budget.suggested_budget || 0)}
                </div>
            </div>
        `;
    }).join('');
}

// Render upcoming expenses (old format)
function renderUpcomingExpenses(expenses) {
    const container = document.getElementById('upcomingExpenses');

    if (!expenses || expenses.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-calendar-check"></i>
                <p>${t('dashboard.noUpcoming')}</p>
            </div>
        `;
        return;
    }

    container.innerHTML = expenses.slice(0, 5).map(expense => {
        const date = new Date(expense.predicted_date);
        const daysText = expense.days_until <= 0
            ? 'Due today'
            : expense.days_until === 1
                ? 'Tomorrow'
                : `In ${expense.days_until} days`;

        return `
            <div class="expense-item">
                <div class="expense-date">
                    <div class="expense-day">${date.getDate()}</div>
                    <div class="expense-month">${date.toLocaleString('default', { month: 'short' })}</div>
                </div>
                <div class="expense-info">
                    <div class="expense-merchant">${expense.merchant}</div>
                    <div class="expense-category">${expense.category}</div>
                </div>
                <div class="expense-amount">
                    ${formatCurrency(expense.predicted_amount)}
                    <div class="expense-days">${daysText}</div>
                </div>
            </div>
        `;
    }).join('');
}

// Render recent transactions
function renderRecentTransactions(transactions) {
    const container = document.getElementById('recentTransactions');
    container.innerHTML = transactions.map(t => createTransactionHTML(t)).join('');
}

// Create transaction HTML
function createTransactionHTML(txn) {
    const isIncome = txn.category === 'income';
    const date = new Date(txn.date);

    const categoryIcons = {
        food: 'fa-utensils',
        transport: 'fa-car',
        shopping: 'fa-shopping-bag',
        entertainment: 'fa-film',
        utilities: 'fa-bolt',
        healthcare: 'fa-heartbeat',
        education: 'fa-graduation-cap',
        income: 'fa-arrow-down',
        other: 'fa-circle'
    };

    return `
        <div class="transaction-item">
            <div class="transaction-icon">
                <i class="fas ${categoryIcons[txn.category] || 'fa-circle'}"></i>
            </div>
            <div class="transaction-info">
                <div class="transaction-merchant">${txn.merchant}</div>
                <div class="transaction-date">${formatDateIST(txn.date)}</div>
            </div>
            <span class="transaction-category">${t('categories.' + txn.category) || txn.category}</span>
            <div class="transaction-amount ${isIncome ? 'income' : 'expense'}">
                ${isIncome ? '+' : '-'}${formatCurrency(txn.amount)}
            </div>
        </div>
    `;
}

// Render alerts (new format)
function renderAlertsNew(alerts) {
    const container = document.getElementById('alertsList');

    if (!alerts || alerts.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-check-circle"></i>
                <p>${t('dashboard.noAlerts')}</p>
            </div>
        `;
        return;
    }

    container.innerHTML = alerts.slice(0, 4).map(alert => {
        const severity = alert.severity || 'medium';
        const message = alert.message || alert.reason || 'Alert';
        const details = alert.details || alert.suggested_action || '';

        return `
            <div class="alert-item ${severity}">
                <div class="alert-icon ${severity}">
                    <i class="fas fa-exclamation-circle"></i>
                </div>
                <div class="alert-content">
                    <div class="alert-reason">${message}</div>
                    <div class="alert-action">${details}</div>
                </div>
                <span class="alert-severity">${severity}</span>
            </div>
        `;
    }).join('');
}

// Render alerts (old format for compatibility)
function renderAlerts(alerts) {
    if (alerts.length > 0 && alerts[0].message) {
        return renderAlertsNew(alerts);
    }
    const container = document.getElementById('alertsList');

    if (!alerts || alerts.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-check-circle"></i>
                <p>${t('dashboard.noAlerts')}</p>
            </div>
        `;
        return;
    }

    container.innerHTML = alerts.slice(0, 4).map(alert => `
        <div class="alert-item ${alert.severity}">
            <div class="alert-icon ${alert.severity}">
                <i class="fas fa-exclamation-circle"></i>
            </div>
            <div class="alert-content">
                <div class="alert-reason">${alert.reason}</div>
                <div class="alert-action">${alert.suggested_action}</div>
            </div>
            <span class="alert-severity">${alert.severity}</span>
        </div>
    `).join('');
}

// Load transactions section
async function loadTransactions() {
    const container = document.getElementById('allTransactions');
    container.innerHTML = '<div class="loading"><div class="spinner"></div>Loading...</div>';

    try {
        const response = await fetchWithAuth(`${API_BASE_URL}/transactions/`);

        if (!response) return; // Auth failed

        const data = await response.json();

        container.innerHTML = data.transactions
            .slice()
            .reverse()
            .map(t => createTransactionHTML(t))
            .join('');
    } catch (error) {
        container.innerHTML = '<div class="empty-state">Failed to load transactions</div>';
    }
}

// Load insights section
async function loadInsights() {
    const container = document.getElementById('spendingInsights');
    container.innerHTML = '<div class="loading"><div class="spinner"></div>Loading...</div>';

    try {
        const response = await fetchWithAuth(`${API_BASE_URL}/transactions/insights/spending`);

        if (!response) return; // Auth failed

        const data = await response.json();

        // Check for insights array
        const insights = data.insights || [];

        if (insights.length === 0 && (!data.category_breakdown || data.category_breakdown.length === 0)) {
            container.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-chart-line"></i>
                    <p>${t('insights.noInsights')}</p>
                </div>
            `;
            return;
        }

        // Display insights as text items
        let html = '';

        // Show text insights if available
        if (insights.length > 0) {
            html += insights.map(insight => `
                <div class="insight-item">
                    <div class="insight-text">${insight}</div>
                </div>
            `).join('');
        }

        // Show category breakdown
        const categories = data.category_breakdown || [];
        if (categories.length > 0) {
            html += `
                <div class="insight-section">
                    <h4>${t('dashboard.spendingByCategory')}</h4>
                    ${categories.map(cat => `
                        <div class="insight-category-row">
                            <span class="category-name">${t('categories.' + cat.category) || cat.category}</span>
                            <span class="category-bar-container">
                                <span class="category-bar" style="width: ${cat.percentage || 0}%"></span>
                            </span>
                            <span class="category-amount">${formatCurrency(cat.amount)}</span>
                        </div>
                    `).join('')}
                </div>
            `;
        }

        container.innerHTML = html || `
            <div class="empty-state">
                <i class="fas fa-chart-line"></i>
                <p>${t('insights.noInsights')}</p>
            </div>
        `;
    } catch (error) {
        container.innerHTML = '<div class="empty-state">Failed to load insights</div>';
    }
}

// Load security section
async function loadSecurity() {
    const riskContainer = document.getElementById('riskScoreDetails');
    const alertsContainer = document.getElementById('allAlerts');

    riskContainer.innerHTML = '<div class="loading"><div class="spinner"></div></div>';
    alertsContainer.innerHTML = '<div class="loading"><div class="spinner"></div>Loading...</div>';

    try {
        const [riskResponse, alertsResponse] = await Promise.all([
            fetchWithAuth(`${API_BASE_URL}/transactions/fraud/risk-score`),
            fetchWithAuth(`${API_BASE_URL}/transactions/fraud/alerts`)
        ]);

        if (!riskResponse || !alertsResponse) return; // Auth failed

        const riskData = await riskResponse.json();
        const alertsData = await alertsResponse.json();

        // Render risk score
        riskContainer.innerHTML = `
            <div class="risk-score-display">
                <div class="risk-score-circle ${riskData.level}">
                    ${riskData.score}
                </div>
                <div class="risk-description">${riskData.description}</div>
                <div style="margin-top: 16px;">
                    <span style="color: #ef4444; margin-right: 16px;">
                        <i class="fas fa-exclamation-circle"></i> High: ${riskData.high_severity_count || 0}
                    </span>
                    <span style="color: #f59e0b;">
                        <i class="fas fa-exclamation-triangle"></i> Medium: ${riskData.medium_severity_count || 0}
                    </span>
                </div>
            </div>
        `;

        // Render all alerts
        if (!alertsData.alerts || alertsData.alerts.length === 0) {
            alertsContainer.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-shield-alt"></i>
                    <p>No security alerts - your account is secure!</p>
                </div>
            `;
        } else {
            alertsContainer.innerHTML = alertsData.alerts.map(alert => `
                <div class="alert-item ${alert.severity}">
                    <div class="alert-icon ${alert.severity}">
                        <i class="fas fa-exclamation-circle"></i>
                    </div>
                    <div class="alert-content">
                        <div class="alert-reason">${alert.reason}</div>
                        <div class="alert-action">${alert.suggested_action}</div>
                    </div>
                    <span class="alert-severity">${alert.severity}</span>
                </div>
            `).join('');
        }
    } catch (error) {
        riskContainer.innerHTML = '<div class="empty-state">Failed to load risk score</div>';
        alertsContainer.innerHTML = '<div class="empty-state">Failed to load alerts</div>';
    }
}

// Load budget section
async function loadBudget() {
    const planContainer = document.getElementById('budgetPlan');
    const suggestionsContainer = document.getElementById('budgetSuggestions');

    planContainer.innerHTML = '<div class="loading"><div class="spinner"></div></div>';
    suggestionsContainer.innerHTML = '<div class="loading"><div class="spinner"></div></div>';

    try {
        const [planResponse, suggestionsResponse] = await Promise.all([
            fetchWithAuth(`${API_BASE_URL}/transactions/budget/plan`),
            fetchWithAuth(`${API_BASE_URL}/transactions/budget/suggestions`)
        ]);

        if (!planResponse || !suggestionsResponse) return; // Auth failed

        const planData = await planResponse.json();
        const suggestionsData = await suggestionsResponse.json();

        // Render budget plan
        const current = planData.current_allocation;
        const recommended = planData.recommended_allocation;
        const totalIncome = planData.monthly_income;

        planContainer.innerHTML = `
            <div class="budget-allocation">
                <div class="budget-row">
                    <div class="budget-label">${t('budget.needs')}</div>
                    <div class="budget-bar-container">
                        <div class="budget-bar needs" style="width: ${(current.needs / totalIncome * 100).toFixed(1)}%"></div>
                    </div>
                    <div class="budget-value">${formatCurrency(current.needs)}</div>
                </div>
                <div class="budget-row">
                    <div class="budget-label">${t('budget.wants')}</div>
                    <div class="budget-bar-container">
                        <div class="budget-bar wants" style="width: ${(current.wants / totalIncome * 100).toFixed(1)}%"></div>
                    </div>
                    <div class="budget-value">${formatCurrency(current.wants)}</div>
                </div>
                <div class="budget-row">
                    <div class="budget-label">${t('budget.savings')}</div>
                    <div class="budget-bar-container">
                        <div class="budget-bar savings" style="width: ${(Math.max(0, current.current_savings) / totalIncome * 100).toFixed(1)}%"></div>
                    </div>
                    <div class="budget-value">${formatCurrency(Math.max(0, current.current_savings))}</div>
                </div>
            </div>
            <div style="text-align: center; color: var(--text-secondary); margin-top: 16px;">
                ${t('budget.monthlyIncome')}: <strong>${formatCurrency(totalIncome)}</strong> |
                ${t('budget.potentialSavings')}: <strong style="color: var(--success);">${formatCurrency(planData.savings_potential)}</strong>
            </div>
        `;

        // Render suggestions
        if (!suggestionsData.suggestions || suggestionsData.suggestions.length === 0) {
            suggestionsContainer.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-check-circle"></i>
                    <p>${t('insights.noInsights')}</p>
                </div>
            `;
        } else {
            suggestionsContainer.innerHTML = suggestionsData.suggestions.map(s => `
                <div class="suggestion-item">
                    <div class="suggestion-header">
                        <span class="suggestion-category">${s.category}</span>
                        <span class="suggestion-savings">${t('budget.saveMonthly')} ${formatCurrency(s.potential_savings)}/mo</span>
                    </div>
                    <div class="suggestion-reasoning">${s.reasoning}</div>
                    <div class="suggestion-numbers">
                        ${t('budget.current')}: ${formatCurrency(s.current_spending)} →
                        ${t('budget.suggested')}: ${formatCurrency(s.suggested_budget)}
                    </div>
                </div>
            `).join('');
        }
    } catch (error) {
        planContainer.innerHTML = '<div class="empty-state">Failed to load budget plan</div>';
        suggestionsContainer.innerHTML = '<div class="empty-state">Failed to load suggestions</div>';
    }
}

// Send chat message
async function sendMessage() {
    const input = document.getElementById('chatInput');
    const message = input.value.trim();

    if (!message) return;

    // Add user message
    addChatMessage(message, 'user');
    input.value = '';

    // Show typing indicator
    const typingId = addTypingIndicator();

    try {
        const response = await fetchWithAuth(`${API_BASE_URL}/transactions/query`, {
            method: 'POST',
            body: JSON.stringify({
                query: message,
                language: currentLanguage
            })
        });

        if (!response) return; // Auth failed

        const data = await response.json();
        console.log('Chat response:', data); // Debug logging

        // Remove typing indicator and add response
        removeTypingIndicator(typingId);
        const answer = data.response || data.answer || 'I could not process your request.';
        addChatMessage(answer, 'bot');

        // Refresh dashboard if needed
        if (message.toLowerCase().includes('spending') ||
            message.toLowerCase().includes('budget') ||
            message.toLowerCase().includes('fraud')) {
            initializeApp();
        }
    } catch (error) {
        removeTypingIndicator(typingId);
        addChatMessage('Sorry, I encountered an error processing your request. Please try again.', 'bot');
    }
}

// Ask query from quick query buttons
function askQuery(query) {
    document.getElementById('chatInput').value = query;
    sendMessage();
}

// Add chat message
function addChatMessage(text, sender) {
    const container = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}-message`;
    messageDiv.innerHTML = `
        <div class="message-avatar"><i class="fas ${sender === 'bot' ? 'fa-robot' : 'fa-user'}"></i></div>
        <div class="message-content">
            <p>${text}</p>
        </div>
    `;
    container.appendChild(messageDiv);
    container.scrollTop = container.scrollHeight;
}

// Add typing indicator
function addTypingIndicator() {
    const container = document.getElementById('chatMessages');
    const id = 'typing-' + Date.now();
    const typingDiv = document.createElement('div');
    typingDiv.id = id;
    typingDiv.className = 'message bot-message';
    typingDiv.innerHTML = `
        <div class="message-avatar"><i class="fas fa-robot"></i></div>
        <div class="message-content">
            <p><i class="fas fa-ellipsis-h"></i> Thinking...</p>
        </div>
    `;
    container.appendChild(typingDiv);
    container.scrollTop = container.scrollHeight;
    return id;
}

// Remove typing indicator
function removeTypingIndicator(id) {
    const element = document.getElementById(id);
    if (element) {
        element.remove();
    }
}

// Get user's preferred currency
function getUserCurrency() {
    const user = JSON.parse(localStorage.getItem('user') || sessionStorage.getItem('user') || '{}');
    return user.currency || 'INR';
}

// Get currency locale
function getCurrencyLocale(currency) {
    const localeMap = {
        'INR': 'en-IN',
        'USD': 'en-US',
        'EUR': 'de-DE',
        'GBP': 'en-GB',
        'JPY': 'ja-JP',
        'CAD': 'en-CA',
        'AUD': 'en-AU'
    };
    return localeMap[currency] || 'en-IN';
}

// Format currency based on user preference
function formatCurrency(amount) {
    const currency = getUserCurrency();
    const locale = getCurrencyLocale(currency);
    return new Intl.NumberFormat(locale, {
        style: 'currency',
        currency: currency
    }).format(amount);
}

// Format date to IST (Indian Standard Time)
function formatDateIST(dateString) {
    if (!dateString) return '';

    // Check if the string ends with Z (UTC indicator), if not add it
    let isoString = dateString;
    if (typeof dateString === 'string') {
        // If it doesn't have timezone info, treat it as UTC
        if (!dateString.endsWith('Z') && !dateString.includes('+')) {
            isoString = dateString + 'Z';
        }
    }

    // Parse the UTC date
    const utcDate = new Date(isoString);

    // Check if date is valid
    if (isNaN(utcDate.getTime())) {
        return dateString;
    }

    // IST is UTC+5:30
    const istOffsetMs = 5.5 * 60 * 60 * 1000;
    const istTimestamp = utcDate.getTime() + istOffsetMs;
    const istDate = new Date(istTimestamp);

    const day = String(istDate.getUTCDate()).padStart(2, '0');
    const month = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][istDate.getUTCMonth()];
    const year = istDate.getUTCFullYear();
    const hours = String(istDate.getUTCHours()).padStart(2, '0');
    const minutes = String(istDate.getUTCMinutes()).padStart(2, '0');

    return `${day} ${month} ${year}, ${hours}:${minutes} IST`;
}

// Show error
function showError(message) {
    const container = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message bot-message';
    messageDiv.innerHTML = `
        <div class="message-avatar" style="background: #ef4444;"><i class="fas fa-exclamation"></i></div>
        <div class="message-content">
            <p style="color: #ef4444;">${message}</p>
        </div>
    `;
    container.appendChild(messageDiv);
}

// ============ Transaction Management ============

// Initialize transaction form (only once)
let transactionFormInitialized = false;

function initTransactionForm() {
    // Prevent multiple initializations
    if (transactionFormInitialized) return;
    transactionFormInitialized = true;

    // Set today's date as default
    const today = new Date().toISOString().split('T')[0];
    const dateInput = document.getElementById('txnDate');
    if (dateInput) {
        dateInput.value = today;
    }

    // Form submission - use once: true to prevent duplicate listeners
    const form = document.getElementById('addTransactionForm');
    if (form) {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            await addTransaction();
        }, { once: false });
    }

    // Add input change listeners for amount validation
    const amountInput = document.getElementById('txnAmount');
    if (amountInput) {
        amountInput.addEventListener('input', (e) => {
            // Remove any non-numeric characters except decimal point
            let value = e.target.value.replace(/[^0-9.]/g, '');
            // Ensure only one decimal point
            const parts = value.split('.');
            if (parts.length > 2) {
                value = parts[0] + '.' + parts.slice(1).join('');
            }
            e.target.value = value;
        });
    }

    // File upload
    const fileInput = document.getElementById('csvFileInput');
    if (fileInput) {
        fileInput.addEventListener('change', handleFileUpload);

        // Drag and drop
        const uploadArea = document.getElementById('uploadArea');
        if (uploadArea) {
            uploadArea.addEventListener('dragover', (e) => {
                e.preventDefault();
                uploadArea.classList.add('drag-over');
            });

            uploadArea.addEventListener('dragleave', () => {
                uploadArea.classList.remove('drag-over');
            });

            uploadArea.addEventListener('drop', (e) => {
                e.preventDefault();
                uploadArea.classList.remove('drag-over');
                const files = e.dataTransfer.files;
                if (files.length > 0) {
                    fileInput.files = files;
                    handleFileUpload({ target: fileInput });
                }
            });
        }
    }
}

// Add new transaction
async function addTransaction() {
    const date = document.getElementById('txnDate').value;
    const merchant = document.getElementById('txnMerchant').value;
    const category = document.getElementById('txnCategory').value;
    const amount = parseFloat(document.getElementById('txnAmount').value);
    const type = document.getElementById('txnType').value;

    if (!date || !merchant || !category || !amount) {
        showNotification('Please fill in all fields', 'error');
        return;
    }

    try {
        const response = await fetchWithAuth(`${API_BASE_URL}/transactions/`, {
            method: 'POST',
            body: JSON.stringify({
                date: date,
                merchant: merchant,
                category: category,
                amount: amount,
                type: type
            })
        });

        if (!response) return; // Auth failed

        const data = await response.json();

        if (response.ok && data.id) {
            showNotification('Transaction added successfully!', 'success');
            document.getElementById('addTransactionForm').reset();

            // Reset date to today
            const today = new Date().toISOString().split('T')[0];
            document.getElementById('txnDate').value = today;

            // Refresh data
            await loadTransactions();
            await initializeApp();

            // Update count
            updateTransactionCount();
        } else {
            showNotification(data.message || data.detail || 'Failed to add transaction', 'error');
        }
    } catch (error) {
        console.error('Error adding transaction:', error);
        showNotification('Failed to add transaction', 'error');
    }
}

// Handle CSV file upload
async function handleFileUpload(event) {
    const file = event.target.files[0];
    if (!file) return;

    if (!file.name.endsWith('.csv')) {
        showNotification('Please upload a CSV file', 'error');
        return;
    }

    const resultDiv = document.getElementById('uploadResult');
    resultDiv.innerHTML = '<div class="loading"><i class="fas fa-spinner fa-spin"></i> Uploading...</div>';

    try {
        const formData = new FormData();
        formData.append('file', file);

        const token = getToken();
        const response = await fetch(`${API_BASE_URL}/transactions/upload-csv`, {
            method: 'POST',
            headers: {
                ...(token && { 'Authorization': `Bearer ${token}` })
            },
            body: formData
        });

        if (response.status === 401) {
            logout();
            return;
        }

        const data = await response.json();

        if (data.success) {
            let message = `Successfully added ${data.added_count} transactions!`;
            if (data.errors && data.errors.length > 0) {
                message += `<br><small>Errors: ${data.errors.join(', ')}</small>`;
            }
            resultDiv.innerHTML = `<div class="success-message">${message}</div>`;
            showNotification(`Added ${data.added_count} transactions from CSV`, 'success');

            // Refresh data
            await loadTransactions();
            await initializeApp();
            updateTransactionCount();
        } else {
            resultDiv.innerHTML = `<div class="error-message">${data.message || 'Upload failed'}</div>`;
        }
    } catch (error) {
        console.error('Error uploading CSV:', error);
        resultDiv.innerHTML = '<div class="error-message">Failed to upload CSV</div>';
        showNotification('Failed to upload CSV', 'error');
    }
}

// Download CSV template
function downloadTemplate() {
    const template = 'date,merchant,category,amount,type\n' +
                     '2026-03-15,Starbucks,food,5.67,expense\n' +
                     '2026-03-14,Gas Station,transport,45.00,expense\n' +
                     '2026-03-13,Salary Deposit,income,5000.00,income\n';

    const blob = new Blob([template], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'transaction_template.csv';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
}

// Clear all data
async function clearAllData() {
    if (!confirm('Are you sure you want to clear all transactions? This cannot be undone.')) {
        return;
    }

    try {
        const response = await fetchWithAuth(`${API_BASE_URL}/transactions/clear-all`, {
            method: 'POST'
        });

        if (!response) return; // Auth failed

        const data = await response.json();

        if (data.success) {
            showNotification('All data cleared. You can now add your own transactions.', 'success');
            await loadTransactions();
            await initializeApp();
            updateTransactionCount();
        }
    } catch (error) {
        console.error('Error clearing data:', error);
        showNotification('Failed to clear data', 'error');
    }
}

// Update transaction count display
async function updateTransactionCount() {
    try {
        const response = await fetchWithAuth(`${API_BASE_URL}/transactions/?limit=1`);

        if (!response) return; // Auth failed

        const data = await response.json();
        const count = data.total_count || 0;

        const countEl = document.getElementById('transactionCount');
        if (countEl) {
            countEl.textContent = `${count} transaction${count !== 1 ? 's' : ''}`;
        }
    } catch (error) {
        console.error('Error getting count:', error);
    }
}

// Show notification
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.innerHTML = `
        <i class="fas ${type === 'success' ? 'fa-check-circle' : type === 'error' ? 'fa-exclamation-circle' : 'fa-info-circle'}"></i>
        <span>${message}</span>
    `;

    document.body.appendChild(notification);

    setTimeout(() => {
        notification.classList.add('show');
    }, 10);

    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Set transaction type from toggle
function setTransactionType(type) {
    document.getElementById('txnType').value = type;

    // Update button styles
    document.querySelectorAll('.type-btn').forEach(btn => {
        btn.classList.remove('active');
        if (btn.dataset.type === type) {
            btn.classList.add('active');
        }
    });

    // Auto-update category if needed
    const categorySelect = document.getElementById('txnCategory');
    if (type === 'income' && categorySelect.value !== 'income') {
        categorySelect.value = 'income';
    }
}

// Reset transaction form
function resetTransactionForm() {
    document.getElementById('addTransactionForm').reset();
    setTransactionType('expense');

    // Reset date to today
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('txnDate').value = today;
}

// User menu functions
function toggleUserMenu() {
    const dropdown = document.getElementById('userDropdown');
    dropdown?.classList.toggle('show');
}

function loadUserInfo() {
    const user = localStorage.getItem('user') || sessionStorage.getItem('user');
    if (user) {
        const userData = JSON.parse(user);
        const usernameEl = document.getElementById('username');
        if (usernameEl) {
            usernameEl.textContent = userData.username || userData.full_name || 'User';
        }
    }
}

function showProfile() {
    // This is now defined in the Profile Management section above
    // Keeping this stub to avoid errors during page load
    showNotification('Loading profile...', 'info');
}

function showAccounts() {
    toggleUserMenu();
    switchSection('transactions');
    updateActiveNav(document.querySelector('[data-section="transactions"]'));
}

// Make functions available globally
window.sendMessage = sendMessage;
window.askQuery = askQuery;
window.addTransaction = addTransaction;
window.handleFileUpload = handleFileUpload;
window.downloadTemplate = downloadTemplate;
window.clearAllData = clearAllData;
window.setTransactionType = setTransactionType;
window.resetTransactionForm = resetTransactionForm;
window.toggleUserMenu = toggleUserMenu;
window.showProfile = showProfile;
window.showAccounts = showAccounts;
window.logout = logout;

// ============ SPLIT EXPENSES ============

// Initialize split expenses section
document.addEventListener('DOMContentLoaded', () => {
    // Setup split forms
    const createGroupForm = document.getElementById('createGroupForm');
    if (createGroupForm) {
        createGroupForm.addEventListener('submit', handleCreateGroup);
    }

    const quickSplitForm = document.getElementById('quickSplitForm');
    if (quickSplitForm) {
        quickSplitForm.addEventListener('submit', handleQuickSplit);
    }

    const addExpenseToGroupForm = document.getElementById('addExpenseToGroupForm');
    if (addExpenseToGroupForm) {
        addExpenseToGroupForm.addEventListener('submit', handleAddExpenseToGroup);
    }

    const recordSettlementForm = document.getElementById('recordSettlementForm');
    if (recordSettlementForm) {
        recordSettlementForm.addEventListener('submit', handleRecordSettlement);
    }
});

// Load split expenses data
async function loadSplitExpenses() {
    await loadSplitSummary();
    await loadMyGroups();
    await loadPeopleSummary();
}

// Load split summary
async function loadSplitSummary() {
    const container = document.getElementById('splitSummaryContent');
    if (!container) return;

    try {
        const response = await fetchWithAuth(`${API_BASE_URL}/splits/summary`);
        if (!response) return;

        const data = await response.json();

        container.innerHTML = `
            <div class="split-stats">
                <div class="stat-item">
                    <span class="stat-value">${data.total_groups || 0}</span>
                    <span class="stat-label">${t('splits.groups')}</span>
                </div>
                <div class="stat-item positive">
                    <span class="stat-value">${formatCurrency(data.total_owed || 0)}</span>
                    <span class="stat-label">${t('splits.youAreOwed')}</span>
                </div>
                <div class="stat-item negative">
                    <span class="stat-value">${formatCurrency(data.total_owing || 0)}</span>
                    <span class="stat-label">${t('splits.youOwe')}</span>
                </div>
                <div class="stat-item ${data.net_balance >= 0 ? 'positive' : 'negative'}">
                    <span class="stat-value">${formatCurrency(Math.abs(data.net_balance || 0))}</span>
                    <span class="stat-label">${data.net_balance >= 0 ? t('splits.netCredit') : t('splits.netDebt')}</span>
                </div>
            </div>
        `;
    } catch (error) {
        console.error('Error loading split summary:', error);
        container.innerHTML = '<div class="empty-state">Failed to load summary</div>';
    }
}

// Load my groups
async function loadMyGroups() {
    const container = document.getElementById('myGroupsList');
    if (!container) return;

    try {
        const response = await fetchWithAuth(`${API_BASE_URL}/splits/groups`);
        if (!response) return;

        const groups = await response.json();

        if (!groups || groups.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-users"></i>
                    <p>${t('splits.noGroups')}</p>
                </div>
            `;
            return;
        }

        container.innerHTML = groups.map(group => `
            <div class="group-item" onclick="viewGroupDetails('${group.id}')">
                <div class="group-icon">
                    <i class="fas fa-users"></i>
                </div>
                <div class="group-info">
                    <div class="group-name">${group.name}</div>
                    <div class="group-meta">
                        ${group.member_count || 0} ${currentLanguage === 'hi' ? 'सदस्य' : 'members'} · ${group.currency}
                    </div>
                </div>
                <div class="group-arrow">
                    <i class="fas fa-chevron-right"></i>
                </div>
            </div>
        `).join('');
    } catch (error) {
        console.error('Error loading groups:', error);
        container.innerHTML = '<div class="empty-state">Failed to load groups</div>';
    }
}

// Handle create group form
async function handleCreateGroup(e) {
    e.preventDefault();

    const name = document.getElementById('groupName').value;
    const description = document.getElementById('groupDescription').value;
    const membersInput = document.getElementById('groupMembers').value;

    const members = membersInput.split(',')
        .map(m => m.trim())
        .filter(m => m.length > 0)
        .map(name => ({ name, is_registered_user: false }));

    try {
        const response = await fetchWithAuth(`${API_BASE_URL}/splits/groups`, {
            method: 'POST',
            body: JSON.stringify({
                name,
                description,
                currency: 'USD',
                members
            })
        });

        if (!response) return;

        if (response.ok) {
            showNotification('Group created successfully!', 'success');
            document.getElementById('createGroupForm').reset();
            await loadMyGroups();
            await loadSplitSummary();
        } else {
            const error = await response.json();
            showNotification(error.detail || 'Failed to create group', 'error');
        }
    } catch (error) {
        console.error('Error creating group:', error);
        showNotification('Failed to create group', 'error');
    }
}

// Handle quick split form
async function handleQuickSplit(e) {
    e.preventDefault();

    const description = document.getElementById('splitDescription').value;
    const amount = parseFloat(document.getElementById('splitAmount').value);
    const splitType = document.getElementById('splitType').value;
    const splitWithInput = document.getElementById('splitWith').value;
    const youPaid = document.getElementById('youPaid').checked;

    const splitWith = splitWithInput.split(',')
        .map(n => n.trim())
        .filter(n => n.length > 0);

    try {
        const response = await fetchWithAuth(`${API_BASE_URL}/splits/expenses/quick`, {
            method: 'POST',
            body: JSON.stringify({
                description,
                total_amount: amount,
                paid_by_you: youPaid,
                split_with: splitWith,
                split_type: splitType,
                category: 'other'
            })
        });

        if (!response) return;

        if (response.ok) {
            showNotification('Split created successfully!', 'success');
            document.getElementById('quickSplitForm').reset();
            document.getElementById('youPaid').checked = true;
            await loadSplitSummary();
            await loadMyGroups();
        } else {
            const error = await response.json();
            showNotification(error.detail || 'Failed to create split', 'error');
        }
    } catch (error) {
        console.error('Error creating split:', error);
        showNotification('Failed to create split', 'error');
    }
}

// View group details
async function viewGroupDetails(groupId) {
    try {
        // Load group info
        const groupResponse = await fetchWithAuth(`${API_BASE_URL}/splits/groups/${groupId}`);
        if (!groupResponse) return;
        const group = await groupResponse.json();

        // Load group balances
        const balancesResponse = await fetchWithAuth(`${API_BASE_URL}/splits/groups/${groupId}/balances`);
        if (!balancesResponse) return;
        const balancesData = await balancesResponse.json();

        // Load group expenses
        const expensesResponse = await fetchWithAuth(`${API_BASE_URL}/splits/groups/${groupId}/expenses`);
        if (!expensesResponse) return;
        const expenses = await expensesResponse.json();

        // Load activity feed
        const activityResponse = await fetchWithAuth(`${API_BASE_URL}/splits/groups/${groupId}/activity`);
        const activityData = activityResponse && activityResponse.ok ? await activityResponse.json() : { activities: [] };

        // Check if can delete
        const canDeleteResponse = await fetchWithAuth(`${API_BASE_URL}/splits/groups/${groupId}/can-delete`);
        const canDeleteData = canDeleteResponse ? await canDeleteResponse.json() : { can_delete: false, is_creator: false };

        // Show modal with details
        const modal = document.getElementById('groupDetailsModal');
        const modalGroupName = document.getElementById('modalGroupName');
        const actionsDiv = document.getElementById('groupActions');
        const balancesDiv = document.getElementById('groupBalances');
        const activityDiv = document.getElementById('groupActivity');
        const expensesDiv = document.getElementById('groupExpenses');

        // Set group name in header
        modalGroupName.textContent = group.name;

        // Render action buttons
        actionsDiv.innerHTML = `
            <div class="action-buttons">
                <button class="btn btn-primary" onclick="openAddExpenseModal('${groupId}')">
                    <i class="fas fa-plus"></i> Add Expense
                </button>
                <button class="btn btn-success" onclick="openSettlementModal('${groupId}')">
                    <i class="fas fa-handshake"></i> Settle Up
                </button>
                ${canDeleteData.is_creator ? `
                    <button class="btn btn-danger" onclick="deleteGroup('${groupId}')" ${!canDeleteData.can_delete ? 'disabled title="All balances must be settled first"' : ''}>
                        <i class="fas fa-trash"></i> Delete Group
                    </button>
                ` : ''}
            </div>
            ${!canDeleteData.can_delete && canDeleteData.is_creator ? `
                <div class="warning-message">
                    <i class="fas fa-exclamation-triangle"></i>
                    Settle all balances before deleting this group
                </div>
            ` : ''}
        `;

        // Render balances with remove buttons for zero balance members
        balancesDiv.innerHTML = `
            <h4>Balances</h4>
            <div class="balances-list">
                ${balancesData.members.map(m => `
                    <div class="balance-item ${m.balance > 0 ? 'positive' : m.balance < 0 ? 'negative' : ''}" data-member-id="${m.member_id}">
                        <div class="member-info">
                            <span class="member-name">${m.member_name}</span>
                            ${Math.abs(m.balance) < 0.01 && canDeleteData.is_creator ? `
                                <button class="btn-remove-member" onclick="removeMember('${groupId}', '${m.member_id}', '${m.member_name}')" title="Remove member">
                                    <i class="fas fa-times"></i>
                                </button>
                            ` : ''}
                        </div>
                        <span class="balance-amount">
                            ${m.balance > 0 ? '+' : ''}${formatCurrency(m.balance)}
                        </span>
                    </div>
                `).join('')}
            </div>
            ${balancesData.suggested_settlements.length > 0 ? `
                <h4>Suggested Settlements</h4>
                <div class="settlements-list">
                    ${balancesData.suggested_settlements.map(s => `
                        <div class="settlement-item">
                            <span>${s.from_member_name} pays ${s.to_member_name}</span>
                            <span class="amount">${formatCurrency(s.amount)}</span>
                        </div>
                    `).join('')}
                </div>
            ` : ''}
        `;

        // Render activity feed
        const activities = activityData.activities || [];
        activityDiv.innerHTML = `
            <h4><i class="fas fa-stream"></i> Activity Feed</h4>
            <div class="activity-list">
                ${activities.length === 0 ? '<p class="empty">No activity yet</p>' : activities.map(a => {
                    const date = formatDateIST(a.timestamp);
                    if (a.type === 'expense') {
                        return `
                            <div class="activity-item expense-activity">
                                <div class="activity-icon"><i class="fas fa-receipt"></i></div>
                                <div class="activity-content">
                                    <span class="activity-text"><strong>${a.actor}</strong> added expense <strong>${a.description}</strong></span>
                                    <span class="activity-meta">${formatCurrency(a.amount)} · ${date}</span>
                                </div>
                            </div>
                        `;
                    } else {
                        return `
                            <div class="activity-item settlement-activity">
                                <div class="activity-icon"><i class="fas fa-handshake"></i></div>
                                <div class="activity-content">
                                    <span class="activity-text"><strong>${a.actor}</strong> settled <strong>${formatCurrency(a.amount)}</strong> to <strong>${a.recipient}</strong></span>
                                    ${a.notes ? `<span class="activity-note">"${a.notes}"</span>` : ''}
                                    <span class="activity-meta">${date}</span>
                                </div>
                            </div>
                        `;
                    }
                }).join('')}
            </div>
        `;

        // Render expenses with payer info
        expensesDiv.innerHTML = `
            <h4>${t('splits.expenses')} (${expenses.length})</h4>
            <div class="expenses-list">
                ${expenses.length === 0 ? `<p class="empty">${t('splits.noExpenses')}</p>` : expenses.map(e => `
                    <div class="expense-item">
                        <div class="expense-info">
                            <span class="description">${e.description}</span>
                            <span class="meta">${e.paid_by_name || 'Unknown'} ${currentLanguage === 'hi' ? 'ने भुगतान किया' : 'paid'} · ${formatDateIST(e.expense_date)}</span>
                        </div>
                        <span class="amount">${formatCurrency(e.total_amount)}</span>
                    </div>
                `).join('')}
            </div>
        `;

        modal.classList.remove('hidden');
    } catch (error) {
        console.error('Error loading group details:', error);
        showNotification('Failed to load group details', 'error');
    }
}

// Close group modal
function closeGroupModal() {
    const modal = document.getElementById('groupDetailsModal');
    if (modal) {
        modal.classList.add('hidden');
    }
}

// Load people summary
async function loadPeopleSummary() {
    const container = document.getElementById('peopleSummaryList');
    if (!container) return;

    try {
        const response = await fetchWithAuth(`${API_BASE_URL}/splits/people-summary`);
        if (!response) return;

        const data = await response.json();

        if (!data.people || data.people.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-user-friends"></i>
                    <p>${t('splits.noPeople')}</p>
                </div>
            `;
            return;
        }

        container.innerHTML = data.people.map(person => `
            <div class="person-item ${person.net_balance > 0 ? 'positive' : person.net_balance < 0 ? 'negative' : ''}">
                <div class="person-info">
                    <div class="person-name">${person.person_name}</div>
                    <div class="person-groups">${person.groups.join(', ')}</div>
                </div>
                <div class="person-balance">
                    ${person.net_balance > 0
                        ? `<span class="owed">${t('splits.owesYou')} ${formatCurrency(person.net_balance)}</span>`
                        : person.net_balance < 0
                            ? `<span class="owe">${t('splits.youOweThem')} ${formatCurrency(Math.abs(person.net_balance))}</span>`
                            : `<span class="settled">${t('splits.settled')}</span>`
                    }
                </div>
            </div>
        `).join('');
    } catch (error) {
        console.error('Error loading people summary:', error);
        container.innerHTML = '<div class="empty-state">Failed to load people summary</div>';
    }
}

// Open add expense modal
async function openAddExpenseModal(groupId) {
    try {
        // Get group details to populate members
        const response = await fetchWithAuth(`${API_BASE_URL}/splits/groups/${groupId}`);
        if (!response) return;

        const group = await response.json();

        // Set group ID
        document.getElementById('expenseGroupId').value = groupId;

        // Populate "Paid By" dropdown
        const paidBySelect = document.getElementById('groupExpensePaidBy');
        paidBySelect.innerHTML = '<option value="">Select who paid...</option>' +
            (group.members || []).map(m =>
                `<option value="${m.id}">${m.name}</option>`
            ).join('');

        // Populate participants checkboxes
        const participantsDiv = document.getElementById('groupExpenseParticipants');
        participantsDiv.innerHTML = (group.members || []).map(m => `
            <label class="checkbox-label">
                <input type="checkbox" name="participant" value="${m.id}" checked>
                ${m.name}
            </label>
        `).join('');

        // Show modal
        const modal = document.getElementById('addExpenseModal');
        modal.classList.remove('hidden');
    } catch (error) {
        console.error('Error loading group for add expense:', error);
        showNotification('Failed to load group details', 'error');
    }
}

// Close add expense modal
function closeAddExpenseModal() {
    const modal = document.getElementById('addExpenseModal');
    if (modal) {
        modal.classList.add('hidden');
    }
}

// Handle add expense to group form
async function handleAddExpenseToGroup(e) {
    e.preventDefault();

    const groupId = document.getElementById('expenseGroupId').value;
    const description = document.getElementById('groupExpenseDescription').value;
    const amount = parseFloat(document.getElementById('groupExpenseAmount').value);
    const splitType = document.getElementById('groupExpenseSplitType').value;
    const category = document.getElementById('groupExpenseCategory').value;
    const paidBy = document.getElementById('groupExpensePaidBy').value;

    // Get selected participants
    const participantCheckboxes = document.querySelectorAll('input[name="participant"]:checked');
    const participants = Array.from(participantCheckboxes).map(cb => ({
        member_id: cb.value
    }));

    if (participants.length === 0) {
        showNotification('Please select at least one participant', 'error');
        return;
    }

    try {
        const response = await fetchWithAuth(`${API_BASE_URL}/splits/groups/${groupId}/expenses`, {
            method: 'POST',
            body: JSON.stringify({
                description,
                total_amount: amount,
                paid_by: paidBy,
                split_type: splitType,
                category,
                participants
            })
        });

        if (!response) return;

        if (response.ok) {
            showNotification('Expense added successfully!', 'success');
            document.getElementById('addExpenseToGroupForm').reset();
            closeAddExpenseModal();

            // Refresh group details if modal is open
            const groupModal = document.getElementById('groupDetailsModal');
            if (!groupModal.classList.contains('hidden')) {
                viewGroupDetails(groupId);
            }

            await loadSplitSummary();
            await loadPeopleSummary();
        } else {
            const error = await response.json();
            showNotification(error.detail || 'Failed to add expense', 'error');
        }
    } catch (error) {
        console.error('Error adding expense:', error);
        showNotification('Failed to add expense', 'error');
    }
}

// Delete group
async function deleteGroup(groupId) {
    // Check if can delete first
    try {
        const checkResponse = await fetchWithAuth(`${API_BASE_URL}/splits/groups/${groupId}/can-delete`);
        if (!checkResponse) return;

        const checkData = await checkResponse.json();

        if (!checkData.is_creator) {
            showNotification('Only the group creator can delete the group', 'error');
            return;
        }

        if (!checkData.can_delete) {
            showNotification('Cannot delete group with unsettled balances. Please settle all debts first.', 'error');
            return;
        }

        if (!confirm('Are you sure you want to delete this group? All expenses will be archived.')) {
            return;
        }

        const response = await fetchWithAuth(`${API_BASE_URL}/splits/groups/${groupId}`, {
            method: 'DELETE'
        });

        if (!response) return;

        if (response.ok) {
            showNotification('Group deleted successfully!', 'success');
            closeGroupModal();
            await loadMyGroups();
            await loadSplitSummary();
            await loadPeopleSummary();
        } else {
            const error = await response.json();
            showNotification(error.detail || 'Failed to delete group', 'error');
        }
    } catch (error) {
        console.error('Error deleting group:', error);
        showNotification('Failed to delete group', 'error');
    }
}

// Open settlement modal
async function openSettlementModal(groupId) {
    try {
        // Load group details to populate members
        const response = await fetchWithAuth(`${API_BASE_URL}/splits/groups/${groupId}`);
        if (!response) return;

        const group = await response.json();

        // Load balances to show who owes what
        const balancesResponse = await fetchWithAuth(`${API_BASE_URL}/splits/groups/${groupId}/balances`);
        const balancesData = balancesResponse ? await balancesResponse.json() : { members: [] };

        // Set group ID
        document.getElementById('settlementGroupId').value = groupId;

        // Create options with balance info
        const fromSelect = document.getElementById('settlementFrom');
        const toSelect = document.getElementById('settlementTo');

        // Filter members by balance: negative = owes money (can pay), positive = is owed (can receive)
        const debtors = balancesData.members.filter(m => m.balance < -0.01);
        const creditors = balancesData.members.filter(m => m.balance > 0.01);

        fromSelect.innerHTML = '<option value="">Select payer...</option>' +
            debtors.map(m =>
                `<option value="${m.member_id}">${m.member_name} (owes ${formatCurrency(Math.abs(m.balance))})</option>`
            ).join('');

        toSelect.innerHTML = '<option value="">Select recipient...</option>' +
            creditors.map(m =>
                `<option value="${m.member_id}">${m.member_name} (owed ${formatCurrency(m.balance)})</option>`
            ).join('');

        // Show modal
        const modal = document.getElementById('settlementModal');
        modal.classList.remove('hidden');
    } catch (error) {
        console.error('Error loading group for settlement:', error);
        showNotification('Failed to load group details', 'error');
    }
}

// Close settlement modal
function closeSettlementModal() {
    const modal = document.getElementById('settlementModal');
    if (modal) {
        modal.classList.add('hidden');
    }
}

// Handle record settlement form
async function handleRecordSettlement(e) {
    e.preventDefault();

    const groupId = document.getElementById('settlementGroupId').value;
    const fromMemberId = document.getElementById('settlementFrom').value;
    const toMemberId = document.getElementById('settlementTo').value;
    const amount = parseFloat(document.getElementById('settlementAmount').value);
    const notes = document.getElementById('settlementNotes').value;

    if (fromMemberId === toMemberId) {
        showNotification('Payer and recipient cannot be the same person', 'error');
        return;
    }

    try {
        const response = await fetchWithAuth(`${API_BASE_URL}/splits/groups/${groupId}/settlements`, {
            method: 'POST',
            body: JSON.stringify({
                from_member_id: fromMemberId,
                to_member_id: toMemberId,
                amount: amount,
                notes: notes
            })
        });

        if (!response) return;

        if (response.ok) {
            showNotification('Settlement recorded successfully!', 'success');
            document.getElementById('recordSettlementForm').reset();
            closeSettlementModal();

            // Refresh all data to show updated balances
            await viewGroupDetails(groupId);
            await loadSplitSummary();
            await loadPeopleSummary();
        } else {
            const error = await response.json();
            showNotification(error.detail || 'Failed to record settlement', 'error');
        }
    } catch (error) {
        console.error('Error recording settlement:', error);
        showNotification('Failed to record settlement', 'error');
    }
}

// Remove member from group
async function removeMember(groupId, memberId, memberName) {
    if (!confirm(`Remove ${memberName} from the group? They must have zero balance.`)) {
        return;
    }

    try {
        const response = await fetchWithAuth(`${API_BASE_URL}/splits/groups/${groupId}/members/${memberId}`, {
            method: 'DELETE'
        });

        if (!response) return;

        if (response.ok) {
            showNotification(`${memberName} removed from group`, 'success');
            // Refresh group details
            viewGroupDetails(groupId);
        } else {
            const error = await response.json();
            showNotification(error.detail || 'Failed to remove member', 'error');
        }
    } catch (error) {
        console.error('Error removing member:', error);
        showNotification('Failed to remove member', 'error');
    }
}

// ============ PROFILE MANAGEMENT ============

// Show profile modal
async function showProfile() {
    toggleUserMenu();

    // Load user data
    const user = JSON.parse(localStorage.getItem('user') || sessionStorage.getItem('user') || '{}');

    // Populate profile form
    document.getElementById('profileName').textContent = user.full_name || user.username || 'User';
    document.getElementById('profileEmail').textContent = user.email || 'user@example.com';
    document.getElementById('profileFullName').value = user.full_name || '';
    document.getElementById('profileUsername').value = user.username || '';
    document.getElementById('profileEmailInput').value = user.email || '';
    document.getElementById('profileCurrency').value = user.preferred_currency || 'INR';
    document.getElementById('profileLanguage').value = currentLanguage;

    // Load stats
    await loadProfileStats();

    // Show modal
    const modal = document.getElementById('profileModal');
    modal.classList.remove('hidden');
}

// Close profile modal
function closeProfileModal() {
    const modal = document.getElementById('profileModal');
    modal.classList.add('hidden');
}

// Load profile stats
async function loadProfileStats() {
    try {
        // Get transaction count
        const txnResponse = await fetchWithAuth(`${API_BASE_URL}/transactions/?limit=1`);
        if (txnResponse) {
            const txnData = await txnResponse.json();
            document.getElementById('profileTransactions').textContent = txnData.total_count || 0;
        }

        // Get group count
        const groupResponse = await fetchWithAuth(`${API_BASE_URL}/splits/groups`);
        if (groupResponse) {
            const groups = await groupResponse.json();
            document.getElementById('profileGroups').textContent = groups.length || 0;
        }

        // Get user join date from stored user data
        const user = JSON.parse(localStorage.getItem('user') || sessionStorage.getItem('user') || '{}');
        if (user.created_at) {
            const date = new Date(user.created_at);
            document.getElementById('profileJoined').textContent = date.toLocaleDateString();
        } else {
            document.getElementById('profileJoined').textContent = 'Recently';
        }
    } catch (error) {
        console.error('Error loading profile stats:', error);
    }
}

// Handle profile form submission
async function handleProfileUpdate(e) {
    e.preventDefault();

    const fullName = document.getElementById('profileFullName').value;
    const email = document.getElementById('profileEmailInput').value;
    const currency = document.getElementById('profileCurrency').value;
    const language = document.getElementById('profileLanguage').value;

    try {
        const response = await fetchWithAuth(`${API_BASE_URL}/auth/me`, {
            method: 'PUT',
            body: JSON.stringify({
                full_name: fullName,
                email: email,
                preferred_currency: currency,
                language: language
            })
        });

        if (!response) return;

        if (response.ok) {
            // Update stored user data
            const user = JSON.parse(localStorage.getItem('user') || sessionStorage.getItem('user') || '{}');
            user.full_name = fullName;
            user.email = email;
            user.preferred_currency = currency;

            if (localStorage.getItem('user')) {
                localStorage.setItem('user', JSON.stringify(user));
            } else {
                sessionStorage.setItem('user', JSON.stringify(user));
            }

            // Apply language change immediately
            if (language !== currentLanguage) {
                changeLanguage(language);
            }

            showNotification('Profile updated successfully!', 'success');
            closeProfileModal();

            // Refresh user display
            loadUserInfo();
        } else {
            const error = await response.json();
            showNotification(error.detail || 'Failed to update profile', 'error');
        }
    } catch (error) {
        console.error('Error updating profile:', error);
        showNotification('Failed to update profile', 'error');
    }
}

// Show change password modal
function showChangePasswordModal() {
    closeProfileModal();
    const modal = document.getElementById('changePasswordModal');
    modal.classList.remove('hidden');
}

// Close change password modal
function closeChangePasswordModal() {
    const modal = document.getElementById('changePasswordModal');
    modal.classList.add('hidden');
    document.getElementById('changePasswordForm').reset();
}

// Handle change password
async function handleChangePassword(e) {
    e.preventDefault();

    const currentPassword = document.getElementById('currentPassword').value;
    const newPassword = document.getElementById('newPassword').value;
    const confirmPassword = document.getElementById('confirmPassword').value;

    if (newPassword !== confirmPassword) {
        showNotification('New passwords do not match', 'error');
        return;
    }

    try {
        const response = await fetchWithAuth(`${API_BASE_URL}/auth/me/change-password`, {
            method: 'POST',
            body: JSON.stringify({
                current_password: currentPassword,
                new_password: newPassword
            })
        });

        if (!response) return;

        if (response.ok) {
            showNotification('Password changed successfully!', 'success');
            closeChangePasswordModal();
        } else {
            const error = await response.json();
            showNotification(error.detail || 'Failed to change password', 'error');
        }
    } catch (error) {
        console.error('Error changing password:', error);
        showNotification('Failed to change password', 'error');
    }
}

// Setup profile form listeners
document.addEventListener('DOMContentLoaded', () => {
    const profileForm = document.getElementById('profileForm');
    if (profileForm) {
        profileForm.addEventListener('submit', handleProfileUpdate);
    }

    const changePasswordForm = document.getElementById('changePasswordForm');
    if (changePasswordForm) {
        changePasswordForm.addEventListener('submit', handleChangePassword);
    }
});

// Make profile functions available globally
window.showProfile = showProfile;
window.closeProfileModal = closeProfileModal;
window.showChangePasswordModal = showChangePasswordModal;
window.closeChangePasswordModal = closeChangePasswordModal;
window.loadProfileStats = loadProfileStats;

// Make split functions available globally
window.loadSplitExpenses = loadSplitExpenses;
window.viewGroupDetails = viewGroupDetails;
window.closeGroupModal = closeGroupModal;
window.handleCreateGroup = handleCreateGroup;
window.handleQuickSplit = handleQuickSplit;
window.loadPeopleSummary = loadPeopleSummary;
window.openAddExpenseModal = openAddExpenseModal;
window.closeAddExpenseModal = closeAddExpenseModal;
window.handleAddExpenseToGroup = handleAddExpenseToGroup;
window.deleteGroup = deleteGroup;
window.openSettlementModal = openSettlementModal;
window.closeSettlementModal = closeSettlementModal;
window.handleRecordSettlement = handleRecordSettlement;
window.removeMember = removeMember;