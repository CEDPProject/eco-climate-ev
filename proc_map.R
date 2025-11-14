
.libPaths("/data/kcm/POWER/INS_RPACK/test/RPACKAGES")

suppressWarnings(suppressMessages(library(plyr)))
suppressWarnings(suppressMessages(library(sf)))
suppressWarnings(suppressMessages(library(ggplot2)))
suppressWarnings(suppressMessages(library(raster)))
suppressWarnings(suppressMessages(library(dplyr)))
suppressWarnings(suppressMessages(library(zoo)))
suppressWarnings(suppressMessages(library(data.table)))
suppressWarnings(suppressMessages(library(lubridate)))

# 인코딩을 "CP949" 또는 "UTF-8"로 설정
options("rgdal_show_exportToProj4_warnings"="none") # Proj4 경고 비활성화 (필요 시)
Sys.setenv("GDAL_FILENAME_IS_UTF8"="YES")   # UTF-8 파일 이름 지원
Sys.setenv("SHAPE_ENCODING"="CP949")        # SHP 파일 한글 인코딩 지정 (필요에 따라 "UTF-8"로 변경 가능)

sig <- st_read("/data/kcm/FROST/DFS/0906/0906/frost/src/lib/SIG_202101/TL_SCCO_SIG.shp") %>% mutate(SIG_CD=as.character(SIG_CD))
#unique(sig$SIG_CD)

############
obs<-list.files(path = "/data/kcm/S82_CE/demand_forecast/demand_forecast/data/row_data", pattern = glob2rx(paste0("*.csv")), full.names = T) %>% lapply(fread) %>% rbind.fill %>%
     mutate(diff_time=difftime(end,start,units="mins"),date=floor_date(end,unit="month")) %>% filter(diff_time>=1) %>% as.data.table

obs<-obs[, .(charge=sum(charge,na.rm=T)),by=.(no,eng,kor,date)]
setorder(obs, eng, date)

df_new<-data.frame()
for (region in unique(obs$kor)) {

    region_data <- obs[kor == region]

    if (nrow(region_data)>30){
       
    tmp<-read.csv(paste0("output_new/", region, ".csv"), header=T) %>% mutate(id=as.character(unique(region_data$no)),kor=unique(region_data$kor),yy=substr(ds,1,4)) %>% 
    group_by(id,kor,yy) %>% summarize(yhat=sum(yhat,na.rm=T)) %>% ungroup()

    } else {

    tmp<-data.frame(id=as.character(unique(region_data$no)),kor=unique(region_data$kor),yy=as.character(c(2018:2030)),yhat=NA)
    tmp %>% as.data.frame %>% print

    }
    #tmp %>% as.data.frame %>% print
    
    df_new<-bind_rows(df_new,tmp)

}


#df1<-left_join(sig,df_new,by=c("SIG_CD"="id")) %>% filter(yy=="2030")
#
#ggplot(data = df1) +
#  geom_sf(aes(fill = yhat)) +  # '변수'에 따라 색상 설정
#  scale_fill_viridis_c(option = "C", na.value = "black") +  # Viridis 색상 팔레트 사용
#  theme_minimal() + 
#  labs(
#    title = "시군구별 데이터 시각화",
#    fill = "변수 이름"  # 범례 제목 설정
#  ) +
#  theme(
#    plot.title = element_text(hjust = 0.5, size = 16), # 제목 중앙 정렬
#    legend.position = "right"                         # 범례 위치
#  )









#sido <- st_transform(sido, st_crs(grd1))
#
#joined_data <- st_join(sido, raster, left = TRUE) %>% select(CTPRVN_CD, CTP_ENG_NM, CTP_KOR_NM, id) %>% mutate(CTP_KOR_NM=as.character(CTP_KOR_NM),CTPRVN_CD=as.character(CTPRVN_CD)) %>%
#               mutate(CTP_KOR_NM=ifelse(CTP_KOR_NM=="강원도","강원특별자치도",ifelse(CTP_KOR_NM=="전라북도","전북특별자치도",CTP_KOR_NM))) %>% mutate(CTPRVN_CD=ifelse(CTP_KOR_NM=="강원특별자치도","51",CTPRVN_CD)) %>%
#               as.data.table %>% select(-geometry)
#joined_data %>% as.data.frame
#write.csv(joined_data,"lib/dfs_sido_join.csv",quote=F,row.names=F,fileEncoding="euc-kr")
