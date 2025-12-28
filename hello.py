import requests
from fpdf import FPDF
from datetime import datetime

# -----------------------
# INPUT
# -----------------------
username = input("Enter GitHub username: ")

# Optional GitHub token
GITHUB_TOKEN = None   # paste token here if you have one
HEADERS = {"Authorization": f"token {GITHUB_TOKEN}"} if GITHUB_TOKEN else {}

# -----------------------
# FUNCTIONS
# -----------------------

def get_user_info(username):
    url = f"https://api.github.com/users/{username}"
    return requests.get(url, headers=HEADERS, verify=False).json()

def get_user_repos(username):
    url = f"https://api.github.com/users/{username}/repos"
    return requests.get(url, headers=HEADERS, verify=False).json()

def get_last_commit(owner, repo):
    url = f"https://api.github.com/repos/{owner}/{repo}/commits"
    r = requests.get(url, headers=HEADERS, verify=False)
    if r.status_code != 200:
        return None
    data = r.json()
    if isinstance(data, list) and len(data) > 0:
        return data[0]["commit"]["author"]["date"]
    return None

# -----------------------
# MAIN
# -----------------------

user = get_user_info(username)

if "message" in user:
    print("❌ GitHub user not found")
    exit()

repos = get_user_repos(username)

latest_commit = None
for repo in repos:
    last = get_last_commit(username, repo["name"])
    if last:
        dt = datetime.strptime(last, "%Y-%m-%dT%H:%M:%SZ")
        if latest_commit is None or dt > latest_commit:
            latest_commit = dt

# -----------------------
# PDF
# -----------------------

pdf = FPDF()
pdf.add_page()
pdf.set_font("Helvetica", "B", 16)
pdf.cell(200, 10, f"GitHub Report: {username}", ln=True, align="C")

pdf.set_font("Helvetica", size=12)
pdf.ln(5)
pdf.cell(200, 10, f"Name: {user.get('name', 'N/A')}", ln=True)
pdf.cell(200, 10, f"Public Repositories: {len(repos)}", ln=True)
pdf.cell(
    200,
    10,
    f"Last Commit: {latest_commit.strftime('%Y-%m-%d %H:%M') if latest_commit else 'N/A'}",
    ln=True,
)

pdf.ln(5)
pdf.set_font("Helvetica", "B", 12)
pdf.cell(200, 10, "Repositories:", ln=True)

pdf.set_font("Helvetica", size=11)
for repo in repos:
    pdf.cell(200, 8, f"- {repo['name']}", ln=True)

filename = f"{username}_github_report.pdf"
pdf.output(filename)

print(f"\n✅ PDF generated successfully: {filename}")