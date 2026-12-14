# 협력용 중고폰 매입가 (PWA)

협력용 중고폰 매입 단가표를 휴대폰 홈 화면 아이콘으로 바로 열 수 있게 만든 웹 앱(PWA)입니다.

- 주소: https://bbidorisoo-create.github.io/buyback-proce/
- 안드로이드 크롬: 주소를 연 뒤 우측 상단 ⋮ → **앱 설치**(또는 **홈 화면에 추가**)
- 아이폰 사파리: 공유 → **홈 화면에 추가**

## 구성

| 파일 | 설명 |
| --- | --- |
| `index.html` | 단가표 화면 전체(단가 데이터는 파일 안 `EMBEDDED_SEED`에 들어 있음) |
| `manifest.json` | 앱 이름·아이콘·테마색 등 설치 정보 |
| `sw.js` | Service Worker. 네트워크 우선 → 열 때마다 최신 `index.html`을 받아오고, 인터넷이 없으면 마지막으로 받아둔 화면을 보여줌 |
| `icon-192.png`, `icon-512.png`, `icon-180.png` | 홈 화면 아이콘 |
| `make_icons.py` | 아이콘 생성 스크립트(Pillow) |
| `pwa_patch.py` | 단가표 원본에 manifest·service worker 연결부를 붙이는 스크립트 |

## 단가표 갱신 방법

1. 새 단가표가 담긴 원본(`coop-miniapp/index.html`)을 가져옵니다.
2. PWA 연결부를 다시 붙입니다. (이미 붙은 파일에 또 실행해도 결과는 같습니다)

   ```bash
   python3 pwa_patch.py <새 원본 index.html> index.html
   ```

3. `main` 브랜치에 push합니다.
4. GitHub Pages가 1분 안팎으로 다시 배포되고, 앱을 열면 새 단가표가 표시됩니다. (Service Worker가 네트워크 우선이라 별도 캐시 삭제가 필요 없습니다.)

## 참고

- 이 페이지는 정적 호스팅용이라 서버 API(`api/prices`, `api/mintit`)가 없습니다. 그래서 페이지에 심어 둔 단가표를 그대로 보여주고, 새로고침 버튼은 "최신 단가표" 안내만 표시합니다.
- 실시간 민팃 조회 버튼은 서버가 필요한 기능이라 "저장된 시세" 안내로 대체됩니다.
- 저장소는 공개(public)입니다. 주소를 아는 사람은 누구나 단가표를 볼 수 있습니다.
