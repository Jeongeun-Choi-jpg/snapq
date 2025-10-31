$ErrorActionPreference = "Stop"

$repo = "C:\Users\최정은\Desktop\snapq"
$log  = "C:\Users\최정은\Desktop\snapq\data\backups\auto_git_log.txt"
$ts   = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")

function Log($msg) {
    Add-Content -Path $log -Value ("[$ts] " + $msg)
}

try {
    Set-Location $repo

    # 원격과 동기화(충돌 최소화)
    git fetch origin
    git pull --rebase origin main

    # 변경 확인
    $status = git status --porcelain
    if ([string]::IsNullOrWhiteSpace($status)) {
        Log "No changes. Skip."
        exit 0
    }

    # 커밋 + 푸시
    git add .
    $commitMsg = "auto backup $((Get-Date).ToString('yyyy-MM-dd_HH:mm'))"
    git commit -m $commitMsg

    git push origin main
    Log "Pushed: $commitMsg"
}
catch {
    Log ("ERROR: " + $_.Exception.Message)
    exit 1
}
