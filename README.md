# Ghost Mannequin · 투명인간 의상 만들기

**사진이나 영상에서 의상만 추출하거나, 글로 설명한 착장을 투명 PNG로 만드는 Codex 스킬입니다.** 옷을 입었을 때 생기는 주름과 부피, 장갑과 신발의 위치를 살려 영상 제작용 레퍼런스로 쓸 수 있습니다.

## 1. 설치하기

이미지 생성·편집을 지원하는 **Codex 채팅창**에 아래 문장을 붙여 넣으세요. 터미널을 열 필요가 없습니다.

```text
$skill-installer https://github.com/wonsub/ghost-mannequin/tree/main/skills/ghost-mannequin 에 있는 스킬을 설치해 줘.
```

설치가 끝나면 다음 메시지에서 `$ghost-mannequin`을 호출하세요. 목록에 보이지 않으면 새 대화를 열어 보세요.

<details>
<summary>직접 설치하거나 기존 버전을 업데이트하는 방법</summary>

1. [저장소 ZIP 다운로드](https://github.com/wonsub/ghost-mannequin/archive/refs/heads/main.zip) 후 압축을 풉니다.
2. 압축을 푼 폴더에서 [skills/ghost-mannequin](skills/ghost-mannequin) **폴더 전체**를 아래 위치로 복사합니다. `SKILL.md`, `agents`, `scripts`가 함께 있어야 합니다.

| 환경 | 설치를 마친 뒤의 파일 위치 |
| --- | --- |
| Windows | `%USERPROFILE%\.codex\skills\ghost-mannequin\SKILL.md` |
| macOS · Linux | `~/.codex/skills/ghost-mannequin/SKILL.md` |
| CODEX_HOME을 직접 지정한 경우 | `<CODEX_HOME>/skills/ghost-mannequin/SKILL.md` |

기존 버전을 업데이트할 때는 수정한 파일을 백업하고 해당 스킬 폴더만 최신 버전으로 교체한 뒤 새 대화에서 확인하세요.

</details>

## 2. 사진 없이 바로 써 보기

아래 문장으로 새 착장을 만들 수 있습니다. 색상과 소재, 소품을 바꿔 보세요.

```text
$ghost-mannequin 아이보리 파이핑이 있는 청록색 새틴 항공 재킷, 아이보리 니트, 차콜 카고 팬츠, 검은 워커로 한 벌 만들어 줘. 정면 전신이 보이는 투명 PNG로 저장해 줘.
```

<p align="center">
  <a href="docs/text-example.png"><img src="docs/text-example.png" width="260" alt="청록색 항공 재킷과 아이보리 니트, 차콜 카고 팬츠, 검은 워커를 조합한 투명인간 착장"></a>
  <br>
  <sub>글로 만든 예시 · 1024 × 1536 · 누르면 투명 PNG 원본이 열립니다.</sub>
</p>

## 3. 사진이나 영상에서 추출하기

원본을 첨부하거나 Codex가 읽을 수 있는 파일 경로를 알려 주세요. 여러 사람이 나온다면 위치나 옷 색으로 대상을 지정하세요.

### 사진 · 캐릭터 이미지

```text
$ghost-mannequin 첨부 사진에서 인물과 배경, 손에 든 소품을 지워 줘. 장갑과 신발은 남기고 한 사람이 실제로 입은 것처럼 실루엣을 자연스럽게 이어 줘.
```

### 영상 · 특정 장면과 인물

```text
$ghost-mannequin 00:12부터 00:18 사이 화면 왼쪽에서 파란 재킷을 입은 사람의 의상만 추출해 줘. 신발까지 보이는 가장 선명한 장면을 쓰고 선택한 시각도 알려 줘.
```

### 영상 · 착장별 일괄 추출

```text
$ghost-mannequin 이 영상에서 주인공이 갈아입은 의상마다 투명 PNG를 한 장씩 만들어 줘. 같은 착장은 하나로 합치고 미리보기와 ZIP도 만들어 줘.
```

### 사진이나 영상 · 원하는 부분만 변경

```text
$ghost-mannequin 두 번째 장면의 의상에서 재킷만 벽돌색으로 바꿔 줘. 흰색 줄무늬, 반바지, 스타킹, 등산화는 그대로 남겨 줘.
```

### ZIP · 원본 의상 그대로 유지

```text
$ghost-mannequin 첨부 ZIP의 사진과 영상에서 착장을 추출해 줘. 새 옷을 추가하거나 소매 길이를 바꾸지 말고 맨살이 있던 곳은 투명하게 비워 둬. 파일 번호를 유지해 줘.
```

## 결과와 검수

- **기본 결과**는 착장별 투명 PNG입니다. 영상에서는 대표 장면의 의상을 정지 이미지로 추출합니다. 일괄 작업은 기본본을 `PNG/`, 선택한 변형을 `Extra/`에 정리하고 비교용 미리보기와 ZIP을 만듭니다.
- **자연스럽게 연결**할 때는 필요에 따라 걷어 올린 소매를 내리거나 얇은 원단으로 빈 구간을 이을 수 있습니다. 원본의 빈 공간도 보존하려면 “의상을 추가하지 말고 원본 길이 유지”라고 적어 주세요.
- **가려진 부분**은 주변 원단을 참고해 복원하므로 작은 무늬나 단추가 달라질 수 있습니다. 짧게 지나가는 착장은 해당 시각을 알려 주면 찾기 쉽습니다.

<details>
<summary>도구 준비와 문제 해결</summary>

이미지는 Codex의 이미지 생성·편집 기능으로 만듭니다. 아래 도구는 해당 작업에만 쓰입니다. 글로 한 벌을 만들어 보는 데는 FFmpeg가 필요하지 않습니다.

| 작업 | 필요한 도구 |
| --- | --- |
| ZIP에서 사진·영상 꺼내기 | Python 3.10 이상 |
| 로컬 영상에서 프레임 선택 | Python 3.10 이상과 PATH에서 실행되는 `ffmpeg`, `ffprobe` |
| 투명도·분리된 부품 검사 | Python 3.10 이상과 Pillow |
| 동봉된 미리보기 도구 | Windows PowerShell 5.1 또는 Windows용 PowerShell 7 |

- 영상이 열리지 않으면 터미널에서 `ffmpeg -version`과 `ffprobe -version`을 확인하세요. 원하는 장면을 캡처해 사진으로 첨부해도 됩니다.
- Pillow가 없다면 검사에 쓰는 Python 환경에서 `python -m pip install Pillow`를 실행하세요. 환경에 따라 `python3` 또는 `py -3`를 사용합니다.
- `REVIEW`는 확인이 필요한 결과입니다. 모자처럼 원래 떨어져 있는 액세서리도 표시될 수 있습니다.
- [스킬 작동 방식과 도구 사용법](skills/ghost-mannequin/SKILL.md)을 참고하세요.

</details>

<details>
<summary>English quick start</summary>

Use Codex with image generation and editing enabled. Paste the first line in Codex to install, then send the second line as a new message. You can also attach a photo, video, or ZIP and specify the person, time range, and details to keep.

```text
$skill-installer Install https://github.com/wonsub/ghost-mannequin/tree/main/skills/ghost-mannequin
```

```text
$ghost-mannequin Create a teal satin bomber jacket, ivory knit top, charcoal cargo pants and black boots as one naturally worn outfit on a transparent background.
```

Video input produces a still PNG for each distinct outfit. Local video sampling uses Python 3.10+, FFmpeg and ffprobe.

</details>
