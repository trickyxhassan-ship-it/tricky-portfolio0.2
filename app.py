"""
╔══════════════════════════════════════════════════════════╗
║         TRICKY ARTIST — PORTFOLIO ADMIN PANEL            ║
║         Backend: Flask (Python)                          ║
║         Run:  python app.py                              ║
╚══════════════════════════════════════════════════════════╝

HOW TO START (non-coder friendly):
 1. Install Python from https://python.org  (tick "Add to PATH")
 2. Open Terminal / Command Prompt in THIS folder
 3. Run:  pip install flask pillow
 4. Run:  python app.py
 5. Open browser → http://localhost:5000/admin
"""

import os, json, shutil, secrets
from datetime import datetime
from flask import (Flask, render_template, request, redirect,
                   url_for, session, flash, jsonify, send_from_directory)
from werkzeug.utils import secure_filename
from PIL import Image           # pip install pillow  — for thumbnail generation

# ─── Configuration ────────────────────────────────────────────────────────────
app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = secrets.token_hex(32)          # auto-generated session key

# ── paths (all relative to this file) ─────────────────────────────────────────
BASE_DIR      = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR    = os.path.join(BASE_DIR, "static")
PROJECTS_DIR  = os.path.join(STATIC_DIR, "assets", "projects")
JSON_PATH     = os.path.join(STATIC_DIR, "projects.json")

# Admin credentials — CHANGE THESE before going live
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "tricky2025"

ALLOWED_EXT = {"png", "jpg", "jpeg", "gif", "webp", "avif"}
MAX_FILE_MB  = 20

# ─── Bootstrap folder structure ───────────────────────────────────────────────
os.makedirs(PROJECTS_DIR, exist_ok=True)
os.makedirs(os.path.join(STATIC_DIR, "uploads", "temp"), exist_ok=True)

def load_projects():
    if not os.path.exists(JSON_PATH):
        return []
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def save_projects(data):
    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXT

def slugify(text):
    import re
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_-]+", "-", text)
    return text

def make_thumbnail(src_path, thumb_path, size=(600, 600)):
    try:
        img = Image.open(src_path)
        img.thumbnail(size, Image.LANCZOS)
        img.save(thumb_path, optimize=True, quality=85)
    except Exception as e:
        print(f"  [thumb] skipped: {e}")
        shutil.copy2(src_path, thumb_path)

# ─── Auth helpers ─────────────────────────────────────────────────────────────
def is_logged_in():
    return session.get("admin_logged_in") is True

def login_required(fn):
    from functools import wraps
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not is_logged_in():
            flash("Please log in first.", "error")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

# ─── Routes ───────────────────────────────────────────────────────────────────

@app.route("/admin/login", methods=["GET", "POST"])
def login():
    if is_logged_in():
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        u = request.form.get("username", "").strip()
        p = request.form.get("password", "")
        if u == ADMIN_USERNAME and p == ADMIN_PASSWORD:
            session["admin_logged_in"] = True
            flash("Welcome back! 👋", "success")
            return redirect(url_for("dashboard"))
        flash("Wrong credentials — try again.", "error")
    return render_template("login.html")


@app.route("/admin/logout")
def logout():
    session.clear()
    flash("Logged out successfully.", "success")
    return redirect(url_for("login"))


@app.route("/admin")
@app.route("/admin/dashboard")
@login_required
def dashboard():
    projects = load_projects()
    stats = {
        "total":      len(projects),
        "graphics":   sum(1 for p in projects if p.get("category","").lower() == "graphics"),
        "web":        sum(1 for p in projects if p.get("category","").lower() == "web"),
        "art":        sum(1 for p in projects if p.get("category","").lower() == "art"),
        "motion":     sum(1 for p in projects if p.get("category","").lower() == "motion"),
        "branding":   sum(1 for p in projects if p.get("category","").lower() == "branding"),
    }
    return render_template("dashboard.html", projects=projects, stats=stats)


