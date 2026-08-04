# GitHub Setup & Initialization Guide

Follow this guide to initialize local Git version control and publish the Universal AI Software Factory Workspace to GitHub.

---

## 1. Initialize Local Git Repository

Open your terminal inside the workspace directory (`C:\Users\USER\.gemini\antigravity-ide\scratch\Universal-AI-Software-Factory`) and run:

```bash
git init
```

---

## 2. Stage All Factory Files

Stage all workspace files, agent definitions, workflows, templates, and documentation:

```bash
git add .
```

---

## 3. Commit Initial Release Candidate (`v0.1.0`)

Create the foundational release commit:

```bash
git commit -m "feat: initial release v0.1.0 foundation"
```

---

## 4. Set Main Branch Name

Set the primary branch to `main`:

```bash
git branch -M main
```

---

## 5. Add GitHub Remote Repository

Link your local repository to your target GitHub repository URL:

```bash
git remote add origin https://github.com/your-org/Universal-AI-Software-Factory.git
```

---

## 6. Push to GitHub & Create Release Tag

Push your commits and release tag to GitHub:

```bash
git push -u origin main
git tag -a v0.1.0 -m "Universal AI Software Factory Foundation v0.1.0"
git push origin v0.1.0
```
