package com.smartnivesh.dto;

import lombok.AllArgsConstructor;
import lombok.Data;

import java.util.Map;

/** The Financial Advisor's suggestion, based on salary/expenses/age/risk profile. */
@Data
@AllArgsConstructor
public class AdvisorResponse {
    private Double recommendedEmergencyFund;
    private Double recommendedMonthlySip;
    private Map<String, Double> assetAllocationPercent; // e.g. {"Equity": 60.0, "Debt": 25.0, "Gold": 10.0, "Cash": 5.0}
    private String advice; // short plain-English explanation
}
