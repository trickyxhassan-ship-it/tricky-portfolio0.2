# 🎨 Tricky Artist — Admin Panel

A beautiful, no-code admin panel for your portfolio website.  
Matches your existing site's black/purple/orange aesthetic perfectly.

---

## 📁 Folder Structure

After setup, your project will look like this:

```
your-portfolio/
│
├── app.py                    ← The entire server (run this!)
├── START_ADMIN.bat           ← Windows: double-click to start
├── start_admin.sh            ← Mac/Linux: run in terminal
│
├── templates/
│   ├── base.html             ← Shared layout + nav
│   ├── login.html            ← Admin login page
│   ├── dashboard.html        ← Project list & stats
│   ├── add_project.html      ← Add / Edit project form
│   └── index.html            ← (your existing portfolio HTML — copy here)
│
└── static/
    ├── projects.json         ← Auto-generated project database
    └── assets/
        └── projects/
            ├── my-project-1/
            │   ├── my-project-1-01.jpg
            │   ├── my-project-1-02.jpg
            │   └── thumbs/
            │       ├── my-project-1-01.jpg   ← auto-resized
            │       └── my-project-1-02.jpg
            └── another-project/
                └── ...
```

---

## 🚀 Setup (Step by Step)

### Windows

1. **Install Python**
   - Go to https://python.org/downloads
   - Download the latest version (3.11 or newer)
   - ✅ IMPORTANT: tick **"Add Python to PATH"** during install

2. **Place files**  
   Copy all files into your website folder.

3. **Start the server**  
   Double-click `START_ADMIN.bat`

4. **Open admin panel**  
   Browser → `http://localhost:5000/admin`

---

### Mac / Linux

```bash
# Install Python (if not already installed)
# Mac:   brew install python3
# Linux: sudo apt install python3 python3-pip

# Install required packages
pip3 install flask pillow

# Start the server
python3 app.py
```

Then open: `http://localhost:5000/admin`

---

## 🔐 Login

| Field    | Value        |
|----------|-------------|
| Username | `admin`      |
| Password | `tricky2025` |

> **Change the password!** Open `app.py` in Notepad and find:
> ```python
> ADMIN_USERNAME = "admin"
> ADMIN_PASSWORD = "tricky2025"
> ```
> Change `tricky2025` to something secure.

---

## 📖 How to Use

### Add a Project
1. Click **"Add Project"** in the sidebar
2. Fill in: Name, Description, Category, Tools, Year, Client
3. Drag & drop your images (or click to browse)
4. Click **"Upload Project"**

The panel will automatically:
- ✅ Create a folder `/static/assets/projects/project-name/`
- ✅ Save all your images there
- ✅ Generate thumbnails (600×600 max)
- ✅ Update `projects.json`

### Edit a Project
- Click **"Edit"** next to any project on the dashboard
- Change any fields or add more images
- Remove individual images by clicking the **×** button

### Delete a Project
- Click the **🗑** button and confirm
- Removes images from disk AND from `projects.json`

### Reorder Projects
- On the dashboard, **drag rows** up/down
- Order saves automatically — your website reflects the new order instantly

---

## 🌐 Connecting to Your Website

Your existing `index.html` uses this line to show projects:
```javascript
const PROJECTS = {{ projects | tojson }};
```

**To make it work with Flask:**
1. Copy your `index.html` into the `templates/` folder
2. The `app.py` already serves it at `http://localhost:5000/`

Or, if you prefer a static site, your website just needs to read `projects.json`:
```javascript
fetch('/static/projects.json')
  .then(r => r.json())
  .then(projects => { /* render your cards */ });
```

---

## ⚙️ Configuration (app.py)

| Setting | Default | What it does |
|---------|---------|-------------|
| `ADMIN_USERNAME` | `admin` | Login username |
| `ADMIN_PASSWORD` | `tricky2025` | Login password |
| `MAX_FILE_MB` | `20` | Max image file size |
| Port | `5000` | `app.run(port=5000)` |

---

## 🛠 Troubleshooting

**"python is not recognized"**  
→ Reinstall Python and tick "Add Python to PATH"

**"No module named flask"**  
→ Run: `pip install flask pillow`

**Port already in use**  
→ Change `port=5000` to `port=5001` in `app.py`

**Images not showing**  
→ Make sure image paths start with `/static/`

---

Built with ❤️ to match the Tricky Artist portfolio theme.
