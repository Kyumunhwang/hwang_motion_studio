# Hwang Motion Studio · 로컬 모션그래픽 제작 완벽 매뉴얼

이 문서는 `https://www.careerhackeralex.com/sharings/cha-motion-kit`의 **HyperFrames 기반 모션그래픽 제작 방식**을 참고해, Windows 11에 설치된 **전역 무료 동영상 도구 4종**(`HyperFrames 0.10.80`, `Edge TTS`, `Whisper`, `FFmpeg 9.1`)만으로 로컬에서 고퀄리티 모션그래픽과 유튜브 쇼츠/롱폼 영상을 제작하도록 구축한 **Hwang Motion Studio**의 상세 설계·제작·운영 매뉴얼입니다.

---

## 1. 시스템 아키텍처 & 실행 모드 (A안 / B안 / Streamlit B안)

이 워크스페이스는 원본 다운로드 폴더를 **절대 수정하지 않는 읽기 전용 자산**으로 유지하고, 모든 빌드·미리보기·렌더링·합성·AI 생성을 `motion_studio/` 내부의 격리된 폴더에서 수행합니다.

```text
d:\01_Motion_Graphic\
├── generative-5-source\          # [읽기 전용] 제너레이티브 5종 (Canvas/GSAP/물리/텍스트 리플로우)
├── remix-7-source\               # [읽기 전용] 리믹스 7종 (10단 UI 모프/토큰 버킷/오실로스코프 등)
├── immersive-61-source\          # [읽기 전용] 이머시브 61종 원본 (create 21 / demo 20 / explain 10 / record 10)
├── immersive-61-mp4\             # [읽기 전용] 사전 렌더링된 무음 MP4 61개 (1080×830, 30fps)
│
├── start_motion_studio.bat       # [원클릭] A안 풀 스튜디오 실행 (http://127.0.0.1:3410/)
├── start_b_studio.bat            # [원클릭] B안 한국어 코어 앱 실행 (http://127.0.0.1:3410/b-studio)
├── start_streamlit_b.bat         # [원클릭] B안 Streamlit 앱 실행 (http://127.0.0.1:3411/)
├── MANUAL_KO.md                  # 현재 상세 매뉴얼 (웹 UI 내 /manual 로도 열람 가능)
│
└── motion_studio\
    ├── __init__.py
    ├── config.py                 # 전역 도구 절대 경로, 포트 탐색(3001-3999), JSON 설정/비밀키 마스킹
    ├── data_parser.py            # 73개 + AI 커스텀 템플릿 메타데이터/변수/프롬프트 파싱
    ├── video_engine.py           # HyperFrames/Edge TTS/Whisper/FFmpeg 서브프로세스 어댑터
    ├── ai_logic.py               # google-genai SDK 기반 변수 매핑/스토리보드/신규 템플릿 생성
    ├── jobs.py                   # 스레드 안전 백그라운드 작업 큐 + 실시간 로그 + jobs.json 저장
    ├── server.py                 # 무설치 Python 표준 ThreadingHTTPServer + Range MP4 스트리밍 API
    ├── streamlit_app.py          # B안 Streamlit 버전 (전역 Python 기본 스택 준수)
    ├── web\
    │   ├── styles.css            # Volt Lime 다크 테마 (#0A0A0A / #F4F3EE / #D4F527, 로컬 폰트)
    │   ├── index.html            # A안 풀 스튜디오 SPA (EN 기본 / KO 토글)
    │   ├── app.js                # 카탈로그·라이브 프리뷰·오디오 랩·시퀀서·AI 생성·작업 모니터
    │   ├── b_studio.html         # B안 한국어 간편 앱 (1080×830 단일 클립 전용)
    │   └── b_studio.js           # B안 간편 워크플로우 컨트롤러
    ├── custom_pieces\            # Gemini로 생성하거나 직접 추가한 커스텀 템플릿 저장소
    ├── uploads\                  # 사용자가 업로드한 이미지/화면녹화/오디오
    ├── workspace\
    │   ├── builds\               # 렌더링 격리 스테이징 폴더
    │   ├── previews\             # 라이브 HTML 미리보기 임시 스테이징 (최근 20개 유지)
    │   ├── audio\                # Edge TTS(.mp3/.vtt/.srt) 및 Whisper(.srt/.vtt/.txt) 산출물
    │   ├── logs\                 # check JSON, render log, ffmpeg log, tts/whisper log
    │   └── receipts\             # 렌더 결과 SHA-256 검증 영수증 JSON
    ├── exports\                  # 최종 완성된 MP4 출력 폴더
    └── data\
        ├── settings.json         # 기본 품질/FPS/음성/모델 설정
        ├── favorites.json        # 즐겨찾기 템플릿 목록
        ├── jobs.json             # 최근 작업 이력 (최대 80건)
        └── projects.json         # 저장된 다중 씬 시퀀스 프로젝트
```

