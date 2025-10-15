from flask import Flask, request, render_template, jsonify, url_for, redirect, send_file
import joblib
import csv
import os
from werkzeug.utils import secure_filename

# ================= CONFIGURAÇÕES INICIAIS =================

app = Flask(__name__)

# Diretório base (garante que funcione no servidor)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Pasta de uploads
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Arquivos CSV
ARQUIVO_CADASTRO = os.path.join(BASE_DIR, "cadastro.csv")
ARQUIVO_FEEDBACK = os.path.join(BASE_DIR, "feedbacks.csv")

# Carrega modelo
modelo = joblib.load(os.path.join(BASE_DIR, "meu_modelo.sav"))
print("✅ Modelo carregado com sucesso:", modelo)

# Mapeamento das saídas
mapa_classes = {
    -1: "Pouco Realista",
    0: "Moderadamente Realista",
    1: "Muito Realista"
}

# ================= ROTAS PRINCIPAIS =================

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/filmes")
def filmes():
    filmes = []
    if os.path.isfile(ARQUIVO_CADASTRO):
        with open(ARQUIVO_CADASTRO, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            filmes = list(reader)
    return render_template("filmes.html", filmes=filmes)

@app.route("/excluir/<int:index>", methods=["POST"])
def excluir_filme(index):
    if os.path.isfile(ARQUIVO_CADASTRO):
        with open(ARQUIVO_CADASTRO, "r", encoding="utf-8") as f:
            filmes = list(csv.DictReader(f))
        if 0 <= index < len(filmes):
            # Remove o poster do filme
            poster_path = filmes[index].get("Poster", "").replace("/static/", "static/")
            poster_full_path = os.path.join(BASE_DIR, poster_path)
            if os.path.isfile(poster_full_path):
                os.remove(poster_full_path)
            # Remove do CSV
            filmes.pop(index)
            # Reescreve CSV
            with open(ARQUIVO_CADASTRO, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=["Filme", "Cena", "Veracidade", "Batalha", "Porcentagem", "Resultado_IA", "Poster"])
                writer.writeheader()
                writer.writerows(filmes)
    return redirect(url_for("filmes"))

@app.route("/explicacao")
def explicacao():
    return render_template("explicacao.html")

@app.route("/sobre")
def sobre():
    return render_template("sobre.html")

@app.route("/creditos")
def creditos():
    return render_template("creditos.html")

@app.route("/realidade")
def realidade():
    return render_template("realidade.html")

# ================= ROTAS DE ANÁLISE E FEEDBACK =================

@app.route("/analisar", methods=["POST"])
def analisar():
    nome_filme = request.form["nomeFilme"]
    cena = request.form["cena"]
    veracidade_usuario = request.form["veracidade"]
    batalha_usuario = request.form["batalha"]
    porcentagem_usuario = int(request.form["porcentagem"])

    poster = request.files["poster"]
    nome_arquivo = secure_filename(poster.filename)
    caminho_poster = os.path.join(app.config["UPLOAD_FOLDER"], nome_arquivo)
    poster.save(caminho_poster)

    # Cálculo interno da IA (NÃO ALTERADO)
    if porcentagem_usuario <= 50:
        porcentagem_ia = -1
    elif 50 < porcentagem_usuario <= 70:
        porcentagem_ia = 0
    else:
        porcentagem_ia = 1

    veracidade_ia = 1 if veracidade_usuario.lower() == "sim" else 0
    batalha_ia = 1 if batalha_usuario.lower() == "sim" else 0

    entrada = [[veracidade_ia, porcentagem_ia, batalha_ia]]
    previsao = modelo.predict(entrada)[0]
    resultado_texto = mapa_classes.get(previsao, "Indefinido")

    # Salva no cadastro (EXATAMENTE COMO ANTES)
    existe_cadastro = os.path.isfile(ARQUIVO_CADASTRO)
    with open(ARQUIVO_CADASTRO, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not existe_cadastro:
            writer.writerow(["Filme", "Cena", "Veracidade", "Batalha", "Porcentagem", "Resultado_IA", "Poster"])
        writer.writerow([
            nome_filme,
            cena,
            veracidade_usuario,
            batalha_usuario,
            porcentagem_usuario,
            resultado_texto,
            url_for("static", filename=f"uploads/{nome_arquivo}")
        ])

    return jsonify({
        "filme": nome_filme,
        "cena": cena,
        "veracidade": veracidade_usuario,
        "batalha": batalha_usuario,
        "porcentagem": porcentagem_usuario,
        "resultado": resultado_texto,
        "poster": url_for("static", filename=f"uploads/{nome_arquivo}")
    })

@app.route("/feedback", methods=["POST"])
def feedback():
    dados = request.get_json()
    existe_feedback = os.path.isfile(ARQUIVO_FEEDBACK)

    # Cálculo interno (NÃO ALTERADO)
    porcentagem_bruta = int(dados.get("porcentagem", 0))
    if porcentagem_bruta <= 50:
        porcentagem_ia = -1
    elif 50 < porcentagem_bruta <= 70:
        porcentagem_ia = 0
    else:
        porcentagem_ia = 1

    veracidade_ia = 1 if dados.get("veracidade") in ["1", 1, True, "sim"] else 0
    batalha_ia = 1 if dados.get("batalha") in ["1", 1, True, "sim"] else 0

    with open(ARQUIVO_FEEDBACK, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not existe_feedback:
            writer.writerow(["Filme", "Cena", "Veracidade_IA", "Batalha_IA", "Porcentagem_IA", "Resultado_IA", "Feedback_Usuario", "Poster"])
        writer.writerow([
            dados.get("filme"),
            dados.get("cena"),
            veracidade_ia,
            batalha_ia,
            porcentagem_ia,
            dados.get("resultado"),
            dados.get("feedback"),
            dados.get("poster")
        ])

    return jsonify({"mensagem": "Feedback registrado com sucesso!"})

# ================= ROTA PRA BAIXAR OS CSVs (opcional, útil pra Render) =================

@app.route("/baixar-csv/<tipo>")
def baixar_csv(tipo):
    if tipo == "cadastro" and os.path.exists(ARQUIVO_CADASTRO):
        return send_file(ARQUIVO_CADASTRO, as_attachment=True)
    elif tipo == "feedback" and os.path.exists(ARQUIVO_FEEDBACK):
        return send_file(ARQUIVO_FEEDBACK, as_attachment=True)
    else:
        return jsonify({"erro": "Arquivo não encontrado"}), 404

# ================= EXECUÇÃO =================

if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
