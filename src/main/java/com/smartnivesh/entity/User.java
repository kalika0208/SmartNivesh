package com.smartnivesh.entity;

import jakarta.persistence.*;
import lombok.Data;
import lombok.NoArgsConstructor;
import lombok.AllArgsConstructor;

import java.time.LocalDate;

/**
 * Represents one registered user.
 * age + riskProfile are used later by the FinancialAdvisorService to
 * generate investment suggestions.
 */
@Entity
@Table(name = "users")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class User {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(unique = true, nullable = false)
    private String email;

    @Column(nullable = false)
    private String password; // stored as a BCrypt hash, never plain text

    private String fullName;

    private Integer age;

    // Simple string for now: "LOW", "MEDIUM", "HIGH"
    private String riskProfile;

    private LocalDate createdAt = LocalDate.now();
}
