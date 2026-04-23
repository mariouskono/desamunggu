/**
 * tailwind-config.js
 * Konfigurasi Tailwind CSS terpusat untuk seluruh halaman Desa Wisata Munggu.
 * Diload sekali, dipakai di mana saja — menghindari duplikasi config di setiap HTML.
 */
tailwind.config = {
    darkMode: 'class',
    theme: {
        extend: {
            fontFamily: {
                sans: ['Plus Jakarta Sans', 'sans-serif'],
                serif: ['Playfair Display', 'serif']
            },
            colors: {
                munggu: {
                    green: '#1b4332',
                    gold: '#d4af37',
                    sand: '#f8f5f2'
                }
            }
        }
    }
};
