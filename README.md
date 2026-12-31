# 처음 쓰는 버드 AI: 개인 AI 에이전트 사용과 기술 이해

![네이버 버드 공식 앱 캐릭터를 사용한 책 표지](assets/bird-book-cover.png)

*표지의 캐릭터는 NAVER Corp.가 [Google Play 공식 앱 등록](https://play.google.com/store/apps/details?gl=KR&hl=ko&id=com.naver.nep)에 공개한 버드 아이콘 원본입니다. 표지 제목과 배치는 저자가 구성한 비공식 한국어 안내서입니다.*

네이버의 개인 AI 에이전트 **버드(Bird)**를 처음 접하는 독자를 위한 실전 안내서입니다. 서울에서 작은 베이커리를 운영하는 서윤 씨가 가족과 동료를 위한 주말 브런치 모임을 준비하는 가상 사례를 가지고 시작합니다. 검색·쇼핑·예약·메일·캘린더를 연결할 때부터 결제 및 예약 승인, 기억·보안, 오늘 발표된 스마트플레이스 업무까지 한 단계씩 살펴봅니다.

> **자료 확인일: 2026년 12월 31일.** 네이버는 [버드 출시](https://navercorp.com/media/pressReleasesDetail?seq=10035002)를 12월 16일, [스마트플레이스 API 연동](https://navercorp.com/media/pressReleasesDetail?seq=10035038)을 12월 31일 발표했습니다. 제품 화면은 네이버가 공개한 공식 앱 등록·보도자료·고객센터 이미지의 예시이며 저자의 직접 실행 화면은 아닙니다. 본문 사례·입력문·예상 결과는 따라 해 보는 연습입니다. 각 기능의 실제 동작과 가입·연결 가능 여부는 독자 계정에서 확인해야 합니다.

**12월 31일 실습 개정** · [8장](pages/08.md) 가족 일정 준비와 [11장](pages/11.md) 블로그 기획·기록 관리 실습을 추가했습니다.

## 어떤 질문을 풀어 갈까

| 독자의 질문 | 읽을 곳 | 직접 확인할 것 |
| --- | --- | --- |
| 버드는 다른 검색이나 챗봇과 무엇이 다른가 | 01~04장 | 입장, 첫 질문, 피드·제안·목표 |
| 무엇을 연결하고 어떻게 행동을 맡길까 | 05~09장 | 연결 범위, 구매·예약·메일·친구의 확인 |
| 꾸준히 일을 맡기고 결과를 찾아보려면 | 10~12장 | 브리핑·알림, 보관함, 브라우저 직접 조작 |
| 기억과 보안, 에이전트 기술을 어떻게 볼까 | 13~16장 | 개인정보, 암호화 키, API, 승인·검증 |
| 멈춘 작업은 어떻게 복구하고 매장을 운영할까 | 17~19장 | 진행 상태, 스마트플레이스, 다른 에이전트 비교 |

**공식 설치:** [Google Play](https://play.google.com/store/apps/details?gl=KR&hl=ko&id=com.naver.nep) · [App Store](https://apps.apple.com/kr/app/id6838129845) · [버드 고객센터](https://help.naver.com/service/30057/category/bookmark?lang=ko)

- [들어가며](pages/00.md) · [목차](TOC.md) · [공식 출처 대장](docs/SOURCE_LEDGER.md) · [이미지 대장](docs/IMAGE_LEDGER.md)
- [시리즈 길잡이](SERIES.md) · [위키독스에서 이 책 읽기](https://wikidocs.net/book/22856)
- [처음 쓰는 피클 AI](https://wikidocs.net/book/21970) · [처음 쓰는 뮤즈 AI](https://wikidocs.net/book/22782) · [처음 쓰는 클로드듀엣 AI](https://wikidocs.net/book/22855)

## 독자 오픈채팅방

[카카오톡 오픈채팅방](https://open.kakao.com/o/glN01iXi)에서 각자 실습하고 배운 내용을 나눌 수 있습니다. 네이버 공식 고객센터와 별개인 독자 모임입니다. 인증번호·비밀번호·카드정보·타인의 개인정보를 올리지 마세요. 실제 앱 문제는 [버드 고객센터](https://help.naver.com/service/30057/category/bookmark?lang=ko)를 이용하세요.
