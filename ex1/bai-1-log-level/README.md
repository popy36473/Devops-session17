# Bài 1 – Cấu hình Log Level theo môi trường

Spring Boot dùng Logback qua spring-boot-starter. File application.yml chỉ đặt tên ứng dụng. Khi chọn profile, Spring Boot đọc thêm file cấu hình tương ứng trong src/main/resources.

| Profile | File | Logger gốc | com.example |
|---|---|---|---|
| dev | application-dev.yml | DEBUG | Kế thừa DEBUG |
| prod | application-prod.yml | INFO | INFO |

Việc bỏ mức TRACE của com.example khỏi cấu hình chung giúp tránh ghi log quá chi tiết trên môi trường prod.

## Chạy thử

Dùng JDK 17 hoặc 21 và Maven 3.9. Mở terminal tại thư mục chứa pom.xml và chạy lần lượt hai lệnh sau.

```sh
mvn spring-boot:run "-Dspring-boot.run.profiles=prod"
mvn spring-boot:run "-Dspring-boot.run.profiles=dev"
```

Ứng dụng ghi thử năm mức log rồi tự thoát. Dòng ERROR là thông báo giả lập để kiểm tra bộ lọc.

## Kết quả thực tế

Các dòng dưới đây được trích từ console khi chạy trực tiếp bằng Java 21 với Spring Boot 3.4.5. Profile prod không ghi DEBUG hay TRACE. Profile dev ghi thêm DEBUG.

```text
../prod.log:2026-12-19T17:02:35.029+07:00  INFO 33 --- [log-level] [           main] com.example.LogLevelApplication          : The following 1 profile is active: "prod"
../prod.log:2026-12-19T17:02:35.381+07:00  INFO 33 --- [log-level] [           main] com.example.LogLevelApplication          : Kiểm tra INFO
../prod.log:2026-12-19T17:02:35.382+07:00  WARN 33 --- [log-level] [           main] com.example.LogLevelApplication          : Kiểm tra WARN
../prod.log:2026-12-19T17:02:35.382+07:00 ERROR 33 --- [log-level] [           main] com.example.LogLevelApplication          : Kiểm tra ERROR (giả lập)
../dev.log:2026-12-19T17:02:36.074+07:00  INFO 64 --- [log-level] [           main] com.example.LogLevelApplication          : The following 1 profile is active: "dev"
../dev.log:2026-12-19T17:02:36.516+07:00 DEBUG 64 --- [log-level] [           main] com.example.LogLevelApplication          : Kiểm tra DEBUG
../dev.log:2026-12-19T17:02:36.516+07:00  INFO 64 --- [log-level] [           main] com.example.LogLevelApplication          : Kiểm tra INFO
../dev.log:2026-12-19T17:02:36.516+07:00  WARN 64 --- [log-level] [           main] com.example.LogLevelApplication          : Kiểm tra WARN
../dev.log:2026-12-19T17:02:36.516+07:00 ERROR 64 --- [log-level] [           main] com.example.LogLevelApplication          : Kiểm tra ERROR (giả lập)
 ```
