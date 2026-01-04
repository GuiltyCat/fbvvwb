import streamlit as st
from streamlit_local_storage import LocalStorage
import requests

from archive import Archive
from audio import audio_html


local_storage = LocalStorage()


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

req = Request("http://192.168.1.10:8000", username, password)

if not req.token:
    st.error("Invalid username or password")
    st.stop()

current_dir = st.session_state.get("current_dir")
if current_dir is None:
    current_dir = local_storage.getItem("current_dir")
    if current_dir is None:
        current_dir = req.parent()
else:
    local_storage.setItem("current_dir", current_dir)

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
