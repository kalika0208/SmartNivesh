package com.smartnivesh.entity;

import jakarta.persistence.*;
import lombok.Data;
import lombok.NoArgsConstructor;
import lombok.AllArgsConstructor;

import java.time.LocalDate;

/** One expense entry, tagged with a category so we can build monthly reports. */
@Entity
@Table(name = "expenses")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class Expense {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne
    @JoinColumn(name = "user_id", nullable = false)
    private User user;

    // e.g. "Food", "Rent", "Travel", "Entertainment", "Utilities"
    private String category;
    private Double amount;
    private LocalDate spentDate;
    private String note;
}
