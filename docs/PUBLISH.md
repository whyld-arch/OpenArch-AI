# Publish OpenArch-AI on GitHub

This guide assumes that you have not created a repository yet. Publishing is optional and is not done automatically by these scripts.

## Easiest method: GitHub website

1. Sign in at https://github.com/new.
2. Enter repository name **OpenArch-AI** and description: **Open-source architectural automation tools for Rhino 8**.
3. Choose Public. Do not initialise with another README, .gitignore or licence; the project already includes them.
4. Create the repository.
5. On the empty repository page, select the link for uploading an existing file. Open the extracted OpenArch-AI project directory in Finder (not the ZIP itself).
6. Drag its contents into the upload area. Include the scripts, docs, tests, README.md, LICENSE, CONTRIBUTING.md, .gitignore and .github folder. Press Command+Shift+Period in Finder to show hidden files. If the browser does not preserve hidden paths or nested folders, use the Terminal method below.
7. Review the file tree and commit with message `Initial release: OpenArch-AI v0.1.0`.
8. Check README rendering, verify the licence and inspect the Actions tab. A green check is evidence only of the automated tests, not of live Rhino compatibility.

## Alternative: Terminal (recommended for complete folder structure)

Open the extracted OpenArch-AI directory in Terminal (type `cd ` followed by dragging the directory from Finder into Terminal). If Git is not installed, macOS may prompt you to install Command Line Tools.

Create an empty public repository on GitHub first, as above, and copy its HTTPS URL.

```sh
git init
git add .
git status
git commit -m "Initial release: OpenArch-AI v0.1.0"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/OpenArch-AI.git
git push -u origin main
```

Replace YOUR_USERNAME with your actual GitHub username. Follow GitHub's authentication prompts using a supported credential helper or GitHub CLI; never put passwords or tokens into project files. If Git requests your identity, configure your own name and GitHub-associated email (a GitHub no-reply email is an option).

Official guide: https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github

## After publishing

- Add topics such as rhino3d, architecture, python and computational-design.
- Test in Rhino, report the results, and fix issues as you discover them.
- Add genuine example images or models you own, where appropriate.
- Invite feedback and contributions, and maintain the repository.
- Optionally tag v0.1.0 after verifying the scripts in Rhino, and describe actual limitations and fixes in the release notes.

If you apply for an open source programme, link your real repository and describe its actual maturity, contribution history and usage. A newly created project does not guarantee programme eligibility. Do not claim downloads, users, stars or contributions that have not occurred.
