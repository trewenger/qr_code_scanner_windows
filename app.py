from flask import Flask, Response, render_template
from werkzeug.middleware.proxy_fix import ProxyFix

from camera import generate_frames, list_cameras


app = Flask(__name__, template_folder='templates', static_folder='static')
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)


@app.route("/")
def index():
    return render_template('index.html')

@app.route("/video_feed")
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route("/cameras")
def cameras():
    cameras = list_cameras()
    return render_template('cameras.html', cameras=cameras)

def main():
    app.run('127.0.0.1', 5000, debug=True)

if __name__ == "__main__":
    main()