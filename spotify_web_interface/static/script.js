// Script pour l'interface Spotify Retro Player

document.addEventListener('DOMContentLoaded', function() {
    // Éléments DOM
    const playPauseButton = document.getElementById('playPauseButton');
    const buttonIcon = document.getElementById('buttonIcon');
    const buttonText = document.getElementById('buttonText');
    const listeningTimeElement = document.getElementById('listeningTime');
    const clockHand = document.getElementById('clockHand');
    const themeToggle = document.getElementById('themeToggle');
    const clickSound = document.getElementById('clickSound');
    const body = document.body;

    // État
    let isPlaying = false;
    let listeningTime = 0; // en secondes
    let listeningInterval = null;
    let startTime = null;

    // Configuration des horaires (23h-6h)
    const START_HOUR = 23;
    const END_HOUR = 6;

    // Charger l'état depuis le serveur
    async function loadState() {
        try {
            const response = await fetch('/api/state');
            if (response.ok) {
                const data = await response.json();
                isPlaying = data.is_playing;
                listeningTime = data.listening_time;
                updateUI();
                updateClock();
            }
        } catch (error) {
            console.error('Erreur lors du chargement de l\'état:', error);
        }
    }

    // Mettre à jour l'UI
    function updateUI() {
        if (isPlaying) {
            playPauseButton.classList.add('playing');
            buttonIcon.textContent = '⏸️';
            buttonText.textContent = 'PAUSE';
        } else {
            playPauseButton.classList.remove('playing');
            buttonIcon.textContent = '▶';
            buttonText.textContent = 'PLAY';
        }

        // Mettre à jour le temps d'écoute
        updateListeningTime();
    }

    // Mettre à jour le temps d'écoute
    function updateListeningTime() {
        const hours = Math.floor(listeningTime / 3600);
        const minutes = Math.floor((listeningTime % 3600) / 60);
        listeningTimeElement.textContent = `${hours}h ${minutes}m`;
    }

    // Mettre à jour l'horloge
    function updateClock() {
        const now = new Date();
        const hours = now.getHours();
        const minutes = now.getMinutes();
        const seconds = now.getSeconds();

        // Calculer le temps restant jusqu'à la fin de la plage
        let endTime, startTime;
        
        if (hours >= START_HOUR || hours < END_HOUR) {
            // On est dans la plage 23h-6h, fin à 6h
            endTime = new Date(now);
            endTime.setHours(END_HOUR, 0, 0, 0);
            if (hours >= END_HOUR) {
                endTime.setDate(endTime.getDate() + 1);
            }
        } else {
            // On est hors plage, prochaine plage commence à 23h
            startTime = new Date(now);
            startTime.setHours(START_HOUR, 0, 0, 0);
            if (hours >= START_HOUR) {
                startTime.setDate(startTime.getDate() + 1);
            }
        }

        // Calculer la position de l'aiguille
        let targetTime, totalDuration;
        
        if (hours >= START_HOUR || hours < END_HOUR) {
            // Mode "temps restant jusqu'à 6h"
            targetTime = endTime;
            totalDuration = (END_HOUR - START_HOUR) * 3600 * 1000;
        } else {
            // Mode "temps jusqu'à 23h"
            targetTime = startTime;
            totalDuration = (24 - (START_HOUR - END_HOUR)) * 3600 * 1000;
        }

        const timeLeft = targetTime - now;
        const progress = 1 - (timeLeft / totalDuration);

        // Calculer l'angle pour l'aiguille (0-360 degrés)
        const angle = progress * 360;
        clockHand.style.transform = `rotate(${angle}deg)`;

        // Mettre à jour la couleur de l'aiguille selon le mode
        if (hours >= START_HOUR || hours < END_HOUR) {
            clockHand.style.background = 'linear-gradient(to right, var(--accent-color), var(--primary-color))';
        } else {
            clockHand.style.background = 'linear-gradient(to right, #888, var(--primary-color))';
        }
    }

    // Basculer lecture/pause
    async function togglePlayPause() {
        clickSound.currentTime = 0;
        clickSound.play();

        isPlaying = !isPlaying;
        updateUI();

        try {
            const response = await fetch('/api/play-pause', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ action: isPlaying ? 'play' : 'pause' })
            });

            if (!response.ok) {
                throw new Error('Erreur lors de la communication avec le serveur');
            }

            const data = await response.json();
            listeningTime = data.listening_time;
            updateListeningTime();

        } catch (error) {
            console.error('Erreur:', error);
            // Revenir à l'état précédent en cas d'erreur
            isPlaying = !isPlaying;
            updateUI();
        }
    }

    // Basculer le thème
    function toggleTheme() {
        if (body.classList.contains('retro-light')) {
            body.classList.remove('retro-light');
            body.classList.add('retro-dark');
            themeToggle.innerHTML = '🌙';
            localStorage.setItem('theme', 'retro-dark');
        } else {
            body.classList.remove('retro-dark');
            body.classList.add('retro-light');
            themeToggle.innerHTML = '☀️';
            localStorage.setItem('theme', 'retro-light');
        }
    }

    // Charger le thème depuis le localStorage
    function loadTheme() {
        const savedTheme = localStorage.getItem('theme') || 'retro-light';
        if (savedTheme === 'retro-dark') {
            body.classList.add('retro-dark');
            themeToggle.innerHTML = '🌙';
        } else {
            body.classList.add('retro-light');
            themeToggle.innerHTML = '☀️';
        }
    }

    // Mettre à jour le temps d'écoute en temps réel
    function startListeningTimer() {
        if (listeningInterval) {
            clearInterval(listeningInterval);
        }

        startTime = Date.now();

        listeningInterval = setInterval(() => {
            if (isPlaying) {
                listeningTime += 1;
                updateListeningTime();
            }
        }, 1000);
    }

    // Initialisation
    function init() {
        loadTheme();
        loadState();
        updateClock();
        startListeningTimer();

        // Mettre à jour l'horloge toutes les secondes
        setInterval(updateClock, 1000);

        // Événements
        playPauseButton.addEventListener('click', togglePlayPause);
        themeToggle.addEventListener('click', toggleTheme);

        // Gérer le clic sur l'icône de thème
        themeToggle.addEventListener('click', function(e) {
            e.stopPropagation();
        });
    }

    // Démarrer l'application
    init();
});