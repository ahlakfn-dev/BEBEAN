# 영상편집 작업 규칙

- 이 저장소는 영상편집 작업용이다.
- 작업을 시작할 때 requirements.txt에 적힌 도구를 먼저 설치한다.
- 자막은 whisper로 만든다.
- 자르기, 합치기, 자막 입히기는 ffmpeg로 한다.
- 결과물은 mp4로 만든다.
- 설명은 항상 한국어로 쉽게 한다.
- 작업을 시작할 때 https://github.com/browser-use/video-use 를 내려받아 install.md대로 설치하고 스킬로 등록한다. 그다음 SKILL.md와 helpers 폴더를 읽고 그 방식대로 영상을 편집한다.
- 인포그래픽과 모션 그래픽은 HyperFrames로 만든다. 작업을 시작할 때 "npx hyperframes skills update"를 실행해 스킬을 설치하고, 그 스킬 설명대로 작업한다.
- 효과음은 earshot으로 만든다. 작업을 시작할 때 "npx skills add Leonxlnx/earshot"으로 스킬도 설치한다.
