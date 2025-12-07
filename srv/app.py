import streamlit as st
import requests

from archive import Archive


def audio_html(file):
    return (
        f"""
<div style="text-align:center">
<audio id="audioPlayer" style="width:100%" src="{file}" controls autoplay align="center"></audio>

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
</div>
"""
    )


class Request:
    def __init__(self, host, username=None, password=None):
        self.host = host
        response = requests.post(
            f"{self.host}/token", data={"username": username, "password": password}
        ).json()
        if response.get("access_token"):
            self.token = response["access_token"]
        else:
            self.token = None

    def get(self, resource, **query):
        query["token"] = self.token
        # use bearer token
        return requests.get(
            f"{self.host}/{resource}",
            headers={"Authorization": f"Bearer {self.token}"},
            params=query,
        )

    def parent(self, path=None):
        return self.get("parent", path=path).json()

    def list(self, path=None):
        return self.get("list", path=path).json()

    def file(self, path):
        j = self.get("short_lived_token").json()
        # print(f"j: {j}")
        token = j.get("token")
        return f"{self.host}/file?token={token}&path={path}"
        # return self.get("file", path=path).content


st.title("File Browser")
# sidebar login form

st.sidebar.header("Login")

form = st.sidebar.form("login")
username = form.text_input("Username")
password = form.text_input("Password", type="password")
submit = form.form_submit_button("Login")

if username == "" or password == "":
    st.stop()

req = Request("http://localhost:8000", username, password)

if not req.token:
    st.error("Invalid username or password")
    st.stop()

current_dir = st.session_state.get("current_dir")
if current_dir is None:
    current_dir = req.parent()

archive = Archive(current_dir)


if archive.path.is_archive:
    file_list = req.list(path=current_dir)

    for file in file_list:
        try:
            if st.button(file):
                st.session_state["current_dir"] = file
                st.rerun()
        except Exception as e:
            pass

else:
    parent = req.parent(path=current_dir)
    st.write(current_dir)
    st.write(parent)
    if st.button(parent):
        st.session_state["current_dir"] = parent
        st.rerun()
    match "." + archive.path.suffix():
        case ".jpg" | ".jpeg" | ".png" | ".gif":
            st.image(req.file(path=current_dir))
        case ".mp3" | ".wav":
            # st.audo(f"http://localhost:8000/file?path={current_dir}")
            # st.components.v1.html(audio_html(req.file(path=current_dir)))
            st.components.v1.html(audio_html(req.file(path=current_dir)))
        case ".mp4" | ".mkv":
            st.video(req.file(path=current_dir))
        case _:
            st.write(f"Unsupported file type: {archive.path.suffix()}")
