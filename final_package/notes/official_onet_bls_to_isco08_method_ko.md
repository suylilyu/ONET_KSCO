# O*NET-SOC 2019 -> ISCO-08 공식 경로 매핑 방법

## 1. 목적

이 문서는 `O*NET-SOC 2019` 직업코드를 `ISCO-08` 직업코드로 변환하는 공식 경로를 설명한다.

핵심 원칙은 다음과 같다.

- 공식 기관 자료만 사용한다.
- 중간 단계에서 후보 매핑을 임의로 버리지 않는다.
- 최종 결과는 `many-to-many`를 허용하는 long format으로 저장한다.
- 단일 대표 ISCO 코드가 필요하더라도 기본 산출물은 축약하지 않는다.

## 2. 사용 자료

### 2.1 입력 데이터

- 로컬 파일: `Detailed.xlsx`
- 핵심 컬럼:
  - `O*NET-SOC 2019 Code`
  - `O*NET-SOC 2019 Title`
  - `O*NET-SOC 2019 Description`

### 2.2 O*NET-SOC 2010 -> O*NET-SOC 2019 크로스워크

- 출처: O*NET Resource Center
- 페이지: https://www.onetcenter.org/taxonomy/2019/walk.html
- 실제 사용 파일: `2010_to_2019_Crosswalk.csv`
- 역할: `O*NET-SOC 2019`를 `O*NET-SOC 2010`으로 역방향 연결

### 2.3 O*NET-SOC 2019 -> 2018 SOC 크로스워크

- 출처: O*NET Resource Center
- 페이지: https://www.onetcenter.org/taxonomy/2019/soc.html
- 실제 사용 파일: `2019_to_SOC_Crosswalk.csv`
- 역할: `2018 SOC`를 참조 정보로 부착

### 2.4 2010 SOC -> ISCO-08 크로스워크

- 원출처: U.S. Bureau of Labor Statistics
- 안내 페이지: https://www.bls.gov/soc/soccrosswalks.htm
- 실제 사용 파일: `ISCO_SOC_Crosswalk_from_ilo.xls`
- 비고: BLS 직접 다운로드가 자동화 환경에서 차단되어 ILO 재배포 사본을 사용했으나, 파일 메타데이터상 원저작자는 BLS다.

## 3. 이번 구현에서 사용한 공식 경로

이번 구현의 공식 경로는 아래와 같다.

`O*NET-SOC 2019 -> O*NET-SOC 2010 -> 2010 SOC -> ISCO-08`

부가적으로 `2019 -> 2018 SOC`는 참조용 컬럼으로 함께 저장했다.

이 경로를 선택한 이유는 다음과 같다.

- 현재 입력 파일이 이미 `O*NET-SOC 2019 Code`를 포함한다.
- `2010 -> 2019` O*NET 크로스워크를 역으로 사용하면 `2010 SOC` 브리지로 자연스럽게 연결된다.
- `2010 SOC -> ISCO-08`는 공식 BLS 크로스워크로 설명 가능하다.
- 자동 다운로드 환경에서 `2018 SOC -> 2010 SOC` BLS 파일이 접근 제한을 보여, `2010 O*NET` 브리지 방식이 더 안정적으로 재현 가능했다.

## 4. 조인 로직

### 4.1 1단계: O*NET-SOC 2019 -> O*NET-SOC 2010

조인 키:

- `onet_soc_2019_code`

설명:

- O*NET 공식 크로스워크는 기본적으로 `2010 -> 2019` 방향이므로, 구현에서는 이를 역방향으로 사용한다.
- 일부 `2019` 코드가 여러 `2010` 코드 후보로 이어질 수 있으므로 후보를 모두 유지한다.

### 4.2 2단계: O*NET-SOC 2010 -> 2010 SOC

조인 키 생성 규칙:

- `11-1011.03` 같은 `O*NET-SOC 2010` 코드에서 소수점 이하 세부코드를 제거
- 결과 예: `11-1011.03 -> 11-1011`

설명:

- 이 단계는 별도 외부 테이블 조인이 아니라 코드 체계 규칙을 이용한 축약이다.
- 세부 O*NET 코드 여러 개가 동일한 `2010 SOC`로 연결될 수 있다.

### 4.3 3단계: 2010 SOC -> ISCO-08