@app.route("/admin/add", methods=["GET", "POST"])
@login_required
def add_project():
    if request.method == "GET":
        return render_template("add_project.html", project=None)

    # ── Collect form fields ──────────────────────────────────────────────
    name        = request.form.get("name",        "").strip()
    slug        = slugify(name)
    description = request.form.get("description", "").strip()
    category    = request.form.get("category",    "").strip()
    tag         = request.form.get("tag",         category).strip()
    tools       = request.form.get("tools",       "").strip()
    year        = request.form.get("year",        str(datetime.now().year)).strip()
    client      = request.form.get("client",      "Personal").strip()
    behance     = request.form.get("behance",     "").strip()
    featured    = "featured" in request.form

    if not name:
        flash("Project name is required.", "error")
        return redirect(url_for("add_project"))

    # ── Check duplicate slug ─────────────────────────────────────────────
    projects = load_projects()
    existing_slugs = [p.get("slug") for p in projects]
    if slug in existing_slugs:
        slug = slug + "-" + str(len(projects) + 1)

    # ── Create project folder ────────────────────────────────────────────
    proj_folder = os.path.join(PROJECTS_DIR, slug)
    thumb_folder = os.path.join(proj_folder, "thumbs")
    os.makedirs(proj_folder,  exist_ok=True)
    os.makedirs(thumb_folder, exist_ok=True)

    # ── Save uploaded images ─────────────────────────────────────────────
    files     = request.files.getlist("images")
    img_paths = []

    for idx, f in enumerate(files):
        if not f or not f.filename or not allowed_file(f.filename):
            continue
        ext      = f.filename.rsplit(".", 1)[1].lower()
        filename = f"{slug}-{idx+1:02d}.{ext}"
        save_path = os.path.join(proj_folder, filename)
        f.save(save_path)

        # thumbnail
        thumb_path = os.path.join(thumb_folder, filename)
        make_thumbnail(save_path, thumb_path)

        # store path relative to static folder
        rel = os.path.join("assets", "projects", slug, filename).replace("\\", "/")
        img_paths.append(rel)

    if not img_paths:
        flash("Upload at least one image.", "error")
        shutil.rmtree(proj_folder, ignore_errors=True)
        return redirect(url_for("add_project"))

    # ── Build project object ─────────────────────────────────────────────
    new_project = {
        "id":          len(projects) + 1,
        "slug":        slug,
        "title":       name,
        "desc":        description,
        "category":    category,
        "tag":         tag,
        "tools":       tools,
        "year":        year,
        "client":      client,
        "behance":     behance,
        "featured":    featured,
        "images":      img_paths,
        "cover":       img_paths[0],
        "created_at":  datetime.now().isoformat(timespec="seconds"),
    }

    projects.append(new_project)
    save_projects(projects)

    flash(f'✅ "{name}" added successfully!', "success")
    return redirect(url_for("dashboard"))


@app.route("/admin/edit/<slug>", methods=["GET", "POST"])
@login_required
def edit_project(slug):
    projects = load_projects()
    proj_idx = next((i for i, p in enumerate(projects) if p.get("slug") == slug), None)

    if proj_idx is None:
        flash("Project not found.", "error")
        return redirect(url_for("dashboard"))

    project = projects[proj_idx]

    if request.method == "GET":
        return render_template("add_project.html", project=project)

    # ── Update fields ────────────────────────────────────────────────────
    project["title"]    = request.form.get("name",        project["title"]).strip()
    project["desc"]     = request.form.get("description", project["desc"]).strip()
    project["category"] = request.form.get("category",    project["category"]).strip()
    project["tag"]      = request.form.get("tag",         project["category"]).strip()
    project["tools"]    = request.form.get("tools",       project.get("tools","")).strip()
    project["year"]     = request.form.get("year",        project.get("year","")).strip()
    project["client"]   = request.form.get("client",      project.get("client","")).strip()
    project["behance"]  = request.form.get("behance",     project.get("behance","")).strip()
    project["featured"] = "featured" in request.form
    project["updated_at"] = datetime.now().isoformat(timespec="seconds")

    # ── Handle new images if any ─────────────────────────────────────────
    files = request.files.getlist("images")
    proj_folder  = os.path.join(PROJECTS_DIR, slug)
    thumb_folder = os.path.join(proj_folder, "thumbs")
    os.makedirs(thumb_folder, exist_ok=True)

    existing_count = len(project["images"])
    for idx, f in enumerate(files):
        if not f or not f.filename or not allowed_file(f.filename):
            continue
        ext      = f.filename.rsplit(".", 1)[1].lower()
        filename = f"{slug}-{existing_count + idx + 1:02d}.{ext}"
        save_path = os.path.join(proj_folder, filename)
        f.save(save_path)
        thumb_path = os.path.join(thumb_folder, filename)
        make_thumbnail(save_path, thumb_path)
        rel = os.path.join("assets", "projects", slug, filename).replace("\\", "/")
        project["images"].append(rel)

    if project["images"]:
        project["cover"] = project["images"][0]

    projects[proj_idx] = project
    save_projects(projects)

    flash(f'✏️ "{project["title"]}" updated!', "success")
    return redirect(url_for("dashboard"))


