
.libPaths("/data/kcm/POWER/INS_RPACK/test/RPACKAGES")

suppressWarnings(suppressMessages(library(plyr)))
suppressWarnings(suppressMessages(library(sf)))
suppressWarnings(suppressMessages(library(ggplot2)))
suppressWarnings(suppressMessages(library(raster)))
suppressWarnings(suppressMessages(library(dplyr)))
suppressWarnings(suppressMessages(library(zoo)))
suppressWarnings(suppressMessages(library(data.table)))
suppressWarnings(suppressMessages(library(lubridate)))
suppressWarnings(suppressMessages(library(DBI)))
suppressWarnings(suppressMessages(library(RMariaDB)))

## 인코딩을 "CP949" 또는 "UTF-8"로 설정
#options("rgdal_show_exportToProj4_warnings"="none") # Proj4 경고 비활성화 (필요 시)
#Sys.setenv("GDAL_FILENAME_IS_UTF8"="YES")   # UTF-8 파일 이름 지원
#Sys.setenv("SHAPE_ENCODING"="CP949")        # SHP 파일 한글 인코딩 지정 (필요에 따라 "UTF-8"로 변경 가능)
#
#options(stringsAsFactors = FALSE)
#sig <- st_read("/data/kcm/FROST/DFS/0906/0906/frost/src/lib/SIG_202101/TL_SCCO_SIG.shp")
##sig %>% select(SIG_CD,SIG_KOR_NM) %>% as.data.frame %>% head(n=30)
#sig0<-sig %>% st_drop_geometry(.)
#
##############
##obs<-list.files(path = "/data/kcm/S82_CE/demand_forecast/demand_forecast/data/row_data", pattern = glob2rx(paste0("*.csv")), full.names = T) %>% lapply(fread) %>% rbind.fill %>%
##     mutate(diff_time=difftime(end,start,units="mins"),date=floor_date(end,unit="month")) %>% filter(diff_time>=1) %>% as.data.table
###obs %>% str
##
##obs<-obs[, .(charge=sum(charge,na.rm=T)),by=.(no,eng,kor,date)]
##setorder(obs, eng, date)
#
#df2<-list.files(path = "output_new1", pattern = glob2rx(paste0("*.csv")), full.names = T) %>% 
#lapply(function(file) { 
#data<-fread(file)
#data %>% mutate(fname=gsub("\\.csv$", "",basename(file)),ds=as.Date(ds))
#}) %>% rbind.fill 
#
#df21<-df2 %>% select(fname,ds,trend,trend_lower,trend_upper,yhat,yhat_lower,yhat_upper) %>% rename(ID=fname)
#write.csv(df21,"FCST_CEV_META.csv",quote=F,row.names=F)
#
#df22<-left_join(df2 %>% distinct(fname, .keep_all = FALSE),sig0,by=c("fname"="SIG_CD")) %>% rename(ID=fname)
#write.csv(df22,"FCST_CEV_DEMAND.csv",quote=F,row.names=F)
#
#df3<-df2 %>% mutate(yy=year(ds)) %>% group_by(fname,yy) %>% summarize(yhat=sum(yhat,na.rm=T)) %>% ungroup() %>% mutate(yhat=ifelse(yhat<0,0,yhat))
#
#df23<-left_join(sig0,df3,by=c("SIG_CD"="fname")) %>% select(-SIG_ENG_NM,-SIG_KOR_NM) %>% rename(ID=SIG_CD,cum_yhat=yhat) %>% filter(yy>=2023 & yy<=2042)
#write.csv(df23,"FCST_CEV_DEMAND_CUM.csv",quote=F,row.names=F)
#
##df %>% arrange(ID) %>% as.data.frame %>% head(n=30)
#
##for (yy1 in seq(2023,2040,by=1)) {
#for (yy1 in seq(2041,2042,by=1)) {
#print(yy1)
#
#df4<-df3 %>% filter(yy==yy1)
#
#df<-left_join(sig,df4,by=c("SIG_CD"="fname")) 
#
#df<-st_transform(df,crs=4326)
##st_crs(df)
#
##df %>% as.data.frame %>% head
#
#p<-ggplot(data = df) +
#   geom_sf(aes(fill = yhat)) +  # '변수'에 따라 색상 설정
#   scale_fill_viridis_c(option = "turbo", na.value = "black", limits = c(min(df3$yhat,na.rm=T),max(df3$yhat,na.rm=T))) +  # 범위 고정 +  # Viridis 색상 팔레트 사용
##   theme_minimal() + 
#   labs(
#    title = paste0(as.character(yy1),"년 전국 누적 전기차 충전량 예측 현황"),
#    fill = "충전량(kWh)"  # 범례 제목 설정
#   ) +
#   theme(
#    plot.title = element_text(hjust = 0.5, size = 12), # 제목 중앙 정렬
#    axis.text.x = element_text(size = 6),  # x축 tick 글자 크기와 기울기
#    axis.text.y = element_text(size = 6),                         # y축 tick 글자 크기
#    legend.position = "bottom",                         # 범례 위치
#    legend.key.size = unit(0.2, "cm"),                # 범례 키 크기 조정
#    legend.text = element_text(size = 4),             # 범례 텍스트 크기 조정
#    legend.title = element_text(size = 6),           # 범례 제목 크기 조정
#    legend.key.width = unit(1.3, "cm"),                  # 범례 키의 너비 조정
#    legend.box.spacing = unit(0.05, "cm")
#   ) +
#   coord_sf(
#    xlim = c(124, 132),  # 경도 범위
#    ylim = c(33, 39)     # 위도 범위
#  )
#
#ggsave(p, filename=paste0("figure_new1/fig_demand_sigungu_",as.character(yy1),".png"), width=10, height=10, unit="cm")
#
#}
#






#sido <- st_transform(sido, st_crs(grd1))
#
#joined_data <- st_join(sido, raster, left = TRUE) %>% select(CTPRVN_CD, CTP_ENG_NM, CTP_KOR_NM, id) %>% mutate(CTP_KOR_NM=as.character(CTP_KOR_NM),CTPRVN_CD=as.character(CTPRVN_CD)) %>%
#               mutate(CTP_KOR_NM=ifelse(CTP_KOR_NM=="강원도","강원특별자치도",ifelse(CTP_KOR_NM=="전라북도","전북특별자치도",CTP_KOR_NM))) %>% mutate(CTPRVN_CD=ifelse(CTP_KOR_NM=="강원특별자치도","51",CTPRVN_CD)) %>%
#               as.data.table %>% select(-geometry)
#joined_data %>% as.data.frame
#write.csv(joined_data,"lib/dfs_sido_join.csv",quote=F,row.names=F,fileEncoding="euc-kr")
