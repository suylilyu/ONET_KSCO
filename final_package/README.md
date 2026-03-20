# O*NET-SOC 2019 -> ISCO-08 -> KSCO 8차 패키지

이 폴더는 `O*NET-SOC 2019` 직업코드를 `ISCO-08`과 `KSCO 8차`로 연결한 최종 전달용 패키지다.

## 구조

- `results/`
  최종 CSV 결과물
- `scripts/`
  결과 재생성 스크립트
- `notes/`
  매핑 로직과 세부사항 설명 문서
- `raw_data/`
  실제로 사용한 원자료
- `requirements.txt`
  Python 의존성 목록

## 포함된 결과

`results/`에는 다음이 들어 있다.

- 공식 경로 `O*NET -> ISCO`
- IBS 경로 `O*NET -> ISCO`
- 공식 vs IBS 비교
- 공식 경로 `O*NET -> ISCO -> KSCO`
- IBS 경로 `O*NET -> ISCO -> KSCO`

모든 결과는 기본적으로 `many-to-many long format`을 유지한다.

## 의존성 설치

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 재현 방법

`final_package` 루트에서 아래처럼 실행하면 된다.

```bash
python scripts/build_onet_isco_crosswalks.py
```

스크립트는 `raw_data/`를 읽어서 `results/` 안의 CSV를 다시 생성한다.

## 원자료 구성

- `raw_data/local_input/`
  - `Detailed.xlsx`
  - `한국표준직업분류(KSCO 8차)-국제표준직업분류(ISCO-08) 연계표_20251103085955.xlsx`
- `raw_data/onet/`
  - `2010_to_2019_Crosswalk.csv`
  - `2019_to_SOC_Crosswalk.csv`
- `raw_data/bls_ilo/`
  - `ISCO_SOC_Crosswalk_from_ilo.xls`
- `raw_data/ibs/`
  - `onetsoc_to_isco_cws_ibs/`
  - `onetsoc_to_isco_cws_ibs-2.zip`

## 문서

- `notes/official_onet_bls_to_isco08_method_ko.md`
- `notes/ibs_onet_to_isco08_method_ko.md`
- `notes/onet_isco_ksco8_extension_method_ko.md`

## 해석 시 주의

- `ISCO`와 `KSCO` 모두 복수 후보가 가능하므로, 기본 결과에서 단일 대표 코드를 자동 선택하지 않았다.
- `ksco_code_raw`는 연계표 원문 코드이며 `*`, `#` 표시를 포함할 수 있다.
- `ksco_code`는 기호를 제거한 정제 코드다.
- `ksco_is_multi_link`는 `*` 여부, `ksco_is_cross_major`는 `#` 여부를 나타낸다.

## 재현 기준

이 패키지는 `scripts/build_onet_isco_crosswalks.py` 1개와 `raw_data/`만 있으면 결과 CSV를 다시 만들 수 있게 정리되어 있다.
