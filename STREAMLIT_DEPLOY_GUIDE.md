# ☁️ Deploy the App to Streamlit Cloud

A complete walkthrough to get your interactive optimizer live on the public internet — **free, no credit card, in 5 minutes**.

---

## ✅ What you'll get

A live URL like `https://stock-portfolio-optimization.streamlit.app` that anyone can visit. Add it to your resume, LinkedIn, and job applications. Recruiters click it and see your work running live.

---

## 🪜 The 5-step deployment

### Step 1 — Make sure your code is on GitHub
The repo at [github.com/Jankipat/stock-portfolio-optimization](https://github.com/Jankipat/stock-portfolio-optimization) already has everything Streamlit Cloud needs:

- ✅ `streamlit_app.py` (the app)
- ✅ `requirements.txt` (dependencies)
- ✅ `.streamlit/config.toml` (theme)

If you've made local changes, push them first:
```bash
git add .
git commit -m "Add Streamlit app"
git push
```

---

### Step 2 — Sign in to Streamlit Cloud
1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Click **Sign in** → **Continue with GitHub**
3. Authorize Streamlit to access your GitHub account

> 💡 First time? Streamlit Cloud is completely free for public apps. No credit card required.

---

### Step 3 — Create your app
1. On the Streamlit Cloud dashboard, click **New app** (top right)
2. Choose **Deploy a public app from GitHub**
3. Fill in:
   - **Repository:** `Jankipat/stock-portfolio-optimization`
   - **Branch:** `main`
   - **Main file path:** `streamlit_app.py`
   - **App URL:** pick a custom subdomain like `stock-portfolio-optimization` (this becomes the URL)

4. Click **Deploy!**

---

### Step 4 — Wait for the build (60–120 seconds)
Streamlit Cloud will:
- Clone your repo
- Install everything in `requirements.txt`
- Start your app
- Show you the live URL

You'll see build logs streaming in real time. When it's done, your app is live at `https://<your-subdomain>.streamlit.app`.

---

### Step 5 — Test, share, and pin
1. Visit your live URL — make sure it loads
2. Click "Run optimization" to confirm everything works
3. Copy the URL into:
   - **Your README** (already done — just update the badge link)
   - **Your resume** under Projects
   - **LinkedIn** as a Featured link
   - **GitHub repo settings** → Website field

🎉 **You're live.**

---

## 🔄 Updating the app

Every time you push to `main` on GitHub, Streamlit Cloud **auto-redeploys** within ~30 seconds. No manual step needed.

```bash
# Make changes locally
git add .
git commit -m "Improve efficient frontier chart"
git push
# App auto-updates in ~30 seconds
```

---

## 🆘 Common issues

### "Module not found" during build
Your `requirements.txt` is missing a package. Check the build logs, add the package, and push again.

### App is slow
- Reduce default Monte Carlo simulations to 5,000–10,000 (the slider in the sidebar)
- Streamlit Cloud's free tier has 1 GB RAM — `yfinance` can be memory-hungry with many tickers

### "App is in zombie mode"
Streamlit Cloud sleeps free apps after 7 days of inactivity. Just visit your URL — it wakes back up in 30 seconds.

### Want HTTPS / custom domain
Free tier gives you `*.streamlit.app` URLs only. Custom domains require Streamlit's paid Teams tier ($250/month). For a portfolio project, the default URL is fine.

---

## 🎨 Make it shine

After deployment, do these for max polish:

### 1. Add an "About" description in Streamlit Cloud
On your app's settings page, add a description that shows up in shared links.

### 2. Add the live link to your repo
Edit your GitHub repo's About section (gear icon next to "About"):
- **Website:** `https://stock-portfolio-optimization.streamlit.app`

### 3. Add the Streamlit badge to your README
Already added — but verify the badge link points to your actual app URL.

### 4. Pin the app in your LinkedIn Featured section
Add it as a Featured link with the live URL — recruiters scrolling LinkedIn will click it.

---

## 💡 Pro tips

- **Custom subdomain matters.** `stock-portfolio-optimization.streamlit.app` reads way better than `random-app-x7g2.streamlit.app` — choose carefully (you can't change it later without deleting).
- **Sleep mode is fine for portfolio apps.** Recruiters waiting 30 seconds for an app to wake up is a signal you built something real, not a one-click template.
- **Show your Streamlit URL in your GitHub README and your README in your Streamlit app** — bidirectional linking. Both go up in search.

---

**You've got this.** Once it's live, you've got a real working product to point recruiters at. 🌟
