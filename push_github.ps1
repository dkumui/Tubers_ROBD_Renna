# Script push project ke GitHub
# Jalankan dari root folder project:
# .\push_github.ps1

$repoUrl = "https://github.com/dkumui/Tubers_ROBD_Renna.git"
$commitMessage = "Initial commit project multimodal database"

Write-Host "=== Mengecek status Git ==="

if (-not (Test-Path ".git")) {
    Write-Host "Git belum diinisialisasi. Menjalankan git init..."
    git init
}

Write-Host "=== Mengatur branch utama ke main ==="
git branch -M main

Write-Host "=== Menambahkan remote origin ==="
$remoteExists = git remote get-url origin 2>$null

if ($LASTEXITCODE -ne 0) {
    git remote add origin $repoUrl
} else {
    Write-Host "Remote origin sudah ada. Mengubah URL remote..."
    git remote set-url origin $repoUrl
}

Write-Host "=== Menambahkan semua file ==="
git add .

Write-Host "=== Membuat commit ==="
git commit -m $commitMessage

Write-Host "=== Push ke GitHub ==="
git push -u origin main

Write-Host "=== Selesai push ke GitHub ==="