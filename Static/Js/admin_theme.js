
document.addEventListener("DOMContentLoaded", async function () {

    const translations = {
        English: {
            dashboard: "Admin Dashboard",
            manageUsers: "Manage Users",
            scanHistory: "Scan History",
            feedback: "Manage Feedback",
            contact: "Contact Settings",
            passwordHistory: "Password History",
            settings: "Settings",
            logout: "Logout",

            totalUsers: "Total Users",
            urlsChecked: "URLs Checked",
            safeUrls: "Safe URLs",
            suspiciousUrls: "Suspicious URLs",
            fakeUrls: "Fake URLs",
            recentUsers: "Recent Registered Users",

            appearance: "Appearance Settings",
            language: "Language Settings",
            notifications: "Notification Settings",
            save: "Save Settings",

            userManagement: "User Management",
            manageUsersTitle: "Manage Registered Users 👥",
            manageUsersDesc: "View and manage all registered users of your URL Guard platform.",
            manageUsersSubtitle: "Manage and monitor registered users on URL Guard",
            registeredAccounts: "Registered user accounts",
            allUsers: "All Registered Users",
            searchUsers: "View and search user account information",
            searchPlaceholder: "Search by username, email or mobile...",
            search: "Search",
            username: "Username",
            email: "Email",
            mobile: "Mobile",
            role: "Role",
            loadingUsers: "Loading users...",
            loadingRecords: "Loading user records...",

            urlScanHistory: "URL Scan History",
            scanDescription: "Monitor and review all URL scans performed by registered users. View scan results, risk scores and detection reasons in one place.",
            totalScans: "Total URL Scans",
            allScanRecords: "All Scan Records",
            scanSearchPlaceholder: "Search by User ID, URL, Domain, Status or Reason...",
            scanId: "SCAN ID",
            userId: "USER ID",
            url: "URL",
            domain: "DOMAIN",
            status: "STATUS",
            riskScore: "RISK SCORE",
            reason: "REASON",
            dateTime: "DATE & TIME",
            loadingHistory: "Loading scan history..."
        },

        Hindi: {
            dashboard: "एडमिन डैशबोर्ड",
            manageUsers: "यूज़र प्रबंधन",
            scanHistory: "स्कैन इतिहास",
            feedback: "फीडबैक प्रबंधन",
            contact: "संपर्क सेटिंग्स",
            passwordHistory: "पासवर्ड इतिहास",
            settings: "सेटिंग्स",
            logout: "लॉगआउट",

            totalUsers: "कुल यूज़र",
            urlsChecked: "जाँचे गए URL",
            safeUrls: "सुरक्षित URL",
            suspiciousUrls: "संदिग्ध URL",
            fakeUrls: "नकली URL",
            recentUsers: "हाल ही में रजिस्टर हुए यूज़र",

            appearance: "दिखावट सेटिंग्स",
            language: "भाषा सेटिंग्स",
            notifications: "नोटिफिकेशन सेटिंग्स",
            save: "सेटिंग्स सेव करें",

            userManagement: "यूज़र प्रबंधन",
            manageUsersTitle: "रजिस्टर्ड यूज़र्स को मैनेज करें 👥",
            manageUsersDesc: "अपने प्लेटफॉर्म के सभी रजिस्टर्ड यूज़र्स देखें और मैनेज करें।",
            manageUsersSubtitle: "रजिस्टर्ड यूज़र्स की निगरानी और प्रबंधन करें",
            registeredAccounts: "रजिस्टर्ड यूज़र अकाउंट",
            allUsers: "सभी रजिस्टर्ड यूज़र्स",
            searchUsers: "यूज़र अकाउंट की जानकारी देखें और खोजें",
            searchPlaceholder: "यूज़रनेम, ईमेल या मोबाइल से खोजें...",
            search: "खोजें",
            username: "यूज़रनेम",
            email: "ईमेल",
            mobile: "मोबाइल",
            role: "भूमिका",
            loadingUsers: "यूज़र्स लोड हो रहे हैं...",
            loadingRecords: "यूज़र रिकॉर्ड लोड हो रहे हैं...",

            urlScanHistory: "URL स्कैन इतिहास",
            scanDescription: "रजिस्टर्ड यूज़र्स द्वारा किए गए सभी URL स्कैन की निगरानी करें। स्कैन परिणाम, जोखिम स्कोर और पहचान के कारण एक ही जगह देखें।",
            totalScans: "कुल URL स्कैन",
            allScanRecords: "सभी स्कैन रिकॉर्ड",
            scanSearchPlaceholder: "यूज़र ID, URL, डोमेन, स्थिति या कारण से खोजें...",
            scanId: "स्कैन ID",
            userId: "यूज़र ID",
            url: "URL",
            domain: "डोमेन",
            status: "स्थिति",
            riskScore: "जोखिम स्कोर",
            reason: "कारण",
            dateTime: "दिनांक और समय",
            loadingHistory: "स्कैन इतिहास लोड हो रहा है..."
        },

        Gujarati: {
            dashboard: "એડમિન ડેશબોર્ડ",
            manageUsers: "યુઝર મેનેજમેન્ટ",
            scanHistory: "સ્કેન ઇતિહાસ",
            feedback: "ફીડબેક મેનેજમેન્ટ",
            contact: "સંપર્ક સેટિંગ્સ",
            passwordHistory: "પાસવર્ડ ઇતિહાસ",
            settings: "સેટિંગ્સ",
            logout: "લૉગઆઉટ",

            totalUsers: "કુલ યુઝર્સ",
            urlsChecked: "ચકાસેલા URL",
            safeUrls: "સુરક્ષિત URL",
            suspiciousUrls: "શંકાસ્પદ URL",
            fakeUrls: "નકલી URL",
            recentUsers: "તાજેતરમાં રજિસ્ટર થયેલા યુઝર્સ",

            appearance: "દેખાવ સેટિંગ્સ",
            language: "ભાષા સેટિંગ્સ",
            notifications: "નોટિફિકેશન સેટિંગ્સ",
            save: "સેટિંગ્સ સેવ કરો",

            userManagement: "યુઝર મેનેજમેન્ટ",
            manageUsersTitle: "રજિસ્ટર્ડ યુઝર્સનું સંચાલન કરો 👥",
            manageUsersDesc: "તમારા પ્લેટફોર્મના બધા રજિસ્ટર્ડ યુઝર્સ જુઓ અને મેનેજ કરો.",
            manageUsersSubtitle: "રજિસ્ટર્ડ યુઝર્સનું નિરીક્ષણ અને સંચાલન કરો",
            registeredAccounts: "રજિસ્ટર્ડ યુઝર એકાઉન્ટ્સ",
            allUsers: "બધા રજિસ્ટર્ડ યુઝર્સ",
            searchUsers: "યુઝર એકાઉન્ટની માહિતી જુઓ અને શોધો",
            searchPlaceholder: "યુઝરનેમ, ઈમેલ અથવા મોબાઇલથી શોધો...",
            search: "શોધો",
            username: "યુઝરનેમ",
            email: "ઈમેલ",
            mobile: "મોબાઇલ",
            role: "ભૂમિકા",
            loadingUsers: "યુઝર્સ લોડ થઈ રહ્યા છે...",
            loadingRecords: "યુઝર રેકોર્ડ લોડ થઈ રહ્યા છે...",

            urlScanHistory: "URL સ્કેન ઇતિહાસ",
            scanDescription: "રજિસ્ટર્ડ યુઝર્સ દ્વારા કરવામાં આવેલા બધા URL સ્કેનનું નિરીક્ષણ કરો. સ્કેન પરિણામો, જોખમ સ્કોર અને ઓળખના કારણો એક જ જગ્યાએ જુઓ.",
            totalScans: "કુલ URL સ્કેન",
            allScanRecords: "બધા સ્કેન રેકોર્ડ",
            scanSearchPlaceholder: "યુઝર ID, URL, ડોમેન, સ્થિતિ અથવા કારણથી શોધો...",
            scanId: "સ્કેન ID",
            userId: "યુઝર ID",
            url: "URL",
            domain: "ડોમેન",
            status: "સ્થિતિ",
            riskScore: "જોખમ સ્કોર",
            reason: "કારણ",
            dateTime: "તારીખ અને સમય",
            loadingHistory: "સ્કેન ઇતિહાસ લોડ થઈ રહ્યો છે..."
        }
    };

    try {

        const response = await fetch("/admin/api/settings");

        if (!response.ok) return;

        const settings = await response.json();

        // THEME
        document.body.classList.toggle(
            "dark-theme",
            settings.theme === "Dark"
        );

        // LANGUAGE
        const selectedLanguage =
            translations[settings.language] || translations.English;

        // SIDEBAR
        document.querySelectorAll(".sidebar-nav a").forEach(link => {

            const text = link.textContent.trim();

            if (text.includes("Dashboard")) {
                link.textContent = "▦ " + selectedLanguage.dashboard;
            }
            else if (text.includes("Manage Users")) {
                link.textContent = "♙ " + selectedLanguage.manageUsers;
            }
            else if (text.includes("Scan History")) {
                link.textContent = "◷ " + selectedLanguage.scanHistory;
            }
            else if (text.includes("Manage Feedback")) {
                link.textContent = "✉ " + selectedLanguage.feedback;
            }
            else if (text.includes("Contact Settings")) {
                link.textContent = "📞 " + selectedLanguage.contact;
            }
            else if (text.includes("Password History")) {
                link.textContent = "🕘 " + selectedLanguage.passwordHistory;
            }
            else if (text.includes("Settings")) {
                link.textContent = "⚙ " + selectedLanguage.settings;
            }

        });

        // LOGOUT
        document.querySelectorAll(".sidebar-bottom a").forEach(link => {
            link.textContent = "↪ " + selectedLanguage.logout;
        });

        // ALL PAGE TEXT
        const textMap = {

            "Admin Dashboard": selectedLanguage.dashboard,

            "Total Users": selectedLanguage.totalUsers,
            "URLs Checked": selectedLanguage.urlsChecked,
            "Safe URLs": selectedLanguage.safeUrls,
            "Suspicious URLs": selectedLanguage.suspiciousUrls,
            "Fake URLs": selectedLanguage.fakeUrls,
            "Recent Registered Users": selectedLanguage.recentUsers,

            "Appearance Settings": selectedLanguage.appearance,
            "Language Settings": selectedLanguage.language,
            "Notification Settings": selectedLanguage.notifications,

            "User Management": selectedLanguage.userManagement,
            "Manage Registered Users 👥": selectedLanguage.manageUsersTitle,
            "View and manage all registered users of your URL Guard platform.": selectedLanguage.manageUsersDesc,
            "Manage and monitor registered users on URL Guard": selectedLanguage.manageUsersSubtitle,
            "Registered user accounts": selectedLanguage.registeredAccounts,
            "All Registered Users": selectedLanguage.allUsers,
            "View and search user account information": selectedLanguage.searchUsers,

            "Search": selectedLanguage.search,
            "ID": "ID",
            "Username": selectedLanguage.username,
            "Email": selectedLanguage.email,
            "Mobile": selectedLanguage.mobile,
            "Role": selectedLanguage.role,

            "Loading users...": selectedLanguage.loadingUsers,
            "Loading user records...": selectedLanguage.loadingRecords,

            "Scan History": selectedLanguage.scanHistory,
            "URL Scan History": selectedLanguage.urlScanHistory,
            "Monitor and review all URL scans performed by registered users. View scan results, risk scores and detection reasons in one place.": selectedLanguage.scanDescription,
            "Total URL Scans": selectedLanguage.totalScans,
            "All Scan Records": selectedLanguage.allScanRecords,
            "SCAN ID": selectedLanguage.scanId,
            "USER ID": selectedLanguage.userId,
            "URL": selectedLanguage.url,
            "DOMAIN": selectedLanguage.domain,
            "STATUS": selectedLanguage.status,
            "RISK SCORE": selectedLanguage.riskScore,
            "REASON": selectedLanguage.reason,
            "DATE & TIME": selectedLanguage.dateTime,
            "Loading scan history...": selectedLanguage.loadingHistory,
            "Loading records...": selectedLanguage.loadingRecords

        };

        document.querySelectorAll(
            "h1, h2, h3, h4, p, button, th, td"
        ).forEach(element => {

            const original = element.textContent.trim().replace(/\s+/g, " ");

            if (textMap[original]) {
                element.textContent = textMap[original];
            }

        });

        // INPUT PLACEHOLDER
        const searchInput = document.getElementById("searchInput");

        if (searchInput) {

            if (searchInput.placeholder.includes("User ID")) {
                searchInput.placeholder = selectedLanguage.scanSearchPlaceholder;
            }
            else {
                searchInput.placeholder = selectedLanguage.searchPlaceholder;
            }

        }

        // SETTINGS SAVE BUTTON
        const saveButton = document.getElementById("saveSettings");

        if (saveButton) {
            saveButton.textContent = selectedLanguage.save;
        }

    } catch (error) {

        console.error("Settings loading error:", error);

    }

});
