# LINKRO 보고 (원격지원 클라이언트)

이 저장소는 오픈소스 원격 데스크톱 프로그램 [RustDesk](https://github.com/rustdesk/rustdesk)를
포크한 것입니다. LINKRO 서비스용으로 이름, 아이콘, 내장 서버 설정을 바꿨습니다.
원본과 마찬가지로 **GNU AGPL-3.0** 라이선스를 따르며, 수정한 소스는 모두 이 저장소에 공개합니다.
RustDesk는 Purslane Tech Pte. Ltd.의 상표이고, 이 프로젝트는 RustDesk 측과 관계가 없습니다.

## 무엇이 바뀌었나

원본 소스는 거의 그대로 두고, 빌드할 때 `linkro/apply_branding.py`가 아래 내용을 적용합니다.

| 항목 | 설정 위치 |
| --- | --- |
| 앱 이름 (설치 폴더, 서비스 이름, 창 제목) | `branding.json` → `app_name` |
| 표시 이름, 회사명, 저작권 문구, 정보 화면 문구 | `branding.json` |
| 내장 ID 서버 / 공개 키 / (선택) 릴레이 서버 | `branding.json` → `rendezvous_server`, `public_key`, `relay_server` |
| 웹사이트, 개인정보 처리방침 링크 | `branding.json` → `website_url`, `privacy_url` |
| 아이콘, 로고 | `linkro/assets/` (임시 아이콘은 `make_icons.py`로 생성) |

브랜드 이름을 바꾸려면 `branding.json`만 고치고 다시 빌드하면 됩니다.
실제 로고가 준비되면 `linkro/assets/`의 같은 이름 파일을 교체하세요.

## 빌드

GitHub Actions의 **LINKRO Windows build** 워크플로가 Windows x64용
설치 파일(`.msi`)과 단일 실행 파일(`.exe`)을 만듭니다.
`linkro/` 폴더가 바뀌어 master에 올라가면 자동으로 빌드되고, Actions 탭에서 직접 실행할 수도 있습니다.
결과물은 Releases의 `linkro-nightly` 항목과 빌드 아티팩트에 올라갑니다.

로컬에서 적용만 해 보려면 `python3 linkro/apply_branding.py`를 실행하세요.
이 스크립트는 파일을 직접 수정하므로 깨끗한 체크아웃에서 실행해야 합니다.
