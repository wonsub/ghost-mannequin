# 투명인간 의상 추출 · Ghost Mannequin

사진 속 인물과 배경, 손에 든 소품을 지우고 한 사람이 입은 듯한 의상 PNG를 만드는 Codex 스킬입니다. 컬러와 원단, 신발 위치를 유지하면서 가려진 옷깃과 소매 안쪽을 복원합니다. 여러 장은 미리보기와 ZIP으로 정리합니다.

## 사용 예시

사진이나 ZIP을 첨부하고 원하는 방식으로 요청하세요.

> $ghost-mannequin 신발과 장갑까지 한 벌로 자연스럽게 이어지게 만들어 줘. 영상용 투명 PNG로 묶어 줘.

> $ghost-mannequin 새 옷을 추가하지 말고 원본 그대로 추출해 줘. 맨살 부분은 투명하게 비워 둬.

첫 번째 방식은 필요할 때만 소매를 내리거나 얇은 원단으로 빈 구간을 잇습니다. 두 번째 방식은 의복의 길이와 빈 공간을 유지합니다. 이미지 편집 과정에서 가려진 부분과 작은 장식은 원본과 달라질 수 있습니다.

## 설치

저장소의 [skills/ghost-mannequin](skills/ghost-mannequin) 폴더 전체를 Codex의 사용자 스킬 디렉터리 아래에 복사합니다. 기본 위치는 `~/.codex/skills/ghost-mannequin/SKILL.md`입니다. `CODEX_HOME`을 지정했다면 해당 경로 아래의 `skills`를 사용합니다. 새 세션에서 `$ghost-mannequin`으로 호출하세요.

실제 편집은 이미지 편집이 가능한 Codex 환경에서 진행합니다. [스킬 안내](skills/ghost-mannequin/SKILL.md)에 있는 ZIP 도구는 Python 3.10 이상, 투명도 검사는 추가로 Pillow, 미리보기는 Windows PowerShell 5.1 또는 Windows용 PowerShell 7을 사용합니다. 투명도 검사는 끊긴 부분과 가장자리 잘림을 표시하며 최종 착장과 디자인은 눈으로 확인합니다.
