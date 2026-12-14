#!/usr/bin/env python3
"""협력용 단가표 HTML(coop-miniapp/index.html)을 홈 화면 앱(PWA)용 index.html로 바꿉니다.

사용법:
    python3 pwa_patch.py <원본 index.html> [출력 index.html]

- <head>에 manifest·theme-color·아이콘·정적 모드 플래그를 넣고
- 서버 API(api/...)가 없는 GitHub Pages에서 조용히 동작하도록 새로고침/민팃 조회를 감싸고
- </body> 앞에 service worker 등록을 붙입니다.
이미 패치된 파일을 다시 넣어도 결과는 같습니다(멱등).
"""
import sys
import pathlib

HEAD_ANCHOR = '<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">\n<title>협력용 중고폰 매입가</title>'

# 원본(단가표 시트)은 매입가 제목 그대로 두고, 패치 결과의 문서 제목만 앱 이름(JVM)으로 바꿉니다.
HEAD_ADD = HEAD_ANCHOR.replace('<title>협력용 중고폰 매입가</title>', '<title>JVM</title>') + """
<meta name="description" content="협력용 중고폰 매입 단가표">
<link rel="manifest" href="./manifest.json">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0b0f17" media="(prefers-color-scheme: dark)">
<link rel="icon" type="image/png" sizes="192x192" href="./icon-192.png">
<link rel="icon" type="image/png" sizes="512x512" href="./icon-512.png">
<link rel="apple-touch-icon" sizes="180x180" href="./icon-180.png">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="JVM">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<script>
  /* 이 페이지가 GitHub Pages 같은 정적 호스팅에서 열렸는지 표시합니다.
     정적 환경에는 단가를 내려주는 서버가 없으므로 api 호출을 건너뛰고
     페이지에 심어 둔 최신 단가표(EMBEDDED_SEED)를 그대로 보여줍니다. */
  window.__PWA_STATIC__ = /\\.github\\.io$/i.test(location.hostname) || location.protocol === 'file:';
</script>
<style>
  @media (display-mode: standalone) {
    .wrap { padding-top: calc(14px + env(safe-area-inset-top)); }
  }
</style>"""

PATCHES = [
    (HEAD_ANCHOR, HEAD_ADD),
    (
        "async function fetchAllVendors(manual) {\n  const btn = document.getElementById('refreshBtn');",
        "async function fetchAllVendors(manual) {\n  if (window.__PWA_STATIC__) {   // 정적 배포: 서버가 없으므로 내장 단가표를 그대로 사용\n"
        "    if (manual) document.getElementById('datesText').textContent = '✅ 최신 단가표를 보여드려요';\n    return;\n  }\n"
        "  const btn = document.getElementById('refreshBtn');",
    ),
    (
        "async function fetchMintit(manual) {\n  try {",
        "async function fetchMintit(manual) {\n  if (window.__PWA_STATIC__) return;\n  try {",
    ),
    (
        "async function mtLive(btn, pet) {\n  const status = document.getElementById('mtStatus');\n  btn.textContent = '...';",
        "async function mtLive(btn, pet) {\n  const status = document.getElementById('mtStatus');\n"
        "  if (window.__PWA_STATIC__) {\n    status.style.display = 'block';\n"
        "    status.textContent = '실시간 조회는 서버가 필요한 기능이라, 지금은 저장된 시세를 보여드려요.';\n    return;\n  }\n"
        "  btn.textContent = '...';",
    ),
    (
        "if (window.initialData && window.initialData.updated_at && window.initialData.updated_at !== LAST_UPDATED) {\n  fetchAllVendors(false);\n}\n</script>\n</body>",
        "if (window.initialData && window.initialData.updated_at && window.initialData.updated_at !== LAST_UPDATED) {\n  fetchAllVendors(false);\n}\n\n"
        "// 3) 홈 화면 앱(PWA)으로 설치했을 때도 열 때마다 최신 단가표를 받아오도록 service worker 등록\n"
        "if ('serviceWorker' in navigator && location.protocol.indexOf('http') === 0) {\n  window.addEventListener('load', function () {\n"
        "    navigator.serviceWorker.register('./sw.js').catch(function () {});\n  });\n}\n</script>\n</body>",
    ),
]


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    src = pathlib.Path(sys.argv[1])
    dst = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else src
    html = src.read_text(encoding="utf-8")

    for old, new in PATCHES:
        if new in html:
            print("이미 적용됨:", old.splitlines()[0][:60])
            continue
        if old not in html:
            print("!! 기준 문구를 찾지 못했습니다 — 원본 형식이 바뀌었을 수 있습니다:", old.splitlines()[0][:60])
            return 2
        html = html.replace(old, new, 1)
        print("적용:", old.splitlines()[0][:60])

    dst.write_text(html, encoding="utf-8")
    print("저장:", dst)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
