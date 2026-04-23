/**
 * components.js
 * Shared component loader untuk Desa Wisata Munggu.
 * Memuat navbar & footer dari file terpisah, lalu menginisialisasi
 * dark mode toggle, menu overlay, dan active navigation state.
 */

(function () {
    'use strict';

    // ─── 1. DARK MODE: Terapkan tema sebelum render agar tidak flicker ───
    const htmlElement = document.documentElement;
    if (
        localStorage.getItem('color-theme') === 'dark' ||
        (!('color-theme' in localStorage) &&
            window.matchMedia('(prefers-color-scheme: dark)').matches)
    ) {
        htmlElement.classList.add('dark');
    }

    // ─── 2. LOAD KOMPONEN ───────────────────────────────────────────────
    async function loadComponent(url, placeholderId) {
        const placeholder = document.getElementById(placeholderId);
        if (!placeholder) return;
        try {
            const response = await fetch(url);
            if (!response.ok) throw new Error(`Gagal memuat ${url}`);
            const html = await response.text();
            placeholder.innerHTML = html;
        } catch (error) {
            console.error('Components Loader:', error);
        }
    }

    async function initComponents() {
        // Muat navbar dan footer secara paralel
        await Promise.all([
            loadComponent('components/navbar.html', 'navbar-placeholder'),
            loadComponent('components/footer.html', 'footer-placeholder')
        ]);

        // Setelah komponen ter-load, inisialisasi fungsionalitas
        initThemeToggle();
        initMenuToggle();
        highlightActiveNav();
    }

    // ─── 3. DARK MODE TOGGLE ────────────────────────────────────────────
    function initThemeToggle() {
        const themeBtn = document.getElementById('theme-toggle');
        const themeIcon = document.getElementById('theme-icon');
        if (!themeBtn || !themeIcon) return;

        // Sinkronkan icon dengan state saat ini
        if (htmlElement.classList.contains('dark')) {
            themeIcon.classList.replace('fa-moon', 'fa-sun');
        }

        themeBtn.addEventListener('click', () => {
            htmlElement.classList.toggle('dark');
            const isDark = htmlElement.classList.contains('dark');
            localStorage.setItem('color-theme', isDark ? 'dark' : 'light');
            themeIcon.classList.replace(
                isDark ? 'fa-moon' : 'fa-sun',
                isDark ? 'fa-sun' : 'fa-moon'
            );
        });
    }

    // ─── 4. MENU OVERLAY TOGGLE ─────────────────────────────────────────
    function initMenuToggle() {
        const menuBtn = document.getElementById('menu-toggle');
        const closeBtn = document.getElementById('close-menu');
        const menuCard = document.getElementById('overlay-menu');
        const backdrop = document.getElementById('menu-backdrop');
        if (!menuBtn || !closeBtn || !menuCard || !backdrop) return;

        function toggleMenu() {
            const isActive = menuCard.classList.contains('opacity-100');
            if (isActive) {
                menuCard.classList.remove('opacity-100', 'pointer-events-auto', 'scale-100');
                menuCard.classList.add('opacity-0', 'pointer-events-none', 'scale-95');
                backdrop.classList.remove('opacity-100', 'pointer-events-auto');
                backdrop.classList.add('opacity-0', 'pointer-events-none');
                document.body.style.overflow = 'auto';
            } else {
                menuCard.classList.remove('opacity-0', 'pointer-events-none', 'scale-95');
                menuCard.classList.add('opacity-100', 'pointer-events-auto', 'scale-100');
                backdrop.classList.remove('opacity-0', 'pointer-events-none');
                backdrop.classList.add('opacity-100', 'pointer-events-auto');
                document.body.style.overflow = 'hidden';
            }
        }

        menuBtn.addEventListener('click', toggleMenu);
        closeBtn.addEventListener('click', toggleMenu);
        backdrop.addEventListener('click', toggleMenu);
    }

    // ─── 5. AUTO ACTIVE NAVIGATION STATE ────────────────────────────────
    function highlightActiveNav() {
        // Deteksi halaman saat ini dari URL
        const path = window.location.pathname;
        const currentPage = path.substring(path.lastIndexOf('/') + 1) || 'index.html';

        const navLinks = document.querySelectorAll('.nav-link');
        navLinks.forEach(link => {
            const linkPage = link.getAttribute('data-page');
            if (linkPage === currentPage) {
                // Hapus hover classes dan tambahkan active state
                link.classList.remove('hover:bg-zinc-100', 'dark:hover:bg-zinc-800');
                link.classList.add(
                    'bg-zinc-100', 'dark:bg-zinc-800',
                    'shadow-sm', 'border', 'border-gray-200', 'dark:border-zinc-700'
                );
                // Ubah warna icon menjadi hijau/putih (bukan gold)
                const icon = link.querySelector('i');
                if (icon) {
                    icon.classList.remove('text-munggu-gold');
                    icon.classList.add('text-munggu-green', 'dark:text-white');
                }
            }
        });
    }

    // ─── EKSEKUSI ───────────────────────────────────────────────────────
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initComponents);
    } else {
        initComponents();
    }
})();
