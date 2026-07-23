/**
 * voice.js
 * ---------
 * Uses the browser's Web Speech API (SpeechRecognition) to convert
 * spoken complaints into text and insert them into the complaint textarea.
 * The user can freely edit the transcribed text before submitting.
 */

(function () {
    const micBtn = document.getElementById('mic-btn');
    const micIcon = document.getElementById('mic-icon');
    const micStatus = document.getElementById('mic-status');
    const textarea = document.getElementById('complaint-textarea');
    const unsupportedAlert = document.getElementById('speech-unsupported');

    if (!micBtn || !textarea) return;

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        micBtn.disabled = true;
        if (unsupportedAlert) unsupportedAlert.classList.remove('d-none');
        if (micStatus) micStatus.textContent = 'Voice input not supported in this browser.';
        return;
    }

    const recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = true;
    recognition.lang = 'en-US';

    let isListening = false;
    // Text that existed in the textarea before this recording session started.
    let baseText = '';

    function setListeningUI(listening) {
        isListening = listening;
        micBtn.classList.toggle('listening', listening);
        micIcon.classList.toggle('bi-mic-fill', !listening);
        micIcon.classList.toggle('bi-mic-mute-fill', listening);
        if (micStatus) {
            micStatus.textContent = listening
                ? 'Listening... tap again to stop.'
                : 'Tap the mic to dictate your complaint';
        }
    }

    micBtn.addEventListener('click', function () {
        if (isListening) {
            recognition.stop();
            return;
        }
        baseText = textarea.value ? textarea.value.trim() + ' ' : '';
        try {
            recognition.start();
            setListeningUI(true);
        } catch (err) {
            console.error('Speech recognition failed to start:', err);
        }
    });

    recognition.addEventListener('result', function (event) {
        let transcript = '';
        for (let i = 0; i < event.results.length; i++) {
            transcript += event.results[i][0].transcript;
        }
        textarea.value = baseText + transcript;
    });

    recognition.addEventListener('end', function () {
        setListeningUI(false);
    });

    recognition.addEventListener('error', function (event) {
        console.error('Speech recognition error:', event.error);
        setListeningUI(false);
        if (micStatus) {
            micStatus.textContent = 'Voice input error: ' + event.error + '. You can type instead.';
        }
    });
})();
