package com.smartnivesh.service;

import com.smartnivesh.entity.User;
import com.smartnivesh.exception.ResourceNotFoundException;
import com.smartnivesh.repository.UserRepository;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Service;

/**
 * Small helper so controllers don't repeat this logic everywhere.
 * JwtAuthFilter already put the user's email into Spring Security's context -
 * this class just looks up the full User row for that email.
 */
@Service
public class CurrentUserService {

    private final UserRepository userRepository;

    public CurrentUserService(UserRepository userRepository) {
        this.userRepository = userRepository;
    }

    public User getCurrentUser() {
        String email = (String) SecurityContextHolder.getContext().getAuthentication().getPrincipal();
        return userRepository.findByEmail(email)
                .orElseThrow(() -> new ResourceNotFoundException("Logged-in user not found"));
    }
}
