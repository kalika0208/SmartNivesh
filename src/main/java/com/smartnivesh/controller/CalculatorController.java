package com.smartnivesh.controller;

import com.smartnivesh.dto.CalculatorRequest;
import com.smartnivesh.dto.CalculatorResponse;
import com.smartnivesh.service.CalculatorService;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/calculator")
@Tag(name = "Calculator", description = "SIP, lump-sum, and inflation-adjusted return calculators")
public class CalculatorController {

    private final CalculatorService calculatorService;

    public CalculatorController(CalculatorService calculatorService) {
        this.calculatorService = calculatorService;
    }

    @PostMapping("/lump-sum")
    public CalculatorResponse lumpSum(@RequestBody CalculatorRequest request) {
        return calculatorService.calculateLumpSum(request);
    }

    @PostMapping("/sip")
    public CalculatorResponse sip(@RequestBody CalculatorRequest request) {
        return calculatorService.calculateSip(request);
    }
}
