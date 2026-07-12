package com.smartnivesh.exception;

/** Thrown when we look up something (a user, investment, goal) by ID and it doesn't exist. */
public class ResourceNotFoundException extends RuntimeException {
    public ResourceNotFoundException(String message) {
        super(message);
    }
}
