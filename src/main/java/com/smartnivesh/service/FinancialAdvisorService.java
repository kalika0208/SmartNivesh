package com.smartnivesh.service;

import com.smartnivesh.dto.AdvisorResponse;
import org.springframework.stereotype.Service;

import java.util.HashMap;
import java.util.Map;

/**
 * FINANCIAL ADVISOR - a RULE-BASED recommendation engine.
 *
 * This is intentionally NOT a machine-learning model. It's a set of
 * well-known personal-finance rules of thumb, written as simple if/else
 * logic so every recommendation is 100% explainable - which is exactly
 * what you want to be able to defend in an interview ("why did it suggest
 * this?" -> "because of this specific rule").
 *
 * RULES USED (all standard, widely taught personal-finance rules):
 * 1. Emergency Fund = 6 x monthly expenses (the standard advice is 3-6 months).
 * 2. "100 minus age" rule for equity allocation:
 *      Equity % = 100 - age  (younger people can take more market risk)
 *    Then the rest is split between Debt/Gold/Cash based on risk profile.
 * 3. Recommended SIP = a percentage of monthly surplus (income - expenses),
 *    scaled by risk profile (aggressive investors are nudged to save more).
 */
@Service
public class FinancialAdvisorService {

    public AdvisorResponse generateAdvice(double monthlyIncome, double monthlyExpenses,
                                           double currentSavings, int age, String riskProfile) {

        double monthlySurplus = Math.max(monthlyIncome - monthlyExpenses, 0);

        // RULE 1: Emergency fund = 6 months of expenses
        double recommendedEmergencyFund = monthlyExpenses * 6;

        // RULE 2: "100 minus age" for equity allocation, adjusted by risk profile
        int baseEquityPercent = Math.max(0, Math.min(100, 100 - age));
        Map<String, Double> allocation = buildAllocation(baseEquityPercent, riskProfile);

        // RULE 3: Recommended SIP as a percentage of surplus, based on risk appetite
        double sipPercentOfSurplus = switch (riskProfile.toUpperCase()) {
            case "HIGH" -> 0.70;
            case "LOW" -> 0.40;
            default -> 0.55; // MEDIUM
        };
        double recommendedMonthlySip = round2(monthlySurplus * sipPercentOfSurplus);

        String advice = buildAdviceText(currentSavings, recommendedEmergencyFund, recommendedMonthlySip, riskProfile);

        return new AdvisorResponse(round2(recommendedEmergencyFund), recommendedMonthlySip, allocation, advice);
    }

    private Map<String, Double> buildAllocation(int baseEquityPercent, String riskProfile) {
        Map<String, Double> allocation = new HashMap<>();
        int equity = baseEquityPercent;

        // Risk profile nudges the base allocation up or down
        switch (riskProfile.toUpperCase()) {
            case "HIGH" -> equity = Math.min(90, equity + 10);
            case "LOW" -> equity = Math.max(20, equity - 15);
            default -> { /* MEDIUM: keep base equity as-is */ }
        }

        int remaining = 100 - equity;
        int debt = (int) Math.round(remaining * 0.6);
        int gold = (int) Math.round(remaining * 0.25);
        int cash = remaining - debt - gold; // whatever is left, so percentages always add to 100

        allocation.put("Equity", (double) equity);
        allocation.put("Debt", (double) debt);
        allocation.put("Gold", (double) gold);
        allocation.put("Cash", (double) cash);
        return allocation;
    }

    private String buildAdviceText(double currentSavings, double recommendedEmergencyFund,
                                    double recommendedSip, String riskProfile) {
        StringBuilder sb = new StringBuilder();

        if (currentSavings < recommendedEmergencyFund) {
            double gap = recommendedEmergencyFund - currentSavings;
            sb.append(String.format(
                "Build your emergency fund first - you're about Rs.%.0f short of the recommended 6 months of expenses. ",
                gap
            ));
        } else {
            sb.append("Your emergency fund already covers 6 months of expenses - good position to invest more actively. ");
        }

        sb.append(String.format(
            "Based on your %s risk profile, consider investing around Rs.%.0f per month via SIP, ",
            riskProfile.toLowerCase(), recommendedSip
        ));
        sb.append("split across equity, debt, and gold as shown in the allocation chart.");

        return sb.toString();
    }

    private double round2(double value) {
        return Math.round(value * 100.0) / 100.0;
    }
}
