import mimetypes

from flask import Flask, redirect, render_template, url_for
from werkzeug.middleware.proxy_fix import ProxyFix

from config import Config

# Windows' registry often lacks a .wasm type; browsers need application/wasm to stream-compile it.
mimetypes.add_type("application/wasm", ".wasm")

app = Flask(__name__, template_folder='templates', static_folder='static')
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)


@app.route("/")
def index():
    return redirect(url_for('dashboard'))

@app.route("/dashboard")
def dashboard():
    return render_template('dashboard.html')

@app.route("/cameras")
def cameras():
    return render_template('cameras.html')

def main():
    app.run(Config.HOST, Config.PORT, debug=Config.DEBUG, ssl_context=Config.ssl_context())

if __name__ == "__main__":
    main()