### 3가지 실행 모드 비교

| 모드 | 진입 경로 / 실행 파일 | UI 언어 | 추가 설치 | 제공 기능 |
| --- | --- | --- | --- | --- |
| **A안 · Full Studio** (추천) | `http://127.0.0.1:3410/`<br>(`start_motion_studio.bat`) | **EN 기본** (상단 `EN / KO` 버튼으로 즉시 전환) | **없음** | 73개 카탈로그 + 라이브 HTML/MP4 프리뷰 + 멀티 포맷(`1080×830`, `1080×1920`, `1920×1080`) + TTS/Whisper/FFmpeg 랩 + **다중 씬 시퀀서** + **Gemini AI 생성기** |
| **B안 · Core Studio (웹 간편판)** | `http://127.0.0.1:3410/b-studio`<br>(상단 **`Plan B · Core App (KO)`** 버튼 클릭 또는 `start_b_studio.bat`) | **한국어 전용** | **없음** | 73개 템플릿 선택 → 문구/미디어 교체 → **`1080×830` 단일 클립** 렌더 → Edge TTS/Whisper/FFmpeg 병합 |
| **B안 · Streamlit App** | 상단 **`Plan B · Streamlit`** 버튼 클릭 또는 `start_streamlit_b.bat` | **English (Streamlit)** | `pip install streamlit` 1회 필요 | Python + Streamlit 단일 스택 단일 클립 렌더 + Gemini 변수 자동 채우기 + TTS/Whisper + 결과 갤러리 |

> **포트 정책 안내**: 기본 `3000`번 포트를 절대 사용하지 않으며, 웹 스튜디오는 `3410`번, Streamlit은 `3411`번을 우선 시도하고 점유 중이면 `3001–3999` 범위의 빈 포트를 자동 탐색해 바인딩합니다.

---

## 2. 전역 동영상 도구 환경 (Windows 11)

프로젝트별로 패키지를 다시 설치하지 않고, 아래 **절대 경로**의 전역 엔진을 직접 호출합니다.

| 도구 | 절대 경로 | 검증 버전 / 역할 |
| --- | --- | --- |
| **HyperFrames** | `C:\Users\hwang\AppData\Roaming\npm\hyperframes.cmd` | `0.10.80` · Headless Chrome 프레임 시크 렌더링(`check`, `render`) |
| **Edge TTS** | `C:\DevTools\VideoEngine\venv\Scripts\edge-tts.exe` | `7.4.3` · 무료 한국어/영어 신경망 음성 합성 + `.vtt`/`.srt` |
| **Whisper** | `C:\DevTools\VideoEngine\venv\Scripts\whisper.exe` | `openai-whisper 20250625` · 고정밀 타임스탬프 `.srt` 자막 추출 |
| **FFmpeg / FFprobe** | `C:\Users\hwang\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\` | `9.1-full_build` · `libass` 자막 번인, `loudnorm`, `tpad`, `concat`, `libx264` 인코딩 |
| **Python / SDK** | Python `3.14.4` (`google-genai 3.4.0`, `Pillow`, `pydantic`, `dotenv`) | 웹 서버, 파이프라인 오케스트레이션, Gemini AI, PNG 배너 오버레이 |

> **중요 호환성 참고**: 다운로드된 원본 `immersive-61-source/scripts/motion-kit/immersive.py`는 `npx -y hyperframes@0.8.105`를 호출합니다. 반면 **Hwang Motion Studio**는 `config.py` → `video_engine.py` 어댑터를 통해 설치된 **`hyperframes.cmd 0.10.80`**을 직접 호출하며, 매 실행 시 `env["PATH"]` 맨 앞에 FFmpeg `bin` 폴더를 자동 주입합니다.

### 환경 정상 여부 수동 점검 (PowerShell)

```powershell
$ffDir = "C:\Users\hwang\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin"
$env:Path = "$ffDir;$env:Path"
& "C:\Users\hwang\AppData\Roaming\npm\hyperframes.cmd" doctor --json
```

JSON 결과에서 `"ok": true` 및 `"renderReady": true`가 표시되면 즉시 렌더링 가능합니다.

---

## 3. 빠른 시작 (3단계)

1. **`d:\01_Motion_Graphic\start_motion_studio.bat`** 더블클릭  
   (또는 터미널에서 `python -m motion_studio.server --port 3410`)
2. 브라우저에서 **`http://127.0.0.1:3410/`** 접속 → 상단 우측 상태 칩(`HF`, `TTS`, `WHISPER`, `FFMPEG`)이 **초록색**인지 확인
   * `GEMINI` 칩은 API 키 설정 시에만 초록색이 되며, **미설정 상태에서도 73개 템플릿 · TTS · Whisper · FFmpeg · 다중 씬 시퀀서는 100% 무료로 동작**합니다.
