package com.smartnivesh.service;

import com.smartnivesh.entity.Investment;
import com.smartnivesh.repository.InvestmentRepository;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

@Service
public class InvestmentService {

    private final InvestmentRepository investmentRepository;
    private final CalculatorService calculatorService;

    public InvestmentService(InvestmentRepository investmentRepository, CalculatorService calculatorService) {
        this.investmentRepository = investmentRepository;
        this.calculatorService = calculatorService;
    }

    public Investment addInvestment(Investment investment) {
        return investmentRepository.save(investment);
    }

    public List<Investment> getInvestmentsForUser(Long userId) {
        return investmentRepository.findByUserId(userId);
    }

    public double getTotalInvested(Long userId) {
        return investmentRepository.findByUserId(userId).stream()
                .mapToDouble(Investment::getInvestedAmount)
                .sum();
    }

    public double getTotalCurrentValue(Long userId) {
        return investmentRepository.findByUserId(userId).stream()
                .mapToDouble(Investment::getCurrentValue)
                .sum();
    }

    public double getTotalProfitOrLoss(Long userId) {
        return getTotalCurrentValue(userId) - getTotalInvested(userId);
    }

    /** Groups current value by investment type - e.g. {"STOCK": 50000, "GOLD": 20000} for the pie chart. */
    public Map<String, Double> getAssetAllocation(Long userId) {
        return investmentRepository.findByUserId(userId).stream()
                .collect(Collectors.groupingBy(Investment::getType, Collectors.summingDouble(Investment::getCurrentValue)));
    }

    /**
     * Portfolio CAGR: treats the whole portfolio as one investment.
     * years = how long since the earliest investment started (minimum 1 to avoid divide-by-zero).
     */
    public double getPortfolioCagr(Long userId) {
        List<Investment> investments = investmentRepository.findByUserId(userId);
        if (investments.isEmpty()) return 0.0;

        double invested = getTotalInvested(userId);
        double current = getTotalCurrentValue(userId);

        LocalDate earliestStart = investments.stream()
                .map(Investment::getStartDate)
                .min(LocalDate::compareTo)
                .orElse(LocalDate.now());

        long daysElapsed = ChronoUnit.DAYS.between(earliestStart, LocalDate.now());
        double years = Math.max(daysElapsed / 365.0, 1.0 / 365.0); // avoid divide by zero

        return calculatorService.calculateCagr(invested, current, years);
    }
}
