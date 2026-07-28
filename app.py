
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager,
    UserMixin,
    login_user,
    logout_user,
    login_required,
    current_user
)

from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime
import os

# ===========================
# CONFIGURACIÓN DE FLASK
# ===========================

app = Flask(__name__)

app.config["SECRET_KEY"] = "CyberShieldAI2026"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///cybershield.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ===========================
# BASE DE DATOS
# ===========================

db = SQLAlchemy(app)

# ===========================
# LOGIN MANAGER
# ===========================

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

# ===========================
# CARGAR USUARIO
# ===========================

@login_manager.user_loader
def load_user(user_id):
    return Usuario.query.get(int(user_id))

# ===========================
# MODELO DE USUARIO
# ===========================

class Usuario(UserMixin, db.Model):

    id = db.Column(db.Integer, primary_key=True)

    nombre = db.Column(
        db.String(100),
        nullable=False
    )

    correo = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )

    password = db.Column(
        db.String(255),
        nullable=False
    )

# ===========================
# MODELO DE ALERTAS
# ===========================

class Alerta(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    hora = db.Column(
        db.String(20),
        nullable=False
    )

    evento = db.Column(
        db.String(250),
        nullable=False
    )

    estado = db.Column(
        db.String(30),
        nullable=False
    )

# ===========================
# MODELO DE ANÁLISIS
# ===========================

class Analisis(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    archivo = db.Column(
        db.String(255),
        nullable=False
    )

    tipo = db.Column(
        db.String(50),
        nullable=False
    )

    riesgo = db.Column(
        db.String(30),
        nullable=False
    )

    fecha = db.Column(
        db.String(30),
        nullable=False
    )

    usuario_id = db.Column(
        db.Integer,
        db.ForeignKey("usuario.id")
    )

# ===========================
# INICIO
# ===========================

@app.route("/")
def inicio():
    return render_template("index.html")

# ===========================
# REGISTRO
# ===========================

@app.route("/registro", methods=["GET", "POST"])
def registro():

    if request.method == "POST":

        nombre = request.form["nombre"]
        correo = request.form["correo"]

        password = generate_password_hash(
            request.form["password"]
        )

        existe = Usuario.query.filter_by(
            correo=correo
        ).first()

        if existe:

            flash("El correo ya está registrado.")

            return redirect(
                url_for("registro")
            )

        nuevo = Usuario(
            nombre=nombre,
            correo=correo,
            password=password
        )

        db.session.add(nuevo)
        db.session.commit()

        flash("Usuario registrado correctamente.")

        return redirect(
            url_for("login")
        )

    return render_template("registro.html")

# ===========================
# LOGIN
# ===========================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        correo = request.form["correo"]
        password = request.form["password"]

        usuario = Usuario.query.filter_by(
            correo=correo
        ).first()

        if usuario and check_password_hash(
            usuario.password,
            password
        ):

            login_user(usuario)

            return redirect(
                url_for("dashboard")
            )

        flash("Correo o contraseña incorrectos.")

    return render_template("login.html")

# ===========================
# DASHBOARD
# ===========================

@app.route("/dashboard")
@login_required
def dashboard():

    ataques = Analisis.query.filter_by(riesgo="Crítico").count()

    advertencias = Analisis.query.filter_by(riesgo="Advertencia").count()

    seguros = Analisis.query.filter_by(riesgo="Seguro").count()

    alertas = Alerta.query.order_by(
        Alerta.id.desc()
    ).all()

    analisis = Analisis.query.order_by(
        Analisis.id.desc()
    ).all()

    return render_template(
        "dashboard.html",
        usuario=current_user,
        ataques=ataques,
        advertencias=advertencias,
        seguros=seguros,
        alertas=alertas,
        analisis=analisis,
        resultado=None
    )


# ===========================
# ANALIZAR ARCHIVO
# ===========================

@app.route("/analizar", methods=["POST"])
@login_required
def analizar_archivo():

    if "archivo" not in request.files:

        flash("No se seleccionó ningún archivo.")

        return redirect(
            url_for("dashboard")
        )

    archivo = request.files["archivo"]

    if archivo.filename == "":

        flash("Selecciona un archivo.")

        return redirect(
            url_for("dashboard")
        )

    nombre = secure_filename(
        archivo.filename
    )

    extension = os.path.splitext(
        nombre
    )[1].lower()

    ruta = os.path.join(
        app.config["UPLOAD_FOLDER"],
        nombre
    )

    archivo.save(ruta)

    # ===========================
    # CLASIFICACIÓN
    # ===========================

    if extension in [
        ".exe",
        ".bat",
        ".cmd",
        ".vbs",
        ".ps1",
        ".msi"
    ]:

        riesgo = "Crítico"

    elif extension in [
        ".zip",
        ".rar",
        ".7z"
    ]:

        riesgo = "Advertencia"

    else:

        riesgo = "Seguro"

    nuevo = Analisis(

        archivo=nombre,

        tipo=extension.replace(".", ""),

        riesgo=riesgo,

        fecha=datetime.now().strftime(
            "%d/%m/%Y %H:%M"
        ),

        usuario_id=current_user.id

    )

    db.session.add(nuevo)

    db.session.commit()

    # ===========================
    # ACTUALIZAR DASHBOARD
    # ===========================

    ataques = Analisis.query.filter_by(
        riesgo="Crítico"
    ).count()

    advertencias = Analisis.query.filter_by(
        riesgo="Advertencia"
    ).count()

    seguros = Analisis.query.filter_by(
        riesgo="Seguro"
    ).count()

    alertas = Alerta.query.order_by(
        Alerta.id.desc()
    ).all()

    analisis = Analisis.query.order_by(
        Analisis.id.desc()
    ).all()

    return render_template(

        "dashboard.html",

        usuario=current_user,

        ataques=ataques,

        advertencias=advertencias,

        seguros=seguros,

        alertas=alertas,

        analisis=analisis,

        resultado=riesgo

    )

    # ===========================
# CERRAR SESIÓN
# ===========================

@app.route("/logout")
@login_required
def logout():

    logout_user()

    flash("Has cerrado sesión correctamente.")

    return redirect(
        url_for("inicio")
    )


# ===========================
# CREAR BASE DE DATOS
# ===========================

with app.app_context():

    try:

        db.create_all()

        if Alerta.query.count() == 0:

            datos = [

                Alerta(
                    hora="09:20",
                    evento="Intento de acceso bloqueado",
                    estado="Crítico"
                ),

                Alerta(
                    hora="10:05",
                    evento="Análisis IA completado",
                    estado="Seguro"
                ),

                Alerta(
                    hora="11:30",
                    evento="Archivo sospechoso detectado",
                    estado="Advertencia"
                ),

                Alerta(
                    hora="12:15",
                    evento="Escaneo de red finalizado",
                    estado="Seguro"
                )

            ]

            db.session.add_all(datos)
            db.session.commit()

        print("✅ Base de datos creada correctamente.")

    except Exception as e:

        print("❌ Error:", e)


# ===========================
# EJECUTAR APLICACIÓN
# ===========================

if __name__ == "__main__":

    app.run(
        debug=True
    )