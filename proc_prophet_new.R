
.libPaths("/data/kcm/POWER/INS_RPACK/test/RPACKAGES")

library(plyr)
library(dplyr)
library(data.table)
library(prophet)
library(purrr)
library(lubridate)
library(ggplot2)
library(gridExtra)
library(DBI)
library(RMariaDB)

stn1<-readxl::read_excel("행정동_20250101.xlsx",col_names=c("stn_id","sido","sigungu")) %>% filter(!is.na(sigungu) | stn_id=="36110") %>% mutate(sigungu=ifelse(stn_id=="36110","세종특별자치시",sigungu))

stn2<-read.csv("cedo_info_meta_202507170928.csv",header=T,stringsAsFactors=F,fileEncoding="euc-kr") %>% mutate(stn_id=as.character(stn_id)) %>% select(-sig_eng_nm) %>%
      tidyr::separate(sig_kor_nm, into = c("sido", "sigungu"), sep = "_") %>% mutate(sido=ifelse(sido=="강원도","강원특별자치도",ifelse(sido=="전라북도","전북특별자치도",sido))) %>% 
      mutate(sido=ifelse(sigungu=="군위군","대구광역시",sido))

stn<-full_join(stn1,stn2,by=c("sido","sigungu"),suffix=c("_new","_old"))
stn %>% as.data.frame 
stn %>% filter(stn_id_new != stn_id_old) %>% as.data.frame

# 데이터베이스 접속 정보
con <- dbConnect(
  drv = RMariaDB::MariaDB(),
  user = "anthrop",       # 사용자 이름
  password = "dpzh!0917",   # 비밀번호
  host = "106.248.227.154",           # 예: "localhost" 또는 "127.0.0.1"
  port = 23306,                  # 기본 포트는 3306
  dbname = "anthropdb"      # 데이터베이스 이름
)

