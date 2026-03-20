# O*NET -> ISCO-08 -> KSCO 8차 확장 방법

## 1. 목적

이 문서는 이미 생성한 `O*NET-SOC 2019 -> ISCO-08` long table을 한국 `KSCO 8차`까지 확장하는 방법을 정리한다.

핵심 원칙은 다음과 같다.

- `ISCO-08`를 국제 기준축으로 유지한다.
- `ISCO -> KSCO` 연계에서 복수 매핑을 모두 보존한다.
- 원본 코드와 정제 코드, 연계표의 표시 기호를 함께 저장한다.

## 2. 사용 자료

### 2.1 입력 long table

- `official_onet2019_to_isco08_long.csv`
- `ibs_onet2019_to_isco08_long.csv`

### 2.2 ISCO(08) -> KSCO(8차) 연계표

- 로컬 파일: `한국표준직업분류(KSCO 8차)-국제표준직업분류(ISCO-08) 연계표_20251103085955.xlsx`
- 사용 시트: `3-2. (연계표) ISCO(08)-KSCO(8차)`

## 3. 조인 로직

조인 키는 `isco08_code`다.

연계표 시트에는 다음 정보가 있다.

- `ISCO(08)` 세분류 코드
- `ISCO(08)` 영문명
- `KSCO 8차` 세분류 코드
- `KSCO 8차` 한글명

연계표의 `KSCO` 코드에는 `*`, `#` 같은 기호가 붙을 수 있다.

- `*`: 복수 연계
- `#`: 대분류를 달리해 연계된 경우

이번 산출물에서는 이를 다음처럼 처리했다.

- `ksco_code_raw`: 원본 코드 그대로 저장
- `ksco_code`: `*`, `#`를 제거한 정제 코드
- `ksco_link_markers`: 기호만 별도 추출
- `ksco_is_multi_link`: `*` 여부
- `ksco_is_cross_major`: `#` 여부

## 4. many-to-many 처리 원칙

`O*NET -> ISCO`가 이미 many-to-many일 수 있고, `ISCO -> KSCO`도 다시 복수 연계가 가능하다.

따라서 최종 구조는 다음처럼 이해해야 한다.

`O*NET-SOC 2019 -> ISCO-08 -> KSCO 8차`

이 전체 경로는 many-to-many다.

권장 원칙:

- 중간 단계에서 대표 KSCO 하나를 선택하지 않는다.
- long format을 기본 산출물로 둔다.
- summary 파일에서는 후보 수만 요약한다.

## 5. 생성 산출물

### 5.1 공식 경로 기반

- `official_onet2019_to_isco08_to_ksco8_long.csv`
- `official_onet2019_to_isco08_to_ksco8_summary.csv`

### 5.2 IBS 경로 기반

- `ibs_onet2019_to_isco08_to_ksco8_long.csv`
- `ibs_onet2019_to_isco08_to_ksco8_summary.csv`

## 6. long table 주요 컬럼

- `onet_soc_2019_code`
- `onet_soc_2019_title`
- `isco08_code`
- `isco08_title`
- `ksco_code_raw`
- `ksco_code`
- `ksco_title_ko`
- `ksco_link_markers`
- `ksco_is_multi_link`
- `ksco_is_cross_major`

## 7. summary 주요 컬럼

- `onet_soc_2019_code`
- `n_isco08_matches`
- `n_ksco_matches`
- `is_isco_ambiguous`
- `is_ksco_ambiguous`
- `has_unmatched_ksco`

## 8. 해석 시 주의점

- `KSCO`는 국내 분류 체계이므로, 국제 비교 기준은 여전히 `ISCO-08`이 더 적절하다.
- 분석 기준축을 `KSCO`로 옮길 수는 있지만, 원본 `ISCO`와 `O*NET` 코드는 같이 보존하는 것이 좋다.
- `*`, `#` 표시를 제거한 `ksco_code`만 쓰면 연계표의 구조 정보 일부를 놓칠 수 있으므로 `ksco_code_raw`와 표시 변수도 같이 써야 한다.

## 9. 권장 결론

최종 병합용 확장 테이블은 `O*NET -> ISCO -> KSCO` long format으로 유지하는 것이 적절하다.

실무적으로는:

- 국제 비교나 논문 본문 표준화에는 `ISCO-08`
- 한국 자료 병합에는 `KSCO 8차`
- 원본 특성 보존에는 `O*NET-SOC 2019`

이 세 축을 동시에 들고 가는 방식이 가장 안전하다.
