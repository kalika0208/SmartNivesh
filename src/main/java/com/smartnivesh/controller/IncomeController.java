package com.smartnivesh.controller;

import com.smartnivesh.entity.Income;
import com.smartnivesh.service.CurrentUserService;
import com.smartnivesh.service.IncomeService;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/income")
@Tag(name = "Income", description = "Manage salary and other income entries")
public class IncomeController {

    private final IncomeService incomeService;
    private final CurrentUserService currentUserService;

    public IncomeController(IncomeService incomeService, CurrentUserService currentUserService) {
        this.incomeService = incomeService;
        this.currentUserService = currentUserService;
    }

    @PostMapping
    public Income addIncome(@RequestBody Income income) {
        income.setUser(currentUserService.getCurrentUser());
        return incomeService.addIncome(income);
    }

    @GetMapping
    public List<Income> getMyIncomes() {
        return incomeService.getIncomesForUser(currentUserService.getCurrentUser().getId());
    }

    @DeleteMapping("/{id}")
    public void deleteIncome(@PathVariable Long id) {
        incomeService.deleteIncome(id);
    }
}