3. 같은 서버에서 다른 앱으로 즉시 이동 가능:
   * 상단 **`Plan B · Core App (KO)`** 클릭 → `/b-studio` (한국어 간편판)
   * 상단 **`Plan B · Streamlit`** 클릭 → Streamlit 설치 시 자동 기동 및 새 탭 열기 (미설치 시 설치 명령 모달 표시)
   * 상단 **`Manual (KO)`** 클릭 → 현재 매뉴얼 브라우저 열람

---

## 4. `cha-motion-kit` 원리 해부 (73개 템플릿 구조)

이 방식이 유료 영상 편집기나 AI 영상 생성보다 훨씬 선명하고 재현성이 높은 이유는 **영상의 모든 프레임을 시간 `t`의 순수 함수로 계산하는 HTML/CSS/GSAP/Canvas 컴포지션**을 Headless Chrome이 한 프레임씩 캡처해 MP4로 인코딩하기 때문입니다.

### 팩별 자산 구성

| 팩 이름 | 폴더 | 개수 | 특징 | 사전 렌더 MP4 |
| --- | --- | --- | --- | --- |
| **Generative** | `generative-5-source\` | 5개 | Canvas 텍스트 리플로우(`gen-text-reflow`), 리퀴드 글래스, 한글 ASCII, 산호 타이포, 점균류 네트워크 | 없음 (라이브 HTML 즉시 재생 & 로컬 렌더) |
| **Remix** | `remix-7-source\` | 7개 | 닫힌 식 스프링 10단 UI 모프(`rx-morph-ui`), 토큰 버킷, 링 탈출, 오실로스코프, 리소 인쇄, 마커 메모, 단어 건축 | 없음 (라이브 HTML 즉시 재생 & 로컬 렌더) |
| **Immersive** | `immersive-61-source\` | 61개 | 화면 데모 20개(`demo-*`), 창작 변환 21개(`create-*`), 설명 10개(`explain-*`), 실제 녹화 10개(`record-*`) | **61개 있음** (`immersive-61-mp4\renders\`) |

* **이미지 교체(`image` 변수) 지원**: 11개 (`create-prompt-image-grid`, `create-contact-sheet-select`, `create-image-to-type-poster` 등)
* **화면녹화 교체(`recording` 변수) 지원**: 12개 (`record-linked-loupe`, `record-camera-tour`, `record-punch-hold-return` 등)

### ⚠️ 핵심 기술 주의사항: 팩별 `brand/` 분리
조사 결과 `generative-5-source/brand`와 `remix-7-source/brand`의 `cha.css`, `cha-motion.js`는 `immersive-61-source/.../brand`와 **서로 다른 버전(SHA-256 해시 불일치)**입니다. 따라서 `video_engine.py`와 `server.py`는 각 템플릿을 스테이징하거나 라이브 프리뷰할 때 **반드시 해당 팩의 고유 `brand/` 폴더**를 매칭해 복사·서빙합니다. 직접 수동으로 빌드할 때도 팩끼리 `brand/`를 섞지 마세요.

### 각 템플릿 폴더의 3파일 구조
1. **`meta.json`**: `slug`, `title_ko`, `duration`, `size([1080, 830])`, `vars`, `max_chars`, `beats`, `sfx_cues`, `source_duration_min`
2. **`index.html`**: 실제 모션그래픽 코드. 루트 요소에 `data-composition-id`, `data-duration`, `data-width="1080"`, `data-height="830"`, `data-composition-variables='[...]'` 선언
3. **`prompt.md`**: 동일한 모션을 AI 코딩 어시스턴트에게 재현시키기 위한 한국어 설계 프롬프트

---

## 5. A안 Full Studio 실전 제작 매뉴얼

### 워크플로우 A: 템플릿 하나를 쇼츠/롱폼 클립으로 커스터마이즈 & 렌더링

1. **Catalog 탭**에서 검색어(예: `morph`, `prompt`, `loupe`) 또는 팩/패밀리 필터로 템플릿 선택
   * `immersive-61` 카드는 마우스를 올리면 사전 렌더링된 MP4가 즉시 반복 재생됩니다.
   * `gen-*` / `rx-*` 카드는 `LIVE` 배지가 표시되며 클릭 시 **실시간 HTML5 GSAP 프리뷰**가 열립니다.
2. **Studio & Render 탭** 좌측 프리뷰에서 동작 확인:
   * `▶ Play` / `⏸` / `↺` 버튼 및 타임라인 스크러버로 `window.__timelines[slug]`를 직접 프레임 단위 탐색 가능
   * 우측 **`Template Variables`** 폼에서 한글/영문 문구 수정 (`max_chars` 글자 수 카운터가 빨간색이 되면 레이아웃 넘침 방지를 위해 문구를 줄이세요)
   * `IMG` 배지 템플릿은 PNG/JPG/WebP 업로드 가능, `REC` 배지 템플릿은 `source_duration_min` 길이 이상의 MP4/MOV/WebM 화면녹화 업로드 가능
   * **`Update Live Preview`** 클릭 → 원본을 건드리지 않고 임시 스테이징(`workspace/previews/`)에 변수를 주입해 즉시 반영 확인
3. **Render & Export Options** 설정:
   * **Format**:
     * `native` (`1080×830`): Premiere/CapCut/DaVinci 삽입용 무손실 모듈
     * `shorts` (`1080×1920 · 9:16`): 차콜 `#0A0A0A` 캔버스 + 라임 포인트 상단 헤드라인 + 중앙 `1080×830` 모션 + 하단 자막 안전 영역
     * `landscape` (`1920×1080 · 16:9`): 와이드 차콜 캔버스 + 상단 레일 헤드라인 + 중앙 스케일 모션 + 하단 자막
   * **Quality**: 시안 확인은 `draft`, 일반 업로드는 `looks`(CRF 18), 최종 마스터는 `delivery`(CRF 16)
   * **FPS**: 일반 `30fps`, `rx-*`/`gen-*`처럼 물리·스프링 모션이 핵심이면 **`60fps`** 추천
