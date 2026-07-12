package com.smartnivesh.service;

import com.smartnivesh.dto.CalculatorRequest;
import com.smartnivesh.dto.CalculatorResponse;
import org.springframework.stereotype.Service;

/**
 * All the math for the investment calculator, using standard finance formulas.
 * Nothing here is a "trick" - these are the same formulas used by every
 * mutual-fund SIP calculator website. Comments explain each formula in
 * plain English so you can defend it in an interview.
 */
@Service
public class CalculatorService {

    /**
     * LUMP SUM FUTURE VALUE
     * Formula: FV = P * (1 + r) ^ n
     *   P = amount invested today
     *   r = annual return rate as a decimal (12% -> 0.12)
     *   n = number of years
     * This is just compound interest - the same formula as a fixed deposit.
     */
    public CalculatorResponse calculateLumpSum(CalculatorRequest req) {
        double p = req.getInvestmentAmount();
        double r = req.getExpectedAnnualReturnPercent() / 100.0;
        int n = req.getDurationYears();

        double futureValue = p * Math.pow(1 + r, n);
        double invested = p;
        double returns = futureValue - invested;
        double inflationAdjusted = adjustForInflation(futureValue, req.getInflationRatePercent(), n);

        return new CalculatorResponse(round2(futureValue), round2(invested), round2(returns), inflationAdjusted);
    }

    /**
     * SIP (Systematic Investment Plan) FUTURE VALUE
     * Formula: FV = SIP * [ ((1 + i)^n - 1) / i ] * (1 + i)
     *   SIP = amount invested every month
     *   i   = MONTHLY return rate as a decimal (annual rate / 12)
     *   n   = number of months (years * 12)
     * This is the standard SIP maturity formula used by every SIP calculator.
     * We compound monthly because SIPs are monthly investments.
     */
    public CalculatorResponse calculateSip(CalculatorRequest req) {
        double sip = req.getSipMonthlyAmount();
        double annualRate = req.getExpectedAnnualReturnPercent() / 100.0;
        double i = annualRate / 12.0;                  // monthly rate
        int n = req.getDurationYears() * 12;            // number of months

        double futureValue = sip * ((Math.pow(1 + i, n) - 1) / i) * (1 + i);
        double invested = sip * n;
        double returns = futureValue - invested;
        double inflationAdjusted = adjustForInflation(futureValue, req.getInflationRatePercent(), req.getDurationYears());

        return new CalculatorResponse(round2(futureValue), round2(invested), round2(returns), inflationAdjusted);
    }

    /**
     * INFLATION ADJUSTMENT
     * Formula: RealValue = FutureValue / (1 + inflationRate) ^ years
     * This tells you what your future money will actually be "worth" in
     * today's terms - a classic personal-finance concept worth mentioning
     * to show you understand real vs nominal returns.
     */
    private Double adjustForInflation(double futureValue, Double inflationRatePercent, int years) {
        if (inflationRatePercent == null) return null;
        double inflation = inflationRatePercent / 100.0;
        double real = futureValue / Math.pow(1 + inflation, years);
        return round2(real);
    }

    /**
     * CAGR (Compound Annual Growth Rate)
     * Formula: CAGR = ( (EndValue / StartValue) ^ (1/years) - 1 ) * 100
     * This tells you the "smoothed out" yearly growth rate of an investment,
     * used everywhere in the Portfolio Dashboard.
     */
    public double calculateCagr(double startValue, double endValue, double years) {
        if (startValue <= 0 || years <= 0) return 0.0;
        double cagr = (Math.pow(endValue / startValue, 1.0 / years) - 1) * 100;
        return round2(cagr);
    }

    private double round2(double value) {
        return Math.round(value * 100.0) / 100.0;
    }
}
