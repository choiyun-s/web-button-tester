<div align="center">

<img src="./assets/antigravity-logo.png" alt="Google Antigravity" height="34" />

<br/>

<img src="https://readme-typing-svg.demolab.com?font=IBM+Plex+Sans+KR&weight=700&size=42&pause=700&color=4169E1&center=true&vCenter=true&width=1100&height=130&lines=%EC%9B%B9+%EB%B2%84%ED%8A%BC+%EB%8F%99%EC%9E%91+%ED%85%8C%EC%8A%A4%ED%8A%B8;WEB+BUTTON+TESTER" alt="Web Button Tester" />

<br/>

<img src="https://img.shields.io/badge/Status-WORKING-4169E1?style=for-the-badge&labelColor=1A1A1A" />
<img src="https://img.shields.io/badge/Version-v1.0.0-1A1A1A?style=for-the-badge&labelColor=4169E1" />
<img src="https://img.shields.io/badge/Platform-Windows_10%2F11-4169E1?style=for-the-badge&labelColor=1A1A1A" />
<img src="https://img.shields.io/badge/Stack-Python_%2B_Playwright-1A1A1A?style=for-the-badge&labelColor=4169E1" />
<img src="https://img.shields.io/badge/UI-Tkinter_GUI-4169E1?style=for-the-badge&labelColor=1A1A1A" />
<img src="https://img.shields.io/badge/Release-EXE_Included-1A1A1A?style=for-the-badge&labelColor=4169E1" />

</div>

<br/>

<div align="center">

[![Download WebButtonTester.exe](https://img.shields.io/badge/DOWNLOAD-WebButtonTester.exe-4169E1?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/choiyun-s/web-button-tester/releases/download/v1.0.0/WebButtonTester.exe)
[![Releases](https://img.shields.io/badge/RELEASES-v1.0.0-1A1A1A?style=for-the-badge&logo=github&logoColor=white)](https://github.com/choiyun-s/web-button-tester/releases/tag/v1.0.0)

</div>

---


# Web Button Tester (웹 버튼 동작 테스트 도구)

웹페이지에서 특정 텍스트를 가진 버튼(예: `"참여"`)이 **무작위 위치나 변경된 레이아웃**에 배치되더라도, HTML(DOM) 구조를 기반으로 정확히 찾아 클릭하고 결과를 검증하는 간단한 GUI 테스트 도구입니다.

코딩 지식이 없어도 바로 실행해서 테스트할 수 있도록 Tkinter 기반의 데스크톱 UI를 제공합니다.

---

## 주요 기능

* **DOM 기반 버튼 탐색:** 화면 좌표(X, Y)가 아니라 Playwright의 `role=button` 및 정확한 텍스트(`exact=True`) 매칭으로 버튼을 찾아 클릭합니다.
* **랜덤 위치·레이아웃 변경 대응:** 버튼 위치가 매번 바뀌는 화면에서도 동일한 텍스트/역할만 유지되면 안정적으로 동작을 검증합니다.
* **1회 클릭 테스트 & 순차 반복 테스트:**
  * **1회 클릭 테스트:** 현재 화면에서 대상 버튼을 찾아 클릭하고 좌표 및 전후 스크린샷을 저장합니다.
  * **순차 반복 테스트 (1~100회):** 지정한 횟수만큼 페이지를 새로고침하며 버튼 탐색 및 클릭 성공 여부를 순차 검증하고 요약 리포트를 출력합니다.
* **수동 로그인 지원:** 브라우저가 화면에 표시된 상태(`headless=False`)로 열리므로, 로그인이 필요한 테스트 페이지에서도 직접 로그인한 뒤 테스트를 실행할 수 있습니다.
* **자동 브라우저 폴백:** Playwright Chromium이 없는 환경에서도 Windows에 설치된 Microsoft Edge 또는 Chrome을 자동으로 찾아 실행합니다.
* **스크린샷 자동 저장:** 테스트 전후 화면 및 실패 시점 화면을 `screenshots/` 폴더에 저장합니다.

---

## 다운로드 (`.exe` 실행 파일)

Python 설치 없이 바로 실행하려면 **Releases** 페이지에서 `WebButtonTester.exe`를 내려받아 더블클릭으로 실행하세요.

* **최신 릴리스:** https://github.com/choiyun-s/web-button-tester/releases/tag/v1.0.0
* **직접 다운로드:** https://github.com/choiyun-s/web-button-tester/releases/download/v1.0.0/WebButtonTester.exe
* **SHA-256:** `DC42F2FFC142EAB7B9EACB65F3D9CC4271C3FC96B3652FF09FEA602D0D10EE0D`

---

## 빠른 시작 (Python 환경)

### 1. 패키지 및 브라우저 설치
```powershell
pip install -r requirements.txt
playwright install chromium
```

### 2. 실행
```powershell
python app.py
```
또는 Windows에서 `run.bat`을 더블클릭하여 실행합니다.

---

## 사용 방법

1. **웹사이트 주소(URL)** 칸에 테스트할 주소(예: `https://example.com` 또는 기본 제공되는 `sample_test_page.html`)를 입력하고 **[1. 브라우저 열기]**를 누릅니다.
2. 로그인이 필요한 사이트라면 열린 브라우저 창에서 직접 로그인하고 테스트 화면으로 이동합니다.
3. **찾을 버튼 글자**를 입력합니다. (기본값: `참여`)
4. **[2. 1회 클릭 테스트]** 또는 반복 횟수 입력 후 **[3. 순차 반복 테스트]**를 눌러 결과를 확인합니다.
5. 하단 **테스트 결과 로그**와 `screenshots/` 폴더에서 실행 결과, 버튼 좌표, 전후 스크린샷을 확인할 수 있습니다.

---

## 단일 실행 파일(`.exe`) 빌드 방법

Python이 설치되지 않은 Windows PC에서 실행해야 할 경우 PyInstaller로 빌드할 수 있습니다.

```powershell
pip install pyinstaller
python -m PyInstaller --noconfirm --onefile --windowed --name WebButtonTester --add-data "sample_test_page.html;." --collect-all playwright app.py
```

빌드가 완료되면 `dist/WebButtonTester.exe` 파일이 생성됩니다.

> **참고:** 유료 코드 서명 인증서가 없는 로컬 빌드 `.exe`는 첫 실행 시 Windows SmartScreen("알 수 없는 게시자") 안내가 표시되거나 일부 백신에서 PyInstaller 구조로 인한 오탐이 발생할 수 있습니다. 보안 검토가 필요한 환경에서는 본 저장소의 `app.py` 소스 코드를 직접 확인하고 실행·빌드하는 것을 권장합니다.

---

## 프로젝트 구조

```text
web-button-tester/
├── app.py                 # Tkinter GUI 및 Playwright DOM 테스트 실행기
├── sample_test_page.html  # 버튼 위치 랜덤 이동 테스트용 로컬 샘플 페이지
├── run.bat                # Windows 실행 스크립트
├── requirements.txt       # Python 의존성 목록
└── README.md              # 프로젝트 안내 문서
```

---

## 주의사항

* 이 도구는 **본인이 소유하거나 테스트 권한을 가진 웹사이트의 UI/기능 검증**을 위해 제작되었습니다.
* 타인의 서비스에 무단으로 자동화 요청을 보내거나 이용약관을 위반하는 용도로 사용하지 마세요.
---

<div align="center">
  <sub>Built with <b>Google Antigravity</b></sub>
</div>