4. **Optional Narration & Subtitles** (원할 때만 입력):
   * **Narration Script**: 한국어 대본 입력 → `ko-KR-SunHiNeural`(여성) 또는 `ko-KR-InJoonNeural`(남성) 선택, 쇼츠 속도감은 `+10%`~`+20%` 권장
   * **나레이션이 영상보다 길면?**: `video_engine.py`가 FFmpeg `tpad=stop_mode=clone`으로 **마지막 프레임을 자연스럽게 홀드**해 말이 절대 잘리지 않도록 자동 연장합니다.
   * **Refine SRT via Whisper**: Edge TTS 기본 `.vtt`→`.srt` 변환 대신, 로컬 Whisper 모델(`small`/`medium`)로 음성 파형 기준 정밀 타임스탬프를 다시 추출합니다.
   * **Burn Subtitles**: `libass`로 한국어 자막(`Malgun Gothic`, 고대비 외곽선)을 영상 하단에 직접 입힙니다.
   * **Loudnorm -14 LUFS**: 유튜브/쇼츠 표준 라우드니스(`loudnorm=I=-14:TP=-1.5:LRA=11`)로 음량을 자동 정규화합니다.
5. **`Render Video`** 클릭 → 자동으로 **Outputs & Jobs** 탭으로 이동해 진행률(%)과 실시간 로그를 모니터링하고, 완료되면 즉시 재생/다운로드합니다.

---

### 워크플로우 B: Audio & FFmpeg 랩 (기존 MP4에 음성·자막·9:16 프레임만 초고속 결합)

사전 렌더링된 `immersive-61` MP4나 직접 촬영한 화면녹화에 **HyperFrames 재렌더링 없이 몇 초 만에** 나레이션·자막·세로 프레임을 입힐 때 사용합니다.

1. **Edge TTS Synthesizer**: 대본 입력 → `Generate MP3 + VTT + SRT` 클릭 (무료 `.mp3` + `.vtt` + 자동 변환 `.srt` 생성)
2. **Whisper Subtitle Extractor**: 업로드한 영상/녹음 파일 또는 생성된 MP3 선택 → `small` / `ko` / `srt`로 추출
3. **FFmpeg Mux & Reframe**:
   * Video Source: `Pre-rendered 61 MP4` / `Studio Exports` / `Uploaded Video`
   * Audio(선택) + SRT(선택) + Format(`1080×1920 Shorts`) + Headline/Footer + `Burn SRT` + `Loudnorm -14`
   * **`Mux & Export MP4`** 클릭 → 수 초 내 업로드 가능한 최종 MP4 완성!

---

### 워크플로우 C: Sequence Stitcher (여러 모션 클립을 1편의 쇼츠로 병합)

