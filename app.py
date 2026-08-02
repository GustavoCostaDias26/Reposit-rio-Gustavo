from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# Conexão com o banco
def get_db_connection():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

# ---------------- Página Inicial ----------------
@app.route("/")
def home():
    conn = get_db_connection()
    inicio = conn.execute("SELECT * FROM inicio ORDER BY id DESC LIMIT 1").fetchone()
    conn.close()
    return render_template("index.html", inicio=inicio)

@app.route("/inicio/edit", methods=["GET", "POST"])
def edit_inicio():
    conn = get_db_connection()
    inicio = conn.execute("SELECT * FROM inicio ORDER BY id DESC LIMIT 1").fetchone()
    if request.method == "POST":
        mensagem = request.form["mensagem"]
        if inicio:
            conn.execute("UPDATE inicio SET mensagem = ? WHERE id = ?", (mensagem, inicio["id"]))
        else:
            conn.execute("INSERT INTO inicio (mensagem) VALUES (?)", (mensagem,))
        conn.commit()
        conn.close()
        return redirect(url_for("home"))
    conn.close()
    return render_template("inicio_form.html", inicio=inicio)

# ---------------- BIO ----------------
@app.route("/bio")
def bio():
    conn = get_db_connection()
    bio = conn.execute("SELECT * FROM bio ORDER BY id DESC LIMIT 1").fetchone()
    conn.close()
    return render_template("bio.html", bio=bio)

@app.route("/bio/edit", methods=["GET", "POST"])
def edit_bio():
    conn = get_db_connection()
    bio = conn.execute("SELECT * FROM bio ORDER BY id DESC LIMIT 1").fetchone()
    if request.method == "POST":
        conteudo = request.form["conteudo"]
        if bio:
            conn.execute("UPDATE bio SET conteudo = ? WHERE id = ?", (conteudo, bio["id"]))
        else:
            conn.execute("INSERT INTO bio (conteudo) VALUES (?)", (conteudo,))
        conn.commit()
        conn.close()
        return redirect(url_for("bio"))
    conn.close()
    return render_template("bio_form.html", bio=bio)

# ---------------- Projetos ----------------
@app.route("/projetos")
def projetos():
    conn = get_db_connection()
    projetos = conn.execute("SELECT * FROM projetos").fetchall()
    conn.close()
    return render_template("projetos.html", projetos=projetos)

@app.route("/projetos/add", methods=["GET", "POST"])
def add_projeto():
    if request.method == "POST":
        titulo = request.form["titulo"]
        descricao = request.form["descricao"]
        tecnologias = request.form["tecnologias"]
        conn = get_db_connection()
        conn.execute("INSERT INTO projetos (titulo, descricao, tecnologias) VALUES (?, ?, ?)",
                     (titulo, descricao, tecnologias))
        conn.commit()
        conn.close()
        return redirect(url_for("projetos"))
    return render_template("projeto_form.html", action="Adicionar")

@app.route("/projetos/<int:id>/edit", methods=["GET", "POST"])
def edit_projeto(id):
    conn = get_db_connection()
    projeto = conn.execute("SELECT * FROM projetos WHERE id = ?", (id,)).fetchone()
    if request.method == "POST":
        titulo = request.form["titulo"]
        descricao = request.form["descricao"]
        tecnologias = request.form["tecnologias"]
        conn.execute("UPDATE projetos SET titulo = ?, descricao = ?, tecnologias = ? WHERE id = ?",
                     (titulo, descricao, tecnologias, id))
        conn.commit()
        conn.close()
        return redirect(url_for("projetos"))
    conn.close()
    return render_template("projeto_form.html", action="Editar", projeto=projeto)

@app.route("/projetos/<int:id>/delete", methods=["POST"])
def delete_projeto(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM projetos WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for("projetos"))

# ---------------- Currículo ----------------
@app.route("/curriculo")
def curriculo():
    conn = get_db_connection()
    curriculo = conn.execute("SELECT * FROM curriculo ORDER BY id DESC LIMIT 1").fetchone()
    conn.close()
    return render_template("curriculo.html", curriculo=curriculo)

@app.route("/curriculo/edit", methods=["GET", "POST"])
def edit_curriculo():
    conn = get_db_connection()
    curriculo = conn.execute("SELECT * FROM curriculo ORDER BY id DESC LIMIT 1").fetchone()
    if request.method == "POST":
        conteudo = request.form["conteudo"]
        if curriculo:
            conn.execute("UPDATE curriculo SET conteudo = ? WHERE id = ?", (conteudo, curriculo["id"]))
        else:
            conn.execute("INSERT INTO curriculo (conteudo) VALUES (?)", (conteudo,))
        conn.commit()
        conn.close()
        return redirect(url_for("curriculo"))
    conn.close()
    return render_template("curriculo_form.html", curriculo=curriculo)

# ---------------- GitHub ----------------
@app.route("/github")
def github():
    return render_template("github.html")

if __name__ == "__main__":
    app.run(debug=True)
