# 채팅 프로그램 제작 프로젝트

## 1. 프로젝트 개요
* **개발 기간**: 2025.09 ~ 2025.12
* **개발 환경**:
    * Language: Python
    * Framework: Socket
    * IDE: Visual Studio Code
* **목표**: 저수준 통신 Scoket 라이브러리를 이용해 채팅 프로그램 제작.

---

## 2. 주요 기술 및 구현 상세

### 구동 화면
<img width="749" height="622" alt="Image" src="https://github.com/user-attachments/assets/f34dcea1-1c73-4299-ae65-34f68e7b702f" />

### 주요 파일
* **clinet2.py**: 채팅 GUI 클라이언트 프로그램. Gemini 를 통해 바이브 코딩으로 만들어 졌습니다.
* **server폴더**: 채팅 서버 디렉토리. 제가 담당한 영역 입니다.
  - Data폴더: 회원간 메시지, 파일 저장공간
  - Server.py: 서버 구동 파일
  - MessageProtocol.py: 메시지 해석 및 처리
  - singup_logic.py: 회원가입 처리 및 저장, 로그인 처리
  - user_logic.py: 회원 개인 파일(메시지 내역, 파일) 관리
  - loginData.txt: 회원 가입 데이터 파일

### 서버 구조
<img width="1280" height="720" alt="Image" src="https://github.com/user-attachments/assets/0e42386f-798c-49b5-838a-c694502a2aaf" />

### 메시지 스레드 생성 구조
<img width="1280" height="720" alt="Image" src="https://github.com/user-attachments/assets/53bdc07e-d260-447b-8df1-c49eaeffc355" />


---

## 3. 배운점
협업 프로젝트로 서버를 설계하면서 클라이언트 와 서버간의 데이터 교환을 위해 필요한 데이터 구조 정의와 규칙을 분석하고 설계하는 중요성을 배웠습니다.
또한 여러 클라이언트의 요청을 동시에 받아 순차적으로 처리하는 구조에 대해 이해하였습니다. 
클라이언트의 다양한 요청을 유연하게 처리할 수 있는 구조에 대해 고민하고 설계하면서 서버 설계에서는 명확한 요구사항 분석과 정교한 설계가 필요함을 배웠습니다.
