package com.smartnivesh.entity;

import jakarta.persistence.*;
import lombok.Data;
import lombok.NoArgsConstructor;
import lombok.AllArgsConstructor;

import java.time.LocalDate;

/** One income entry - e.g. "Monthly Salary" or "Freelance Project". */
@Entity
@Table(name = "incomes")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class Income {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne
    @JoinColumn(name = "user_id", nullable = false)
    private User user;

    private String source;      // "Salary", "Freelance", "Rental", etc.
    private Double amount;
    private LocalDate receivedDate;
    private Boolean recurringMonthly = true;
}
