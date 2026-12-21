package com.example;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.CommandLineRunner;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class LogLevelApplication implements CommandLineRunner {
    private static final Logger log = LoggerFactory.getLogger(LogLevelApplication.class);

    public static void main(String[] args) {
        SpringApplication.run(LogLevelApplication.class, args);
    }

    @Override
    public void run(String... args) {
        log.trace("Kiểm tra TRACE");
        log.debug("Kiểm tra DEBUG");
        log.info("Kiểm tra INFO");
        log.warn("Kiểm tra WARN");
        log.error("Kiểm tra ERROR (giả lập)");
    }
}
