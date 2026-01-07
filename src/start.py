import subprocess
import time


def main():
    api = subprocess.Popen(["../venv/bin/python", "./api.py"], cwd="./server")
    time.sleep(1)
    app = subprocess.Popen(
        ["./venv/bin/python", "-m", "http.server", "8080", "-d", "./client"]
    )

    try:
        while True:
            if api.poll() is not None or app.poll() is not None:
                break
    except KeyboardInterrupt:
        pass
    finally:
        api.terminate()
        app.terminate()

        api.wait()
        app.wait()


if __name__ == "__main__":
    main()
