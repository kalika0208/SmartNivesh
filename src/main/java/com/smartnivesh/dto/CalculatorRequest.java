package com.smartnivesh.dto;

import lombok.Data;

/**
 * Input for the investment calculator.
 * Not every field is required for every calculation - see CalculatorService
 * for exactly which fields each formula uses.
 */
@Data
public class CalculatorRequest {
    private Double investmentAmount;   // lump sum amount, for lump-sum calculation
    private Double sipMonthlyAmount;   // monthly SIP amount, for SIP calculation
    private Double expectedAnnualReturnPercent; // e.g. 12 for 12%
    private Integer durationYears;
    private Double inflationRatePercent; // e.g. 6 for 6%
}
