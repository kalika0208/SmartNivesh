package com.smartnivesh.service;

import com.smartnivesh.dto.CalculatorRequest;
import com.smartnivesh.dto.CalculatorResponse;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;

/**
 * Plain JUnit tests - no Spring context needed since CalculatorService has
 * no dependencies, just pure math. Fast to run, easy to explain: "given
 * this input, I expect this output" for each formula.
 */
class CalculatorServiceTest {

    private final CalculatorService calculatorService = new CalculatorService();

    @Test
    void lumpSum_shouldCompoundCorrectly() {
        // Rs. 100,000 at 10% annual return for 2 years -> 100000 * 1.1^2 = 121000
        CalculatorRequest request = new CalculatorRequest();
        request.setInvestmentAmount(100000.0);
        request.setExpectedAnnualReturnPercent(10.0);
        request.setDurationYears(2);

        CalculatorResponse response = calculatorService.calculateLumpSum(request);

        assertEquals(121000.0, response.getFutureValue(), 0.01);
        assertEquals(100000.0, response.getTotalInvested(), 0.01);
        assertEquals(21000.0, response.getEstimatedReturns(), 0.01);
    }

    @Test
    void sip_totalInvested_shouldEqualMonthlyAmountTimesMonths() {
        // Rs. 5000/month for 1 year -> 12 payments -> total invested = 60000
        CalculatorRequest request = new CalculatorRequest();
        request.setSipMonthlyAmount(5000.0);
        request.setExpectedAnnualReturnPercent(12.0);
        request.setDurationYears(1);

        CalculatorResponse response = calculatorService.calculateSip(request);

        assertEquals(60000.0, response.getTotalInvested(), 0.01);
        // With positive returns, future value must be greater than the amount invested
        assertEquals(true, response.getFutureValue() > response.getTotalInvested());
    }

    @Test
    void cagr_shouldReturnZero_whenStartValueIsZero() {
        double cagr = calculatorService.calculateCagr(0, 50000, 3);
        assertEquals(0.0, cagr, 0.01);
    }

    @Test
    void cagr_shouldMatchKnownFormula() {
        // Investment doubled in exactly 3 years -> CAGR = (2^(1/3) - 1) * 100 ~= 25.99%
        double cagr = calculatorService.calculateCagr(100000, 200000, 3);
        assertEquals(25.99, cagr, 0.05);
    }
}
