# ONET_KSCO

`O*NET-SOC 2019 -> ISCO-08 -> KSCO 8차` 매핑 결과와 재현용 스크립트를 담은 저장소입니다.

## 구조

- `final_package/results/`
  최종 CSV 결과물
- `final_package/scripts/`
  재현 스크립트
- `final_package/notes/`
  한국어 설명 문서
- `final_package/raw_data/`
  실제 사용한 원자료
- `final_package/requirements.txt`
  Python 의존성

## 재현

```bash
cd final_package
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/build_onet_isco_crosswalks.py
```

결과 CSV는 `final_package/results/`에 생성됩니다.
