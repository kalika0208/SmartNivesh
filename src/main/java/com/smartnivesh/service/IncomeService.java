package com.smartnivesh.service;

import com.smartnivesh.entity.Income;
import com.smartnivesh.repository.IncomeRepository;
import org.springframework.stereotype.Service;

import java.util.List;

@Service
public class IncomeService {

    private final IncomeRepository incomeRepository;

    public IncomeService(IncomeRepository incomeRepository) {
        this.incomeRepository = incomeRepository;
    }

    public Income addIncome(Income income) {
        return incomeRepository.save(income);
    }

    public List<Income> getIncomesForUser(Long userId) {
        return incomeRepository.findByUserId(userId);
    }

    public double getTotalMonthlyIncome(Long userId) {
        return incomeRepository.findByUserId(userId).stream()
                .filter(i -> Boolean.TRUE.equals(i.getRecurringMonthly()))
                .mapToDouble(Income::getAmount)
                .sum();
    }

    public void deleteIncome(Long id) {
        incomeRepository.deleteById(id);
    }
}
