package com.smartnivesh.controller;

import com.smartnivesh.entity.Expense;
import com.smartnivesh.service.CurrentUserService;
import com.smartnivesh.service.ExpenseService;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/expense")
@Tag(name = "Expense", description = "Manage categorized expenses and view monthly reports")
public class ExpenseController {

    private final ExpenseService expenseService;
    private final CurrentUserService currentUserService;

    public ExpenseController(ExpenseService expenseService, CurrentUserService currentUserService) {
        this.expenseService = expenseService;
        this.currentUserService = currentUserService;
    }

    @PostMapping
    public Expense addExpense(@RequestBody Expense expense) {
        expense.setUser(currentUserService.getCurrentUser());
        return expenseService.addExpense(expense);
    }

    @GetMapping
    public List<Expense> getMyExpenses() {
        return expenseService.getExpensesForUser(currentUserService.getCurrentUser().getId());
    }

    @GetMapping("/by-category")
    public Map<String, Double> getByCategory() {
        return expenseService.getExpensesByCategory(currentUserService.getCurrentUser().getId());
    }

    @DeleteMapping("/{id}")
    public void deleteExpense(@PathVariable Long id) {
        expenseService.deleteExpense(id);
    }
}
