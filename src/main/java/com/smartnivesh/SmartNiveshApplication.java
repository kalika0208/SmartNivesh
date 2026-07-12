package com.smartnivesh;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * Entry point of the whole backend.
 * Run this class (or `mvn spring-boot:run`) to start the server on port 8080.
 */
@SpringBootApplication
public class SmartNiveshApplication {
    public static void main(String[] args) {
        SpringApplication.run(SmartNiveshApplication.class, args);
    }
}
