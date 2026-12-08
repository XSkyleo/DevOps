import ipaddress
import os
import sqlite3
import subprocess
from flask import Flask, abort, jsonify, request

app = Flask(__name__)

@app.route("/usuario")
def obtener_usuario():
    username = request.args.get("username", "").strip()
    if not username:
        abort(400, description="El parámetro 'username' es obligatorio.")

    with sqlite3.connect("usuarios.db") as conn:
        cursor = conn.cursor()
        # El marcador '?' evita que la entrada del usuario altere la consulta SQL
        query = "SELECT id, username FROM users WHERE username = ?"
        cursor.execute(query, (username,))
        resultados = cursor.fetchall()

    return jsonify(resultados)


@app.route("/ping")
def hacer_ping():
    ip = request.args.get("ip", "").strip()

    # Validación estricta: verifica que sea una IPv4 o IPv6 válida
    try:
        ip_valida = str(ipaddress.ip_address(ip))
    except ValueError:
        abort(400, description="Dirección IP no válida.")

    try:
        # shell=False y lista de argumentos evitan la ejecución de comandos encadenados
        resultado = subprocess.check_output(
            ["ping", "-c", "1", ip_valida],
            shell=False,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=5
        )
        return resultado, 200, {"Content-Type": "text/plain; charset=utf-8"}
    except subprocess.CalledProcessError as e:
        return f"Error al ejecutar ping:\n{e.output}", 502
    except subprocess.TimeoutExpired:
        return "Tiempo de espera agotado.", 504


if __name__ == "__main__":
    # Remediación 3: Deshabilitar debug=True por defecto (CWE-215 / CWE-489)
    debug_mode = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="127.0.0.1", port=5000, debug=debug_mode)
