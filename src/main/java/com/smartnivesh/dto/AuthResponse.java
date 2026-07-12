package com.smartnivesh.dto;

import lombok.AllArgsConstructor;
import lombok.Data;

/** What the server sends back after a successful login/register - the JWT token. */
@Data
@AllArgsConstructor
public class AuthResponse {
    private String token;
    private String email;
    private String fullName;
}