1. Catalog 탭 상단 **레시피 카드**(예: `화면 설명 3단계 구성`, `프롬프트→결과물 공개`, `시선 강탈 리믹스 훅`)에서 **`Load into Sequence →`** 클릭하거나, Studio 탭에서 **`+ Add to Sequence`**로 원하는 장면을 차례로 담습니다.
2. 각 씬별로 **Narration(Edge TTS)**을 입력하고 순서를 `↑` / `↓`로 조정합니다.
   * 변수를 수정하지 않은 `immersive-61` 씬은 **`Reuse pre-rendered MP4`** 체크 시 재렌더링을 건너뛰어 **매우 빠르게** 병합됩니다!
3. **`Save Project`**로 `data/projects.json`에 저장해 언제든 재편집할 수 있습니다.
4. Format(`1080×1920`), Headline, Footer, Voice, `Burn Subtitles`, `Loudnorm -14 LUFS` 확인 후 **`Stitch & Render Sequence`** 클릭:
   * 씬별 TTS 생성 → 씬별 영상 길이 자동 홀드(`tpad`) 및 `1080×830` 정규화 → 씬별 SRT 타임스탬프 오프셋 자동 시프트 합산 → `concat` 무손실 이어붙이기 → 선택적 Whisper 재전사 → 최종 `9:16` / `16:9` 오버레이 + 자막 번인 + `-14 LUFS` 인코딩.

---

### 워크플로우 D: Gemini AI 연동 (선택 · Google AI Studio 무료 티어 가능)

API 키가 없어도 모든 렌더링 기능은 동작하며, 무료 티어 `GEMINI_API_KEY`를 설정하면 다음 3가지 자동화가 열립니다.

#### API 키 설정 방법 (둘 중 택 1)
* **방법 1 (UI 저장)**: 우측 상단 **`Settings`** → `GEMINI_API_KEY` 붙여넣기 → `Save Settings` (`data/settings.json`에 저장, API 응답에는 절대 원문 미노출)
* **방법 2 (`.env` 파일)**: `d:\01_Motion_Graphic\.env` 파일 생성 후 아래 한 줄 작성
  ```env
  GEMINI_API_KEY=여기에_본인_키_입력
  ```

#### AI 3대 기능
1. **변수 자동 채우기 (`AI Fill`)**: Studio 탭에서 주제/대본 입력 → 템플릿 `max_chars` 한도를 준수하는 한글/영문 JSON 변수 자동 매핑 + 라이브 미리보기 즉시 반영
2. **스토리보드 자동 기획 (`AI Generator → Storyboard Planner`)**: 주제/대본 입력 → 73개 템플릿 중 최적 장면 순서 선택 + 씬별 나레이션 분배 → **`Send to Sequence Stitcher →`** 버튼으로 즉시 타임라인 전송
3. **신규 모션 템플릿 자동 생성 (`Generate Custom HyperFrames Template`)**:
   * 예: Slug `custom-kpi-bounce`, 제목 `매출 3배 성장 카운터`, 길이 `8`초, 프롬프트 입력
   * `ai_logic.py`가 **결정론적 GSAP 계약**(로컬 `brand/cha.css`, `window.__timelines[slug]`, `Date.now()/Math.random()` 금지, Volt Lime 단일 시그널)을 강제하는 시스템 프롬프트로 `motion_studio/custom_pieces/<slug>/`에 `index.html`, `meta.json`, `prompt.md`를 자동 저장합니다.
   * 생성 완료 후 Catalog에서 `Custom AI` 필터를 누르면 즉시 프리뷰·편집·렌더링할 수 있습니다.

---

## 6. B안 앱 2종 사용법

### 1) B안 · 코어 스튜디오 (`/b-studio` · 추가 설치 없음)
* A안 상단 **`Plan B · Core App (KO)`** 버튼 클릭 또는 `start_b_studio.bat` 실행
* **특징**: 100% 한국어 UI, `1080×830` 원본 규격 고정, 한 화면에서 `1. 템플릿 선택 → 2. 문구/미디어 교체 및 렌더링 → 3. 완료 영상 다운로드`를 끝내는 초간단 모드입니다.

### 2) B안 · Streamlit 앱 (`motion_studio/streamlit_app.py`)
* 전역 기본 스택(`Python + Streamlit + JSON + google-genai`) 규칙에 맞춰 동일 백엔드 모듈을 재사용한 앱입니다.
* 최초 1회 설치:
  ```powershell
  pip install streamlit
  ```
