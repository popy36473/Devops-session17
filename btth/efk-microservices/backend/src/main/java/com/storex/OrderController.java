package com.storex;

import java.util.Map;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class OrderController {
    private static final Logger log = LoggerFactory.getLogger(OrderController.class);

    @GetMapping("/api/orders")
    public Map<String, Object> orders() {
        log.info("Order list requested");
        return Map.of("orders", 3, "status", "ok");
    }

    @GetMapping("/api/fail")
    public Map<String, Object> fail() {
        log.error("Simulated order processing failure");
        throw new IllegalStateException("Simulated backend failure");
    }
}
