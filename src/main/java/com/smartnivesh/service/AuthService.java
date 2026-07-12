package com.smartnivesh.service;

import com.smartnivesh.dto.AuthResponse;
import com.smartnivesh.dto.LoginRequest;
import com.smartnivesh.dto.RegisterRequest;
import com.smartnivesh.entity.User;
import com.smartnivesh.exception.DuplicateEmailException;
import com.smartnivesh.exception.InvalidCredentialsException;
import com.smartnivesh.repository.UserRepository;
import com.smartnivesh.security.JwtUtil;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

/**
 * LOGIC (simple to follow):
 * REGISTER: check email isn't already used -> hash the password (never store
 *           plain text!) -> save the user -> hand back a JWT so they're
 *           immediately logged in.
 * LOGIN:    find user by email -> compare given password against the stored
 *           hash using passwordEncoder.matches() -> if it matches, issue a
 *           new JWT.
 */
@Service
public class AuthService {

    private final UserRepository userRepository;
    private final PasswordEncoder passwordEncoder;
    private final JwtUtil jwtUtil;

    public AuthService(UserRepository userRepository, PasswordEncoder passwordEncoder, JwtUtil jwtUtil) {
        this.userRepository = userRepository;
        this.passwordEncoder = passwordEncoder;
        this.jwtUtil = jwtUtil;
    }

    public AuthResponse register(RegisterRequest request) {
        if (userRepository.existsByEmail(request.getEmail())) {
            throw new DuplicateEmailException("An account with this email already exists");
        }

        User user = new User();
        user.setFullName(request.getFullName());
        user.setEmail(request.getEmail());
        user.setPassword(passwordEncoder.encode(request.getPassword())); // hash, never plain text
        user.setAge(request.getAge());
        user.setRiskProfile(request.getRiskProfile() != null ? request.getRiskProfile() : "MEDIUM");

        userRepository.save(user);

        String token = jwtUtil.generateToken(user.getEmail());
        return new AuthResponse(token, user.getEmail(), user.getFullName());
    }

    public AuthResponse login(LoginRequest request) {
        User user = userRepository.findByEmail(request.getEmail())
                .orElseThrow(() -> new InvalidCredentialsException("Invalid email or password"));

        if (!passwordEncoder.matches(request.getPassword(), user.getPassword())) {
            throw new InvalidCredentialsException("Invalid email or password");
        }

        String token = jwtUtil.generateToken(user.getEmail());
        return new AuthResponse(token, user.getEmail(), user.getFullName());
    }
}