* 설치 후 A안 상단 **`Plan B · Streamlit`** 버튼 클릭 또는 `start_streamlit_b.bat` 실행 → `http://127.0.0.1:3411`에서 열립니다.

---

## 7. 나만의 모션그래픽 템플릿 직접 제작하는 방법 (개발자 가이드)

`motion_studio/custom_pieces/<slug>/` 아래에 폴더 하나를 만들고 `meta.json`, `index.html`, `prompt.md` 3개 파일만 넣으면 스튜디오가 **재시작 없이 자동 인식**합니다.

### HyperFrames 결정론적 렌더링 계약 8원칙 (필수)
1. **외부 CDN/네트워크 호출 금지**: 폰트·GSAP·CSS는 반드시 `brand/` 상대 경로 사용 (`brand/cha.css`, `brand/gsap.min.js`, `brand/cha-motion.js`).
2. **루트 속성 명시**: `id="stage" class="cha" data-composition-id="<slug>" data-start="0" data-duration="<초>" data-width="1080" data-height="830"`.
3. **변수 선언**: `data-composition-variables`에 **JSON 배열** 형식으로 선언 (예: `[{"id":"headline","type":"string","label":"헤드라인","default":"..."}]`).
4. **변수 읽기**: `const V = CHA.vars({ headline: "..." });`로 읽어 스튜디오의 자동 오버라이드가 동작하도록 작성.
5. **단일 paused 타임라인 등록**: `const tl = gsap.timeline({ paused: true }); window.__timelines = window.__timelines || {}; window.__timelines["<slug>"] = tl;`
6. **순수 시간 함수 / 시드 난수만 허용**: `Date.now()`, `setTimeout`, `setInterval`, 시드 없는 `Math.random()`, `repeat: -1` 금지. (난수 필요 시 `CHA.rng(seed)` 사용, 물리/스프링은 `rx-morph-ui`처럼 닫힌 식 계단 응답 사용!)
7. **끝 시간 고정**: 타임라인 마지막 줄에 `tl.set({}, {}, <duration>); tl.seek(0);` 호출.
8. **CHA Volt Lime 디자인 원칙**: 배경 `#0A0A0A`(ink) 또는 `#F4F3EE`(paper), 서체 굵기 `400–600`, 한 프레임의 **주목 포인트 딱 1곳만 `#D4F527`(Volt Lime)** 사용.

### 최소 실행 가능 `index.html` 템플릿

```html
<!doctype html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1080, height=830" />
  <link rel="stylesheet" href="brand/cha.css" />
  <script src="brand/gsap.min.js"></script>
  <script src="brand/cha-motion.js"></script>
  <style>
    #stage { width: 1080px; height: 830px; display: grid; place-items: center; }
    #wrap { width: 880px; }
    #bar { height: 8px; background: var(--lime); transform-origin: 0 50%; margin-top: 28px; }
  </style>
</head>
<body>
  <div id="stage" class="cha" data-composition-id="custom-hello" data-start="0" data-duration="5" data-width="1080" data-height="830"
    data-composition-variables='[{"id":"headline","type":"string","label":"제목","default":"핵심은 단순함입니다"},{"id":"sub","type":"string","label":"부제","default":"로컬 HyperFrames 5초 타이틀"}]'>
    <div id="wrap">
      <div class="t-rail" id="rail">CUSTOM · TITLE CARD</div>
      <div class="t-h1" id="hl" style="margin-top:18px;"></div>
      <div id="bar"></div>
      <div class="t-body" id="sub" style="margin-top:20px;"></div>
    </div>
  </div>
  <script>
    (() => {
      const V = CHA.vars({ headline: "핵심은 단순함입니다", sub: "로컬 HyperFrames 5초 타이틀" });
      document.getElementById("hl").textContent = V.headline;
      document.getElementById("sub").textContent = V.sub;
      const tl = gsap.timeline({ paused: true });
      window.__timelines = window.__timelines || {};
      window.__timelines["custom-hello"] = tl;
      gsap.set(["#rail", "#hl", "#sub"], { opacity: 0, y: 24 });
      gsap.set("#bar", { scaleX: 0 });
      tl.to("#rail", { opacity: 1, y: 0, duration: 0.4, ease: "power3.out" }, 0.1);
      tl.to("#hl", { opacity: 1, y: 0, duration: 0.6, ease: "power3.out" }, 0.25);
      tl.to("#bar", { scaleX: 1, duration: 0.7, ease: "power3.inOut" }, 0.55);
      tl.to("#sub", { opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }, 0.9);
      tl.set({}, {}, 5);
      tl.seek(0);
    })();
  </script>
</body>
</html>
```

### 대응 `meta.json` 예시

