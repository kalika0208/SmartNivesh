package com.smartnivesh.dto;

import jakarta.validation.constraints.NotBlank;
import lombok.Data;

/** What the client sends to POST /api/auth/login */
@Data
public class LoginRequest {

    @NotBlank(message = "Email is required")
    private String email;

    @NotBlank(message = "Password is required")
    private String password;
}
