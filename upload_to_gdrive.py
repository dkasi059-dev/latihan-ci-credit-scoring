import os
import zipfile
import datetime
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/drive"]

def main():
    client_id = os.environ["GDRIVE_CLIENT_ID"]
    client_secret = os.environ["GDRIVE_CLIENT_SECRET"]
    refresh_token = os.environ["GDRIVE_REFRESH_TOKEN"]
    folder_id = os.environ["GDRIVE_FOLDER_ID"]

    if not os.path.isdir("mlruns"):
        print("Folder mlruns tidak ditemukan, tidak ada yang diunggah.")
        return

    timestamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d_%H%M%S")
    archive_name = f"mlruns_{timestamp}.zip"
    print(f"Membuat arsip {archive_name} ...")
    with zipfile.ZipFile(archive_name, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk("mlruns"):
            for f in files:
                full_path = os.path.join(root, f)
                arcname = os.path.relpath(full_path, ".")
                zf.write(full_path, arcname)

    size_mb = os.path.getsize(archive_name) / (1024 * 1024)
    print(f"Arsip selesai: {archive_name} ({size_mb:.2f} MB)")

    creds = Credentials(
        token=None,
        refresh_token=refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=client_id,
        client_secret=client_secret,
        scopes=SCOPES,
    )

    service = build("drive", "v3", credentials=creds)

    file_metadata = {
        "name": archive_name,
        "parents": [folder_id],
    }
    media = MediaFileUpload(
        archive_name,
        mimetype="application/zip",
        resumable=True,
    )

    print("Mengunggah ke Google Drive ...")
    uploaded = service.files().create(
        body=file_metadata,
        media_body=media,
        fields="id, name, webViewLink",
    ).execute()

    print("Berhasil diunggah:")
    print(f"  Nama : {uploaded.get('name')}")
    print(f"  ID   : {uploaded.get('id')}")
    print(f"  Link : {uploaded.get('webViewLink')}")

if __name__ == "__main__":
    main()
