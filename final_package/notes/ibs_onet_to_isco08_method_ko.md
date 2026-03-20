# IBS 경로 기반 O*NET-SOC -> ISCO-08 매핑 방법

## 1. 문서 목적

이 문서는 IBS(Institute for Structural Research)에서 공개한 크로스워크 자료를 활용해 `O*NET-SOC` 직업 분류를 `ISCO-08`로 연결하는 방법을 정리한 것이다.

특히 현재 입력 데이터가 `O*NET-SOC 2019` 기준일 때 어떤 브리지가 필요한지, 공식 경로와 무엇이 다른지, 그리고 many-to-many 매핑을 어떻게 보존해야 하는지를 연구 공유용으로 설명한다.

## 2. 핵심 요약

IBS 경로는 단순한 “직업코드 변환표”라기보다, O*NET 기반 직무·과업(task)·기술(skill) 정보를 ISCO 체계로 옮기기 위한 연구용 파이프라인에 가깝다.

현재 입력 파일이 `O*NET-SOC 2019`이므로, IBS가 직접 지원하는 vintage와 다르다. 따라서 이번 구현에서는 `2019 -> 2010` 브리지를 O*NET 공식 크로스워크로 먼저 만든 뒤, IBS의 `soc10_isco08.dta`를 이용해 `ISCO-08`로 연결했다.

## 3. 주요 출처

- IBS 메인 페이지  
  https://ibs.org.pl/en/resources/occupation-classifications-crosswalks-from-onet-soc-to-isco/
- IBS 설명 PDF  
  https://ibs.org.pl/app/uploads/2016/04/onetsoc_to_isco_cws_ibs_en1.pdf
- IBS ZIP 패키지  
  https://ibs.org.pl/wp-content/uploads/2022/11/onetsoc_to_isco_cws_ibs-2.zip
- O*NET taxonomy crosswalks  
  https://www.onetcenter.org/taxonomy.html
- O*NET 2010/2019 crosswalk  
  https://www.onetcenter.org/taxonomy/2019/walk.html

## 4. IBS 자료의 성격

IBS 패키지에는 다음 파일들이 포함되어 있다.

- `onetsoc09_onetsoc10.dta`
- `onetsoc06_onetsoc09.dta`
- `onetsoc00_onetsoc06.dta`
- `soc00_soc10.dta`
- `soc10_isco08.dta`
- `isco88_soc00.dta`
- `onetsoc_to_isco_cws_ibs.do`

설명 PDF와 do-file 기준으로 IBS 로직은 다음과 같다.

1. O*NET 데이터 정리
2. `O*NET-SOC`를 상위 `SOC` 코드로 축약
3. 분류코드 기준 평균 또는 집계
4. 다음 분류 체계와 merge
5. 필요 시 다시 평균 또는 집계
6. 최종적으로 `ISCO-08` 4-digit 수준 결과 생성

즉 IBS 경로는 `many-to-many`를 전제로 하는 연구용 변환 절차다.

## 5. 공식 경로와의 차이

공식 경로는 이번 작업에서 다음 순서를 따른다.

`O*NET-SOC 2019 -> O*NET-SOC 2010 -> 2010 SOC -> ISCO-08`

IBS 경로는 이번 작업에서 다음 순서를 따른다.

`O*NET-SOC 2019 -> O*NET-SOC 2010 -> IBS soc10_isco08.dta -> ISCO-08`

차이는 다음과 같다.

- 공식 경로는 BLS의 `2010 SOC -> ISCO-08` 엑셀 크로스워크를 사용한다.
- IBS 경로는 IBS가 제공한 `soc10_isco08.dta`를 사용한다.
- IBS는 본래 task/skill 집계 목적의 파이프라인이며, 연구 재현성과 방법론적 연속성이 강점이다.

## 6. IBS 자료가 직접 지원하는 taxonomy vintage

IBS 설명 자료 기준 지원 범위는 다음과 같다.

- `ONET-SOC 00`
- `ONET-SOC 06`
- `ONET-SOC 09`
- `ONET-SOC 10`

중요한 점은 IBS 자료가 `O*NET-SOC 2019`를 직접 대상으로 제공되지 않는다는 것이다.

## 7. O*NET-SOC 2019에 필요한 브리지