```json
{
  "slug": "custom-hello",
  "title_ko": "커스텀 5초 타이틀 카드",
  "category": "custom",
  "pack": "custom-ai",
  "family": "custom",
  "size": [1080, 830],
  "duration": 5,
  "key_at": [1.0, 2.5, 4.5],
  "uses": ["shorts", "longform"],
  "what": "제목, 라임 강조선, 부제가 차례로 등장하는 5초 타이틀 카드.",
  "how_to_use": "headline과 sub 변수를 바꿔 인트로 훅으로 사용하세요.",
  "vars": ["headline", "sub"],
  "techniques": ["deterministic-gsap", "title-card"]
}
```

---

## 8. 무료로 최고 퀄리티 영상을 뽑는 프로 팁

1. **2단계 렌더링으로 시간 절약 + 화질 극대화**
   * 타이밍/문구 테스트: `draft` + `30fps` + `--workers 1`
   * 최종 업로드본: `delivery` (CRF 16) + **`60fps`** (특히 `rx-morph-ui`, `rx-ring-escape`, `gen-text-reflow`에서 움직임이 압도적으로 매끈해짐)
2. **CPU 4코어(i3-6100) 최적화**: 병렬 워커(`--workers`)를 높이면 Chrome 프로세스 메모리 경합으로 오히려 느려질 수 있습니다. 스튜디오 기본값인 `workers = 1`을 권장합니다.
3. **오디오 퀄리티 = 영상 체감 퀄리티**: `Loudnorm -14 LUFS`를 반드시 켜서 유튜브/쇼츠에서 소리가 작거나 튀지 않게 맞추세요. `Edge TTS` 속도는 쇼츠 기준 `+10% ~ +15%`가 집중도가 높습니다.
4. **자막 가독성**: `Edge TTS` 기본 `.vtt`는 문장 단위로 길게 떨어질 때가 있으므로, 중요한 쇼츠는 **`Refine SRT via Whisper` (`small` 또는 `medium`)**를 켜면 단어/어절 호흡에 훨씬 잘 맞습니다.
5. **시각 리듬**: 한 영상에 모든 효과를 쏟아붓기보다 **4~7초 인과 시연(예: 명령 입력 → 실행 → 결과) + 1~2초 결과 홀드** 리듬이 가장 전문적으로 보입니다.
6. **실제 증거 화면 교체**: `record-*` 12개, `create-*` 11개에 기본 포함된 화면/아트는 설명용 재연입니다. 실제 제품 홍보나 벤치마크 주장 시에는 반드시 본인의 화면녹화(`--media`)나 이미지(`--image`)로 교체하세요.

---

## 9. CLI 직접 실행 레시피 (앱 없이 PowerShell에서 호출)

```powershell
# 0) 세션에 FFmpeg PATH 등록
$ffDir = "C:\Users\hwang\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin"
$env:Path = "$ffDir;$env:Path"

# 1) Edge TTS 한국어 음성 + VTT 자막 생성
& "C:\DevTools\VideoEngine\venv\Scripts\edge-tts.exe" `
  --voice ko-KR-SunHiNeural `
  --text "안녕하세요. 로컬 모션그래픽 스튜디오 테스트입니다." `
  --write-media .\voice.mp3 `
  --write-subtitles .\voice.vtt

# 2) Whisper 정밀 SRT 추출
& "C:\DevTools\VideoEngine\venv\Scripts\whisper.exe" .\voice.mp3 `
  --language ko --model small --output_format srt --output_dir .\

# 3) HyperFrames 검증 및 고화질 렌더 (스테이징된 컴포지션 폴더 대상)
& "C:\Users\hwang\AppData\Roaming\npm\hyperframes.cmd" check .\my_piece --samples 5 --json
& "C:\Users\hwang\AppData\Roaming\npm\hyperframes.cmd" render .\my_piece --quality delivery --fps 60 --workers 1 -o .\raw.mp4

# 4) FFmpeg 9:16 쇼츠 변환 + 음성 병합 + -14 LUFS 정규화 + 상대경로 자막 번인
& "$ffDir\ffmpeg.exe" -y -i .\raw.mp4 -i .\voice.mp3 `
  -filter_complex "[0:v]scale=1080:830:flags=lanczos,pad=1080:1920:0:545:color=0x0A0A0A,subtitles=voice.srt:force_style='FontName=Malgun Gothic,FontSize=15,PrimaryColour=&H00FFFFFF,OutlineColour=&H000A0A0A,Outline=2,Bold=1,Alignment=2,MarginV=72',format=yuv420p[v]" `
  -map "[v]" -map 1:a:0 -af "loudnorm=I=-14:TP=-1.5:LRA=11,apad" `
  -c:v libx264 -crf 16 -preset medium -c:a aac -b:a 192k -shortest .\final_shorts.mp4
```

