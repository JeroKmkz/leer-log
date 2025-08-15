import os
from flask import Flask, request, jsonify

app = Flask(__name__)

# Carpeta donde guardas los logs (incluye uno de prueba: data/partida.txt)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

def leer_bloque(archivo_id: str, inicio_linea: int, num_lineas: int):
    """
    Lee 'num_lineas' a partir de 'inicio_linea' (1-indexed) de data/<archivo_id>.
    Devuelve (bloque_texto, siguiente_linea).
    Nunca altera el contenido: devuelve las líneas tal cual.
    """
    ruta = os.path.join(DATA_DIR, archivo_id)
    if not os.path.isfile(ruta):
        return None, None, ("Archivo no encontrado", 404)

    try:
        with open(ruta, "r", encoding="utf-8", errors="ignore") as f:
            lineas = f.readlines()
    except Exception as e:
        return None, None, (f"Error leyendo archivo: {e}", 500)

    total = len(lineas)
    if inicio_linea < 1:
        inicio_linea = 1
    if num_lineas < 1:
        num_lineas = 1

    ini = inicio_linea - 1
    fin = ini + num_lineas  # no inclusivo
    bloque = "".join(lineas[ini:fin])

    siguiente_linea = min(fin + 1, total + 1)  # “la siguiente desde donde continuar”
    return bloque, siguiente_linea, None

@app.route("/", methods=["GET"])
def root():
    return jsonify({"ok": True, "msg": "Servidor /leer-log listo"})

@app.route("/leer-log", methods=["POST"])
def leer_log():
    """
    Body JSON:
      {
        "archivo_id": "partida.txt",
        "inicio_linea": 1,
        "num_lineas": 500
      }
    Respuesta:
      {
        "bloque_texto": "...",
        "siguiente_linea": 501
      }
    """
    data = request.get_json(silent=True) or {}
    archivo_id = data.get("archivo_id")
    inicio_linea = int(data.get("inicio_linea", 1))
    num_lineas = int(data.get("num_lineas", 500))

    if not archivo_id:
        return jsonify({"error": "Falta 'archivo_id'"}), 400

    bloque, siguiente, err = leer_bloque(archivo_id, inicio_linea, num_lineas)
    if err:
        msg, code = err
        return jsonify({"error": msg}), code

    return jsonify({
        "bloque_texto": bloque,
        "siguiente_linea": siguiente
    })

if __name__ == "__main__":
    # Render te da el puerto por la variable de entorno PORT
    port = int(os.environ.get("PORT", "10000"))
    app.run(host="0.0.0.0", port=port)