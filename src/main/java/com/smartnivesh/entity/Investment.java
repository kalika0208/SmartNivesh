package com.smartnivesh.entity;

import jakarta.persistence.*;
import lombok.Data;
import lombok.NoArgsConstructor;
import lombok.AllArgsConstructor;

import java.time.LocalDate;

/**
 * One investment holding, e.g. "SIP in an equity mutual fund" or "10 shares of TCS".
 * currentValue is updated manually by the user for now (a real product would
 * pull live prices from a market data API).
 */
@Entity
@Table(name = "investments")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class Investment {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne
    @JoinColumn(name = "user_id", nullable = false)
    private User user;

    // "MUTUAL_FUND", "STOCK", "ETF", "SIP", "FNO", "GOLD", "FIXED_DEPOSIT"
    private String type;

    private String name;             // e.g. "Nifty 50 Index Fund"
    private Double investedAmount;   // total money put in so far
    private Double currentValue;     // current market value
    private LocalDate startDate;
    private Boolean isSip = false;
    private Double sipMonthlyAmount; // only used if isSip = true
}
