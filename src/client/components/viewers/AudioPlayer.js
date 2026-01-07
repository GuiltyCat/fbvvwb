export class AudioPlayer {
    static getHtml() {
        return `
                <audio id="audioPlayer" controls></audio>
                <div style="margin-top: 20px;">
                    <button id="skipBackwardButton" class="audio-btn"> << </button>
                    <button id="playPauseButton" class="audio-btn" style="min-width: 50px;"> |> </button>
                    <button id="skipForwardButton" class="audio-btn"> >> </button>
                </div>
                <div style="margin-top: 15px;">
                    <label for="skipAmount">Jump: </label>
                    <select id="skipAmount">
                        <option value="1">1s</option>
                        <option value="3">3s</option>
                        <option value="5" selected>5s</option>
                        <option value="10">10s</option>
                        <option value="30">30s</option>
                        <option value="60">1m</option>
                    </select>
            </div>`;
    }
    static init(root, url) {
        const audio = root.querySelector('#audioPlayer');
        const playPauseButton = root.querySelector('#playPauseButton');
        const skipForwardButton = root.querySelector('#skipForwardButton');
        const skipBackwardButton = root.querySelector('#skipBackwardButton');
        const skipAmountSelect = root.querySelector('#skipAmount');

        audio.src = url;

        // 再生・一時停止
        playPauseButton.addEventListener('click', () => {
            if (audio.paused) {
                audio.play();
                playPauseButton.textContent = '||';
            } else {
                audio.pause();
                playPauseButton.textContent = '|>';
            }
        });

        // スキップ
        const getSkipValue = () => parseInt(skipAmountSelect.value, 10);
        skipForwardButton.addEventListener('click', () => audio.currentTime += getSkipValue());
        skipBackwardButton.addEventListener('click', () => audio.currentTime -= getSkipValue());

        // Media Session API
        if ('mediaSession' in navigator) {
            navigator.mediaSession.metadata = new MediaMetadata({
                title: 'Audio Playback',
                artist: 'File Manager'
            });
        }

        // Wake Lock (画面スリープ防止)
        let wakeLock = null;
        audio.onplay = async () => {
            try {
                if ('wakeLock' in navigator) {
                    wakeLock = await navigator.wakeLock.request('screen');
                }
            } catch (err) { console.error(err); }
        };
    }

    async auto_token_update() {
        audio.onerror = async () => {
            const error = audio.error;
            if (error.code == MediaError.VALIDATION_ERROR) {
                console.log('token expired. renew token');
                const currentTime = audio.currentTime;
                const newUrl = await AuthService.getToken();
                audio.src = newUrl;
                audio.currentTime = currentTime;
                audo.load();

                audio.oncanplay = () => {
                    audio.currentTime = currentTime;
                    audio.play();
                    audio.oncanplay = null;
                }
            }
        }
    }
}
