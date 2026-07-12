package com.smartnivesh.exception;

/** Thrown when login email/password don't match. */
public class InvalidCredentialsException extends RuntimeException {
    public InvalidCredentialsException(String message) {
        super(message);
    }
}
