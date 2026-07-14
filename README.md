# Bridging Silence with Intelligent Text to Sign Language (sample)

This repository contains a small demo project with both a Flask app (`app.py`) and a Django app under the `A2SL` package. The Django app contains views that render templates in `templates/` and uses small MP4 assets from the `assets/` directory for sign animations.

Goal: bring the project to a runnable, testable state and provide basic setup steps.

Quick setup (Windows PowerShell):

1. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies

```powershell
pip install -r requirements.txt
```

3. Initialize the Django database and run tests

```powershell
python manage.py migrate
python -m pytest -q
```

4. Run the development server (Django)

```powershell
python manage.py runserver
```

Notes and next steps:
- NLTK data is required at runtime. If views print warnings about missing corpora, run the following once (in Python):

```python
import nltk
for pkg in ('punkt','averaged_perceptron_tagger','wordnet','omw-1.4'):
    nltk.download(pkg)
```

- The repository contains a working Flask demo in `app.py`. You can run it directly with `python app.py` but it uses `assets/` as the static folder.

- Remaining work to reach 100%: expand tests, add sample assets, improve UI, and fix edge cases around tokenization and asset lookup.
