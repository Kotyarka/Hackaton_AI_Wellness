// Общие утилиты
document.addEventListener('DOMContentLoaded', () => {
    // Авто-скрытие уведомлений
    setTimeout(() => {
        document.querySelectorAll('.fixed.top-4 div').forEach(el => {
            el.style.transition = 'opacity 0.5s';
            el.style.opacity = '0';
            setTimeout(() => el.remove(), 500);
        });
    }, 5000);
});