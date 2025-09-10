# 변경 이력 (Changelog)
이 프로젝트의 모든 주요 변경 사항을 기록합니다.
형식: Keep a Changelog / 버전: Semantic Versioning.

## [Unreleased]
### 추가됨
- 

### 변경됨
- 문서 체계 정리: 중복/초안 파일 제거 (docs/guide.md, docs/prompt.md, docs/SPEC_walking_skeleton.md)
- 저장소 위생: `.gitignore` 추가 (__pycache__/, .venv/, .env 등 무시)
- README 최신 구조로 보정(빠른 시작/현재 구현 상태 추가)
- 문서 한글화: PR 템플릿, CHANGELOG 머리말, .env.example 주석
- Cursor 규칙 강화: 기록 보존/Append 원칙, 최소 변경, 문서 기본 언어(한국어)

### 수정됨
- 

## [v0.1.0] - 2025-09-10
### 추가됨
- Walking Skeleton: /me/subscriptions, /me/resource-groups, /me/scopes, /healthz
### 참고
- 인증: DefaultAzureCredential (로컬 `az login`)
