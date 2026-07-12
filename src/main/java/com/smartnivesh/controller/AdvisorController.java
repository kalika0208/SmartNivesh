package com.smartnivesh.controller;

import com.smartnivesh.dto.AdvisorResponse;
import com.smartnivesh.entity.User;
import com.smartnivesh.service.CurrentUserService;
import com.smartnivesh.service.ExpenseService;
import com.smartnivesh.service.FinancialAdvisorService;
import com.smartnivesh.service.IncomeService;
import com.smartnivesh.service.SavingsGoalService;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/advisor")
@Tag(name = "Financial Advisor", description = "Rule-based investment allocation and SIP suggestions")
public class AdvisorController {

    private final FinancialAdvisorService advisorService;
    private final IncomeService incomeService;
    private final ExpenseService expenseService;
    private final SavingsGoalService savingsGoalService;
    private final CurrentUserService currentUserService;

    public AdvisorController(FinancialAdvisorService advisorService, IncomeService incomeService,
                              ExpenseService expenseService, SavingsGoalService savingsGoalService,
                              CurrentUserService currentUserService) {
        this.advisorService = advisorService;
        this.incomeService = incomeService;
        this.expenseService = expenseService;
        this.savingsGoalService = savingsGoalService;
        this.currentUserService = currentUserService;
    }

    @GetMapping("/suggestion")
    public AdvisorResponse getSuggestion() {
        User user = currentUserService.getCurrentUser();

        double monthlyIncome = incomeService.getTotalMonthlyIncome(user.getId());
        double monthlyExpenses = expenseService.getTotalMonthlyExpense(user.getId());

        // Sum whatever the user has already saved across their goals, as a proxy for "current savings"
        double currentSavings = savingsGoalService.getGoalsForUser(user.getId()).stream()
                .mapToDouble(g -> g.getCurrentAmount())
                .sum();

        int age = user.getAge() != null ? user.getAge() : 25;
        String riskProfile = user.getRiskProfile() != null ? user.getRiskProfile() : "MEDIUM";

        return advisorService.generateAdvice(monthlyIncome, monthlyExpenses, currentSavings, age, riskProfile);
    }
}
