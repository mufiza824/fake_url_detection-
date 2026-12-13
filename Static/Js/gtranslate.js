
(function () {

    const languageCodes = {
        English: "en",
        Hindi: "hi",
        Gujarati: "gu"
    };

    let currentLanguage = "en";
    let observer = null;
    let translationTimer = null;

    // Save language preference
    function setGoogleLanguage(language) {

        currentLanguage = languageCodes[language] || "en";

        document.cookie =
            `googtrans=/en/${currentLanguage}; path=/; max-age=31536000; SameSite=Lax`;
    }

    // Called from Admin Settings
    window.applyAdminLanguage = function (language) {

        setGoogleLanguage(language);
        window.location.reload();

    };

    // Re-translate dynamically added content
    function observeDynamicContent() {

        if (!document.body || observer) return;

        observer = new MutationObserver(function (mutations) {

            const newContentAdded = mutations.some(function (mutation) {
                return mutation.addedNodes.length > 0;
            });

            if (!newContentAdded || currentLanguage === "en") return;

            clearTimeout(translationTimer);

            translationTimer = setTimeout(function () {

                if (typeof window.doGTranslate === "function") {

                    observer.disconnect();

                    window.doGTranslate("en|" + currentLanguage);

                    setTimeout(function () {
                        observer.observe(document.body, {
                            childList: true,
                            subtree: true
                        });
                    }, 1500);

                }

            }, 1000);

        });

        observer.observe(document.body, {
            childList: true,
            subtree: true
        });
    }

    // Initialize GTranslate
    async function initializeTranslation() {

        try {

            const response = await fetch("/admin/api/settings");

            if (response.ok) {

                const settings = await response.json();

                setGoogleLanguage(settings.language || "English");

            }

        } catch (error) {

            console.error("Language loading error:", error);

        }

        window.gtranslateSettings = {
            default_language: "en",
            languages: ["en", "gu", "hi"],
            native_language_names: true,
            wrapper_selector: ".gtranslate_wrapper"
        };

        const wrapper = document.createElement("div");
        wrapper.className = "gtranslate_wrapper";
        wrapper.style.display = "none";

        document.body.appendChild(wrapper);

        const script = document.createElement("script");

        script.src = "https://cdn.gtranslate.net/widgets/latest/dropdown.js";
        script.defer = true;

        script.onload = function () {
            observeDynamicContent();
        };

        document.body.appendChild(script);

    }

    initializeTranslation();

})();
