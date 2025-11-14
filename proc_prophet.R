
.libPaths("/data/kcm/POWER/INS_RPACK/test/RPACKAGES")

library(plyr)
library(dplyr)
library(data.table)
library(prophet)
library(purrr)
library(lubridate)
library(DBI)
library(RMariaDB)

## 데이터베이스 접속 정보
#con <- dbConnect(
#  drv = RMariaDB::MariaDB(),
#  user = "anthrop",       # 사용자 이름
#  password = "dpzh!0917",   # 비밀번호
#  host = "106.248.227.154",           # 예: "localhost" 또는 "127.0.0.1"
#  port = 23306,                  # 기본 포트는 3306
#  dbname = "anthropdb"      # 데이터베이스 이름
#)
#
#if (!dbExistsTable(con, "cedo_evch_data_fcst_sig_mm")) {
#dbExecute(con, "
#CREATE TABLE cedo_evch_data_fcst_sig_mm (
#  stn_id       VARCHAR(20) NOT NULL COMMENT '시군구코드',
#  fcst_tm      VARCHAR(12) NOT NULL COMMENT '예측시간(YYYYMMDD)',
#  yhat         DECIMAL(7,2) NULL COMMENT '전기차 충전량 예측값',
#  yhat_lower   DECIMAL(7,2) NULL COMMENT '예측값(yhat)의 하한값',
#  yhat_upper   DECIMAL(7,2) NULL COMMENT '예측값(yhat)의 상한값',
#  trend        DECIMAL(7,2) NULL COMMENT '추세 추정값',
#  trend_lower  DECIMAL(7,2) NULL COMMENT '추세 추정값의 하한값',
#  trend_upper  DECIMAL(7,2) NULL COMMENT '추세 추정값의 상한값',
#  PRIMARY KEY (stn_id, fcst_tm)
#);
#")
#} else {
# message("테이블 이미 존재합니다.")
#}
#
#if (!dbExistsTable(con, "cedo_evch_data_fcst_sig_yy_cum")) {
#dbExecute(con, "
#CREATE TABLE cedo_evch_data_fcst_sig_yy_cum (
#  stn_id    VARCHAR(20) NOT NULL COMMENT '시군구코드',
#  fcst_tm   VARCHAR(12) NOT NULL COMMENT '예측시간(YYYY)',
#  yhat_cum  DECIMAL(7,2) NULL COMMENT '전기차 충전량 연누적 예측값',
#  PRIMARY KEY (stn_id, fcst_tm)
#);
#")
#} else {
# message("테이블 이미 존재합니다.")
#}
#
#if (!dbExistsTable(con, "cedo_info_meta")) {
#dbExecute(con, "
#CREATE TABLE cedo_info_meta (
#  stn_id     VARCHAR(20) NOT NULL COMMENT '시군구코드',
#  sig_eng_nm VARCHAR(20) NOT NULL COMMENT '영문 법정동명',
#  sig_kor_nm VARCHAR(20) NOT NULL COMMENT '한글 법정동명',
#  PRIMARY KEY (stn_id)
#);
#")
#} else {
# message("테이블 이미 존재합니다.")
#}
#
## 연결 종료
##dbDisconnect(con)
#dbListTables(con)

obs<-list.files(path = "/data/kcm/S82_CE/demand_forecast/demand_forecast/data/row_data", pattern = glob2rx(paste0("*.csv")), full.names = T) %>% lapply(fread) %>% rbind.fill %>% 
     mutate(diff_time=difftime(end,start,units="mins"),date=floor_date(end,unit="month")) %>% filter(diff_time>=1) %>% as.data.table

#stn<-list.files(path = "/data/kcm/S82_CE/demand_forecast/demand_forecast/data", pattern = glob2rx(paste0("full_station*.csv")), full.names = T) %>% lapply(fread) %>% rbind.fill %>% select(-eng)

#obs<-left_join(obs,stn,by=c("b_id")) 

obs<-obs[, .(charge=sum(charge,na.rm=T)),by=.(no,eng,kor,date)]
setorder(obs, eng, date)

unique(obs$kor)

obs %>% filter(kor=="서울특별시_강남구") %>% as.data.frame

#obs1<-obs[, .(date = do.call(seq.POSIXt, c(as.list(sort(range(date))), by = 3600*24))), by = .(no,eng,kor)]
#
#obs<-left_join(obs1,obs,by=c("no","eng","kor","date")) %>% mutate(charge=ifelse(is.na(charge),0,charge)) %>% filter(no=="26320")
#obs<-obs %>% filter(kor=="서울특별시_강남구")
#obs<-obs %>% filter(kor=="부산광역시_북구")
#obs<-obs %>% filter(kor=="강원도_춘천시")

##obs %>% as.data.frame

df<-data.frame(ds=obs$date,y=obs$charge) %>% filter(ds<"2022-01-01")

#model <- prophet(yearly.seasonality=20,weekly.seasonality=TRUE, daily.seasonality=TRUE) 
model <- prophet(weekly.seasonality=TRUE, changepoint.prior.scale=0.1) %>%  #changepoint.prior.scale=0.5,
         #add_seasonality(name = "monthly", period = 30.5, fourier.order = 5) %>% 
         fit.prophet(df)

#changepoints=c("2019-12-01","2020-12-01","2021-12-01"))#yearly.seasonality=TRUE,weekly.seasonality=TRUE, daily.seasonality=TRUE, seasonality.mode="additive")

summary(model)

test<- make_future_dataframe(model, periods=12, freq='month')
#test<- make_future_dataframe(model, periods=365, freq='day')

fcst <- predict(model, test)

left_join(fcst %>% select(ds,yhat) %>% filter(ds>="2022-01-01"),data.frame(ds=obs$date,y=obs$charge) %>% filter(ds>="2022-01-01"),by=c("ds")) %>% as.data.frame

#plot(model, fcst) + add_changepoints_to_plot(model)
##prophet_plot_components(model, fcst)
#
#










#expanded_data <- obs[, {
#  days_seq <- seq.Date(as.Date(start), as.Date(end), by = "day")
#  .(date = days_seq,
#    start = ifelse(days_seq == as.Date(start), start, as.POSIXct(paste(days_seq, "00:00:00"))),
#    end = ifelse(days_seq == as.Date(end), end, as.POSIXct(paste(days_seq, "23:59:59"))),
#    b_id, s_id, charge, eng)
#}, by = 1:nrow(obs)]
#
## 결과 보기
#expanded_data %>% as.data.frame %>% head(n=30)

#obs1 %>% as.data.frame %>% head(n=30)

#obs %>% group_by(
#tmp %>% filter(big %in% c("부산광역시")) %>% as.data.frame %>% head(n=10)
