package com.smartnivesh.service;

import com.smartnivesh.dto.AdvisorResponse;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

class FinancialAdvisorServiceTest {

    private final FinancialAdvisorService advisorService = new FinancialAdvisorService();

    @Test
    void allocation_shouldAlwaysSumTo100Percent() {
        AdvisorResponse response = advisorService.generateAdvice(80000, 40000, 50000, 30, "MEDIUM");

        double total = response.getAssetAllocationPercent().values().stream()
                .mapToDouble(Double::doubleValue)
                .sum();

        assertEquals(100.0, total, 0.01);
    }

    @Test
    void youngerAge_shouldGetHigherEquityAllocation_thanOlderAge() {
        AdvisorResponse youngResponse = advisorService.generateAdvice(80000, 40000, 50000, 25, "MEDIUM");
        AdvisorResponse oldResponse = advisorService.generateAdvice(80000, 40000, 50000, 55, "MEDIUM");

        double youngEquity = youngResponse.getAssetAllocationPercent().get("Equity");
        double oldEquity = oldResponse.getAssetAllocationPercent().get("Equity");

        assertTrue(youngEquity > oldEquity, "A 25-year-old should be suggested more equity than a 55-year-old");
    }

    @Test
    void emergencyFund_shouldBeSixTimesMonthlyExpenses() {
        AdvisorResponse response = advisorService.generateAdvice(80000, 30000, 0, 30, "MEDIUM");
        assertEquals(180000.0, response.getRecommendedEmergencyFund(), 0.01);
    }
}
