package com.smartnivesh.controller;

import com.smartnivesh.entity.SavingsGoal;
import com.smartnivesh.service.CurrentUserService;
import com.smartnivesh.service.SavingsGoalService;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/goals")
@Tag(name = "Savings Goals", description = "Emergency fund tracker and goal-based investing")
public class SavingsGoalController {

    private final SavingsGoalService savingsGoalService;
    private final CurrentUserService currentUserService;

    public SavingsGoalController(SavingsGoalService savingsGoalService, CurrentUserService currentUserService) {
        this.savingsGoalService = savingsGoalService;
        this.currentUserService = currentUserService;
    }

    @PostMapping
    public SavingsGoal addGoal(@RequestBody SavingsGoal goal) {
        goal.setUser(currentUserService.getCurrentUser());
        return savingsGoalService.addGoal(goal);
    }

    @GetMapping
    public List<SavingsGoal> getMyGoals() {
        return savingsGoalService.getGoalsForUser(currentUserService.getCurrentUser().getId());
    }

    @DeleteMapping("/{id}")
    public void deleteGoal(@PathVariable Long id) {
        savingsGoalService.deleteGoal(id);
    }
}
