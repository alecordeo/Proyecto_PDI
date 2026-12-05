"""Servidor Flask: sirve el front y expone la API de análisis."""
from flask import Flask, jsonify, request, send_from_directory
import procesamiento as p

app = Flask(__name__, static_folder="static", static_url_path="")
app.config["MAX_CONTENT_LENGTH"] = 30 * 1024 * 1024


def _imagen():
    f = request.files.get("imagen")
    if f is None:
        raise ValueError("Falta la imagen.")
    return p.decodificar(f.read())


def _num(nombre, defecto, mn, mx):
    try:
        v = int(request.form.get(nombre, defecto))
    except ValueError:
        v = defecto
    return max(mn, min(mx, v))


@app.get("/")
def inicio():
    return send_from_directory("static", "index.html")


@app.post("/api/luminancia")
def api_luminancia():
    return jsonify(p.luminancia(_imagen(), _num("umbral", 60, 0, 255)))


@app.post("/api/mapa-calor")
def api_mapa():
    return jsonify(p.mapa_calor(_imagen(), _num("bloque", 25, 5, 200), _num("umbral", 60, 0, 255)))


@app.post("/api/luminarias")
def api_luminarias():
    return jsonify(p.luminarias(_imagen(), _num("umbral", 150, 0, 255), _num("area", 100, 1, 50000)))


@app.post("/api/pipeline")
def api_pipeline():
    caso = request.form.get("caso", "auto")
    return jsonify(p.pipeline(_imagen(), caso if caso in ("auto", "mucha", "poca", "sin") else "auto"))


@app.get("/api/ejemplo")
def api_ejemplo():
    import cv2
    return app.response_class(cv2.imencode(".png", p.escena_ejemplo())[1].tobytes(), mimetype="image/png")


@app.errorhandler(ValueError)
def error_valor(e):
    return jsonify(error=str(e)), 400


if __name__ == "__main__":
    print("Abre http://127.0.0.1:5050")
    app.run(host="127.0.0.1", port=5050, debug=False)