if (!dbExistsTable(con, "cedo_evch_data_fcst_sig_mm")) {
dbExecute(con, "
CREATE TABLE cedo_evch_data_fcst_sig_mm (
  stn_id       VARCHAR(20) NOT NULL COMMENT '시군구코드',
  fcst_tm      VARCHAR(10) NOT NULL COMMENT '예측시간(YYYYMMDD)',
  yhat         DECIMAL(15,3) NULL COMMENT '전기차 충전량 예측값',
  yhat_lower   DECIMAL(15,3) NULL COMMENT '예측값(yhat)의 하한값',
  yhat_upper   DECIMAL(15,3) NULL COMMENT '예측값(yhat)의 상한값',
  trend        DECIMAL(15,3) NULL COMMENT '추세 추정값',
  trend_lower  DECIMAL(15,3) NULL COMMENT '추세 추정값의 하한값',
  trend_upper  DECIMAL(15,3) NULL COMMENT '추세 추정값의 상한값',
  PRIMARY KEY (stn_id, fcst_tm)
);
")
} else {
 message("테이블 이미 존재합니다.")
}

if (!dbExistsTable(con, "cedo_evch_data_fcst_sig_yy_cum")) {
dbExecute(con, "
CREATE TABLE cedo_evch_data_fcst_sig_yy_cum (
  stn_id    VARCHAR(20) NOT NULL COMMENT '시군구코드',
  fcst_tm   VARCHAR(10) NOT NULL COMMENT '예측시간(YYYY)',
  yhat_cum  DECIMAL(15,3) NULL COMMENT '전기차 충전량 연누적 예측값',
  PRIMARY KEY (stn_id, fcst_tm)
);
")
} else {
 message("테이블 이미 존재합니다.")
}


if (!dbExistsTable(con, "cedo_info_meta")) {
dbExecute(con, "
CREATE TABLE cedo_info_meta (
  stn_id     VARCHAR(20) NOT NULL COMMENT '시군구코드',
  sido       VARCHAR(20) NOT NULL COMMENT '시도명',
  sigungu    VARCHAR(20) NOT NULL COMMENT '시군구명',
  PRIMARY KEY (stn_id)
);
")
} else {
 message("테이블 이미 존재합니다.")
}

# 연결 종료
#dbDisconnect(con)
dbListTables(con)

obs<-list.files(path = "/data/kcm/S82_CE/demand_forecast/demand_forecast/data/row_data", pattern = glob2rx(paste0("*.csv")), full.names = T) %>% lapply(fread) %>% rbind.fill %>% 
     mutate(diff_time=difftime(end,start,units="mins"),date=floor_date(end,unit="month"),"%Y-%m-%d") %>% filter(diff_time>=1 & date<"2023-01-01") %>% as.data.table

#Classes ‘data.table’ and 'data.frame':  11703236 obs. of  10 variables:
# $ b_id     : chr  "ME18C180" "ME18C179" "ME18C179" "ME18C179" ...
# $ s_id     : int  1 1 1 1 1 1 1 1 1 1 ...
# $ charge   : num  5.79 0.96 2.35 0.27 12.08 ...
# $ start    : POSIXct, format: "2019-01-25 21:41:50" "2019-01-24 09:07:54" ...
# $ end      : POSIXct, format: "2019-01-25 21:56:41" "2019-01-24 09:10:34" ...
# $ eng      : chr  "Busan-Buk-gu" "Busan-Buk-gu" "Busan-Buk-gu" "Busan-Buk-gu" ...
# $ kor      : chr  "부산광역시_북구" "부산광역시_북구" "부산광역시_북구" "부산광역시_북구" ...
# $ no       : int  26320 26320 26320 26320 26320 26320 26320 26320 26320 26320 ...
# $ diff_time: 'difftime' num  14.85 2.66666666666667 7.25 1 ...
#  ..- attr(*, "units")= chr "mins"
# $ date     : POSIXct, format: "2019-01-01" "2019-01-01" ...

obs<-obs[, .(charge=sum(charge,na.rm=T)),by=.(no,eng,kor,date)]

#plot_list <- list()
for (region in unique(obs$no)) {
#region<-45113
    print(region)
    region_data <- obs[no == region] %>% mutate(no=as.character(no))

    #region_data %>% str %>% print

    df0<-region_data %>% select(no,eng,kor) %>% rename(stn_id=no,sig_eng_nm=eng,sig_kor_nm=kor) %>% distinct(.keep_all=T) %>% select(-sig_eng_nm) %>%
         tidyr::separate(sig_kor_nm, into = c("sido", "sigungu"), sep = "_") %>% mutate(sido=ifelse(sido=="강원도","강원특별자치도",ifelse(sido=="전라북도","전북특별자치도",sido))) %>%
         mutate(sido=ifelse(sigungu=="군위군","대구광역시",sido))

    df0<-left_join(df0,stn1,by=c("sido","sigungu"),suffix=c("_old","")) %>% select(-stn_id_old)

         #mutate(stn_id = ifelse(substr(stn_id, 1, 2) == "42", paste0("51", substr(stn_id, 3, nchar(stn_id))), stn_id))
    df0 %>% as.data.frame %>% head(n=10) %>% print
    dbWriteTable(con, "cedo_info_meta", df0, append = TRUE, row.names = FALSE)

    #if (nrow(region_data)>30){

    df <- data.frame(ds = region_data$date, y = region_data$charge)
    #df %>% as.data.frame %>% head(n=10) %>% print
    #df %>% as.data.frame %>% tail(n=10) %>% print    
 
    #model <- prophet(df %>% filter(ds < "2022-01-01"), weekly.seasonality = TRUE, changepoint.prior.scale = 0.3)
    model <- prophet(df, weekly.seasonality = TRUE)
    
    test <- make_future_dataframe(model, periods = 240, freq = 'month')
    fcst <- predict(model, test)

    # Combine predictions with actual values (post-2022-01-01)
    forecast <-left_join(fcst,df,by=c("ds"))
    #forecast %>% as.data.frame %>% head(n=10) %>% print
    #forecast %>% as.data.frame %>% tail(n=10) %>% print

    #forecast <- left_join(fcst %>% select(ds, yhat_lower,yhat_upper,yhat) %>% filter(ds >= "2022-01-01"),
    #                      data.frame(ds = region_data$date, y = region_data$charge) %>% 
    #                      filter(ds >= "2022-01-01"), 
    #                      by = "ds")

#    df1<-data.frame(region,forecast %>% select(

#    write.csv(forecast, paste0("output_new1/", region, ".csv"), row.names = FALSE)
    df1<-data.frame(stn_id=df0$stn_id,forecast %>% select(ds,yhat,yhat_lower,yhat_upper,trend,trend_lower,trend_upper)) %>% rename(fcst_tm=ds) %>% filter(fcst_tm>="2020-01-01") %>% mutate(fcst_tm=format(fcst_tm,"%Y%m%d")) #%>% 
         #mutate(stn_id = ifelse(substr(stn_id, 1, 2) == "42", paste0("51", substr(stn_id, 3, nchar(stn_id))), stn_id))
    df1 %>% as.data.frame %>% head(n=10) %>% print
    dbWriteTable(con, "cedo_evch_data_fcst_sig_mm", df1, append = TRUE, row.names = FALSE)

    df2<-df1 %>% mutate(year = substr(fcst_tm, 1, 4)) %>% group_by(stn_id, year) %>% summarise(yhat_cum = sum(yhat, na.rm = TRUE), .groups = "drop") %>% rename(fcst_tm=year)
    df2 %>% as.data.frame %>% head(n=10) %>% print
    dbWriteTable(con, "cedo_evch_data_fcst_sig_yy_cum", df2, append = TRUE, row.names = FALSE)

##    # Plot forecast for the current region
#    plot_forecast <- ggplot() +
#        #geom_line(data = df, aes(x = ds, y = y), color = "blue", lwd = 1, linetype = "solid") +  # Actual values
#        geom_line(data = forecast, aes(x = ds, y = y), color = "black", lwd = 1, linetype = "solid") +  # Actual values
#        geom_line(data = forecast, aes(x = ds, y = yhat), color = "red", lwd = 1, linetype = "solid") +  # Forecasted values
#        geom_ribbon(data = forecast, aes(x = ds, ymin = yhat_lower, ymax = yhat_upper), alpha = 0.2) +  # Confidence interval
#        labs(title = paste("Forecast for", region), x = "Date", y = "Charge") #+ theme_minimal()    
#
##    plot_list[[region]] <- plot_forecast
#
#    ggsave(filename = paste0("figure_new/", region, ".png"), 
#           plot = plot_forecast, width = 10, height = 6)

    #}

}




###do.call(grid.arrange, c(plot_list, ncol = 4))  # Adjust ncol for layout




#plot(model, fcst) + add_changepoints_to_plot(model)
#prophet_plot_components(model, fcst)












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
