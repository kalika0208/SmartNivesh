package com.smartnivesh.service;

import com.smartnivesh.entity.SavingsGoal;
import com.smartnivesh.repository.SavingsGoalRepository;
import org.springframework.stereotype.Service;

import java.util.List;

@Service
public class SavingsGoalService {

    private final SavingsGoalRepository savingsGoalRepository;

    public SavingsGoalService(SavingsGoalRepository savingsGoalRepository) {
        this.savingsGoalRepository = savingsGoalRepository;
    }

    public SavingsGoal addGoal(SavingsGoal goal) {
        return savingsGoalRepository.save(goal);
    }

    public List<SavingsGoal> getGoalsForUser(Long userId) {
        return savingsGoalRepository.findByUserId(userId);
    }

    /** How close the user is to a goal, as a percentage - used by the frontend progress bar. */
    public double getProgressPercent(SavingsGoal goal) {
        if (goal.getTargetAmount() == 0) return 0;
        return Math.min(100.0, (goal.getCurrentAmount() / goal.getTargetAmount()) * 100.0);
    }

    public void deleteGoal(Long id) {
        savingsGoalRepository.deleteById(id);
    }
}
