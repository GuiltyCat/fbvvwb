<div style="text-align:center">
<audio id="audioPlayer" style="width:100%" controls autoplay align="center"></audio>
<script>
    window.addEventListener('DOMContentLoaded', () => {
            
            // audio要素を取得
            const player = document.getElementById('audioPlayer');
            
            // 変数をsrcに代入
            player.src = file;
            
            console.log("読み込み完了: srcを設定しました", player.src);
    });
</script>

<button id="skipBackwardButton"><<</button>
<button id="playPauseButton">|></button>
<button id="skipForwardButton">>></button>

<br>
<label for="skipAmount">Jump: </label>
<select id="skipAmount">
    <option value="1">1s</option>
    <option value="3">3s</option>
    <option value="5" selected>5s</option>
    <option value="10">10s</option>
    <option value="30">30s</option>
    <option value="60">1m</option>
    <option value="300">5m</option>
    <option value="600">10m</option>
</select>
"""
        + """\
<script>
    document.addEventListener('DOMContentLoaded', function () {
        var audio = document.getElementById('audioPlayer')
        var playPauseButton = document.getElementById('playPauseButton')
        var skipForwardButton = document.getElementById('skipForwardButton')
        var skipBackwardButton = document.getElementById('skipBackwardButton')

        var skipAmountSelect = document.getElementById('skipAmount')
        var skipButton = document.getElementById('skipButton')

        playPauseButton.addEventListener('click', function() {
            if (audio.paused) {
                audio.play()
                playPauseButton.textContent= '||'
            } else {
                audio.pause()
                playPauseButton.textContent= '|>'
            }
        })

        skipForwardButton.addEventListener('click', function() {
            var selectedSkipAmount = parseInt(skipAmountSelect.value, 10)
            audio.currentTime += selectedSkipAmount
        })

        skipBackwardButton.addEventListener('click', function() {
            var selectedSkipAmount = parseInt(skipAmountSelect.value, 10)
            audio.currentTime -= selectedSkipAmount
        })

    });
</script>
<script>
<!-- use Media Session API -->
if ('mediaSession' in navigator) {
    navigator.mediaSession.metadata = new MediaMetadata({
        title: 'audio',
        artist: 'audio',
        album: 'audio',
    });
</script>
<script>
<!-- use wake lock API -->
let wakeLock = null;
async function lockScreen() {
    try {
        wakeLock = await navigator.wakeLock.request('screen');
        console.log('wake lock acquired');
    } catch (err) {
        console.log(err);
    }
}
audioElement.onplay = lockScreen;
</script>
</div>
