package com.smartnivesh.service;

import org.springframework.stereotype.Service;

import java.util.HashMap;
import java.util.Map;

/**
 * Pulls numbers from the other services and packages them into one response
 * for the dashboard screen, so the frontend only needs ONE API call instead of five.
 */
@Service
public class DashboardService {

    private final IncomeService incomeService;
    private final ExpenseService expenseService;
    private final InvestmentService investmentService;

    public DashboardService(IncomeService incomeService, ExpenseService expenseService,
                             InvestmentService investmentService) {
        this.incomeService = incomeService;
        this.expenseService = expenseService;
        this.investmentService = investmentService;
    }

    public Map<String, Object> getDashboardSummary(Long userId) {
        Map<String, Object> summary = new HashMap<>();

        double monthlyIncome = incomeService.getTotalMonthlyIncome(userId);
        double monthlyExpense = expenseService.getTotalMonthlyExpense(userId);
        double totalInvested = investmentService.getTotalInvested(userId);
        double currentValue = investmentService.getTotalCurrentValue(userId);
        double profitOrLoss = investmentService.getTotalProfitOrLoss(userId);
        double cagr = investmentService.getPortfolioCagr(userId);

        summary.put("monthlyIncome", monthlyIncome);
        summary.put("monthlyExpense", monthlyExpense);
        summary.put("monthlySurplus", monthlyIncome - monthlyExpense);
        summary.put("totalInvested", totalInvested);
        summary.put("currentValue", currentValue);
        summary.put("profitOrLoss", profitOrLoss);
        summary.put("cagrPercent", cagr);
        summary.put("assetAllocation", investmentService.getAssetAllocation(userId));
        summary.put("expenseByCategory", expenseService.getExpensesByCategory(userId));

        return summary;
    }
}
