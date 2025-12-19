// Fonctions utilitaires pour E-LearnX

// Initialisation des tooltips Bootstrap
document.addEventListener('DOMContentLoaded', function() {
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Initialisation des popovers
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
    
    // Gestion du thème sombre/clair
    const themeToggle = document.getElementById('themeToggle');
    if (themeToggle) {
        themeToggle.addEventListener('click', function() {
            const currentTheme = document.documentElement.getAttribute('data-bs-theme');
            const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
            document.documentElement.setAttribute('data-bs-theme', newTheme);
            localStorage.setItem('theme', newTheme);
            
            // Mettre à jour l'icône
            const icon = this.querySelector('i');
            if (newTheme === 'dark') {
                icon.className = 'bi bi-moon-fill';
            } else {
                icon.className = 'bi bi-sun-fill';
            }
        });
        
        // Restaurer le thème sauvegardé
        const savedTheme = localStorage.getItem('theme');
        if (savedTheme) {
            document.documentElement.setAttribute('data-bs-theme', savedTheme);
        }
    }
    
    // Animation des cartes au scroll
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('animate__animated', 'animate__fadeInUp');
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);
    
    // Observer les cartes de cours
    document.querySelectorAll('.course-card').forEach(card => {
        observer.observe(card);
    });
});

// API Helper Functions
class ELearnXApi {
    static async getStats() {
        try {
            const response = await fetch('/api/stats');
            return await response.json();
        } catch (error) {
            console.error('Erreur API:', error);
            return null;
        }
    }
    
    static async updateProgression(coursId, progression) {
        try {
            const response = await fetch(`/api/cours/${coursId}/progression`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ progression })
            });
            return await response.json();
        } catch (error) {
            console.error('Erreur mise à jour progression:', error);
            return null;
        }
    }
    
    static async markVideoWatched(videoId) {
        try {
            const response = await fetch(`/api/videos/${videoId}/watch`, {
                method: 'POST'
            });
            return await response.json();
        } catch (error) {
            console.error('Erreur marquage vidéo:', error);
            return null;
        }
    }
}

// Gestion des notifications
class NotificationManager {
    static show(message, type = 'info', duration = 5000) {
        // Créer la notification
        const notification = document.createElement('div');
        notification.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            z-index: 1050;
            min-width: 300px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        `;
        
        notification.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        // Ajouter au document
        document.body.appendChild(notification);
        
        // Auto-dismiss après la durée
        setTimeout(() => {
            if (notification.parentNode) {
                notification.remove();
            }
        }, duration);
    }
}

// Formatage des dates
function formatDate(dateString) {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now - date;
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);
    
    if (diffMins < 1) return 'À l\'instant';
    if (diffMins < 60) return `Il y a ${diffMins} min`;
    if (diffHours < 24) return `Il y a ${diffHours} h`;
    if (diffDays < 7) return `Il y a ${diffDays} j`;
    
    return date.toLocaleDateString('fr-FR');
}

// Mettre à jour toutes les dates sur la page
function updateRelativeDates() {
    document.querySelectorAll('[data-date]').forEach(element => {
        const dateStr = element.getAttribute('data-date');
        if (dateStr) {
            element.textContent = formatDate(dateStr);
        }
    });
}

// Initialiser les mises à jour en temps réel
function initRealTimeUpdates() {
    // Mettre à jour les dates toutes les minutes
    setInterval(updateRelativeDates, 60000);
    
    // Mettre à jour les statistiques toutes les 30 secondes
    setInterval(() => {
        ELearnXApi.getStats().then(stats => {
            if (stats) {
                // Mettre à jour les éléments DOM avec les nouvelles stats
                updateStatsDisplay(stats);
            }
        });
    }, 30000);
}

// Exposer les fonctions globales
window.ELearnXApi = ELearnXApi;
window.NotificationManager = NotificationManager;
window.formatDate = formatDate;

// Initialiser quand la page est chargée
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initRealTimeUpdates);
} else {
    initRealTimeUpdates();
}