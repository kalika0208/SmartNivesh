package com.smartnivesh.service;

import com.smartnivesh.entity.Expense;
import com.smartnivesh.repository.ExpenseRepository;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

@Service
public class ExpenseService {

    private final ExpenseRepository expenseRepository;

    public ExpenseService(ExpenseRepository expenseRepository) {
        this.expenseRepository = expenseRepository;
    }

    public Expense addExpense(Expense expense) {
        return expenseRepository.save(expense);
    }

    public List<Expense> getExpensesForUser(Long userId) {
        return expenseRepository.findByUserId(userId);
    }

    public double getTotalMonthlyExpense(Long userId) {
        return expenseRepository.findByUserId(userId).stream()
                .mapToDouble(Expense::getAmount)
                .sum();
    }

    /** Groups expenses by category and sums them - powers the monthly report / pie chart. */
    public Map<String, Double> getExpensesByCategory(Long userId) {
        return expenseRepository.findByUserId(userId).stream()
                .collect(Collectors.groupingBy(Expense::getCategory, Collectors.summingDouble(Expense::getAmount)));
    }

    public void deleteExpense(Long id) {
        expenseRepository.deleteById(id);
    }
}
