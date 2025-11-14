# 충전량 예측 분석

설명 : 예측 분석을 위한 모듈

## 사용방법

실행파일 : forcast.py
실행어규먼트:
    필수 args:
        train_start: 학습 시작시간
        train_end: 학습 종료시간
        predict_start: 예측 시작시간
        predict_end: 예측 종료시간
    예시: main.py -train_start 2022-01-01 -train_end 2022-12-31 -predict_start 2023-01-01 -predict_end 2023-12-31 

## 실행 설정 가이드:
### module.ymal
ENVIRONMENT: logging의 권한과 관련된 값
    - develop, release

### mode/train.py
BaseData.base_data(): permeter
    - *path : 경로 (마지막 경로에 "/" 필수)
    - *file_name : 각종 파일 이름

### mode/predict.py
BaseData.base_data(): permeter
    - base_path : base_data에 담길 경로

### log/logging.conf
handler_developmentFileHandler or handler_releaseFileHandler
    - args : log파일 저장할 파일 경로

## 미완성부분:
-- TODO 참고
- dao/* : DB관련 모든 처리
- mode/* : base_data path 및 file 관리
- method/base.py : predict시 b_id(충전소 ID)없어도 실행 할 수 있게끔
- log.EXCEPTION, ERROR, CRITICAL : system shutdown process 필요
- 그외:
    - 상세로그