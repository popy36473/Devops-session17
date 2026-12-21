package com.example;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.CommandLineRunner;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class RollingFileApplication implements CommandLineRunner {
    private static final Logger log = LoggerFactory.getLogger(RollingFileApplication.class);

    public static void main(String[] args) {
        SpringApplication.run(RollingFileApplication.class, args);
    }

    @Override
    public void run(String... args) {
        log.info("RollingFileAppender da bat dau ghi app.log");
    }
}
