// Theme management for GameShelf (dark = default game-store; light = optional)
(function () {
    'use strict';

    const THEME_STORAGE_KEY = 'gameshelf-theme';
    const THEME_ATTRIBUTE = 'data-theme';

    function getTheme() {
        const stored = localStorage.getItem(THEME_STORAGE_KEY);
        if (stored === 'light' || stored === 'dark') {
            return stored;
        }

        if (window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches) {
            return 'light';
        }

        return 'dark';
    }

    function setTheme(theme) {
        if (theme === 'light') {
            document.documentElement.setAttribute(THEME_ATTRIBUTE, 'light');
        } else {
            document.documentElement.removeAttribute(THEME_ATTRIBUTE);
        }
        localStorage.setItem(THEME_STORAGE_KEY, theme);
        updateThemeToggleIcon(theme);
    }

    function toggleTheme() {
        const newTheme = getTheme() === 'dark' ? 'light' : 'dark';
        setTheme(newTheme);
    }

    function updateThemeToggleIcon(theme) {
        const toggleBtn = document.getElementById('theme-toggle');
        if (!toggleBtn) return;

        const icon = toggleBtn.querySelector('span');
        if (!icon) return;

        if (theme === 'dark') {
            toggleBtn.setAttribute('aria-label', 'Switch to light mode');
            toggleBtn.setAttribute('title', 'Switch to light mode');
            icon.textContent = '◐';
        } else {
            toggleBtn.setAttribute('aria-label', 'Switch to dark mode');
            toggleBtn.setAttribute('title', 'Switch to dark mode');
            icon.textContent = '◑';
        }
    }

    function initTheme() {
        setTheme(getTheme());

        if (window.matchMedia) {
            const mediaQuery = window.matchMedia('(prefers-color-scheme: dark)');
            mediaQuery.addEventListener('change', (e) => {
                if (!localStorage.getItem(THEME_STORAGE_KEY)) {
                    setTheme(e.matches ? 'dark' : 'light');
                }
            });
        }

        const toggleBtn = document.getElementById('theme-toggle');
        if (toggleBtn) {
            toggleBtn.addEventListener('click', toggleTheme);
        }
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initTheme);
    } else {
        initTheme();
    }

    window.GameShelfTheme = {
        toggle: toggleTheme,
        set: setTheme,
        get: getTheme
    };
})();