---

## 10. 트러블슈팅 FAQ

| 증상 | 원인 | 해결 방법 |
| --- | --- | --- |
| **`inline_style_attribute_selector` (8 errors)** | `immersive-61` 원본의 `brand/immersive-life.css` 내 `[style*="font-size:..."]` 선택자가 HyperFrames `0.10.80` 신규 린트 규칙과 충돌 | `video_engine.py`의 `_normalize_staged_for_hf010()`가 스테이징 사본에서 해당 규칙을 제거하고 동등한 폰트 크기(`12→15px`, `15/16/17→18px`)를 인라인에 직접 반영하여 원본 훼손 없이 자동 해결합니다 |
| **`HyperFrames check failed`** | `index.html`에 `Math.random()`, `repeat: -1`, 대비(contrast) 미달, 화면 밖 잘림 존재 | `motion_studio/workspace/logs/<파일명>-check.json`을 열어 위반 항목(`Fix:` 라인) 확인. 긴급 우회 시 스튜디오의 `HyperFrames Check` 체크 해제 가능(권장하진 않음) |
| **FFmpeg `subtitles` 필터 파싱 오류** | Windows 드라이브 문자(`D:\...`)와 콜론(`:`), 공백, 한글 경로가 필터 문법과 충돌 | `video_engine.py`는 작업 폴더(`cwd=tmp_dir`)에 `captions.srt`를 복사해 **상대 경로**로 실행하여 이 문제를 원천 차단합니다. 수동 CLI 사용 시에도 항상 같은 폴더의 영문 파일명을 쓰세요 |
| **변수 길이 오류 (`exceeds N chars`)** | 템플릿 `meta.json`의 `max_chars` 한도를 초과해 글자가 잘릴 위험 | 문구를 줄이거나, 테스트 목적이라면 스튜디오의 `Strict Char Limits` 체크를 해제하세요 |
| **녹화 교체 실패 (`requires at least Xs`)** | 업로드한 화면녹화가 템플릿 재생 길이보다 짧음 | `source_duration_min` 이상의 길이로 녹화하거나 FFmpeg로 끝 프레임을 늘린 후 업로드하세요 |
| **Streamlit B안 실행 버튼 클릭 시 오류 안내** | Python `3.14.4`에 설치된 `streamlit`과 `starlette` 버전 불일치(`ImportError: DEFAULT_EXCLUDED_CONTENT_TYPES`) 또는 미설치 | 터미널에서 `pip install -U starlette streamlit` 실행 후 다시 클릭하거나 `start_streamlit_b.bat` 실행. (추가 설치 없이 바로 쓰려면 **`/b-studio`** 사용) |
| **Gemini AI 오류 (`GEMINI_API_KEY is not configured`)** | API 키 미등록 | Google AI Studio에서 무료 키 발급 후 상단 `Settings` 또는 `.env`에 등록 |
| **포트 3410이 이미 사용 중** | 이전 서버 프로세스가 남아 있음 | 서버가 `3001–3999` 내 다음 빈 포트(예: `3411`)로 자동 이동합니다. 터미널 출력 URL로 접속하세요 |
| **자막 글꼴이 네모(□)로 깨짐** | `libass`가 해당 폰트명을 찾지 못함 | Windows 기본 설치 한글 폰트인 `Malgun Gothic`이 지정되어 있는지 확인하세요. `overlay.png` 상단 배너는 Pillow가 `C:\Windows\Fonts\malgunbd.ttf`를 직접 로드합니다 |

---

## 11. 저작권 및 라이선스 유의사항

* 다운로드된 원본 CHA Motion Kit 자료의 출처 및 원저작권은 **Career Hacker Alex** (`careerhackeralex.com`)에 있으며, 각 폴더의 `READ-ME.txt` / `READ-ME.md` / `THIRD-PARTY-NOTICES.md` 및 `licenses/`의 조건에 따라 개인 학습 및 콘텐츠 제작에 활용하세요.
* 포함된 폰트(**Pretendard**, **Geist**, **Geist Mono**)는 **SIL Open Font License (OFL)**, **GSAP**는 표준 GreenSock 라이선스 조건을 따릅니다.
* 기본 화면/수치/벡터 아트는 **설명용 재연(illustrative recreation)**이므로 실제 서비스 성능이나 사실을 주장하는 영상에는 본인이 촬영한 실제 녹화 화면·데이터를 사용하세요.
