import requests

token = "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"
owner = "heisfreshyoungnegga-raver"
repo = "the-alpha-v2"
file_path = r"C:\Users\BLUE\Desktop\THE ALPHA v.2\src-tauri\target\release\bundle\nsis\THE ALPHA_2.0.0_x64-setup.exe"

headers = {"Authorization": f"token {token}", "Accept": "application/vnd.github.v3+json"}

# 1. Create Release
release_data = {
    "tag_name": "v2.0.0",
    "name": "THE ALPHA v2.0.0",
    "body": "Production-ready installer for THE ALPHA v2.0.",
    "draft": False,
    "prerelease": False,
}

r = requests.post(
    f"https://api.github.com/repos/{owner}/{repo}/releases", headers=headers, json=release_data
)
if r.status_code == 201:
    upload_url = r.json()["upload_url"].split("{")[0]
    # 2. Upload Asset
    with open(file_path, "rb") as f:
        upload_headers = {
            "Authorization": f"token {token}",
            "Content-Type": "application/octet-stream",
        }
        params = {"name": "TheAlpha_Setup.exe"}
        ru = requests.post(upload_url, headers=upload_headers, params=params, data=f)
        if ru.status_code == 201:
            print("Successfully created release and uploaded installer.")
        else:
            print(f"Failed to upload: {ru.text}")
else:
    print(f"Failed to create release: {r.text}")
