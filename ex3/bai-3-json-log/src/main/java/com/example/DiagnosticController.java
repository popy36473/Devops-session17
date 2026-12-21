package com.example;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class DiagnosticController {
    private static final Logger log = LoggerFactory.getLogger(DiagnosticController.class);

    @GetMapping("/api/diagnostic/exception")
    public String logException() {
        try {
            throw new IllegalStateException("Loi gia lap de kiem tra JSON logging");
        } catch (IllegalStateException exception) {
            log.error("Diagnostic request failed", exception);
            return "Da ghi exception ra log JSON. Kiem tra console.";
        }
    }
}