현재 입력 데이터가 `O*NET-SOC 2019`이므로, IBS 경로를 적용하려면 중간 브리지가 필요하다.

이번 구현에서는 다음 방식을 사용했다.

1. O*NET 공식 `2010_to_2019_Crosswalk.csv`를 역방향으로 사용
2. `O*NET-SOC 2019 -> O*NET-SOC 2010` 연결 생성
3. `O*NET-SOC 2010`에서 세부코드를 제거해 `soc_2010_numeric` 생성
4. IBS `soc10_isco08.dta`와 조인

즉 이번 IBS 경로는 “IBS 직접 지원 vintage 이전에 O*NET 공식 브리지 추가” 방식이다.

## 8. many-to-many 처리 원칙

IBS 경로에서 가장 중요한 원칙은 중간 단계에서 후보를 버리지 않는 것이다.

### 왜 many-to-many를 유지해야 하는가

- 하나의 `O*NET-SOC`가 여러 `SOC` 또는 여러 `ISCO-08` 후보와 연결될 수 있다.
- 하나의 `ISCO-08` 코드에 여러 O*NET 코드가 대응될 수 있다.
- 연구용 집계에서는 이 다대다 관계 자체가 중요한 정보다.

### 권장 원칙

- 각 단계 조인에서 가능한 모든 매칭 후보를 유지한다.
- 대표 코드 1개를 임의로 선택하지 않는다.
- 기본 산출물은 반드시 long format으로 저장한다.
- 요약본(summary)에서만 후보 수나 ambiguity 여부를 계산한다.

## 9. 생성 산출물

### 9.1 기본 long table

- `ibs_onet2019_to_isco08_long.csv`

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
- `isco08_code`
- `isco08_title`
- `n_isco08_matches`
- `is_ambiguous`
- `mapping_stage_path`

### 9.2 요약 table

- `ibs_onet2019_to_isco08_summary.csv`

주요 컬럼:

- `onet_soc_2019_code`
- `n_onet2010_matches`
- `n_soc2010_matches`
- `n_isco08_matches`
- `n_soc2018_matches`
- `is_ambiguous`
- `has_unmatched_bridge`
- `has_unmatched_isco`

## 10. 권장 검증 항목

### 10.1 입력 측 검증

- 입력 `O*NET-SOC 2019` 고유 코드 수
- 코드 형식 일관성
- title/description 누락 여부

### 10.2 브리지 단계 검증

- `2019 -> 2010` 매칭률
- unmatched 코드 목록
- one-to-one / one-to-many / many-to-one 분포

### 10.3 IBS 매핑 단계 검증

- `soc10 -> isco08` 매칭률
- O*NET 코드별 `ISCO-08` 후보 수 분포
- 과도하게 많은 후보가 달린 코드 목록

### 10.4 의미론적 검증

- 공식 경로와 IBS 경로 결과의 일치율 비교
- 다대다 확장 이후 행 수 증가 비율 확인

## 11. 한계

- IBS 자료는 `O*NET-SOC 2019`를 직접 지원하지 않는다.
- 따라서 O*NET 공식 브리지를 추가해야 한다.
- many-to-many 관계가 본질적이므로 단일 대표코드 생성은 임의성이 생긴다.
- IBS 방법론의 원래 목적은 task/skill 집계이므로, 단순 코드 변환만 볼 때는 공식 경로와 매우 유사한 결과가 나올 수 있다.

## 12. 권장 사용 시나리오

IBS 경로는 다음 상황에서 특히 유용하다.

- O*NET의 task/skill 변수를 ISCO 체계로 변환하려는 경우
- Hardy, Keister, Lewandowski 계열 방법론과의 정합성을 유지하려는 경우
- 공식 경로 결과와 비교해 robustness check를 하려는 경우

## 13. 권장 결론

현재 입력이 `O*NET-SOC 2019`라면 IBS 경로는 직접 적용형이 아니라 브리지 필요형 경로다.

실무 권장안은 다음과 같다.

- 주 산출물은 long format 유지
- `O*NET-SOC 2019 -> O*NET-SOC 2010 -> IBS soc10_isco08.dta -> ISCO-08` 전체 경로 명시
- 공식 경로와 함께 병행 생성
- 두 결과를 비교해 품질검사 및 robustness check 수행