@app.route("/admin/delete/<slug>", methods=["POST"])
@login_required
def delete_project(slug):
    projects = load_projects()
    project  = next((p for p in projects if p.get("slug") == slug), None)
    if not project:
        flash("Not found.", "error")
        return redirect(url_for("dashboard"))

    # remove folder
    proj_folder = os.path.join(PROJECTS_DIR, slug)
    if os.path.exists(proj_folder):
        shutil.rmtree(proj_folder)

    projects = [p for p in projects if p.get("slug") != slug]
    save_projects(projects)

    flash(f'🗑️ "{project["title"]}" deleted.', "success")
    return redirect(url_for("dashboard"))


@app.route("/admin/delete-image", methods=["POST"])
@login_required
def delete_image():
    data    = request.get_json()
    slug    = data.get("slug")
    img_rel = data.get("image")          # e.g.  assets/projects/slug/file.jpg

    projects = load_projects()
    proj_idx = next((i for i, p in enumerate(projects) if p.get("slug") == slug), None)
    if proj_idx is None:
        return jsonify({"ok": False, "msg": "Project not found"})

    project = projects[proj_idx]

    # remove from filesystem
    abs_path = os.path.join(STATIC_DIR, img_rel.replace("/", os.sep))
    if os.path.exists(abs_path):
        os.remove(abs_path)

    project["images"] = [i for i in project["images"] if i != img_rel]
    if project["images"]:
        project["cover"] = project["images"][0]
    else:
        project["cover"] = ""

    projects[proj_idx] = project
    save_projects(projects)
    return jsonify({"ok": True})


@app.route("/admin/reorder", methods=["POST"])
@login_required
def reorder_projects():
    order = request.get_json().get("order", [])
    projects = load_projects()
    slug_map = {p["slug"]: p for p in projects}
    reordered = [slug_map[s] for s in order if s in slug_map]
    # keep any projects not in the order list at the end
    in_order = set(order)
    reordered += [p for p in projects if p["slug"] not in in_order]
    save_projects(reordered)
    return jsonify({"ok": True})


# Serve projects.json for the main website
@app.route("/projects.json")
def serve_projects_json():
    return send_from_directory(STATIC_DIR, "projects.json")


# Serve the portfolio homepage (optional — if you place index.html here)
@app.route("/")
def home():
    projects = load_projects()
    index_path = os.path.join(BASE_DIR, "templates", "index.html")
    if os.path.exists(index_path):
        return render_template("index.html", projects=projects)
    return redirect(url_for("dashboard"))


# ─── Run ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n" + "═"*54)
    print("  🎨  TRICKY ARTIST Admin Panel  —  Running!")
    print("═"*54)
    print("  Open your browser:  http://localhost:5000/admin")
    print(f"  Username : {ADMIN_USERNAME}")
    print(f"  Password : {ADMIN_PASSWORD}")
    print("  Press CTRL+C to stop the server")
    print("═"*54 + "\n")
    app.run(debug=True, port=5000)
