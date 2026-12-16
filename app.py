from flask import Flask, Response, render_template
from werkzeug.middleware.proxy_fix import ProxyFix

from camera import generate_frames


app = Flask(__name__, template_folder='templates', static_folder='static')
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)


@app.route("/")
def index():
    return render_template('index.html')

@app.route("/video_feed")
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')


def main():
    app.run('127.0.0.1', 5000, False)

if __name__ == "__main__":
    main()