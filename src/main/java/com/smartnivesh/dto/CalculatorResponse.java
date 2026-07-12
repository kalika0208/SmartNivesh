package com.smartnivesh.dto;

import lombok.AllArgsConstructor;
import lombok.Data;

@Data
@AllArgsConstructor
public class CalculatorResponse {
    private Double futureValue;
    private Double totalInvested;
    private Double estimatedReturns;
    private Double inflationAdjustedValue; // futureValue adjusted for inflation, if provided
}
