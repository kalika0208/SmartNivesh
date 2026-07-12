package com.smartnivesh.controller;

import com.smartnivesh.entity.Investment;
import com.smartnivesh.service.CurrentUserService;
import com.smartnivesh.service.InvestmentService;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/investment")
@Tag(name = "Investment", description = "Manage mutual funds, stocks, ETFs, SIPs, gold, FDs, F&O")
public class InvestmentController {

    private final InvestmentService investmentService;
    private final CurrentUserService currentUserService;

    public InvestmentController(InvestmentService investmentService, CurrentUserService currentUserService) {
        this.investmentService = investmentService;
        this.currentUserService = currentUserService;
    }

    @PostMapping
    public Investment addInvestment(@RequestBody Investment investment) {
        investment.setUser(currentUserService.getCurrentUser());
        return investmentService.addInvestment(investment);
    }

    @GetMapping
    public List<Investment> getMyInvestments() {
        return investmentService.getInvestmentsForUser(currentUserService.getCurrentUser().getId());
    }
}
