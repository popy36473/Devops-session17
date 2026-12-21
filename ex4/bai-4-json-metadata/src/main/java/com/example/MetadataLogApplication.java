package com.example;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.CommandLineRunner;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class MetadataLogApplication implements CommandLineRunner {
    private static final Logger log = LoggerFactory.getLogger(MetadataLogApplication.class);

    public static void main(String[] args) {
        SpringApplication.run(MetadataLogApplication.class, args);
    }

    @Override
    public void run(String... args) {
        log.info("Order service started");
        log.info("Metadata fields are included in this JSON log event");
    }
}
