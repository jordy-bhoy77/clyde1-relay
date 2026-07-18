from flask import Flask, Response, stream_with_context
import subprocess

app = Flask(__name__)

# Clyde 1 live source
CLYDE1_SOURCE = "https://stream.planetradio.co.uk/clyde1/live.m3u8"

@app.route("/clyde1")
def clyde1():
    ffmpeg_cmd = [
        "ffmpeg",
        "-loglevel", "quiet",
        "-fflags", "+discardcorrupt",
        "-reconnect", "1",
        "-reconnect_streamed", "1",
        "-reconnect_delay_max", "5",
        "-i", CLYDE1_SOURCE,
        "-vn",
        "-acodec", "libmp3lame",
        "-ar", "44100",
        "-ac", "2",
        "-b:a", "128k",
        "-f", "mp3",
        "pipe:1"  # sends audio directly to the browser
    ]

    process = subprocess.Popen(
        ffmpeg_cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        bufsize=4096
    )

    def generate():
        while True:
            chunk = process.stdout.read(4096)
            if not chunk:
                break
            yield chunk

    return Response(stream_with_context(generate()), content_type="audio/mpeg")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)

