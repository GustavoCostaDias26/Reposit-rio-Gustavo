from flask import Flask, render_template, request, redirect, url_for, session, flash
from functools import wraps
import hmac
import os
import sqlite3

app = Flask(__name__)


def _carregar_env(caminho):
    """Lê linhas CHAVE=valor de um arquivo .env local (se existir), sem sobrescrever o ambiente."""
    if not os.path.isfile(caminho):
        return
    with open(caminho, encoding="utf-8") as f:
        for linha in f:
            linha = linha.strip()
            if not linha or linha.startswith("#") or "=" not in linha:
                continue
            chave, valor = linha.split("=", 1)
            os.environ.setdefault(chave.strip(), valor.strip().strip('"').strip("'"))


_carregar_env(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

# Segredos vêm do arquivo .env (local) ou de variáveis de ambiente (hospedagem).
# Nunca coloque a senha direto no código.
#   SECRET_KEY     -> texto longo e aleatório (assina o cookie de sessão)
#   ADMIN_PASSWORD -> senha para você editar o site. Sem ela, o login fica desativado.
app.secret_key = os.environ.get("SECRET_KEY") or os.urandom(32)
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "")
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("FLASK_ENV") == "production",
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")
STATIC_DIR = os.path.join(BASE_DIR, "static")

# ---------------- Dados do perfil (edite aqui) ----------------
PERFIL = {
    "nome": "Gustavo Costa Dias",
    "cargo": "Software Engineer | Automation Engineer",
    "email": "ghuga.gustavo@gmail.com",
    # WhatsApp: com código do país + DDD (símbolos e espaços são removidos no link)
    "whatsapp": "+55 19 98186-1430",
    "github": "https://github.com/GustavoCostaDias26",
    "linkedin": "https://www.linkedin.com/in/gustavo-costa-dias-68103a191/",
    "localizacao": "Brasil",
    "skills": ["Python", "JavaScript/TypeScript", "Node.js", "SQL", "APIs REST", "RPA", "Integração de Sistemas", "Docker", "AWS", "Bootstrap", "Git & GitHub"],
}

# Coloque sua foto em static/img/ (jpg, png, webp...) e seu currículo (.pdf) em static/.
# O primeiro arquivo encontrado de cada tipo é usado, com qualquer nome.
EXT_FOTO = (".jpg", ".jpeg", ".png", ".webp", ".gif")


def _primeiro_arquivo(subpasta, extensoes):
    pasta = os.path.join(STATIC_DIR, subpasta)
    if not os.path.isdir(pasta):
        return None
    for nome in sorted(os.listdir(pasta)):
        if nome.lower().endswith(extensoes):
            return f"{subpasta}/{nome}" if subpasta else nome
    return None


def login_required(view):
    """Só deixa passar quem fez login como administrador."""
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapper


@app.context_processor
def inject_globais():
    foto = _primeiro_arquivo("img", EXT_FOTO)
    pdf = _primeiro_arquivo("", (".pdf",))
    return {
        "admin": bool(session.get("admin")),
        "perfil": PERFIL,
        "tem_foto": bool(foto),
        "foto_rel": foto,
        "tem_pdf": bool(pdf),
        "pdf_rel": pdf,
    }


# Conexão com o banco
def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def ensure_schema():
    """Cria tabelas ausentes e adiciona a coluna 'link' em projetos."""
    conn = get_db_connection()
    conn.execute("CREATE TABLE IF NOT EXISTS inicio (id INTEGER PRIMARY KEY AUTOINCREMENT, mensagem TEXT NOT NULL)")
    conn.execute("CREATE TABLE IF NOT EXISTS bio (id INTEGER PRIMARY KEY AUTOINCREMENT, conteudo TEXT NOT NULL)")
    conn.execute("CREATE TABLE IF NOT EXISTS curriculo (id INTEGER PRIMARY KEY AUTOINCREMENT, conteudo TEXT NOT NULL)")
    conn.execute("""CREATE TABLE IF NOT EXISTS projetos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        titulo TEXT NOT NULL,
        descricao TEXT NOT NULL,
        tecnologias TEXT NOT NULL)""")
    colunas = [c["name"] for c in conn.execute("PRAGMA table_info(projetos)")]
    if "link" not in colunas:
        conn.execute("ALTER TABLE projetos ADD COLUMN link TEXT DEFAULT ''")
    conn.commit()
    conn.close()


ensure_schema()


# ---------------- Página Inicial ----------------
@app.route("/")
def home():
    conn = get_db_connection()
    inicio = conn.execute("SELECT * FROM inicio ORDER BY id DESC LIMIT 1").fetchone()
    bio = conn.execute("SELECT * FROM bio ORDER BY id DESC LIMIT 1").fetchone()
    destaques = conn.execute("SELECT * FROM projetos ORDER BY id DESC LIMIT 3").fetchall()
    total_projetos = conn.execute("SELECT COUNT(*) FROM projetos").fetchone()[0]
    conn.close()
    return render_template("index.html", inicio=inicio, bio=bio,
                           destaques=destaques, total_projetos=total_projetos)

# ---------------- Login do administrador ----------------
@app.route("/admin", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        senha = request.form.get("senha", "")
        if ADMIN_PASSWORD and hmac.compare_digest(senha.encode(), ADMIN_PASSWORD.encode()):
            session["admin"] = True
            return redirect(url_for("home"))
        flash("Senha incorreta." if ADMIN_PASSWORD else "Login desativado: defina ADMIN_PASSWORD no servidor.")
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.pop("admin", None)
    return redirect(url_for("home"))


@app.route("/inicio/edit", methods=["GET", "POST"])
@login_required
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
@login_required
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
@login_required
def add_projeto():
    if request.method == "POST":
        titulo = request.form["titulo"]
        descricao = request.form["descricao"]
        tecnologias = request.form["tecnologias"]
        link = request.form.get("link", "").strip()
        conn = get_db_connection()
        conn.execute("INSERT INTO projetos (titulo, descricao, tecnologias, link) VALUES (?, ?, ?, ?)",
                     (titulo, descricao, tecnologias, link))
        conn.commit()
        conn.close()
        return redirect(url_for("projetos"))
    return render_template("projeto_form.html", action="Adicionar")

@app.route("/projetos/<int:id>/edit", methods=["GET", "POST"])
@login_required
def edit_projeto(id):
    conn = get_db_connection()
    projeto = conn.execute("SELECT * FROM projetos WHERE id = ?", (id,)).fetchone()
    if request.method == "POST":
        titulo = request.form["titulo"]
        descricao = request.form["descricao"]
        tecnologias = request.form["tecnologias"]
        link = request.form.get("link", "").strip()
        conn.execute("UPDATE projetos SET titulo = ?, descricao = ?, tecnologias = ?, link = ? WHERE id = ?",
                     (titulo, descricao, tecnologias, link, id))
        conn.commit()
        conn.close()
        return redirect(url_for("projetos"))
    conn.close()
    return render_template("projeto_form.html", action="Editar", projeto=projeto)

@app.route("/projetos/<int:id>/delete", methods=["POST"])
@login_required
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
@login_required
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
