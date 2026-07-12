package com.smartnivesh.exception;

/** Thrown when someone tries to register with an email that's already taken. */
public class DuplicateEmailException extends RuntimeException {
    public DuplicateEmailException(String message) {
        super(message);
    }
}