조인 키:

- `soc_2010_code`

설명:

- BLS 크로스워크는 이 단계에서 `many-to-many` 가능성을 가진다.
- 예를 들어 하나의 `2010 SOC`가 여러 `ISCO-08` unit group과 연결될 수 있다.
- 따라서 long format 유지가 필수다.

## 5. many-to-many 처리 원칙

중요한 점은 “마지막 단계에서만 1:many를 허용”하는 것이 아니라, 전 단계에서 후보를 모두 보존하는 것이다.

원칙:

- 원본 `O*NET-SOC 2019` 행을 유지한다.
- 각 단계 조인에서 매칭되는 모든 후보를 펼친다.
- 중간 단계에서 대표 코드 하나를 임의로 선택하지 않는다.
- 최종 결과는 `O*NET-SOC 2019 -> ISCO-08` long table로 저장한다.

## 6. 생성 산출물

### 6.1 기본 long table

- `official_onet2019_to_isco08_long.csv`

주요 컬럼:

- `onet_soc_2019_code`
- `onet_soc_2019_title`
- `onet_soc_2019_description`
- `soc_2018_code`
- `soc_2018_title`
- `onet_soc_2010_code`
- `onet_soc_2010_title`
- `soc_2010_code`
- `soc_2010_numeric`
- `soc_2010_title`
- `isco08_code`
- `isco08_title`
- `n_isco08_matches`
- `is_ambiguous`
- `mapping_stage_path`

### 6.2 요약 table

- `official_onet2019_to_isco08_summary.csv`

주요 컬럼:

- `onet_soc_2019_code`
- `n_onet2010_matches`
- `n_soc2010_matches`
- `n_isco08_matches`
- `n_soc2018_matches`
- `is_ambiguous`
- `has_unmatched_bridge`
- `has_unmatched_isco`

## 7. 검증 절차

### 7.1 입력 검증

- `O*NET-SOC 2019 Code` 고유 개수 확인
- 중복 코드 여부 확인
- 설명 누락 여부 확인

### 7.2 단계별 매칭률 점검

- `2019 -> 2010` 브리지 매칭률
- `2010 SOC -> ISCO-08` 매칭률
- 조인 후 행 수 증가 비율

### 7.3 결과 검증

- `n_isco08_matches > 1` 비율 확인
- 직업명과 ISCO 직업군의 상식적 정합성 점검
- IBS 경로와 비교했을 때 코드 집합이 얼마나 같은지 확인

## 8. 한계

- `O*NET-SOC 2019`의 세부 분류는 `2010 SOC` 단계에서 상위 코드 수준으로 축약된다.
- `2010 SOC -> ISCO-08`는 본질적으로 many-to-many이므로 단일 대표 코드 자동 선택은 임의성이 크다.
- `2018 SOC -> 2010 SOC` 공식 파일은 자동화 환경에서 접근 제한이 있었고, 이번 구현은 `2010 O*NET` 브리지 방식으로 우회했다.

## 9. 단일 대표 ISCO가 꼭 필요할 때

기본 원칙은 후보를 모두 보존하는 것이다.

그래도 단일 코드가 꼭 필요하면 다음을 별도 규칙으로 문서화해야 한다.

- 4-digit ISCO를 유지한 뒤 수동 검토
- 외부 가중치가 있을 때만 대표 코드 선택
- 논문 본문과 부록에 선택 규칙 명시

가중치 없이 대표 코드 1개를 자동 선택하는 방식은 권장하지 않는다.

## 10. 권장 결론

현재 데이터에는 공식 경로를 주 매핑 경로로 쓰는 것이 적절하다.

권장 운영 방식:

- 메인 결과: 공식 경로 기반 long CSV
- 보조 결과: ambiguity와 unmatched를 정리한 summary CSV
- 추가 검증: IBS 경로와 결과 비교

## 11. 출처

- O*NET Resource Center, Crosswalk 2010 to 2019  
  https://www.onetcenter.org/taxonomy/2019/walk.html
- O*NET Resource Center, O*NET-SOC 2019 to 2018 SOC  
  https://www.onetcenter.org/taxonomy/2019/soc.html
- BLS, Crosswalks between the 2010 SOC and systems used by other Federal and international statistical agencies  
  https://www.bls.gov/soc/soccrosswalks.htm
