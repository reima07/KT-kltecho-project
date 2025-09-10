# AZ Servant (AZS)

**사내 권한·정책·네트워크(FW) 가시화 & 승인 기반 자동 실행 에이전트**

---

## ✨ 한 줄 요약
개발자가 오늘 당장 *“이 구독 / 리소스그룹 / 리소스에서 무엇을 할 수 있는지”*를 한 화면에 보여주고,  
- 가능한 건 → 승인 후 자동 실행,  
- 불가능한 건 → 근거 포함 ServiceNow 신청서로 전환.  

---

## 🚩 왜 필요한가
- **배포 지연**: 권한·Policy·FW 제약이 사전 가시화 없이 배포 단계에서 드러남 → 반복 대기 & 티켓 폭증  
- **비용·리스크**: 재작업, 운영팀 부담 증가, 근거 추적 어려움  
- **개선 방향**:  
  - 사전 판정(가능/불가/조건부 + 근거)  
  - 승인 절차 내장(무분별 실행 방지)  
  - 신청 페이로드 자동화(ServiceNow)  

---

## 🛠 무엇을 만드는가
- **Agent 중심**: 규칙·API 기반으로 판정 → 승인 → 실행까지 이어지는 표준 업무 에이전트  
- **MCP 인터페이스**: IDE(Cursor/VSCode), Slack, 사내 포털에서 툴처럼 호출  
- **MVP 리소스 대상**  
  1. ACR (카탈로그/태그/Push/Pull)  
  2. Event Hubs (네임스페이스/허브 생성)  
  3. Key Vault (데이터 권한, 시크릿 가이드)  

---

## 🔄 동작 방식 (Plan → Consent → Apply → Request)

### Plan
- Effective permissions 조회 (상속 반영)  
- Policy assignments 분석 (리전/태그/SKU/암호화)  
- 네트워크 egress/ingress 요구 확인  
- 시크릿 거버넌스 가이드  
- → 출력: 가능/불가/조건부 표 + 근거 + 수정 스니펫

### Consent
- 생성/변경 항목별 승인 체크 → 승인 토큰 발급  
- 승인 토큰 없이는 쓰기 불가

### Apply
- Cloud Shell 스크립트 / 내부 러너(MI) / OBO 실행 모드  
- 결과: 리소스 ID, Activity Log, 표준 태그, 증빙 번들

### Request
- 불가 항목을 ServiceNow JSON/MD 양식으로 생성 (역할/스코프/사유/근거/FW 포함)  

---

## 🏗 배포 모델
- **내부 VNet 러너 + Managed Identity(MI)** 권장  
- 컨트롤러(Plan/승인/UI/MCP) ↔ 큐/버스 ↔ 내부 러너(MI 실행)  
- 인바운드 없음, 러너는 폴링 방식  
- 최소 egress: AAD, ARM, KV, ACR, Service Bus/Queue, ServiceNow  

---

## 🔐 권한 모델
- Plan용 MI: 읽기 전용  
- Apply용 MI: 최소 쓰기 권한(리소스별 커스텀 롤)  
- Plan/Apply MI 분리 권장  

---

## 🤖 LLM 사용 범위
- **사용**: README/문서에서 리소스 힌트 추출, Policy/에러 메시지 요약, ServiceNow 신청 사유 문안  
- **비사용**: 권한/정책/네트워크 판정 및 실행(→ 전부 API·규칙 기반)  

---

## 🧑‍💻 MCP 툴 설계
- `azs.plan(scope, repo?, requirements?)`  
- `azs.apply(plan_id, approved_steps[], mode=..., approval_token)`  
- `azs.request(blocked_items[], plan_id)`  
- 쓰기 툴은 승인 토큰 필수, 무분별 호출 불가  

---

## 🚶 사용자 여정 예시
1. 사용자가: “`rg-...-144`에서 Event Hubs 만들고 싶어요. 이름 `ehns-az01-sbox-144`, 지역 `koreacentral`.”  
2. Plan → 권한 OK, Policy 태그 필요, 네트워크 불필요  
3. 승인 → 체크 후 승인 토큰 발급  
4. Apply → 내부 러너 실행, 결과 리소스 ID 제공  
5. 불가했다면 → ServiceNow 신청서 생성  

---

## 📊 기대 효과
- 리드타임 단축 (배포 실패 사전 예방)  
- 심사 효율 ↑ (근거 포함 신청서)  
- 표준 준수 강화 (태그·리전·SKU·암호화)  
- DevEx 향상 (즉시 “가능한 경로” 확보)  
- MCP 재사용 (IDE/Slack/Hub 어디서든 동일 경험)  

---

## 📌 범위 밖 (초기 버전)
- 자동 승인/제출 (운영 정책상 분리 유지)  
- 전 사내 모든 리소스 타입(초기엔 ACR/Event Hubs/KV)  
- 런타임 트래픽 튜닝(앱 레벨 최적화)  

---

## 📚 문서 구조
- **README.md**: 프로젝트 개요/설치/실행  
- **docs/CHANGELOG.md**: 버전별 변경 내역  
- **docs/releases/**: 버전별 릴리스 노트  
- **docs/TROUBLESHOOTING.md**: 문제 해결집  
- **docs/decisions/**: 주요 아키텍처 결정(ADR)  
- **docs/SPEC_current.md**: 현재 목표 스펙  

---

## 🔖 버전 관리 규칙
- 기능 개발: `feat/<area>-<short>` 브랜치 → main 머지  
- 버전은 태그로만 관리 (`v0.1.0`, `v0.2.0` …)  
- 문서 갱신: 코드 변경 시 항상 CHANGELOG/문서도 함께 수정  

---

## 🚀 빠른 시작 (로컬 PoC)
- Python 3.10+, Azure CLI(`az login`) 필요

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
az login && az account set --subscription <SUB_ID>
uvicorn app:app --reload --port 8080
```

환경변수로 Azure OpenAI 요약 기능을 켤 수 있습니다(선택): `.env.example` 참고.

```bash
cp .env.example .env  # 선택
```

## 🧪 현재 구현 상태 (v0.1.x — Walking Skeleton)
- 제공 엔드포인트(FastAPI)
  - GET `/me/subscriptions`
  - GET `/me/resource-groups?subscription_id=<SUB_ID|/subscriptions/<id>>`
  - GET `/me/scopes`
  - GET `/healthz`

예시:

```bash
curl "http://localhost:8080/me/subscriptions"
curl "http://localhost:8080/me/resource-groups?subscription_id=<SUB_ID>"
curl "http://localhost:8080/me/scopes"
```

> ACR/Event Hubs/Key Vault 등 Apply 기능은 다음 버전 계획에 포함되어 있습니다.
