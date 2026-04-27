# 🚀 GitHub Upload Guide — Stock Portfolio Optimization

A complete walkthrough to get this project on GitHub in **15 minutes**, no prior git experience required.

---

## ✅ Before you start

You'll need:
- A **GitHub account** — sign up free at [github.com](https://github.com/signup)
- **Git installed** — check by running `git --version` in your terminal
  - Don't have it? Install from [git-scm.com](https://git-scm.com/downloads) (Mac/Windows/Linux)
- This project bundle unzipped on your computer

---

## 🪜 The 6-step upload

### Step 1 — Create the repo on GitHub

1. Go to [github.com/new](https://github.com/new)
2. Fill in:
   - **Repository name:** `stock-portfolio-optimization`
   - **Description:** `Modern Portfolio Theory analysis of US large-caps with Monte Carlo simulation and efficient frontier optimization in Python`
   - **Public** ✅ (so recruiters can see it)
   - **Do NOT** check "Add a README file" — you already have one
   - **Do NOT** add .gitignore or license — you already have those
3. Click **Create repository**

GitHub will show you a page with setup commands. Keep that tab open.

---

### Step 2 — Configure git locally (one-time only)

Open your terminal and run:

```bash
git config --global user.name "Janki Patel"
git config --global user.email "pateljanki539@gmail.com"
```

> 💡 Use the same email that's on your GitHub account.

---

### Step 3 — Initialize the project as a git repo

In your terminal, navigate into the project folder:

```bash
cd path/to/portfolio_optimization
```

Then initialize it:

```bash
git init -b main
git add .
git commit -m "Initial commit: Stock Portfolio Optimization project"
```

You should see output listing all the files being added.

---

### Step 4 — Connect to GitHub and push

Replace `<your-username>` with your actual GitHub username:

```bash
git remote add origin https://github.com/<your-username>/stock-portfolio-optimization.git
git push -u origin main
```

The first time you push, GitHub will prompt for credentials.

> ⚠️ **GitHub no longer accepts passwords for git operations.** You'll need a **Personal Access Token (PAT)** instead. See the section below.

---

### Step 5 — Get a Personal Access Token (PAT)

1. Go to [github.com/settings/tokens](https://github.com/settings/tokens)
2. Click **Generate new token** → **Generate new token (classic)**
3. Set:
   - **Note:** `stock-portfolio-optimization`
   - **Expiration:** 90 days
   - **Scopes:** check `repo` (full control of private repos — works for public too)
4. Click **Generate token**
5. **COPY THE TOKEN IMMEDIATELY** — you won't see it again

When git asks for a password during `git push`, **paste the token instead of your password**.

> 💡 On Mac, save it to Keychain: `git config --global credential.helper osxkeychain` so you only enter it once.

---

### Step 6 — Verify your repo

1. Refresh your GitHub repo page
2. You should see all your files, the README rendered with the chart preview, and badges at the top
3. Click on `notebook/portfolio_optimization.ipynb` — GitHub renders Jupyter notebooks beautifully
4. Click on `report/Portfolio_Optimization_Report.pdf` — GitHub previews PDFs in-browser

🎉 **You're done.** Add the link to your resume, LinkedIn, and job applications.

---

## 🧹 What to upload vs skip

### ✅ Upload these
```
README.md
LICENSE
.gitignore
requirements.txt
data/fetch_data.py
data/prices.csv
analysis.py
build_notebook.py
notebook/portfolio_optimization.ipynb
report/Portfolio_Optimization_Report.pdf
charts/*.png  (all 7)
*.csv  (all results files)
```

### ❌ The .gitignore I included automatically excludes:
- `__pycache__/` — Python cache files
- `.ipynb_checkpoints/` — Jupyter autosaves
- `fonts/` — local-only font files for PDF generation
- `build_report.py` — used to generate the PDF, kept private
- `.DS_Store`, `.vscode/`, etc. — OS/IDE clutter

---

## 🎨 Make it shine on GitHub

After uploading, do these for maximum recruiter impact:

### 1. Add an "About" section
On your repo page, click the ⚙️ next to **About** (top-right). Add:
- **Description:** `Modern Portfolio Theory: 10 US large-caps, 20K Monte Carlo simulations, efficient frontier`
- **Website:** your portfolio site or LinkedIn
- **Topics:** `python` `finance` `portfolio-optimization` `data-analysis` `quantitative-finance` `monte-carlo` `data-science` `jupyter-notebook`

### 2. Pin this repo to your profile
- Go to your GitHub profile
- Click **Customize your pins**
- Pin `stock-portfolio-optimization`

### 3. Update your GitHub profile bio
Mention you're an aspiring data analyst. Add your email and LinkedIn. Recruiters check this.

### 4. Add the link to your resume
Under your projects section:
> **Stock Portfolio Optimization** — Python, scipy, MPT
> Implemented Modern Portfolio Theory with 20K Monte Carlo simulations on 10 US large-caps; achieved 1.84 backtested Sharpe ratio (77% improvement over baseline).
> [github.com/<your-username>/stock-portfolio-optimization](https://github.com/<your-username>/stock-portfolio-optimization)

---

## 🆘 Common issues & fixes

### "Permission denied (publickey)"
You're using SSH instead of HTTPS. Fix by using the HTTPS URL:
```bash
git remote set-url origin https://github.com/<your-username>/stock-portfolio-optimization.git
```

### "Updates were rejected because the remote contains work"
Means GitHub already has files (probably you accidentally added a README on creation). Fix:
```bash
git pull origin main --rebase
git push -u origin main
```

### "Your branch is behind 'origin/main'"
Pull first, then push:
```bash
git pull origin main
git push
```

### Charts/PDF too big for git
You're fine — these files are well under GitHub's 100 MB per-file limit.

### Want to update the project later?
```bash
git add .
git commit -m "Describe what changed"
git push
```

---

## 📈 Building out your full portfolio

After this project, the same workflow works for the other 4 finance projects:

1. **Stock Market Crash Analysis** — `stock-market-crash-analysis`
2. **Mutual Fund Planning** — `mutual-fund-planner`
3. **Financial Data Analysis** — `financial-data-analysis`
4. **Quantitative Stock Analysis** — `quantitative-stock-analysis`

Each gets its own repo. Keep the README format consistent — recruiters scanning your profile will see a coherent story.

> 💡 **Pro tip:** Once you have 3+ projects, create a profile README at `github.com/<your-username>/<your-username>` that links them all together. That becomes your GitHub "homepage."

---

**You've got this.** 🌟
